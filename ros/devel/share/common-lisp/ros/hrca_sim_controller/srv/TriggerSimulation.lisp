; Auto-generated. Do not edit!


(cl:in-package hrca_sim_controller-srv)


;//! \htmlinclude TriggerSimulation-request.msg.html

(cl:defclass <TriggerSimulation-request> (roslisp-msg-protocol:ros-message)
  ((start
    :reader start
    :initarg :start
    :type cl:boolean
    :initform cl:nil))
)

(cl:defclass TriggerSimulation-request (<TriggerSimulation-request>)
  ())

(cl:defmethod cl:initialize-instance :after ((m <TriggerSimulation-request>) cl:&rest args)
  (cl:declare (cl:ignorable args))
  (cl:unless (cl:typep m 'TriggerSimulation-request)
    (roslisp-msg-protocol:msg-deprecation-warning "using old message class name hrca_sim_controller-srv:<TriggerSimulation-request> is deprecated: use hrca_sim_controller-srv:TriggerSimulation-request instead.")))

(cl:ensure-generic-function 'start-val :lambda-list '(m))
(cl:defmethod start-val ((m <TriggerSimulation-request>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader hrca_sim_controller-srv:start-val is deprecated.  Use hrca_sim_controller-srv:start instead.")
  (start m))
(cl:defmethod roslisp-msg-protocol:serialize ((msg <TriggerSimulation-request>) ostream)
  "Serializes a message object of type '<TriggerSimulation-request>"
  (cl:write-byte (cl:ldb (cl:byte 8 0) (cl:if (cl:slot-value msg 'start) 1 0)) ostream)
)
(cl:defmethod roslisp-msg-protocol:deserialize ((msg <TriggerSimulation-request>) istream)
  "Deserializes a message object of type '<TriggerSimulation-request>"
    (cl:setf (cl:slot-value msg 'start) (cl:not (cl:zerop (cl:read-byte istream))))
  msg
)
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql '<TriggerSimulation-request>)))
  "Returns string type for a service object of type '<TriggerSimulation-request>"
  "hrca_sim_controller/TriggerSimulationRequest")
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql 'TriggerSimulation-request)))
  "Returns string type for a service object of type 'TriggerSimulation-request"
  "hrca_sim_controller/TriggerSimulationRequest")
(cl:defmethod roslisp-msg-protocol:md5sum ((type (cl:eql '<TriggerSimulation-request>)))
  "Returns md5sum for a message object of type '<TriggerSimulation-request>"
  "570b7d04f9d3b17893f17c4fdcf5ca06")
(cl:defmethod roslisp-msg-protocol:md5sum ((type (cl:eql 'TriggerSimulation-request)))
  "Returns md5sum for a message object of type 'TriggerSimulation-request"
  "570b7d04f9d3b17893f17c4fdcf5ca06")
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql '<TriggerSimulation-request>)))
  "Returns full string definition for message of type '<TriggerSimulation-request>"
  (cl:format cl:nil "bool start          # true = 开始, false = 暂停~%~%~%"))
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql 'TriggerSimulation-request)))
  "Returns full string definition for message of type 'TriggerSimulation-request"
  (cl:format cl:nil "bool start          # true = 开始, false = 暂停~%~%~%"))
(cl:defmethod roslisp-msg-protocol:serialization-length ((msg <TriggerSimulation-request>))
  (cl:+ 0
     1
))
(cl:defmethod roslisp-msg-protocol:ros-message-to-list ((msg <TriggerSimulation-request>))
  "Converts a ROS message object to a list"
  (cl:list 'TriggerSimulation-request
    (cl:cons ':start (start msg))
))
;//! \htmlinclude TriggerSimulation-response.msg.html

(cl:defclass <TriggerSimulation-response> (roslisp-msg-protocol:ros-message)
  ((success
    :reader success
    :initarg :success
    :type cl:boolean
    :initform cl:nil)
   (message
    :reader message
    :initarg :message
    :type cl:string
    :initform ""))
)

(cl:defclass TriggerSimulation-response (<TriggerSimulation-response>)
  ())

(cl:defmethod cl:initialize-instance :after ((m <TriggerSimulation-response>) cl:&rest args)
  (cl:declare (cl:ignorable args))
  (cl:unless (cl:typep m 'TriggerSimulation-response)
    (roslisp-msg-protocol:msg-deprecation-warning "using old message class name hrca_sim_controller-srv:<TriggerSimulation-response> is deprecated: use hrca_sim_controller-srv:TriggerSimulation-response instead.")))

(cl:ensure-generic-function 'success-val :lambda-list '(m))
(cl:defmethod success-val ((m <TriggerSimulation-response>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader hrca_sim_controller-srv:success-val is deprecated.  Use hrca_sim_controller-srv:success instead.")
  (success m))

(cl:ensure-generic-function 'message-val :lambda-list '(m))
(cl:defmethod message-val ((m <TriggerSimulation-response>))
  (roslisp-msg-protocol:msg-deprecation-warning "Using old-style slot reader hrca_sim_controller-srv:message-val is deprecated.  Use hrca_sim_controller-srv:message instead.")
  (message m))
(cl:defmethod roslisp-msg-protocol:serialize ((msg <TriggerSimulation-response>) ostream)
  "Serializes a message object of type '<TriggerSimulation-response>"
  (cl:write-byte (cl:ldb (cl:byte 8 0) (cl:if (cl:slot-value msg 'success) 1 0)) ostream)
  (cl:let ((__ros_str_len (cl:length (cl:slot-value msg 'message))))
    (cl:write-byte (cl:ldb (cl:byte 8 0) __ros_str_len) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 8) __ros_str_len) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 16) __ros_str_len) ostream)
    (cl:write-byte (cl:ldb (cl:byte 8 24) __ros_str_len) ostream))
  (cl:map cl:nil #'(cl:lambda (c) (cl:write-byte (cl:char-code c) ostream)) (cl:slot-value msg 'message))
)
(cl:defmethod roslisp-msg-protocol:deserialize ((msg <TriggerSimulation-response>) istream)
  "Deserializes a message object of type '<TriggerSimulation-response>"
    (cl:setf (cl:slot-value msg 'success) (cl:not (cl:zerop (cl:read-byte istream))))
    (cl:let ((__ros_str_len 0))
      (cl:setf (cl:ldb (cl:byte 8 0) __ros_str_len) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 8) __ros_str_len) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 16) __ros_str_len) (cl:read-byte istream))
      (cl:setf (cl:ldb (cl:byte 8 24) __ros_str_len) (cl:read-byte istream))
      (cl:setf (cl:slot-value msg 'message) (cl:make-string __ros_str_len))
      (cl:dotimes (__ros_str_idx __ros_str_len msg)
        (cl:setf (cl:char (cl:slot-value msg 'message) __ros_str_idx) (cl:code-char (cl:read-byte istream)))))
  msg
)
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql '<TriggerSimulation-response>)))
  "Returns string type for a service object of type '<TriggerSimulation-response>"
  "hrca_sim_controller/TriggerSimulationResponse")
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql 'TriggerSimulation-response)))
  "Returns string type for a service object of type 'TriggerSimulation-response"
  "hrca_sim_controller/TriggerSimulationResponse")
(cl:defmethod roslisp-msg-protocol:md5sum ((type (cl:eql '<TriggerSimulation-response>)))
  "Returns md5sum for a message object of type '<TriggerSimulation-response>"
  "570b7d04f9d3b17893f17c4fdcf5ca06")
(cl:defmethod roslisp-msg-protocol:md5sum ((type (cl:eql 'TriggerSimulation-response)))
  "Returns md5sum for a message object of type 'TriggerSimulation-response"
  "570b7d04f9d3b17893f17c4fdcf5ca06")
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql '<TriggerSimulation-response>)))
  "Returns full string definition for message of type '<TriggerSimulation-response>"
  (cl:format cl:nil "bool success~%string message~%~%~%"))
(cl:defmethod roslisp-msg-protocol:message-definition ((type (cl:eql 'TriggerSimulation-response)))
  "Returns full string definition for message of type 'TriggerSimulation-response"
  (cl:format cl:nil "bool success~%string message~%~%~%"))
(cl:defmethod roslisp-msg-protocol:serialization-length ((msg <TriggerSimulation-response>))
  (cl:+ 0
     1
     4 (cl:length (cl:slot-value msg 'message))
))
(cl:defmethod roslisp-msg-protocol:ros-message-to-list ((msg <TriggerSimulation-response>))
  "Converts a ROS message object to a list"
  (cl:list 'TriggerSimulation-response
    (cl:cons ':success (success msg))
    (cl:cons ':message (message msg))
))
(cl:defmethod roslisp-msg-protocol:service-request-type ((msg (cl:eql 'TriggerSimulation)))
  'TriggerSimulation-request)
(cl:defmethod roslisp-msg-protocol:service-response-type ((msg (cl:eql 'TriggerSimulation)))
  'TriggerSimulation-response)
(cl:defmethod roslisp-msg-protocol:ros-datatype ((msg (cl:eql 'TriggerSimulation)))
  "Returns string type for a service object of type '<TriggerSimulation>"
  "hrca_sim_controller/TriggerSimulation")