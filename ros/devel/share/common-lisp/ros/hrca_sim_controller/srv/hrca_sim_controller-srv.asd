
(cl:in-package :asdf)

(defsystem "hrca_sim_controller-srv"
  :depends-on (:roslisp-msg-protocol :roslisp-utils )
  :components ((:file "_package")
    (:file "TriggerSimulation" :depends-on ("_package_TriggerSimulation"))
    (:file "_package_TriggerSimulation" :depends-on ("_package"))
  ))