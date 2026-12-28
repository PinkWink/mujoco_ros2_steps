"""Find the cups with the head camera: colour -> pixels -> depth -> a point in base_footprint.

Used are the RGB picture, the depth picture, the intrinsics K and where the camera is mounted
on the robot. Nothing the simulator knows about the cups is used. (The pictures themselves are
rendered by MuJoCo: an ideal camera without noise, blur or holes in the depth.)

Publishes /vision/detections (Detection3DArray, frame base_footprint), one detection per cup
with the label parcel_<colour>: the name the PickPlace skill asks for with locate:=vision.

    ./scripts/robotworld start camera_handler:=warehouse_lecture.vision.cup_finder:CupPipeline

CUP_FINDER_DEBUG=<folder> also writes rgb.png, depth.png and found.png there for every picture.
"""

import os
from pathlib import Path

import cv2
import numpy as np
from geometry_msgs.msg import PointStamped
from mobile_openarm_mujoco.bridge import stamp as sim_stamp
from warehouse_interfaces.msg import Detection3D, Detection3DArray

from ..ros.handler_base import WorkerHandler
from .aruco import ArucoDetector, base_from_optical
from .pipeline import CompositeHandler

# Colour ranges in HSV (OpenCV: H 0..179, S and V 0..255), measured in pictures of the head camera.
COLOURS = {
    "pink": ((158, 110, 90), (170, 175, 235)),      # V below 235: the table top is a lighter pink
    "blue": ((105, 120, 60), (120, 210, 255)),
    "yellow": ((18, 150, 120), (28, 235, 255)),
}
CUP_DIAMETER, CUP_HEIGHT = 0.05, 0.09               # known beforehand, like the size of an ArUco marker
# Where a cup can be when the robot stands at a table, in base_footprint (m): within reach, at table height.
REACH = dict(x=(0.25, 0.80), y=(-0.40, 0.40), z=(0.60, 1.00))
MIN_PIXELS, MIN_HEIGHT = 30, 0.03                   # a cup is a blob of some size that stands up from the table


def floor_from_optical(physics, camera):
    """4x4 transform optical frame -> base_footprint, with base_footprint on the floor under the robot.

    base_from_optical (aruco.py) measures from the MuJoCo body called base_footprint, and that body rides
    2 cm above the floor (the robot rests on its wheels). Heights of things on a table are wanted from
    the floor, as the skills and the planning scene use them, so only the height is taken from there."""
    T = base_from_optical(physics, camera)
    T[2, 3] += float(physics.data.xpos[physics.model.body("base_footprint").id][2])
    return T


def points_in_base(depth, K, T_base_optical):
    """Every pixel as a point (x, y, z) in base_footprint: H x W x 3, NaN where the depth is missing."""
    h, w = depth.shape
    v, u = np.mgrid[0:h, 0:w]
    z = np.where(np.isfinite(depth), depth, np.nan)
    rays = np.linalg.inv(K) @ np.vstack([u.ravel(), v.ravel(), np.ones(u.size)])    # optical frame, z = 1
    optical = rays * z.ravel()
    base = T_base_optical[:3, :3] @ optical + T_base_optical[:3, 3:4]
    return base.T.reshape(h, w, 3)


def find_cups(rgb, depth, K, T_base_optical):
    """[(colour, (x, y, z) of the cup centre in base_footprint, (x1, y1, x2, y2) in pixels, pixel count)]."""
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    xyz = points_in_base(depth, K, T_base_optical)
    with np.errstate(invalid="ignore"):
        reach = np.all([(xyz[..., i] > REACH[a][0]) & (xyz[..., i] < REACH[a][1]) for i, a in enumerate("xyz")], axis=0)
    found = []
    for colour, (low, high) in COLOURS.items():
        mask = (cv2.inRange(hsv, np.array(low), np.array(high)) > 0) & reach
        count, labels, stats, centroids = cv2.connectedComponentsWithStats(mask.astype(np.uint8))
        best = None
        for i in range(1, count):
            blob = labels == i
            heights = xyz[..., 2][blob]
            if stats[i, cv2.CC_STAT_AREA] < MIN_PIXELS or heights.max() - heights.min() < MIN_HEIGHT:
                continue                                # too small, or flat on the table (a patch of the table top)
            if best is None or stats[i, cv2.CC_STAT_AREA] > stats[best, cv2.CC_STAT_AREA]:
                best = i
        if best is None:
            continue
        blob = labels == best
        u, v = centroids[best]
        ray = np.linalg.inv(K) @ np.array([u, v, 1.0])
        surface = float(np.median(depth[blob])) * ray               # the visible side of the cup, optical frame
        centre = surface * (1.0 + CUP_DIAMETER / 2 / np.linalg.norm(surface))     # half a diameter further: the axis
        x, y, _ = T_base_optical[:3, :3] @ centre + T_base_optical[:3, 3]
        z = float(xyz[..., 2][blob].max()) - CUP_HEIGHT / 2          # the rim is the highest point
        x1, y1, w, h = stats[best, :4]
        found.append((colour, (float(x), float(y), z), (int(x1), int(y1), int(x1 + w), int(y1 + h)), int(stats[best, cv2.CC_STAT_AREA])))
    return found


class CupFinder(WorkerHandler):
    def __init__(self, camera="head_camera", topic="/vision/detections"):
        super().__init__(adaptive=False, stats_topic="/vision/stats/cups")
        self.camera, self.topic = camera, topic
        self.debug = os.environ.get("CUP_FINDER_DEBUG", "")

    def on_setup(self, context):
        self.pub = context.node.create_publisher(Detection3DArray, self.topic, 10)
        if self.debug:
            Path(self.debug).mkdir(parents=True, exist_ok=True)

    def prepare(self, frames):
        frame = frames.get(self.camera)
        if frame is None or frame.depth_m is None:
            return None
        return frame.rgb, frame.depth_m, frame.K, floor_from_optical(self.context.physics, self.camera), frame.sim_time

    def process(self, item):
        rgb, depth, K, T_base_optical, sim_time = item
        found = find_cups(rgb, depth, K, T_base_optical)
        if self.debug:
            self.save(rgb, depth, found)
        return sim_time, found

    def publish(self, result):
        sim_time, found = result
        msg = Detection3DArray()
        msg.header.stamp = sim_stamp(sim_time)
        msg.header.frame_id = "base_footprint"
        for colour, (x, y, z), box, pixels in found:
            d = Detection3D(label=f"parcel_{colour}", score=1.0, track_id=-1, camera=self.camera, has_position=True)
            d.bbox_xyxy = [float(v) for v in box]
            d.position = PointStamped(header=msg.header)
            d.position.point.x, d.position.point.y, d.position.point.z = x, y, z
            msg.detections.append(d)
        self.pub.publish(msg)

    def save(self, rgb, depth, found):
        """Pictures for looking at what the finder saw (development and the lecture video)."""
        marked = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        for colour, _, (x1, y1, x2, y2), _ in found:
            cv2.rectangle(marked, (x1, y1), (x2, y2), (255, 255, 255), 1)
            cv2.putText(marked, colour, (x1, max(10, y1 - 3)), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (255, 255, 255), 1)
        near = np.clip((np.where(np.isfinite(depth), depth, 3.0) - 0.3) / 1.7, 0.0, 1.0)     # 0.3 m white ... 2 m black
        grey = (255 * (1.0 - near)).astype(np.uint8)
        for name, picture in (("rgb", cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)), ("depth", grey), ("found", marked)):
            cv2.imwrite(f"{self.debug}/.{name}.png", picture)
            os.replace(f"{self.debug}/.{name}.png", f"{self.debug}/{name}.png")


class CupPipeline(CompositeHandler):
    """Docking markers (base camera) and the cup finder (head camera) behind the one camera_handler slot."""

    def __init__(self):
        super().__init__([ArucoDetector(adaptive=False), CupFinder()])
