#!/usr/bin/env python3
"""Lesson 08 (Vision): compare where the camera sees the cups with where they really are.

Start the simulator with the cup finder in front of the drinks stand, and dock:
    ./scripts/robotworld start spawn:=drinks rviz:=false camera_handler:=warehouse_lecture.vision.cup_finder:CupPipeline
    python lessons/06_pick_place/dock_only.py drinks
Then:
    python lessons/08_vision/cup_check.py

camera  the cup centre in base_footprint from /vision/detections (colour + depth of the head camera)
truth   the same from the simulator (/warehouse/object_poses and /ground_truth), only to check
"""

import math
import sys
import time

import rclpy
from rclpy.node import Node
from rclpy.parameter import Parameter

from warehouse_interfaces.msg import Detection3DArray
from warehouse_skills.locate import RobotPose, TruthLocator
from warehouse_skills.moveit_client import SkillError

COLOURS = ["pink", "blue", "yellow"]


def main():
    rclpy.init()
    node = Node("lesson08_cup_check", parameter_overrides=[Parameter("use_sim_time", value=True)])
    robot = RobotPose(node)
    truth = TruthLocator(node, robot)
    seen = {}
    node.create_subscription(Detection3DArray, "/vision/detections", lambda m: seen.update(msg=m), 10)
    end = time.monotonic() + 15.0
    while time.monotonic() < end and "msg" not in seen:
        rclpy.spin_once(node, timeout_sec=0.2)
    end = time.monotonic() + 10.0                         # the truth topics, and one more picture
    while time.monotonic() < end and (truth.poses is None or robot.pose is None):
        rclpy.spin_once(node, timeout_sec=0.2)
    for _ in range(5):
        rclpy.spin_once(node, timeout_sec=0.2)
    code = 0
    if "msg" not in seen:
        print("no /vision/detections: was the simulator started with the cup finder?", file=sys.stderr)
        code = 1
    else:
        found = {d.label: d.position.point for d in seen["msg"].detections if d.has_position}
        print(f"picture of {seen['msg'].detections[0].camera if seen['msg'].detections else 'the camera'}: {len(found)} cup(s) found   (x forward, y left, z up, in base_footprint)")
        for colour in COLOURS:
            try:
                tx, ty, tz = truth.relative(f"cup_{colour}")
            except SkillError as error:
                print(f"error: {error}", file=sys.stderr)
                code = 1
                break
            p = found.get(f"parcel_{colour}")
            if p is None:
                print(f"   {colour:6s} camera  not seen                      truth  x={tx:.3f} y={ty:+.3f} z={tz:.3f}")
                continue
            error = math.dist((p.x, p.y, p.z), (tx, ty, tz))
            print(f"   {colour:6s} camera  x={p.x:.3f} y={p.y:+.3f} z={p.z:.3f}   truth  x={tx:.3f} y={ty:+.3f} z={tz:.3f}   error {error * 1000:4.1f} mm")
    node.destroy_node()
    rclpy.shutdown()
    sys.exit(code)


if __name__ == "__main__":
    main()
