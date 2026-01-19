;; Auto-generated. Do not edit!


(when (boundp 'hrca_sim_controller::TriggerSimulation)
  (if (not (find-package "HRCA_SIM_CONTROLLER"))
    (make-package "HRCA_SIM_CONTROLLER"))
  (shadow 'TriggerSimulation (find-package "HRCA_SIM_CONTROLLER")))
(unless (find-package "HRCA_SIM_CONTROLLER::TRIGGERSIMULATION")
  (make-package "HRCA_SIM_CONTROLLER::TRIGGERSIMULATION"))
(unless (find-package "HRCA_SIM_CONTROLLER::TRIGGERSIMULATIONREQUEST")
  (make-package "HRCA_SIM_CONTROLLER::TRIGGERSIMULATIONREQUEST"))
(unless (find-package "HRCA_SIM_CONTROLLER::TRIGGERSIMULATIONRESPONSE")
  (make-package "HRCA_SIM_CONTROLLER::TRIGGERSIMULATIONRESPONSE"))

(in-package "ROS")





(defclass hrca_sim_controller::TriggerSimulationRequest
  :super ros::object
  :slots (_start ))

(defmethod hrca_sim_controller::TriggerSimulationRequest
  (:init
   (&key
    ((:start __start) nil)
    )
   (send-super :init)
   (setq _start __start)
   self)
  (:start
   (&optional (__start :null))
   (if (not (eq __start :null)) (setq _start __start)) _start)
  (:serialization-length
   ()
   (+
    ;; bool _start
    1
    ))
  (:serialize
   (&optional strm)
   (let ((s (if strm strm
              (make-string-output-stream (send self :serialization-length)))))
     ;; bool _start
       (if _start (write-byte -1 s) (write-byte 0 s))
     ;;
     (if (null strm) (get-output-stream-string s))))
  (:deserialize
   (buf &optional (ptr- 0))
   ;; bool _start
     (setq _start (not (= 0 (sys::peek buf ptr- :char)))) (incf ptr- 1)
   ;;
   self)
  )

(defclass hrca_sim_controller::TriggerSimulationResponse
  :super ros::object
  :slots (_success _message ))

(defmethod hrca_sim_controller::TriggerSimulationResponse
  (:init
   (&key
    ((:success __success) nil)
    ((:message __message) "")
    )
   (send-super :init)
   (setq _success __success)
   (setq _message (string __message))
   self)
  (:success
   (&optional (__success :null))
   (if (not (eq __success :null)) (setq _success __success)) _success)
  (:message
   (&optional __message)
   (if __message (setq _message __message)) _message)
  (:serialization-length
   ()
   (+
    ;; bool _success
    1
    ;; string _message
    4 (length _message)
    ))
  (:serialize
   (&optional strm)
   (let ((s (if strm strm
              (make-string-output-stream (send self :serialization-length)))))
     ;; bool _success
       (if _success (write-byte -1 s) (write-byte 0 s))
     ;; string _message
       (write-long (length _message) s) (princ _message s)
     ;;
     (if (null strm) (get-output-stream-string s))))
  (:deserialize
   (buf &optional (ptr- 0))
   ;; bool _success
     (setq _success (not (= 0 (sys::peek buf ptr- :char)))) (incf ptr- 1)
   ;; string _message
     (let (n) (setq n (sys::peek buf ptr- :integer)) (incf ptr- 4) (setq _message (subseq buf ptr- (+ ptr- n))) (incf ptr- n))
   ;;
   self)
  )

(defclass hrca_sim_controller::TriggerSimulation
  :super ros::object
  :slots ())

(setf (get hrca_sim_controller::TriggerSimulation :md5sum-) "570b7d04f9d3b17893f17c4fdcf5ca06")
(setf (get hrca_sim_controller::TriggerSimulation :datatype-) "hrca_sim_controller/TriggerSimulation")
(setf (get hrca_sim_controller::TriggerSimulation :request) hrca_sim_controller::TriggerSimulationRequest)
(setf (get hrca_sim_controller::TriggerSimulation :response) hrca_sim_controller::TriggerSimulationResponse)

(defmethod hrca_sim_controller::TriggerSimulationRequest
  (:response () (instance hrca_sim_controller::TriggerSimulationResponse :init)))

(setf (get hrca_sim_controller::TriggerSimulationRequest :md5sum-) "570b7d04f9d3b17893f17c4fdcf5ca06")
(setf (get hrca_sim_controller::TriggerSimulationRequest :datatype-) "hrca_sim_controller/TriggerSimulationRequest")
(setf (get hrca_sim_controller::TriggerSimulationRequest :definition-)
      "bool start          # true = 开始, false = 暂停
---
bool success
string message
")

(setf (get hrca_sim_controller::TriggerSimulationResponse :md5sum-) "570b7d04f9d3b17893f17c4fdcf5ca06")
(setf (get hrca_sim_controller::TriggerSimulationResponse :datatype-) "hrca_sim_controller/TriggerSimulationResponse")
(setf (get hrca_sim_controller::TriggerSimulationResponse :definition-)
      "bool start          # true = 开始, false = 暂停
---
bool success
string message
")



(provide :hrca_sim_controller/TriggerSimulation "570b7d04f9d3b17893f17c4fdcf5ca06")


