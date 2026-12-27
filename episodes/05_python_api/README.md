# Episode 5. Python API: MjModel, MjData, mj_step

Until now the viewer ran the simulation. This episode runs it from Python, one step at a time, first in an
interactive session and then with the script `mujoco_basics.py`.

Needs the virtual environment of episode 2 and the working copy `~/arm` of episode 3.

```bash
source ~/mujoco_venv/bin/activate
cd ~/arm
python
```

## 1. Model and data

```python
import mujoco
model = mujoco.MjModel.from_xml_path("two_link_arm.xml")
data = mujoco.MjData(model)
model.njnt, model.nu, model.opt.timestep        # (2, 2, 0.002)
data.time, data.qpos, data.qvel, data.ctrl      # all 0
```

| | What it is | Examples | Changes while stepping |
|---|---|---|---|
| `MjModel` | the description | `njnt`, `nu`, `opt.timestep`, lengths, masses, shapes | no |
| `MjData` | the state | `time`, `qpos` (joint angles), `qvel` (joint speeds), `ctrl` (commands), `xpos` | every step |

## 2. Step

```python
mujoco.mj_step(model, data)
data.time                                       # 0.002: one step is one timestep
data.ctrl[:] = [0.6, 1.5]                       # target angles of the two actuators [rad]
mujoco.mj_step(model, data)
data.time, data.qpos.round(4)                   # (0.004, array([-0.0074,  0.0306]))
```

```python
for i in range(500): mujoco.mj_step(model, data)

round(data.time, 3), data.qpos.round(3)         # (1.004, array([0.647, 1.519]))
data.body("camera_link").xpos.round(3)          # array([0.396, 0.   , 0.154])
```

- 500 steps are 1 second of simulation time.
- The angles are a little past the targets 0.6 and 1.5: the sag of episode 4.
- The position of a body is in the data too: find the body by name and read `xpos`.

## 3. Timestep and reset

```python
model.opt.timestep = 0.01
mujoco.mj_step(model, data)
round(data.time, 3)                             # 1.014
mujoco.mj_resetData(model, data)
data.time, data.qpos                            # (0.0, array([0., 0.]))
model.opt.timestep                              # 0.01
exit()
```

- A larger timestep finishes sooner, but too large makes the simulation unstable (like kp 5000 in episode 4).
- `mj_resetData` puts the data back to the start. The model keeps what you changed.

## 4. The loop

Write `data.ctrl`, call `mj_step`, read from `data`, repeat. The ROS 2 bridge of part 2 is this loop: what it
writes comes from a topic, what it reads goes out on a topic.

## 5. The same as a script

```bash
git -C ~/mujoco_ros2_steps pull
cp ~/mujoco_ros2_steps/lessons/01_mujoco_ros2/mujoco_basics.py .
python mujoco_basics.py
```

```
joints 2  actuators 2  timestep 0.002 s
t 0.5 s  qpos [0.627 1.514]  camera_link xpos [0.395 0.    0.161]
t 1.0 s  qpos [0.647 1.519]  camera_link xpos [0.396 0.    0.153]
t 1.5 s  qpos [0.642 1.517]  camera_link xpos [0.396 0.    0.156]
t 2.0 s  qpos [0.641 1.517]  camera_link xpos [0.396 0.    0.156]
```

(The `git pull` is only needed if you cloned before this script was changed to load `two_link_arm.xml`.)

## 6. Code: mujoco_basics.py (episode 5-1)

| Lines | What |
|---|---|
| 1 - 9 | What the script does (load, write, step, read) and the imports |
| 10 - 13 | The MJCF path: `Path(__file__).with_name(...)` is the file next to the script, so it is found from any folder |
| 14 - 17 | `MjModel.from_xml_path` (takes a string), `MjData(model)`, the first print |
| 18 - 23 | `data.ctrl[:]` writes the whole array (the number of values must equal `model.nu`), 1000 steps = 2 s, a print every 250 steps |

The 1000 steps take far less than 2 seconds of real time. Keeping pace with real time is the subject of episode 10.

## Next

Episode 6 takes camera images inside this loop.
