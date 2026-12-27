# Episode 17. Wall graphics and people

Two things that sit on top of the booth of episode 16: the pictures on the walls, and a person who walks.

Needs the workspace of episode 8. `source scripts/env.sh` in both terminals.

## 1. The pictures are drawn by code

MuJoCo cannot write text. Every sign, number and label on the booth walls is a picture that
`src/robotworld/robotworld/textures.py` draws with Pillow when the world is built, and that is then put on
a plane.

```bash
cd ~/mujoco_ros2_steps
git pull
grep -A 5 "^FONTS" src/robotworld/robotworld/textures.py
fc-list | grep -c -i nanum
python scripts/build_world.py
ls artifacts/world/textures | wc -l        # 31
```

- The first font of the list that exists is used: three Nanum fonts, then DejaVu. `install.sh` of episode 8
  installed `fonts-nanum`. Without it the pictures are drawn with DejaVu: other letter shapes and widths,
  but they are still made.
- A text is fitted to its box: start large, shrink by 2 px until the line fits. A longer text gets
  smaller letters, it never leaves its box.
- MuJoCo ignores the alpha of a texture. A logo with a transparent background is first pasted onto the
  colour of the wall it hangs on.
- 200 pixels per metre.

## 2. Change what a wall says

The numbers under "Our record in numbers" come from `src/robotworld/booth/scenario.yaml`:

```bash
grep -A 4 stats_items src/robotworld/booth/scenario.yaml
sed -i "s/'200+'/'250+'/" src/robotworld/booth/scenario.yaml
python scripts/build_world.py
python scripts/view_world.py          # press ] six times: the studio view
```

The first number on the wall is now 250+. Put the file back:

```bash
git checkout src/robotworld/booth/scenario.yaml
```

## 3. A person who walks

Terminal 1:

```bash
./scripts/robotworld drive rviz:=false actors:=$PWD/src/mobile_openarm_mujoco/worlds/actors_avoid.yaml
```

`actors_avoid.yaml` adds one visitor in the aisle outside the booth, at (10.5, -7.5).

Terminal 2:

```bash
ros2 service call /warehouse/set_actor warehouse_interfaces/srv/SetActor \
  "{name: visitor_standing, operation: set_path, waypoints: [{x: 10.5, y: -7.5}, {x: 10.5, y: -1.0}], speed: 0.8}"
ros2 service call /warehouse/set_actor warehouse_interfaces/srv/SetActor "{name: visitor_standing, operation: pause}"
```

The visitor moves along the aisle at 0.8 m/s, back and forth between the two points, and stops on
`pause` (`resume` continues). Other operations: `teleport`, `set_attributes`.

What this person is and is not:

- a mocap body: the code sets its position, physics does not push it;
- a shape that slides: the legs do not move;
- visible to the lidar and the cameras, but without contact forces. The robot and the person pass
  through each other, so the robot has to avoid it with its lidar (episode 22).

Stop the launch with Ctrl+C in terminal 1.
