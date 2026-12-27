# Episode 2. MuJoCo Install and the Viewer

Install MuJoCo with one `pip install`, get ready-made robot models, and open two of them in the viewer.
ROS 2 is not used yet: Python and MuJoCo are enough.

## 1. What you need

- Ubuntu 24.04 (Python 3.12 comes with it)
- A graphics driver that can draw OpenGL (the viewer is an OpenGL window)

## 2. Install

```bash
sudo apt update
sudo apt install -y python3-venv git
python3 -m venv ~/mujoco_venv
source ~/mujoco_venv/bin/activate
pip install mujoco==4.2.0
python -c "import mujoco; print(mujoco.__version__)"
```

- The last command prints `4.2.0`.
- The version is fixed on purpose: 4.2.0 was the newest release when this episode was recorded (2026-12-27),
  and the code of this course was checked with it.
- MuJoCo 4 installs two viewers: `mujoco.viewer` and the newer MuJoCo Studio (`mujoco-studio`). This course uses
  `mujoco.viewer`, the one its ROS 2 bridge also uses. Studio is not covered.
- Every new terminal needs `source ~/mujoco_venv/bin/activate` again.

## 3. Robot models: MuJoCo Menagerie

```bash
cd ~
git clone --depth 1 https://github.com/google-deepmind/mujoco_menagerie.git
ls mujoco_menagerie
ls mujoco_menagerie/franka_emika_panda
```

- MuJoCo Menagerie is a collection of robot models kept by Google DeepMind. One folder is one robot.
- The download is large (about 2.6 GB even with `--depth 1`).
- In a robot folder, `panda.xml` is the robot and `scene.xml` is the robot with a floor and a light. Open `scene.xml`.

## 4. The viewer with the Franka Panda

```bash
python -m mujoco.viewer --mjcf=mujoco_menagerie/franka_emika_panda/scene.xml
```

The simulation runs as soon as the window opens.

| Input | What it does |
|---|---|
| Left button, drag | Rotate the camera |
| Wheel | Zoom |
| Right button, drag | Move the camera |
| Double-click on a link | Select the link |
| Ctrl + right button, drag | Pull the selected link (a force) |
| Space | Pause, and run again |
| Backspace | Reset |

- Right panel, **Control**: one slider for each actuator (the Panda has 8). The actuators of this model are
  position actuators, so the value of a slider is a target angle. Move `actuator2` and `actuator4`: the arm bends.
- Right panel, **Joint**: the joint angles now.
- **Clear all** sets every target to 0.
- Pull a link: a red arrow shows the force and the arm gives way. Let go: the actuators bring it back to the target angles.
- **Quit** is in the File section of the left panel.

## 5. The viewer with the Unitree Go2

```bash
python -m mujoco.viewer --mjcf=mujoco_menagerie/unitree_go2/scene.xml
```

- The robot is already on the floor when the window opens. Press Backspace to reset and watch it go down again.
- The Control panel shows 12 actuators, all at 0. The actuators of this model are torque motors: 0 means no force.
  Nothing is broken. There is no controller that keeps the robot standing.
- MuJoCo computes the physics. Moving the robot is the job of the control values we give it.

## 6. If you know Gazebo or Isaac Sim

- MuJoCo is a library more than a program: installed with pip and called from Python. The viewer is a small tool on top of it.
- A model is one XML file, MJCF. Episode 3 reads one.
- Nothing in it connects to ROS 2. This course writes that bridge in part 2.

These are differences in how the tools are used, not a comparison of performance.

## Next

Episode 3 reads an MJCF file: body, joint, geom.
