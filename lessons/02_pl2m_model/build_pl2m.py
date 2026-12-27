"""Build the MuJoCo model of PL-2M on an empty floor and look at what is in it.

    python lessons/02_pl2m_model/build_pl2m.py                       # build, print the counts
    python lessons/02_pl2m_model/build_pl2m.py --viewer              # and open the viewer
    python lessons/02_pl2m_model/build_pl2m.py --viewer --collision  # show the collision shapes instead

The model is written to /tmp/pl2m/warehouse.xml (the file name the package uses, whatever the world).
"""
import argparse
import time
from collections import Counter
from pathlib import Path

import mujoco
import mujoco.viewer
from mobile_openarm_mujoco.model import build_model

HERE = Path(__file__).resolve().parent
JOINT = {0: "free", 1: "ball", 2: "slide", 3: "hinge"}
VISUAL, COLLISION = 2, 1                                   # geom groups used by build_model


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", default="/tmp/pl2m")
    parser.add_argument("--viewer", action="store_true")
    parser.add_argument("--collision", action="store_true", help="show the collision shapes, hide the visual ones")
    args = parser.parse_args()

    path = build_model(args.out, world_file=HERE / "empty_world.yaml", actors_file="none")
    model = mujoco.MjModel.from_xml_path(str(path))
    print("model      ", path)
    print("bodies     ", model.nbody - 1)
    joints = Counter(JOINT[t] for t in model.jnt_type)
    print("joints     ", model.njnt, dict(joints))
    groups = Counter(int(g) for g in model.geom_group)
    print("geoms      ", f"visual {groups[VISUAL]}, collision {groups[COLLISION]}")
    kinds = Counter("position" if model.actuator_biasprm[i, 1] else "velocity" for i in range(model.nu))   # kp or not
    print("actuators  ", model.nu, dict(kinds))
    print("equality   ", model.neq, "  contact excludes", model.nexclude)
    print("cameras    ", [model.camera(i).name for i in range(model.ncam)])
    print("mass       ", f"{model.body_subtreemass[model.body('base_footprint').id]:.1f} kg")

    if args.collision:                                     # collision geoms are invisible (alpha 0): swap
        for i in range(model.ngeom):
            if model.geom_group[i] == COLLISION:
                model.geom_rgba[i] = (0.2, 0.75, 0.45, 1)
            elif model.geom_group[i] == VISUAL:
                model.geom_rgba[i, 3] = 0
                model.geom_matid[i] = -1
    if args.viewer:
        data = mujoco.MjData(model)
        for i in range(model.ngeom):                       # the aisle paint of the default floor: not needed here
            if model.geom_bodyid[i] == 0 and model.geom_group[i] == VISUAL:
                model.geom_rgba[i, 3] = 0
        with mujoco.viewer.launch_passive(model, data) as viewer:
            viewer.cam.lookat[:] = (0, 0, 0.6)
            viewer.cam.distance, viewer.cam.azimuth, viewer.cam.elevation = 3.0, 140, -15
            while viewer.is_running():                     # the sliders of the Control panel write data.ctrl
                start = time.time()
                mujoco.mj_step(model, data)
                viewer.sync()
                time.sleep(max(0.0, model.opt.timestep - (time.time() - start)))


if __name__ == "__main__":
    main()
