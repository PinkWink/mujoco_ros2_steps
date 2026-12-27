"""Wheel odometry next to the true pose: how far has /odom drifted?

    python lessons/03_slam/odom_check.py            # one line per second, Ctrl+C to stop

/odom starts at (0, 0, 0) where the robot started. /ground_truth is the pose in the world, known only to the
simulator. The first /ground_truth message is taken as the start, so both are shown in the same frame.
"""
import math

import rclpy
from geometry_msgs.msg import PoseStamped
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions


def yaw_of(q):
    return math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))


class OdomCheck(Node):
    def __init__(self):
        super().__init__("odom_check")
        self.odom = self.truth = self.start = None
        self.create_subscription(Odometry, "/odom", self.on_odom, 10)
        self.create_subscription(PoseStamped, "/ground_truth", self.on_truth, 10)
        self.create_timer(1.0, self.report)
        print("        odom  x      y    yaw  |  true  x      y    yaw  |  error", flush=True)

    def on_odom(self, msg):
        p = msg.pose.pose
        self.odom = (p.position.x, p.position.y, yaw_of(p.orientation))

    def on_truth(self, msg):
        p = msg.pose
        pose = (p.position.x, p.position.y, yaw_of(p.orientation))
        if self.start is None:
            self.start = pose
        x0, y0, a0 = self.start                              # the true pose seen from the start pose
        dx, dy = pose[0] - x0, pose[1] - y0
        c, s = math.cos(-a0), math.sin(-a0)
        self.truth = (c * dx - s * dy, s * dx + c * dy, math.atan2(math.sin(pose[2] - a0), math.cos(pose[2] - a0)))

    def report(self):
        if self.odom is None or self.truth is None:
            return
        o, t = self.odom, self.truth
        error = math.hypot(o[0] - t[0], o[1] - t[1])
        print(f"        {o[0]:7.3f} {o[1]:6.3f} {math.degrees(o[2]):6.1f}  |  {t[0]:7.3f} {t[1]:6.3f} {math.degrees(t[2]):6.1f}  |  "
              f"{error * 100:5.1f} cm", flush=True)


def main():
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    node = OdomCheck()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()


if __name__ == "__main__":
    main()
