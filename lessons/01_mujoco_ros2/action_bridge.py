"""urdf_bridge.py with one more way to take a command: a FollowJointTrajectory action.

A topic carries a value and nothing comes back. An action carries a goal and answers three times:
accepted or rejected, feedback while it runs, and a result at the end.

  action   /arm_controller/follow_joint_trajectory (control_msgs/action/FollowJointTrajectory)
           goal      a trajectory: joint names and points (positions + time from start)
           feedback  desired, actual and error positions, 20 times a second
           result    SUCCESSFUL, PATH_TOLERANCE_VIOLATED or GOAL_TOLERANCE_VIOLATED

  python lessons/01_mujoco_ros2/action_bridge.py --viewer
  ros2 action send_goal --feedback /arm_controller/follow_joint_trajectory control_msgs/action/FollowJointTrajectory \
      "{trajectory: {joint_names: [joint1, joint2], points: [{positions: [0.6, 1.5], time_from_start: {sec: 3}}]}}"

The checks and the interpolation are the ones of the PL-2M bridge (mobile_openarm_mujoco/trajectory.py).
"""
import argparse
import time

import mujoco
import numpy as np
import rclpy
from control_msgs.action import FollowJointTrajectory
from mobile_openarm_mujoco.trajectory import Trajectory, seconds, validate_trajectory
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.signals import SignalHandlerOptions
from rclpy.task import Future
from rosgraph_msgs.msg import Clock
from trajectory_msgs.msg import JointTrajectoryPoint

from urdf_bridge import UrdfBridge, stamp

PATH_TOLERANCE, GOAL_TOLERANCE, GOAL_TIME = 0.35, 0.05, 2.0      # rad, rad, s: used when the goal names none


class ActionBridge(UrdfBridge):
    def __init__(self, viewer, state_hz, camera_hz):
        super().__init__(viewer, state_hz, camera_hz)
        self.active = None                                   # the goal that is running: one at a time
        self.server = ActionServer(
            self, FollowJointTrajectory, "/arm_controller/follow_joint_trajectory",
            goal_callback=self.on_goal,                      # 1. accept or reject
            cancel_callback=lambda handle: CancelResponse.ACCEPT,
            execute_callback=self.execute)                   # 2. runs until the result is ready

    # ---- 1. accept or reject: an answer the sender gets at once -------------------------------
    def on_goal(self, request):
        if self.active is not None:
            self.get_logger().warn("goal rejected: another goal is running")
            return GoalResponse.REJECT
        limits = {j: self.model.jnt_range[self.model.joint(j).id] for j in self.joints}
        try:
            validate_trajectory(request.trajectory, self.joints, limits, self.data.time)
        except ValueError as error:
            self.get_logger().warn(f"goal rejected: {error}")
            return GoalResponse.REJECT
        return GoalResponse.ACCEPT

    # ---- 2. an accepted goal: remember it and wait; the loop does the work ---------------------
    async def execute(self, handle):
        names = list(handle.request.trajectory.joint_names)
        now = self.data.qpos[[self.qadr[self.joints.index(n)] for n in names]]
        self.active = {
            "handle": handle, "names": names, "future": Future(), "start": self.data.time, "last_feedback": -1.0,
            "trajectory": Trajectory(handle.request.trajectory, now),          # starts at the current angles
            "actuators": [self.model.actuator(n + "_pos").id for n in names]}
        return await self.active["future"]                   # filled by finish(), from the loop

    def finish(self, status, code, text=""):
        result = FollowJointTrajectory.Result(error_code=code, error_string=text)
        getattr(self.active["handle"], status)()             # succeed(), abort() or canceled()
        self.active["future"].set_result(result)
        self.active = None

    def outside(self, desired, tolerances, default):
        """True if a joint is further from `desired` than its tolerance (the goal's own, or the default)."""
        a = self.active
        given = {t.name: t.position for t in tolerances}
        actual = self.data.qpos[[self.qadr[self.joints.index(n)] for n in a["names"]]]
        return any(abs(q - d) > (given.get(n) or default) for n, q, d in zip(a["names"], actual, desired))

    # ---- 3. once per step: follow the trajectory, send feedback, decide the result ------------
    def update(self):
        a = self.active
        if a is None:
            return
        handle, traj, Result = a["handle"], a["trajectory"], FollowJointTrajectory.Result
        if handle.is_cancel_requested:
            return self.finish("canceled", Result.SUCCESSFUL)
        t = self.data.time - a["start"]
        desired = traj.sample(t)                             # where the joints should be now
        self.data.ctrl[a["actuators"]] = desired
        if self.data.time - a["last_feedback"] >= 0.05:
            actual = self.data.qpos[[self.qadr[self.joints.index(n)] for n in a["names"]]]
            feedback = FollowJointTrajectory.Feedback(joint_names=a["names"])
            feedback.header.stamp = stamp(self.data.time)
            feedback.desired = JointTrajectoryPoint(positions=desired.tolist())
            feedback.actual = JointTrajectoryPoint(positions=actual.tolist())
            feedback.error = JointTrajectoryPoint(positions=(desired - actual).tolist())
            handle.publish_feedback(feedback)
            a["last_feedback"] = self.data.time
        request, end = handle.request, traj.times[-1]
        if t < end and self.outside(desired, request.path_tolerance, PATH_TOLERANCE):
            self.finish("abort", Result.PATH_TOLERANCE_VIOLATED, "left the path")
        elif t >= end and not self.outside(traj.positions[-1], request.goal_tolerance, GOAL_TOLERANCE):
            self.finish("succeed", Result.SUCCESSFUL)
        elif t > end + (seconds(request.goal_time_tolerance) or GOAL_TIME):
            self.finish("abort", Result.GOAL_TOLERANCE_VIOLATED, "did not reach the goal in time")

    # ---- the loop of urdf_bridge.py with one more line: update() ------------------------------
    def spin(self):
        wall0 = time.monotonic()
        while rclpy.ok() and (self.viewer is None or self.viewer.is_running()):
            mujoco.mj_step(self.model, self.data)
            t = self.data.time
            self.clock_pub.publish(Clock(clock=stamp(t)))
            if t >= self.next_state:
                self.publish_joints(t); self.publish_tip_pose(t); self.next_state += self.state_period
            if t >= self.next_camera:
                self.publish_camera(t); self.next_camera += self.camera_period
            rclpy.spin_once(self, timeout_sec=0)              # goals, cancels and /cmd arrive here
            self.update()                                     # the running goal moves the arm
            if self.viewer is not None:
                self.viewer.sync()
            lag = wall0 + t - time.monotonic()
            if lag > 0:
                time.sleep(lag)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--viewer", action="store_true", help="open the MuJoCo viewer window")
    ap.add_argument("--state-hz", type=float, default=50.0)
    ap.add_argument("--camera-hz", type=float, default=5.0)
    args = ap.parse_args()
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    node = ActionBridge(args.viewer, args.state_hz, args.camera_hz)
    try:
        node.spin()
    except KeyboardInterrupt:
        pass
    finally:
        if node.viewer is not None:
            node.viewer.close()
            time.sleep(0.5)
        node.renderer.close()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
