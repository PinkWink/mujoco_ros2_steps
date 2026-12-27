# Episode 11. TF and RViz: leave it to robot_state_publisher

The bridge of episode 9 computed the TF itself, with body names typed by hand. A larger robot cannot be done
that way. Here the work is split:

| Who | What |
|---|---|
| `urdf_bridge.py` | what only the simulator knows: `/joint_states`, `/clock`, the camera image |
| `robot_state_publisher` | the URDF + `/joint_states` → `/tf` and `/tf_static` for every link |
| RViz | draws the shapes of the URDF at the places of `/tf` |

Everything starts from the same URDF: the MuJoCo model is built from it (episode 7), so the simulator and the
TF agree.

Needs the workspace of episode 8. `source scripts/env.sh` in all three terminals.

## 1. The bridge

Terminal 1:

```bash
cd ~/mujoco_ros2_steps
git pull
python lessons/01_mujoco_ros2/urdf_bridge.py --viewer
# [INFO] [urdf_bridge]: bridge up: joints ['joint1', 'joint2'], 2 actuators, cmd on /cmd
```

Terminal 2:

```bash
ros2 topic list          # /joint_states is there, /tf is not; /tip_pose is the camera pose computed by MuJoCo
```

## 2. robot_state_publisher and RViz

Terminal 2:

```bash
ros2 launch lessons/01_mujoco_ros2/view_urdf.launch.py sim:=true
```

`sim:=true` sets `use_sim_time` for both nodes (episode 10). RViz shows the arm with the axes and the name of
every link, and the camera image at the top left. With the arm upright the camera looks at the empty sky, so the
image is black.

(Without `sim:=true` and without a bridge, the launch file starts sliders that publish `/joint_states`.)

## 3. A command

Terminal 3:

```bash
ros2 topic pub -1 /cmd std_msgs/msg/Float64MultiArray "{data: [0.6, 1.5]}"
```

The arm bends in RViz and in the MuJoCo viewer, and the two boxes come into the camera image. MuJoCo moved;
RViz follows `/joint_states`. The image is drawn by MuJoCo: an ideal sensor without noise.

## 4. TF next to the simulator

```bash
ros2 node list                                                   # /robot_state_publisher /rviz /urdf_bridge
ros2 topic list | grep tf                                        # /tf (moving joints), /tf_static (fixed joints)
ros2 run tf2_ros tf2_echo base_link camera_optical_frame         # Translation: [0.404, 0.000, 0.151]   Ctrl+C
ros2 topic echo /tip_pose --once --field pose.position           # x 0.404, y 0.0, z 0.151
```

The transform computed from the URDF and the pose inside MuJoCo are the same.

Stop the launch and the bridge with Ctrl+C. RViz may print an `[ERROR]` line while it closes; nothing is wrong.

## Next

Episode 11-1 reads `urdf_bridge.py`.
