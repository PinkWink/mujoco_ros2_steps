"""Which clock does a node read?  Prints the node's clock next to the clock of the PC, once a second (of the PC).

  python lessons/01_mujoco_ros2/sim_time_check.py                                      # the clock of the PC
  python lessons/01_mujoco_ros2/sim_time_check.py --ros-args -p use_sim_time:=true     # the time on /clock

With use_sim_time the node's clock is whatever arrives on /clock: it starts at 0 with the simulation,
and it stands still when nobody publishes /clock.
"""
import time

import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions


def main():
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)          # Ctrl+C -> KeyboardInterrupt
    node = Node("sim_time_check")
    sim = node.get_parameter("use_sim_time").value
    print(f"use_sim_time = {sim}", flush=True)
    wall0 = time.monotonic()
    try:
        for second in range(1, 10**6):
            while (left := wall0 + second - time.monotonic()) > 0:      # one second of the PC ...
                rclpy.spin_once(node, timeout_sec=left)                 # ... while /clock messages arrive here
            now = node.get_clock().now().nanoseconds / 1e9
            print(f"PC {second:3d} s    node clock {now:16.3f} s", flush=True)
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
