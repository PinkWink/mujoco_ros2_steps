# Throughput statistics of the camera handler (for tuning on low-end PCs)
std_msgs/Header header
float32 capture_fps       # capture rate in simulation time
float32 realtime_ratio    # simulation time / real time
float32 inference_ms      # the last inference time of the worker
int32 queue_depth
int32 dropped_frames
string[] cameras
