# Episode 1. Course introduction

The last episode of the course runs this: a robot with two arms (PL-2M) drives to the drinks stand of
an exhibition booth, picks up a cup, carries it to a consult table, and does the same with a second cup,
after one command line. The booth, the robot model and the programs between them are built in the
course, one step at a time. Everything is simulation (MuJoCo).

| Used | For |
|---|---|
| PL-2M | a mobile base with two arms |
| MuJoCo | the physics simulator |
| ROS 2 Jazzy | the software on top |
| Nav2, MoveIt | driving to a goal, moving the arms |

The eight parts are listed in the [README](../../README.md).

## What the course does not do

- No real robot: simulation only.
- One environment: Ubuntu 24.04 with ROS 2 Jazzy. Nothing else was tried.
- No language model: a mission is a list of steps (go, pick, place) written by a person.
- Some values come from the simulator because it knows them, for example where a cup stands.
  Each episode says so where this happens.

## What you need

- A PC with Ubuntu 24.04. The course was made on one PC with an NVIDIA graphics card;
  other graphics cards, or none, were not checked.
- MuJoCo 4.2.0 (installed in episode 2) and ROS 2 Jazzy (prepared in episode 8).
- This repository. The commands of each video are in the guide of that episode.

## Two kinds of episodes

- A plain number (2, 3, 4, ...): you run things yourself.
- A number with a second number (3-1, 5-1, ...): the code of that step is read line by line.
  You can skip these and still follow the next episode.
