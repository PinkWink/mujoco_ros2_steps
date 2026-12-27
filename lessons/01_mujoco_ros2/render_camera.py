"""Take pictures with the camera on the arm tip, no window and no ROS 2: colour, depth and segmentation.

  python lessons/01_mujoco_ros2/render_camera.py            # writes tip_rgb.png, tip_depth.png, tip_seg.png here
  python lessons/01_mujoco_ros2/render_camera.py --every 1  # a picture on every step: see what it costs

A Renderer draws the scene of a model as one camera sees it and hands the picture back as a NumPy array.
"""
import argparse
import time
from pathlib import Path

import mujoco
import numpy as np
from PIL import Image

ap = argparse.ArgumentParser()
ap.add_argument("--every", type=int, default=50, help="a picture every this many steps (50: 10 a second)")
a = ap.parse_args()

here = Path(__file__).parent
model = mujoco.MjModel.from_xml_path(str(here / "two_link_arm.xml"))
data = mujoco.MjData(model)
W, H = 640, 480                                    # not larger than <global offwidth offheight> of the file
renderer = mujoco.Renderer(model, H, W)

data.ctrl[:] = [0.6, 1.5]                          # the arm bends forward: the tip camera looks at the two boxes
pictures, start = 0, time.perf_counter()
while data.time < 2.0:
    mujoco.mj_step(model, data)
    if round(data.time / model.opt.timestep) % a.every == 0:
        renderer.update_scene(data, camera="tip_camera")   # the scene as it is now, seen by this camera
        renderer.render()
        pictures += 1
wall = time.perf_counter() - start
print(f"2.0 s of simulation, {pictures} pictures: {wall * 1000:.0f} ms of real time")

renderer.update_scene(data, camera="tip_camera")
rgb = renderer.render()                            # uint8, H x W x 3, colour
renderer.enable_depth_rendering()
depth = renderer.render()                          # float32, H x W, distance along the view direction [m]
renderer.disable_depth_rendering()
renderer.enable_segmentation_rendering()
seg = renderer.render()[:, :, 0]                   # int32, H x W, the geom id of every pixel, -1 = nothing
renderer.disable_segmentation_rendering()

print(f"rgb {rgb.shape} {rgb.dtype}   depth {depth.shape} {depth.dtype}  {depth.min():.2f} ~ {depth.max():.2f} m")
print("geoms in the picture:", [model.geom(i).name for i in np.unique(seg) if i >= 0])

f = H / 2 / np.tan(np.deg2rad(model.cam_fovy[model.camera("tip_camera").id]) / 2)
print(f"intrinsics: fx = fy = {f:.1f} px   cx = {(W - 1) / 2}   cy = {(H - 1) / 2}")

Image.fromarray(rgb).save(here / "tip_rgb.png")
near = np.clip(depth, 0, 1.0)                      # show 0 ~ 1 m as white ~ black
Image.fromarray((255 * (1 - near)).astype(np.uint8)).save(here / "tip_depth.png")
colours = np.random.default_rng(0).integers(60, 255, (model.ngeom + 1, 3), dtype=np.uint8)
colours[-1] = 0                                    # index -1: nothing there
Image.fromarray(colours[seg]).save(here / "tip_seg.png")
