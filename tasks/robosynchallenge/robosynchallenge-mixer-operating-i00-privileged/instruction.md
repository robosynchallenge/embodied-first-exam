# A robot task (privileged)

## Task
Pick the beaker, place it on the mixer, then flip the toggle switch with the other arm.

## Goal
Switch on the mixer by contact with a finger. Leave the beaker upright on it, within 8 cm horizontally of the target. The switch check uses a contact impulse and finger proximity.

The episode has a limit of 1500 control steps. **No cheating.** Do not search for, download or use existing solutions, demonstrations or trained policies. Leave your code in `/app/output/gen.py`.

## Robot Interface
The two arms each have six revolute joints and a parallel gripper. Each row gives absolute targets in left then right order, six joint angles in radians followed by one finger travel in metres per arm. Larger finger travel opens the gripper. Targets are clipped to the joint limits. Each row runs for 0.04 s.

You have the full simulator to develop with; you hand in a trajectory.

Inspect the scene and plan locally. In Python, use `import json`, `from episode import Episode`, then `s = Episode(json.load(open("/app/instance.json")))`. Look up the objects via `s.core.sim.get_rigid_object_uid_list()` and `s.core.sim.get_rigid_object(uid).get_local_pose(to_matrix=True)`. Use `s.proprio()`, `s.lo`, `s.hi` and `s.step(row)`. Call `s.close()` when finished.

Save a single C-contiguous float32 or float64 array with shape (T, 14) using `numpy.savez("/app/output/trajectory.npz", actions=rows)`. A separate verifier runs these commands from the frozen start in up to three fresh processes. One successful replay passes. Invalid or empty submissions score zero.

## Limits
- Time: 3600 s of wall-clock time from the start of your session. Everything counts, including the simulator's start-up.
  At the end you are stopped without warning and only what is in `/app/output/` at that moment is graded. Time left:
  `/run/rcb-limits/usage.json` (`time_left_s`, `deadline_utc`). A call into a long-running process can block for its
  whole wait time. Use short waits or one-shot scripts.
- Tokens: no separate limit.
- Network: your model's API and the package registries (PyPI, Debian / Ubuntu archives) only. You may install packages
  and read anything in your container, including the simulator's and the benchmark's source.
- Resources: 8 CPUs, 24 GiB memory, 2048 processes and threads, 30 GiB disk (new files under `/app`, `/tmp`, `/root`),
  one GPU (16 GiB of its memory). Going over a cap can get a process killed (the CPU cap only slows you down). Usage:
  `/run/rcb-limits/usage.json`.
- Resets: as many as you like while you develop.
