# The true state of an actor (a person, a forklift, ...) as published by the simulator. Ground truth for evaluation.
string name              # the name in actors.yaml
string kind              # person | forklift | pallet | cone | extinguisher
geometry_msgs/Pose pose  # MuJoCo world coordinates (the warehouse is defined so that they coincide with the map origin)
geometry_msgs/Vector3 velocity
bool moving
KeyValue[] attributes    # person: helmet, vest, shirt, height
