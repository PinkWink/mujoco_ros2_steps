#!/usr/bin/env python3
"""Lesson 05 (MoveIt): look into the planning scene, and attach a box to a hand.

Run the simulator with MoveIt first (./scripts/robotworld moveit, or ./scripts/robotworld start). Then:
    python lessons/05_moveit/scene_check.py list            # obstacles MoveIt knows, and what is attached to the robot
    python lessons/05_moveit/scene_check.py attach left     # a 5 x 5 x 20 cm box in the left hand (in MoveIt only)
    python lessons/05_moveit/scene_check.py detach left

The attached box exists only in MoveIt's planning scene: nothing appears in MuJoCo. It shows what the
pick skill does after closing the gripper, so that plans keep the cup away from the table too.
"""

import argparse
import sys
import threading

import rclpy
from moveit_msgs.msg import CollisionObject, PlanningScene, PlanningSceneComponents
from moveit_msgs.srv import ApplyPlanningScene, GetPlanningScene
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node
from rclpy.parameter import Parameter

from warehouse_skills.moveit_client import MoveItClient, SkillError, wait
from warehouse_skills.pick_place_server import load_skills

BOX, NAME = (0.20, 0.05, 0.05), "demo_box"      # in the hand frame: x = height (down), y = width, z = depth


class SceneCheck(Node):
    def __init__(self):
        super().__init__("lesson05_scene_check", parameter_overrides=[Parameter("use_sim_time", value=True)])
        self.cfg = load_skills()
        self.moveit = MoveItClient(self, self.cfg, self.cfg["arms"])
        self.get_scene = self.create_client(GetPlanningScene, "/get_planning_scene")

    def list(self):
        want = PlanningSceneComponents.WORLD_OBJECT_GEOMETRY | PlanningSceneComponents.ROBOT_STATE_ATTACHED_OBJECTS
        req = GetPlanningScene.Request(components=PlanningSceneComponents(components=want))
        scene = wait(self.get_scene.call_async(req), 5.0, "get_planning_scene").scene
        objects = scene.world.collision_objects
        print(f"world objects: {len(objects)} (frame {objects[0].header.frame_id if objects else '-'})")
        for o in sorted(objects, key=lambda o: o.id):
            p, kind = o.primitives[0], "box"
            if p.type == p.CYLINDER:
                kind = "cylinder"
            size = " x ".join(f"{v:.2f}" for v in p.dimensions)
            print(f"   {o.id:18s} {kind:8s} {size}")
        attached = scene.robot_state.attached_collision_objects
        print(f"attached to the robot: {len(attached)}")
        for a in attached:
            print(f"   {a.object.id:18s} on {a.link_name}, may touch {len(a.touch_links)} links")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["list", "attach", "detach"])
    ap.add_argument("side", nargs="?", default="left", choices=["left", "right"])
    a = ap.parse_args()
    rclpy.init()
    node = SceneCheck()
    executor = MultiThreadedExecutor(num_threads=4)
    executor.add_node(node)
    threading.Thread(target=executor.spin, daemon=True).start()
    code = 0
    try:
        node.moveit.ready(timeout=30.0)
        if a.command == "list":
            node.list()
        elif a.command == "attach":
            node.moveit.attach(a.side, NAME, BOX, below_tcp=0.08)
            print(f"attached {NAME} (5 x 5 x 20 cm, upright) to the {a.side} hand")
        else:
            node.moveit.detach(a.side, NAME)
            # MoveIt puts a detached object back into the world, right where the hand is: take it out.
            gone = PlanningScene(is_diff=True)
            gone.world.collision_objects = [CollisionObject(id=NAME, operation=CollisionObject.REMOVE)]
            wait(node.moveit.scene.call_async(ApplyPlanningScene.Request(scene=gone)), 5.0, "remove")
            print(f"detached {NAME} from the {a.side} hand")
    except SkillError as error:
        print(f"error: {error}", file=sys.stderr)
        code = 1
    finally:
        executor.shutdown()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
    sys.exit(code)


if __name__ == "__main__":
    main()
