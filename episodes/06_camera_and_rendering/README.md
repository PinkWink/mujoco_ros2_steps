# Episode 6. Cameras and rendering

The arm of episode 3 has a camera on its tip. This episode takes pictures with it from Python, without a window:
colour, depth and segmentation. It also measures what a picture costs.

Needs the virtual environment of episode 2 and the working copy `~/arm` of episode 3.

```bash
source ~/mujoco_venv/bin/activate
cd ~/arm
git -C ~/mujoco_ros2_steps pull
cp ~/mujoco_ros2_steps/lessons/01_mujoco_ros2/render_camera.py .
pip install pillow                      # to save the pictures as PNG
```

## 1. The Renderer

| Step | Call | What it does |
|---|---|---|
| make | `mujoco.Renderer(model, height, width)` | not larger than `offwidth` / `offheight` of the MJCF (line 8 of `two_link_arm.xml`) |
| scene | `renderer.update_scene(data, camera="tip_camera")` | the data as it is now, seen by this camera |
| picture | `renderer.render()` | draws it and returns a NumPy array |

```bash
grep -n renderer render_camera.py | cut -c 1-60
```

- Lines 31 - 32: a picture inside the step loop.
- Lines 37 - 38: plain `render()` is the colour picture.
- Lines 39 - 41: `enable_depth_rendering()`, `render()`, `disable_depth_rendering()`.
- Lines 42 - 44: the same for segmentation.

## 2. Run it

```bash
python render_camera.py
ls *.png
```

```
2.0 s of simulation, 20 pictures: 18 ms of real time
rgb (480, 640, 3) uint8   depth (480, 640) float32  0.13 ~ 43.60 m
geoms in the picture: ['floor', 'red_box', 'blue_box']
intrinsics: fx = fy = 415.7 px   cx = 319.5   cy = 239.5
```

| Picture | Array | Values |
|---|---|---|
| colour (`tip_rgb.png`) | 480 x 640 x 3, uint8 | 0 - 255 |
| depth (`tip_depth.png`) | 480 x 640, float32 | metres. 0.13 is the nearest point; 43.60 is what a pixel with nothing in it gets (the far limit of the camera) |
| segmentation (`tip_seg.png`) | 480 x 640, int32 | the geom id of every pixel, -1 where there is nothing |

The depth PNG shows 0 - 1 m as white to black; the segmentation PNG gives every geom a colour of its own.

## 3. Camera intrinsics

The MJCF only has the vertical field of view, `fovy="60"`.

```
fy = (height / 2) / tan(fovy / 2) = 240 / tan(30 deg) = 415.7 px        fx = fy (square pixels)
cx = (width - 1) / 2 = 319.5        cy = (height - 1) / 2 = 239.5
```

With these numbers and the depth, a pixel becomes a position in space. Episode 31 uses that to find a cup.

## 4. What a picture costs

```bash
python render_camera.py --every 2000    # no picture at all
python render_camera.py --every 1       # a picture on every step
```

| Pictures in 2 s of simulation | Real time |
|---|---|
| 0 | 2 ms |
| 20 (the default: every 50 steps, 10 a second) | 18 ms |
| 1000 (every step) | 326 ms |

The numbers are from the recording PC and depend on the computer and its GPU. A picture costs far more than a
step, so a camera takes only as many pictures as are needed.

## 5. Code: cameras.py, CameraRig (episode 6-1)

`src/mobile_openarm_mujoco/mobile_openarm_mujoco/cameras.py`, lines 1 - 158. The robot's code does what
`render_camera.py` did, behind one class.

| Lines | What |
|---|---|
| 1 - 24 | The promises of the file (no ROS, one thread) and `CameraFrame`: `rgb`, `depth_m`, `segmentation`, `K`, `T_world_optical`, `sim_time` |
| 27 - 55 | `CameraRig.__init__` and `_check`: the size must fit the offscreen buffer of the MJCF, the camera names, the creating thread, which geom groups are drawn |
| 57 - 67 | `intrinsics`: `K` from `cam_fovy` and the picture size |
| 69 - 115 | `_capture`: colour, then depth (pixels at the far limit become `inf`), then segmentation (geom id to body id), then the pose in the optical frame |
| 117 - 130 | `read` and `read_all`: `mj_forward`, then capture. Simulation time does not advance |
| 132 - 157 | `body_boxes` (a pixel box for every body in a segmentation map), `close`, use with `with` |

```python
from mobile_openarm_mujoco.cameras import CameraRig

with CameraRig(model, data) as rig:              # 640 x 480 by default
    frame = rig.read("tip_camera", depth=True, segmentation=True)
    print(frame.rgb.shape, frame.depth_m.shape, frame.K)
    print(rig.body_boxes(frame.segmentation))    # {body id: (x1, y1, x2, y2)}
```

- A wrong camera name raises `ValueError` and lists the names that exist.
- A size larger than `<global offwidth offheight>` of the MJCF raises `ValueError`.
- After `close()`, or from another thread, a call raises `RuntimeError`.
- In `two_link_arm.xml` the two boxes are geoms of the world body, so `body_boxes` returns one box for the world.
  The figures of the episode put each box into a body of its own.

These cameras are ideal sensors without noise. The pictures and the depth of a real camera are not this clean.

## 6. Code: CameraPump and camera_demo.py (episode 6-2)

`cameras.py`, lines 160 - 199, and `camera_demo.py`, 46 lines.

| File, lines | What |
|---|---|
| `cameras.py` 160 - 174 | `CameraPump(rig, handler, fps=5.0, ...)`: `handler` is a Python function of the same process |
| `cameras.py` 176 - 185 | `fps` can be read and set while running |
| `cameras.py` 187 - 199 | `update()`: called after every step, takes pictures only when one period of simulation time has passed, then calls `handler(frames)` |
| `camera_demo.py` 1 - 11 | An example handler to replace with your own code |
| `camera_demo.py` 13 - 27 | Saves at most once a simulation second, into `$MOBILE_OPENARM_MODEL_DIR/cameras` (default `~/.cache/mobile_openarm/cameras`) |
| `camera_demo.py` 28 - 46 | `<camera>.png`, `<camera>_depth.npy`, `frames.json`: written under a temporary name, then renamed, always the newest frame only |

| fps | Calls of the handler in 2 s of simulation |
|---|---|
| 1 | 2 |
| 5 (the default) | 10 |
| 20 | 40 |

The rate follows simulation time, not real time. The handler runs inside the simulation loop, so the simulation
waits while it works.

## Next

Episode 7 writes the same arm as a URDF and converts it to MJCF.
