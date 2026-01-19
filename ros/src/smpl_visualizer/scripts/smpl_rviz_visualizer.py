#!/usr/bin/env python3

"""
ROS环境下使用RViz显示SMPL模型的节点（完整版）
解析GLAMR输出的pkl文件并在RViz中复现SMPL模型动作
依赖: smplx, torch
"""

import rospy
import numpy as np
import pickle
import sys
import os
from visualization_msgs.msg import Marker, MarkerArray
from geometry_msgs.msg import Point, Pose, Quaternion
from std_msgs.msg import Header, ColorRGBA
from tf2_ros import TransformBroadcaster
from geometry_msgs.msg import TransformStamped
import tf.transformations as tf_trans
from typing import List, Optional
from std_msgs.msg import Bool

# 导入 smplx 和 torch（用于 SMPL 前向计算）
try:
    import smplx
    import torch
except ImportError as e:
    rospy.logfatal(f"缺少依赖: {e}. 请安装 smplx 和 torch: pip install smplx torch")
    sys.exit(1)


class GLAMRDataParser:
    """GLAMR数据解析器"""
    
    def __init__(self, pkl_file: str):
        self.pkl_path = pkl_file
        self.data = None
        self.person_data = None
        
    def load_data(self, person_id: int = 0) -> dict:
        if not os.path.exists(self.pkl_path):
            raise FileNotFoundError(f"文件不存在: {self.pkl_path}")
            
        with open(self.pkl_path, 'rb') as f:
            self.data = pickle.load(f)
            
        if 'person_data' not in self.data:
            raise ValueError("数据格式错误：缺少 'person_data'")
            
        if person_id not in self.data['person_data']:
            raise ValueError(f"人物ID {person_id} 不存在于数据中")
            
        self.person_data = self.data['person_data'][person_id]
        return self.person_data
    
    def get_smpl_parameters(self) -> tuple:
        if self.person_data is None:
            raise ValueError("请先加载数据")
            
        smpl_poses = self.person_data['smpl_pose']           # (N, 69)
        smpl_orient = self.person_data['smpl_orient_world']  # (N, 3)
        root_trans = self.person_data['root_trans_world']    # (N, 3)
        smpl_beta = self.person_data['smpl_beta']            # (10,)
        
        rospy.loginfo(f"加载成功: 帧数={len(smpl_poses)}, beta shape={smpl_beta.shape}")
        return smpl_poses, smpl_orient, root_trans, smpl_beta


class SMPLVisualizer:
    """SMPL模型在RViz中的完整可视化器（使用真实SMPL网格）"""
    
    def __init__(self):
        rospy.init_node('smpl_visualizer', anonymous=True)
        
        # ROS 参数
        queue_size = rospy.get_param('~queue_size', 50)
        self.rate_hz = rospy.get_param('~rate', 10)
        self.frame_id = rospy.get_param('~frame_id', 'world')
        self.pkl_file = rospy.get_param('~pkl_file', '')
        self.person_id = rospy.get_param('~person_id', 0)
        self.scale_factor = rospy.get_param('~scale_factor', 1.0)
        self.smpl_model_path = rospy.get_param('~smpl_model_path', '')
        self.model_type = rospy.get_param('~model_type', 'smpl')  # 'smpl', 'smplx'
        self.gender = rospy.get_param('~gender', 'neutral')       # 'male', 'female', 'neutral'
        self.global_yaw_offset = rospy.get_param('~global_yaw_offset', -1.5708)  # 默认 -90°

        if not self.pkl_file:
            rospy.logfatal("必须通过参数 ~pkl_file 指定GLAMR pkl文件路径")
            sys.exit(1)
        if not self.smpl_model_path:
            rospy.logfatal("必须通过参数 ~smpl_model_path 指定SMPL模型文件路径（如 SMPL_NEUTRAL.pkl）")
            sys.exit(1)

        # 订阅器
        self.human_running = False
        self.human_state_sub = rospy.Subscriber('/human/running', Bool, self.human_state_callback)

        # 发布器
        self.marker_pub = rospy.Publisher('smpl_mesh_markers', MarkerArray, queue_size=queue_size)
        self.tf_broadcaster = TransformBroadcaster()
        self.rate = rospy.Rate(self.rate_hz)
        
        # 加载数据
        self.glamr_parser = GLAMRDataParser(self.pkl_file)
        try:
            self.glamr_parser.load_data(self.person_id)
            self.smpl_poses, self.smpl_orient, self.root_trans, self.smpl_beta = self.glamr_parser.get_smpl_parameters()
            self.total_frames = len(self.smpl_poses)
        except Exception as e:
            rospy.logerr(f"加载GLAMR数据失败: {e}")
            sys.exit(1)
        
        # 初始化 SMPL 模型（使用 smplx）
        try:
            self.smpl_model = smplx.create(
                model_path=self.smpl_model_path,
                model_type='smpl',
                gender=self.gender,
                num_betas=10,
                use_face_contour=False,
                ext='pkl'
            )
            rospy.loginfo(f"成功加载SMPL模型: {self.smpl_model_path}, gender={self.gender}")
        except Exception as e:
            rospy.logerr(f"加载SMPL模型失败: {e}")
            sys.exit(1)
        
        # 缓存所有帧的 vertices 和 joints（可选，也可逐帧计算）
        self._precompute_all_frames()
        
        self.current_frame = 0
        rospy.loginfo("SMPL Visualizer 初始化完成")

    def _precompute_all_frames(self):
        """预计算所有帧的顶点和关节点（支持 per-frame beta）"""
        N = self.total_frames
        device = torch.device('cpu')  # 可改 'cuda' 如果有 GPU
        
        # 获取 beta：可能是 (10,) 或 (N, 10)
        beta_array = np.array(self.smpl_beta)
        if beta_array.ndim == 1:
            # 全局 beta -> 广播到每帧
            betas = torch.tensor(beta_array, dtype=torch.float32).unsqueeze(0).repeat(N, 1)  # (N, 10)
        elif beta_array.ndim == 2:
            if beta_array.shape[0] == N:
                # 每帧有自己的 beta
                betas = torch.tensor(beta_array, dtype=torch.float32)  # (N, 10)
            else:
                rospy.logwarn(f"Beta shape {beta_array.shape} 与帧数 {N} 不匹配，尝试广播第一帧")
                betas = torch.tensor(beta_array[0], dtype=torch.float32).unsqueeze(0).repeat(N, 1)
        else:
            raise ValueError(f"不支持的 beta 维度: {beta_array.shape}")
        
        # 注意：GLAMR 的 smpl_pose 是 (N, 69)，且不含全局旋转
        body_pose = torch.tensor(self.smpl_poses[:, :], dtype=torch.float32)   # (N, 69) —— 全部作为 body_pose
        global_orient = torch.tensor(self.smpl_orient, dtype=torch.float32)    # (N, 3)
        transl = torch.tensor(self.root_trans, dtype=torch.float32)            # (N, 3)
        
        # 前向计算
        with torch.no_grad():
            output = self.smpl_model(
                betas=betas,
                body_pose=body_pose,          # 注意：smplx 的 body_pose 需要是 (N, 69)
                global_orient=global_orient,
                transl=transl
            )
        
        vertices = output.vertices.cpu().numpy()  # (N, V, 3)
        joints = output.joints.cpu().numpy()      # (N, J, 3)

        # === 动态 Z 轴旋转 ===
        theta = self.global_yaw_offset
        cos_t = np.cos(theta)
        sin_t = np.sin(theta)
        R_z = np.array([
            [cos_t,  sin_t, 0.0],
            [-sin_t, cos_t, 0.0],
            [0.0,    0.0,   1.0]
        ], dtype=np.float32)

        # 应用旋转到所有顶点和关节
        self.all_vertices = np.einsum('ij,nvj->nvi', R_z, vertices)  # (N, V, 3)
        self.all_joints = np.einsum('ij,nvj->nvi', R_z, joints)      # (N, J, 3)
        
        rospy.loginfo(f"预计算完成: vertices shape={self.all_vertices.shape}, joints shape={self.all_joints.shape}")
    def create_mesh_marker(self, vertices: np.ndarray, faces: np.ndarray, marker_id: int = 0) -> Marker:
        marker = Marker()
        marker.header.frame_id = self.frame_id
        marker.header.stamp = rospy.Time.now()
        marker.ns = "smpl_body"
        marker.id = marker_id
        marker.type = Marker.TRIANGLE_LIST
        marker.action = Marker.ADD
        marker.pose.orientation.w = 1.0  # 无额外旋转（已在顶点中体现）
        
        # 缩放和平移已在 SMPL 前向中完成，这里只做整体缩放
        for face in faces:
            for idx in face:
                v = vertices[idx] * self.scale_factor
                p = Point(x=v[0], y=v[1], z=v[2])
                marker.points.append(p)
        
        marker.color = ColorRGBA(r=0.8, g=0.3, b=0.3, a=0.8)
        marker.scale.x = marker.scale.y = marker.scale.z = 1.0  # 已在顶点缩放
        return marker

    def create_joint_markers(self, joint_positions: np.ndarray) -> List[Marker]:
        markers = []
        for i, pos in enumerate(joint_positions):
            marker = Marker()
            marker.header.frame_id = self.frame_id
            marker.header.stamp = rospy.Time.now()
            marker.ns = "smpl_joints"
            marker.id = i
            marker.type = Marker.SPHERE
            marker.action = Marker.ADD
            marker.pose.position.x = pos[0] * self.scale_factor
            marker.pose.position.y = pos[1] * self.scale_factor
            marker.pose.position.z = pos[2] * self.scale_factor
            marker.pose.orientation.w = 1.0
            marker.scale.x = marker.scale.y = marker.scale.z = 0.04 * self.scale_factor
            marker.color = ColorRGBA(r=0.0, g=1.0, b=0.0, a=1.0)
            markers.append(marker)
        return markers

    def create_bone_markers(self, joint_positions: np.ndarray) -> List[Marker]:
        # SMPL 24 关节的标准连接（参考 SMPL joint map）
        bones = [
            (0, 1), (0, 2), (0, 3), (1, 4), (2, 5), (3, 6),
            (4, 7), (5, 8), (6, 9), (7, 10), (8, 11), (9, 12),
            (9, 13), (9, 14), (12, 15), (13, 16), (14, 17),
            (16, 18), (17, 19), (18, 20), (19, 21), (20, 22), (21, 23)
        ]
        markers = []
        for i, (u, v) in enumerate(bones):
            if u >= len(joint_positions) or v >= len(joint_positions):
                continue
            marker = Marker()
            marker.header.frame_id = self.frame_id
            marker.header.stamp = rospy.Time.now()
            marker.ns = "smpl_bones"
            marker.id = i
            marker.type = Marker.LINE_STRIP
            marker.action = Marker.ADD
            marker.pose.orientation.w = 1.0
            marker.scale.x = 0.02 * self.scale_factor
            marker.color = ColorRGBA(r=0.0, g=0.5, b=1.0, a=1.0)
            
            p1 = Point()
            p1.x = joint_positions[u][0] * self.scale_factor
            p1.y = joint_positions[u][1] * self.scale_factor
            p1.z = joint_positions[u][2] * self.scale_factor
            
            p2 = Point()
            p2.x = joint_positions[v][0] * self.scale_factor
            p2.y = joint_positions[v][1] * self.scale_factor
            p2.z = joint_positions[v][2] * self.scale_factor
            
            marker.points = [p1, p2]
            markers.append(marker)
        return markers

    def publish_frame(self, frame_idx: int):
        if frame_idx >= self.total_frames:
            return
        
        vertices = self.all_vertices[frame_idx]  # (V, 3)
        joints = self.all_joints[frame_idx]      # (24, 3) 或 (45, 3) —— 我们只取前24个
        faces = self.smpl_model.faces            # (F, 3)

        marker_array = MarkerArray()

        # Body mesh
        mesh_marker = self.create_mesh_marker(vertices, faces, marker_id=0)
        marker_array.markers.append(mesh_marker)

        # Joints (first 24)
        joint_positions = joints[:24]
        joint_markers = self.create_joint_markers(joint_positions)
        for i, m in enumerate(joint_markers):
            m.id = 100 + i
            marker_array.markers.append(m)

        # Bones
        bone_markers = self.create_bone_markers(joint_positions)
        for i, m in enumerate(bone_markers):
            m.id = 200 + i
            marker_array.markers.append(m)

        # 清除旧标记（可选，也可不清除，靠 ID 覆盖）
        # 此处依赖 ID 不变，所以不需要 DELETE

        self.marker_pub.publish(marker_array)

    def human_state_callback(self, msg):
        self.human_running = msg.data
        if not self.human_running:
            rospy.loginfo("Human motion PAUSED at frame %d", self.current_frame)
        else:
            rospy.loginfo("Human motion RESUMED from frame %d", self.current_frame)

    def run(self):
        rospy.loginfo(f"等待人体启动信号... 共 {self.total_frames} 帧，速率 {self.rate_hz} Hz")
        
        # 初始发布第 0 帧（静止状态）
        self.publish_frame(self.current_frame)
        
        while not rospy.is_shutdown():
            if self.human_running:
                # 推进帧索引（循环播放）
                self.current_frame = (self.current_frame + 1) % self.total_frames
            
            # 无论是否运行，都发布当前帧（保持可见）
            self.publish_frame(self.current_frame)
            
            self.rate.sleep()


if __name__ == '__main__':
    try:
        visualizer = SMPLVisualizer()
        visualizer.run()
    except rospy.ROSInterruptException:
        pass
    except Exception as e:
        rospy.logerr(f"节点异常退出: {e}")
        raise