# Episode 24. Moving to a goal pose

There are two ways to tell MoveIt where an arm should go: the joint angles, or the place of the hand.
This episode uses a small Python example for both and looks at inverse kinematics (IK), which sits
between them.

Needs the workspace of episode 8. `source scripts/env.sh` in both terminals.

## 1. Start

Terminal 1:

```bash
cd ~/mujoco_ros2_steps
git pull
./scripts/robotworld moveit rviz:=false
```

## 2. Where the hands are, and a joint goal

Terminal 2:

```bash
python lessons/05_moveit/ee_control.py where
```

```
left  TCP: x=0.375 y=+0.153 z=0.549   (shoulder y=+0.093)
right TCP: x=0.375 y=-0.153 z=0.549   (shoulder y=-0.093)
```

The TCP is the point between the two fingers. The numbers are in `base_footprint`: x forward, y to the
left, z up, in metres.

```bash
python lessons/05_moveit/ee_control.py named both ready
```

A named pose of the SRDF is a joint goal: the seven angles are the goal, MoveIt only has to find a path
from the present angles to them that touches nothing.

## 3. IK only

```bash
python lessons/05_moveit/ee_control.py ik left 0.45 0.20 0.95
```

Seven joint angles are printed and the arm does not move. Only three numbers are needed because the
example fixes the orientation of the hand: fingers forward and horizontal.

With seven joints the same pose of the hand can be reached by more than one shape of the arm, so the
angles you get can differ from run to run and from the video.

## 4. A pose goal

```bash
python lessons/05_moveit/ee_control.py pose left 0.45 0.20 0.95
python lessons/05_moveit/ee_control.py where
```

```
left: plan to TCP (0.45, 0.2, 0.95) (forward horizontal grasp)
   reached x=0.450 y=+0.202 z=0.951, error 1.8 mm
```

A pose goal is IK followed by a joint goal. The plan is made in the space of the joint angles, so the
hand does not travel on a straight line; that comes in episode 25.

A place the arm cannot reach fails before anything moves:

```bash
python lessons/05_moveit/ee_control.py pose left 0.90 0.20 0.95
```

```
error: No IK solution for left arm at (0.90, 0.20, 0.95)
```

Back to the driving pose:

```bash
python lessons/05_moveit/ee_control.py named both transport
```

Stop the launch with Ctrl+C in terminal 1.
