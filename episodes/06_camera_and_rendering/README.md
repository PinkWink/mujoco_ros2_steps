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

## Next

Episode 6-1 reads `cameras.py`, the code that runs the cameras of the PL-2M.
