# Episode 16. From the design data to the booth

The booth PL-2M stood in during episode 15 is not drawn by hand: code builds it from the design data of a
real exhibition booth. This episode looks at the data, builds the booth and opens it without the robot.

No ROS in this episode. Needs the workspace of episode 8, `source scripts/env.sh` in the terminal.

## The coordinates

| | Design data | MuJoCo |
|---|---|---|
| plan | cm, `x` 0 … 900 (towards the main aisle), `z` 0 … 600 (towards the entrance) | `X = x / 100`, `Y = -z / 100` |
| height | m | `Z` |

The booth spans X 0 … 9 and Y -6 … 0. The robot of episode 15 started at (5.3, -3.2).

## 1. The data

```bash
cd ~/mujoco_ros2_steps
git pull
ls src/robotworld/booth
head -16 src/robotworld/booth/booth_data.json
grep -A 14 '"storage": {' src/robotworld/booth/booth_data.json
```

- `booth_data.json`: the design data (37 entries: colours, sizes, walls, furniture, people, views).
- `scenario.yaml`: values laid over it (the numbers on a wall, the drinks stand).
- `images/`: pictures that hang on the walls.

The storage room, for example, is the rectangle x 0 … 220, z 0 … 300 with 10 cm walls and a door.

## 2. Build

```bash
python scripts/build_world.py          # saved artifacts/world/booth.xml
ls artifacts/world/textures            # 33 pictures for the walls
grep -c "<geom" artifacts/world/booth.xml      # 393
```

Walls, furniture and people are boxes, cylinders and spheres. The pictures with text are drawn by the code
(episode 17).

The parts are added in this order: hall and floor → outer wall and storage → signs and pillar → tables,
classroom, consulting seats, drinks stand, info desk → display robots and people → lights and cameras.

## 3. Look at it

```bash
python scripts/view_world.py
```

`Tab` and `Shift+Tab` fold the panels. `]` steps through the seven views of the design data:
`bird1`, `main1`, `main2`, `north`, `west`, `studio`, `top` (`[` goes back).

What is a stand-in here:

- The 22 people and the two display robots are shapes that do not move.
- The neighbouring booths are 4 m tall in reality; here they are 0.5 m blocks so that they do not hide
  the booth. The lidar still sees them.
- The text on the walls is English. Posters and monitor screens are photos of the real booth and are in
  Korean.

## 4. Reading the code: world.py (episodes 16-1 to 16-5)

`src/robotworld/robotworld/world.py`, 694 lines.

| Episode | Lines | What |
|---|---|---|
| 16-1 | 1 – 172 | the rules, `P` (plan cm → MuJoCo m), `geom`, `box`, `cyl`, `panel`, `monitor` |
| 16-2 | 174 – 284 | `hall`, `floor`, `outer_wall`, `storage`, the prints on the walls |
| 16-3 | 285 – 438 | `fascia_and_pillar`, `mesh`, `wave_sign` (the curved sign) |
| 16-4 | 439 – 603 | tables, classroom, consulting seats, drinks stand, info desk, display robots, people |
| 16-5 | 604 – 694 | `lights`, `cameras`, `run`, `build` |

Things worth remembering:

- `geom(..., solid=...)` makes three kinds of geoms: solid (group 0, collides), decoration (group 2, no
  contact) and `"actor"` (group 0 but no contact: people are seen by lidar and cameras and push nothing).
- A wall with a door is three boxes around the opening. Pictures are planes 0.3 cm in front of a wall;
  two faces in the same place would flicker.
- The curved sign is a mesh: 8 plan points → a Catmull-Rom curve of 113 points → four strips and two
  caps. MuJoCo shades a triangle by the order of its points, `oriented` fixes that order.
- The consulting seats and the drinks stand come from `scenario.yaml`: the drinks stand does not exist in
  the real booth, it was added for the cup task.
- MuJoCo draws at most 8 lights. The booth uses the headlight, one directional light, one spot above the
  booth and five floods on the signs and the back wall; the 12 lamps of the real booth are drawn as shapes
  that do not light anything.
- `World.run()` is also what `build_model` calls to merge the booth into the robot model (episode 14-2).
