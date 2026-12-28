#!/usr/bin/env python3
"""Lesson 06 (Pick & Place): only the docking. Stand in front of a table with the help of its two ArUco markers.

Start the simulator (./scripts/robotworld start) and drive to the pre-dock pose of a station, for example
    ./scripts/robotworld goal 7.65 -2.82 1.5708          # drinks
Then:
    python lessons/06_pick_place/dock_only.py drinks        # look at the markers, dock, report
    python lessons/06_pick_place/dock_only.py drinks --back # drive back out (0.75 m), to try again

What is printed:
  truth   where the robot really is relative to the table edge (simulator only, to check the result)
  camera  the same three numbers, estimated from the two markers in the image of the base camera
The docking itself uses the camera estimate only (warehouse_skills/nav_client.py: wait_markers, geometry, dock).
"""

import argparse
import math
import sys
import threading

import rclpy
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from rclpy.parameter import Parameter

from mobile_openarm_mujoco.model import load_world
from warehouse_lecture.memory.locations import Locations
from warehouse_skills.locate import RobotPose
from warehouse_skills.moveit_client import SkillError
from warehouse_skills.nav_client import NavClient
from warehouse_skills.pick_place_server import load_skills


class DockOnly(Node):
    def __init__(self, key):
        super().__init__("lesson06_dock_only", parameter_overrides=[Parameter("use_sim_time", value=True)])
        self.cfg = load_skills()
        world = load_world()
        self.ids = [int(i) for i in self.cfg["stations"][key]["markers"]]
        self.offsets = {int(m["id"]): float(m["offset_y"]) for m in world["markers"] if int(m["id"]) in self.ids}
        st = world["stations"][Locations().station(key)]
        self.edge, self.yaw = [float(v) for v in st["edge"]], float(st["yaw"])
        self.nav = NavClient(self, self.cfg)
        self.robot = RobotPose(self)

    @staticmethod
    def line(source, ahead, left, heading, note=""):
        turn = "" if source == "docked" else f", heading {math.degrees(heading):+.1f} deg"
        print(f"   {source:7s} edge {ahead:.3f} m ahead, base {left:+.3f} m left of the axis{turn}{note}", flush=True)

    def truth(self):
        """The same three numbers from the simulator: distance to the table edge, offset from the station axis, heading error."""
        x, y, yaw = self.robot.xyyaw()
        c, s = math.cos(self.yaw), math.sin(self.yaw)
        dx, dy = x - self.edge[0], y - self.edge[1]
        heading = math.atan2(math.sin(yaw - self.yaw), math.cos(yaw - self.yaw))
        self.line("truth", -(dx * c + dy * s), -dx * s + dy * c, heading)

    def camera(self):
        fixes = self.nav.wait_markers(self.ids)
        along, side, turn, _, _ = self.nav.geometry(fixes, self.offsets)
        self.line("camera", along, -side, -turn, f"   (markers {sorted(fixes)})")

    def dock(self):
        target = float(self.cfg["dock"]["target_dx"])
        print(f"docking: stop {target:.2f} m in front of the marker plane", flush=True)
        seen = []

        def report(text):                                   # the servo loop reports far more often than the camera sees
            if text not in seen:
                seen.append(text)
                print(f"      {text}", flush=True)

        dx, residual = self.nav.dock(self.offsets, target, 0.0, report)
        self.line("docked", dx, -residual, 0.0, "   (last camera fix + odometry; heading not measured)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("station", choices=["drinks", "consult_1", "consult_2"])
    ap.add_argument("--back", action="store_true", help="drive back out of the dock instead")
    a = ap.parse_args()
    rclpy.init()
    node = DockOnly(a.station)
    executor = MultiThreadedExecutor(num_threads=4)
    executor.add_node(node)
    threading.Thread(target=executor.spin, daemon=True).start()
    code = 0
    try:
        node.nav.ready(timeout=30.0)
        node.nav.settle(1.5)
        if a.back:
            back = float(node.cfg["dock"]["undock_distance"])
            print(f"driving back {back:.2f} m", flush=True)
            node.nav.drive(-back)
            node.truth()
        else:
            print(f"station {a.station}: markers {node.ids}", flush=True)
            print("before", flush=True)
            node.truth()
            node.camera()
            node.dock()
            print("after", flush=True)
            node.truth()
    except SkillError as error:
        print(f"error: {error}", file=sys.stderr)
        code = 1
    finally:
        node.nav.stop()
        executor.shutdown()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
    sys.exit(code)


if __name__ == "__main__":
    main()
