# One detection from the camera handler (Python). The image itself is not published.
string label             # YOLO class or colour name
float32 score
int32 track_id           # -1 without tracking
string camera            # base_camera | head_camera | left_wrist_camera | right_wrist_camera
float32[4] bbox_xyxy     # pixel coordinates (x1, y1, x2, y2)
bool has_position
geometry_msgs/PointStamped position   # in the frame named by frame_id (optical_frame or map)
KeyValue[] attributes    # person: helmet, vest, ...
