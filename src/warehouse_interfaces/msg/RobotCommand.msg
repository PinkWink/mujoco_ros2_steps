# One structured command
string request_id
string intent            # move_object | go_to | find | report | answer | arm_pose | gripper | stop
string target            # name of an object, person or pose (e.g. parcel_red, person, ready)
string source            # where move_object starts
string destination       # where move_object / go_to ends
KeyValue[] params        # more arguments (e.g. attributes=helmet:false, question=...)
string utterance         # the original text
