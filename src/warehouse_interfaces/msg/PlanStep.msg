# One step of a task plan. The Task Manager runs the steps in order.
string action        # navigate | detect | pick | place | arm_pose | gripper | report | answer
string target        # pick/detect: parcel_red|parcel_blue|parcel_yellow|person ... ; arm_pose: pose name ; gripper: open|close
string location      # navigate: destination ; pick: the station with the object ; place: the station to put it on (keys of locations.yaml)
string arm           # left | right | empty = automatic
string note          # a short phrase to show the user (e.g. "going to the pick-up station")
