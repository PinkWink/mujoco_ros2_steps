# One ArUco marker found by the camera handler (in the frame_id of the array header, usually base_footprint)
int32 id
float32 size               # side of the black square (m)
geometry_msgs/Pose pose    # centre of the marker; z axis = the normal the marker faces
float32 normal_yaw         # direction of the normal seen from the base (rad). pi when facing it head-on
float32 distance           # from the camera to the marker (m)
float32[8] corners         # pixel coordinates x1,y1,...,x4,y4
