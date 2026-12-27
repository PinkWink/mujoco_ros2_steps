"""Send a step list to the Task Manager (/execute_plan) from the command line and watch every step.

    ./scripts/robotworld start                                   # terminal 1: simulator + Task Manager
    ./scripts/robotworld mission navigate:info                   # terminal 2
    ./scripts/robotworld mission pick:cup_pink@drinks place:@consult_2
    ./scripts/robotworld mission --dry pick:cup_pink@drinks place:@consult_2      # only check and print the plan

One step is  action[:target][@location]:
    navigate:<place>        pick:<cup>@<station>        place:@<station>
    detect:<target>         arm_pose:<pose>             gripper:open|close        report
The plan is checked before it is sent (known places and cups, something must be held before place); a
missing navigate step in front of pick / place is added. The Task Manager runs the steps in order and
publishes (step, total, action, phase, detail) feedback. If a step fails it stops there and the result
says how many steps were done (steps_done, failed_step) and what is still held (spoken).
"""
import argparse
import sys
import time

import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node
from rclpy.parameter import Parameter
from action_msgs.msg import GoalStatus
from warehouse_interfaces.action import ExecutePlan

from .plan import PlanStep, RobotPlan


def build(items):
    """'navigate:info' 'pick:cup_pink@drinks' 'place:@consult_2' 'report' -> RobotPlan."""
    steps = []
    for item in items:
        action, _, rest = item.partition(":")
        target, _, location = rest.partition("@")
        if action == "navigate" and target and not location:
            target, location = "", target
        steps.append(PlanStep(action=action, target=target, location=location))
    return RobotPlan(summary=" > ".join(items), steps=steps)


class PlanClient(Node):
    def __init__(self):
        super().__init__("plan_client", parameter_overrides=[Parameter("use_sim_time", value=True)])
        self.client = ActionClient(self, ExecutePlan, "/execute_plan")

    def run(self, plan, timeout=1800.0):
        if not self.client.wait_for_server(timeout_sec=15.0):
            raise SystemExit("/execute_plan not available: start the simulator first (./scripts/robotworld start)")
        t0 = time.monotonic()
        last = [""]

        def on_fb(m):
            f = m.feedback
            text = f"{f.step + 1}/{f.total} {f.action}/{f.phase}] {f.detail}"
            if text != last[0] and "visual dock" not in f.detail:
                last[0] = text
                print(f"   [{time.monotonic() - t0:5.1f}s {text}", flush=True)

        future = self.client.send_goal_async(plan.to_msg(), feedback_callback=on_fb)
        rclpy.spin_until_future_complete(self, future, timeout_sec=10)
        handle = future.result()
        if handle is None or not handle.accepted:
            print("   rejected (another plan running?)")
            return None
        result = handle.get_result_async()
        rclpy.spin_until_future_complete(self, result, timeout_sec=timeout)
        if not result.done():
            handle.cancel_goal_async()
            print("   timeout")
            return None
        r = result.result().result
        status = {v: k[7:] for k, v in vars(GoalStatus).items() if k.startswith("STATUS_")}[result.result().status]
        print(f"<< {status} success={r.success} steps_done={r.steps_done}/{len(plan.steps)} failed_step={r.failed_step} "
              f"({time.monotonic() - t0:.0f} s)")
        print(f"   spoken: {r.spoken}")
        return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("steps", nargs="+", help="action[:target][@location] ...")
    ap.add_argument("--dry", action="store_true", help="check and print the plan, do not send it")
    a = ap.parse_args()
    try:
        plan = build(a.steps)
    except ValueError as error:                       # unknown action or place name
        print("not a plan:", str(error).splitlines()[0])
        sys.exit(2)
    problems = plan.validate_world()
    print(">> plan:\n   " + plan.describe().replace("\n", "\n   "), flush=True)
    if problems:
        print("not executable:", "; ".join(problems))
        sys.exit(1)
    if a.dry:
        return
    rclpy.init()
    node = PlanClient()
    try:
        r = node.run(plan)
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()
    sys.exit(0 if r is not None and r.success else 1)


if __name__ == "__main__":
    main()
