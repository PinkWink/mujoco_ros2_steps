"""Read the sensors of two_link_arm_sensors.xml, no ROS 2: give a target, let the arm settle, print every sensor.

  python lessons/01_mujoco_ros2/read_sensors.py                 # targets 0.6 and 1.5 rad, kp as in the file (30 and 20)
  python lessons/01_mujoco_ros2/read_sensors.py --kp 5          # weaker actuators: the arm sags further
  python lessons/01_mujoco_ros2/read_sensors.py --target 1.2 0.0

A position actuator pushes with  torque = kp * (target - angle).  Holding the arm against gravity needs a torque,
and that torque only exists while the angle is off the target. So the arm sags: the smaller kp, the larger the error.
"""
import argparse
from pathlib import Path

import mujoco

ap = argparse.ArgumentParser()
ap.add_argument("--target", type=float, nargs=2, default=[0.6, 1.5], help="target angle of joint1 and joint2 [rad]")
ap.add_argument("--kp", type=float, help="use this kp for both actuators instead of the values in the file")
ap.add_argument("--seconds", type=float, default=3.0)
a = ap.parse_args()

model = mujoco.MjModel.from_xml_path(str(Path(__file__).with_name("two_link_arm_sensors.xml")))
data = mujoco.MjData(model)
if a.kp is not None:
    model.actuator_gainprm[:, 0] = a.kp            # a position actuator keeps kp in two places:
    model.actuator_biasprm[:, 1] = -a.kp           # gain = kp, bias = -kp * angle
print(f"sensors {model.nsensor}  numbers in data.sensordata {model.nsensordata}  kp {model.actuator_gainprm[:, 0]}")

data.ctrl[:] = a.target
while data.time < a.seconds:
    mujoco.mj_step(model, data)

for i in range(model.nsensor):
    s = model.sensor(i)                            # s.adr: where its numbers start, s.dim: how many
    values = data.sensordata[s.adr[0]:s.adr[0] + s.dim[0]]
    print(f"  {s.name:14s} {values.round(4)}")
for j, target in enumerate(a.target):
    angle = data.sensor(f"joint{j + 1}_angle").data[0]
    print(f"joint{j + 1}: target {target:.3f}  angle {angle:.3f}  error {target - angle:+.3f} rad")
