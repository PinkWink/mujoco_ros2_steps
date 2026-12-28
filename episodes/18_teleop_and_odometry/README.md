# Episode 18. Teleop and odometry

Part 5 is about driving in the booth. Before the robot drives by itself, drive it by hand, and look at how
it knows where it is and when that goes wrong.

Odometry is the pose computed from how far the wheels have turned. It starts at 0 where the robot started
and is summed up step by step, so an error that gets in stays in.

Needs the workspace of episode 8. `source scripts/env.sh` in all three terminals.

## 1. Bridge and the check

Terminal 1:

```bash
cd ~/mujoco_ros2_steps
git pull
./scripts/robotworld drive rviz:=false
```

Terminal 2:

```bash
python lessons/03_slam/odom_check.py
```

```
        odom  x      y    yaw  |  true  x      y    yaw  |  error
         -0.005 -0.000    0.0  |   -0.000  0.000   -0.0  |    0.5 cm
```

One line per second: the odometry pose, the true pose in the same frame, and the distance between them.
The true pose comes from `/ground_truth`, which only a simulator has. The few millimetres at the start are
the wheels settling when the bridge starts.

## 2. Drive by hand

Terminal 3:

```bash
./scripts/robotworld teleop
```

Keep terminal 3 selected. `i` forward, `,` back, `j` / `l` turn, `k` stop. Hold a key to keep moving: the
bridge stops the robot when no command arrives for 0.5 s.

Drive a metre and turn: the error stays where it was. The wheels of the simulation have exact sizes and
the floor is even. A real robot is not this good.

## 3. Make it wrong

Drive against a table and keep pushing. The robot cannot go on, the wheels still turn, and the robot
twists a little. Afterwards:

```
          1.080  1.011   82.0  |    1.082  0.933  101.5  |    7.8 cm
```

Odometry believes it went on. The heading is 20° off, and with a wrong heading every further metre
adds to the position error. Odometry cannot repair this by itself.

## 4. The transform

Stop teleop with Ctrl+C, then:

```bash
ros2 run tf2_ros tf2_echo odom base_footprint
```

The translation is the odometry pose: the bridge publishes it as the transform `odom → base_footprint`.
RViz and Nav2 take the robot's place from TF, so they are wrong too now. The repair is one more frame in
front, `map`: the lidar is matched to a map and the difference goes into `map → odom` (episodes 20 and 21).

Stop `odom_check.py` and the launch with Ctrl+C.
