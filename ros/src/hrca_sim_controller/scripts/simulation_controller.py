#!/usr/bin/env python

"""
Human-Robot Collaboration Simulation Controller

功能概述：
- 独立控制 Franka 机器人 和 SMPL 人体模型 的运动启停
- 机器人默认循环执行 [A → B → Home]
- 人体动画由 smpl_visualizer 节点驱动，本节点仅发布启停信号

操作说明（在本终端按以下键）：

  R : 切换机器人运动（启动/暂停）
      - 默认路径 [A → B → Home] 循环
      - 暂停后恢复会继续向序列中的下一点运动

  H : 切换人体运动（启动/暂停）
      - 人体动画由外部 smpl_visualizer 节点播放
      - 暂停时冻结当前帧，恢复时从中断帧继续播放

"""

import rospy
import sys
import select
import tty
import termios
from std_msgs.msg import Bool
from geometry_msgs.msg import Pose
from hrca_sim_controller.srv import TriggerSimulation, TriggerSimulationResponse
import threading
import moveit_commander
from tf.transformations import quaternion_from_euler
import time


class SimulationController:
    def __init__(self):
        # ===== 状态控制 =====
        self.robot_running = False
        self.human_running = False
        self.state_lock = threading.Lock()

        # ===== MoveIt 初始化 =====
        moveit_commander.roscpp_initialize(sys.argv)
        self.robot = moveit_commander.RobotCommander()
        self.scene = moveit_commander.PlanningSceneInterface()
        self.group_name = "robot"
        self.arm_group = moveit_commander.MoveGroupCommander(self.group_name)
        self.arm_group.set_end_effector_link("panda_hand")
        self.arm_group.set_planning_time(5.0)
        self.arm_group.set_goal_tolerance(0.01)
        # self.hand_group = moveit_commander.MoveGroupCommander("hand")

        # ===== 预设目标点（固定序列）=====
        self.waypoints = [
            self._create_pose(0.2, 0.2, 0.4, 3.14, 0.0, 0.0),   # A
            self._create_pose(0.2, -0.2, 0.6, 3.14, 0.0, 1.57), # B
            self._create_pose(0.3, 0.0, 0.5, 3.14, 0.0, 0.785)  # Home
        ]
        self.current_index = 0  # 下一个要执行的 waypoint 索引

        # ===== ROS 接口 =====
        self.trigger_service = rospy.Service('/simulation/trigger', TriggerSimulation, self.handle_trigger)
        self.state_pub = rospy.Publisher('/simulation/running', Bool, queue_size=1, latch=True)
        self.human_state_pub = rospy.Publisher('/human/running', Bool, queue_size=1, latch=True)
        self.publish_global_state()

        rospy.loginfo("Simulation Controller ready.")
        rospy.loginfo("Keyboard commands (press in this terminal):")
        rospy.loginfo("  R : Toggle ROBOT motion (start/pause)")
        rospy.loginfo("  H : Toggle HUMAN motion (start/pause)")

        # ===== 启动机器人控制线程 =====
        self.robot_thread = threading.Thread(target=self.robot_worker, daemon=True)
        self.robot_thread.start()

    def _create_pose(self, x, y, z, roll, pitch, yaw):
        pose = Pose()
        pose.position.x = x
        pose.position.y = y
        pose.position.z = z
        q = quaternion_from_euler(roll, pitch, yaw)
        pose.orientation.x = q[0]
        pose.orientation.y = q[1]
        pose.orientation.z = q[2]
        pose.orientation.w = q[3]
        return pose

    def handle_trigger(self, req):
        """全局启停（保留兼容性）"""
        with self.state_lock:
            self.robot_running = req.start
            self.human_running = req.start
            self.publish_global_state()
            human_msg = Bool()
            human_msg.data = self.human_running
            self.human_state_pub.publish(human_msg)
            action = "started" if req.start else "stopped"
            rospy.loginfo(f"Global simulation {action}.")
            return TriggerSimulationResponse(success=True, message=f"Global {action}")

    def publish_global_state(self):
        msg = Bool()
        msg.data = self.robot_running or self.human_running
        self.state_pub.publish(msg)

    def get_key(self):
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(sys.stdin.fileno())
            if select.select([sys.stdin], [], [], 0.05)[0]:
                key = sys.stdin.read(1).lower()
            else:
                key = None
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        return key

    def process_key(self, key):
        with self.state_lock:
            if key == 'r':
                self.robot_running = not self.robot_running
                state = "STARTED" if self.robot_running else "PAUSED"
                rospy.loginfo(f"[ROBOT] {state}")
            elif key == 'h':
                self.human_running = not self.human_running
                human_msg = Bool()
                human_msg.data = self.human_running
                self.human_state_pub.publish(human_msg)
                state = "STARTED" if self.human_running else "PAUSED"
                rospy.loginfo(f"[HUMAN] {state}")

    def robot_worker(self):
        """独立线程：负责机器人运动，避免阻塞主线程"""
        rate = rospy.Rate(0.5)  # 每2秒尝试一次（可根据需要调整）
        while not rospy.is_shutdown():
            with self.state_lock:
                running = self.robot_running

            if running:
                try:
                    target = self.waypoints[self.current_index]
                    self.arm_group.set_pose_target(target)
                    success, plan, _, _ = self.arm_group.plan()
                    if success:
                        executed = self.arm_group.execute(plan, wait=True)  # 阻塞此线程，但不影响主线程
                        if executed:
                            rospy.loginfo(f"Reached waypoint {self.current_index + 1}/3")
                            self.current_index = (self.current_index + 1) % len(self.waypoints)
                        else:
                            rospy.logwarn("Execution failed.")
                    else:
                        rospy.logwarn("Planning failed.")
                except Exception as e:
                    rospy.logerr(f"Robot motion error: {e}")
                    time.sleep(1)
            else:
                time.sleep(0.1)
            rate.sleep()

    def control_loop(self):
        """主线程：只处理键盘输入"""
        rospy.loginfo("Press keys in this terminal to control robot/human.")
        while not rospy.is_shutdown():
            key = self.get_key()
            if key:
                self.process_key(key)
            rospy.sleep(0.01)  # 轻量休眠

    def run(self):
        self.control_loop()


if __name__ == '__main__':
    rospy.init_node('simulation_controller')
    controller = SimulationController()
    controller.run()