# One remembered person or object met on patrol
string id
string kind
KeyValue[] attributes
geometry_msgs/PoseStamped pose   # map coordinates
string place                     # the name of the nearest place in locations.yaml
builtin_interfaces/Time first_seen
builtin_interfaces/Time last_seen
int32 sightings
string snapshot_path
string description               # a one-line description made by rules
