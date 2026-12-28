# A Mobile Dual-Arm Robot with MuJoCo and ROS 2, Step by Step

Code and guides of the PinkLAB video course. A mobile robot with two arms (PL-2M) works in a MuJoCo copy of an
exhibition booth: it drives with Nav2, moves its arms with MoveIt, and carries cups from a drinks stand to the tables.
The course builds this one step at a time, starting from `pip install mujoco`.

- Simulation only. No real robot is needed and none is driven by this code.
- Ubuntu 24.04 and ROS 2 Jazzy. Part 1 needs only Python and MuJoCo.
- MuJoCo 4.2.0. The code was checked with this version.
- The packages keep their original names (`mobile_openarm_*`, `vicpinky_description`); the videos call the robot PL-2M.

## Episodes

Each episode has a guide in `episodes/`.

| Part | Episodes | Topic |
|---|---|---|
| 0 | 1 | Course introduction |
| 1 | 2 – 7 | MuJoCo basics: viewer, MJCF, actuators and sensors, Python API, cameras, URDF to MJCF |
| 2 | 8 – 12 | MuJoCo and ROS 2: a minimal bridge, simulation time, TF and RViz, actions |
| 3 | 13 – 15 | The PL-2M model: from xacro to MJCF, moving the joints |
| 4 | 16 – 17 | Building the booth world |
| 5 | 18 – 22 | Driving: odometry, lidar, SLAM, Nav2 |
| 6 | 23 – 26 | Arms: MoveIt, pose goals, straight paths, the planning scene |
| 7 | 27 – 32 | Driving and arms together: pick, place, docking, a depth camera |
| 8 | 33 – 35 | Missions: Task Manager, a web page, the final mission |

| Episode | Guide |
|---|---|
| 1. Course introduction | [episodes/01_course_intro](episodes/01_course_intro/README.md) |
| 2. MuJoCo Install and the Viewer | [episodes/02_install_and_viewer](episodes/02_install_and_viewer/README.md) |
| 3. Reading MJCF: body, joint, geom | [episodes/03_reading_mjcf](episodes/03_reading_mjcf/README.md) |
| 4. Actuators and sensors | [episodes/04_actuator_and_sensor](episodes/04_actuator_and_sensor/README.md) |
| 5. Python API: MjModel, MjData, mj_step (and 5-1: code) | [episodes/05_python_api](episodes/05_python_api/README.md) |
| 6. Cameras and rendering (and 6-1, 6-2: code) | [episodes/06_camera_and_rendering](episodes/06_camera_and_rendering/README.md) |
| 7. From URDF to MJCF (and 7-1, 7-2: code) | [episodes/07_urdf_to_mjcf](episodes/07_urdf_to_mjcf/README.md) |
| 8. ROS 2 setup | [episodes/08_ros2_setup](episodes/08_ros2_setup/README.md) |
| 9. The smallest bridge: one step loop (and 9-1: code) | [episodes/09_minimal_bridge](episodes/09_minimal_bridge/README.md) |
| 10. Simulation time: /clock and use_sim_time (and 10-1: code) | [episodes/10_sim_time](episodes/10_sim_time/README.md) |
| 11. TF and RViz: leave it to robot_state_publisher (and 11-1, 11-2: code) | [episodes/11_tf_and_rviz](episodes/11_tf_and_rviz/README.md) |
| 12. Taking commands: from a topic to an action (and 12-1, 12-2: code) | [episodes/12_topic_to_action](episodes/12_topic_to_action/README.md) |
| 13. A look at PL-2M | [episodes/13_pl2m_overview](episodes/13_pl2m_overview/README.md) |
| 14. From xacro to MJCF (and 14-1 to 14-4: code) | [episodes/14_xacro_to_mjcf](episodes/14_xacro_to_mjcf/README.md) |
| 15. Moving the joints: wheels, arms, grippers (and 15-1 to 15-4: code) | [episodes/15_moving_joints](episodes/15_moving_joints/README.md) |
| 16. From the design data to the booth (and 16-1 to 16-5: code) | [episodes/16_booth_world](episodes/16_booth_world/README.md) |
| 17. Wall graphics and people (and 17-1 to 17-4: code) | [episodes/17_wall_graphics_and_people](episodes/17_wall_graphics_and_people/README.md) |
| 18. Teleop and odometry | [episodes/18_teleop_and_odometry](episodes/18_teleop_and_odometry/README.md) |
| 19. Lidar | [episodes/19_lidar](episodes/19_lidar/README.md) |
| 20. SLAM: a map of the booth (and 20-1: settings) | [episodes/20_slam](episodes/20_slam/README.md) |
| 21. Nav2: to the goal by itself (and 21-1 to 21-3: settings) | [episodes/21_nav2](episodes/21_nav2/README.md) |
| 22. Avoiding obstacles, and a round of the booth (and 22-1: code) | [episodes/22_avoid_and_patrol](episodes/22_avoid_and_patrol/README.md) |
| 23. MoveIt: the parts (and 23-1, 23-2: the SRDF) | [episodes/23_moveit_setup](episodes/23_moveit_setup/README.md) |
| 24. Moving to a goal pose (and 24-1, 24-2: code) | [episodes/24_pose_goal](episodes/24_pose_goal/README.md) |
| 25. Straight paths and the gripper (and 25-1: code) | [episodes/25_cartesian_and_gripper](episodes/25_cartesian_and_gripper/README.md) |
| 26. The planning scene (and 26-1: code) | [episodes/26_planning_scene](episodes/26_planning_scene/README.md) |
| 27. Picking a cup (and 27-1: code) | [episodes/27_pick_a_cup](episodes/27_pick_a_cup/README.md) |
| 28. Placing a cup | [episodes/28_place_a_cup](episodes/28_place_a_cup/README.md) |
| 29. ArUco docking (and 29-1 to 29-3: code) | [episodes/29_aruco_docking](episodes/29_aruco_docking/README.md) |
| 30. Carrying a cup across the booth (and 30-1 to 30-6: code) | [episodes/30_carry_a_cup](episodes/30_carry_a_cup/README.md) |
| 31. Advanced 1: finding the cups with the depth camera (and 31-1: code) | [episodes/31_find_cups](episodes/31_find_cups/README.md) |
| 32. Advanced 2: picking with the position the camera found (and 32-1: code) | [episodes/32_pick_by_camera](episodes/32_pick_by_camera/README.md) |
| 33. Task Manager (and 33-1 to 33-5: code) | [episodes/33_task_manager](episodes/33_task_manager/README.md) |
| 34. Web FMS (and 34-1 to 34-3: code) | [episodes/34_web_fms](episodes/34_web_fms/README.md) |
| 35. The final mission | [episodes/35_final_mission](episodes/35_final_mission/README.md) |

## Folders

| Folder | What is in it |
|---|---|
| `episodes/` | One guide for each episode |
| `lessons/01_mujoco_ros2/` | Small examples of parts 1 and 2: a 2-link arm, sensors, a minimal ROS 2 bridge |
| `src/` | ROS 2 packages: robot description, MuJoCo bridge, navigation, MoveIt, skills, the booth world |
| `fms/` | A web page to watch and command the robot |
| `scripts/` | Install, environment check, and the `robotworld` launcher |

## Install (from part 2 on)

With Ubuntu 24.04 and ROS 2 Jazzy (`ros-jazzy-desktop`) installed:

```bash
./scripts/install.sh            # apt packages, rosdep, .venv, pip, colcon build
./scripts/robotworld doctor     # check the environment
./scripts/robotworld start      # booth + robot + Nav2 + MoveIt + pick and place + Task Manager
./scripts/robotworld stop
```

The episodes explain each of these steps. Part 1 needs none of them: see episode 2.

## What is imitated

- The robot, the booth and the people in it are models in a simulator. Cameras and the lidar are ideal sensors
  without noise.
- Until episode 30 the position of a cup comes from the simulator. Episodes 31 and 32 find it with a camera.
- Each guide says what else is imitated in that episode.

## License

- Code: PolyForm Noncommercial License 1.0.0, see [LICENSE](LICENSE).
- Guides (`README.md` and `episodes/`): CC BY-NC 4.0, see [LICENSE-docs.md](LICENSE-docs.md).
- A package with its own `LICENSE` or `UPSTREAM.md` in `src/` keeps the license named there.
