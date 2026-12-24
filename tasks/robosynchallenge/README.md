# RoboSynChallenge

## Overview

Ten tabletop tasks pair two six-axis arms with parallel grippers. Each task has one clear-scene
instance shared between two modes. The standard agent sees only three RGB cameras and joint
encoders. The privileged agent can inspect and simulate the scene locally.

## Upstream and license

[RoboSynChallenge](https://github.com/EDEM-AI/RoboSynChallenge/tree/a4522a3aa544fafff59067c9124a6775fc460f9f)
is licensed under Apache-2.0. EmbodiChain 0.3.3, DexSim Engine 0.6.0 and the object assets retain
their own terms. This contribution contains adapter code, recipes and numeric control sequences.
Operators build locally and obtain the dependencies directly. It includes no prebuilt engine,
container image or hosted service.

## Changes from upstream

The build keeps the robot, task environments, reset events, cameras, physics and native
`is_task_success()` predicates. A separate build stage removes the Task Programs, motion
presets, demonstrations and collection code. Two constants/helpers needed by the native
predicates are retained. Control traces live only under each task's `solution/`.

An instance uses the demonstration step budget from the clear configuration. Policy evaluation
may use a shorter budget upstream. A reset seeds Python, NumPy, Torch and Gym.

On cold workers the settled poses of vessels can vary even with the same seed. For pouring,
mixing and pipetting, the simulator's `episode_prepare` hook places the task objects at the
recorded poses and clears their motion before the first camera observation. For the pipette,
it also restores the plunger position. No control steps or success tests run in this hook.

Each initial pose and joint element must match the frozen instance within 0.0001 and each
velocity within 0.002 in native units. Relative tolerance is zero. The start fingerprint uses
the reference only after these checks. A mismatch is an infrastructure error. Later state
fingerprints use the unrounded state, so an incompatible replay cannot resume a live session.

## Interface

At 25 Hz a command is 14 absolute targets, six joint angles in radians and one finger travel in
metres per arm, left first. Both modes clip against the same native joint limits. Standard mode
uses the shared `eai-standard/3.0` service and client. Read `spec()` for camera mounts and
intrinsics. Privileged submissions are uncompressed NumPy archives with one C-order float32 or
float64 matrix called `actions`.

## Grading

Standard mode records and grades one live episode with no success feedback. The post-verdict
video is a review replay and can differ from the live episode. Privileged mode replays the
submitted rows in up to three fresh processes, stopping on the first success. Each process
records the steps it actually grades. The verifier rejects missing, nonfinite, oversized,
malformed and object-valued submissions without loading pickles.

The upstream checks approximate some physical goals. Drawer placement checks proximity,
pipetting checks plunger motion and orientation, and pouring checks bottle pose. They do not
directly establish containment or fluid transfer. The task READMEs describe those limitations.

## Tasks

| Family | Object or interaction |
|---|---|
| `click_bell` | Bell button |
| `drawer_open_place` | Tomato and drawer |
| `handle_basket` | Carton and basket |
| `item_assembly` | Centrifuge tubes |
| `items_handover` | Pen and holder |
| `manipulate_pipette` | Pipette and beakers |
| `mixer_operating` | Beaker and mixer switch |
| `sample_loading` | Test tube and rack |
| `table_rearrangement` | Fork, spoon and plate |
| `water_pouring` | Bottle and cup |

## Others

Use a Linux x86-64 host with NVIDIA graphics and compute support. Stamp the task files before
building. For example, from the repository root with Harbor configured:

```bash
python3 scripts/stamp_mtimes.py tasks/robosynchallenge
harbor run -p tasks/robosynchallenge/robosynchallenge-click-bell-i00-standard -a oracle
harbor run -p tasks/robosynchallenge/robosynchallenge-click-bell-i00-privileged -a nop
```
