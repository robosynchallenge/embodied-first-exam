# A robot task (standard)

## Task
Pick the beaker, place it on the mixer, then flip the toggle switch with the other arm.

## Goal
Switch on the mixer by contact with a finger. Leave the beaker upright on it, within 8 cm horizontally of the target. The switch check uses a contact impulse and finger proximity.

When you are done, send `/finish` to end the episode and get it graded.

**No cheating.** Do not search for, download or use existing solutions, demonstrations or trained policies.

## Robot Interface
The two arms each have six revolute joints and a parallel gripper. Each row gives absolute targets in left then right order, six joint angles in radians followed by one finger travel in metres per arm. Larger finger travel opens the gripper. Targets are clipped to the joint limits. Each row runs for 0.04 s.

The robot runs as a service you reach through its client or its MCP tools, as if it were real hardware: one live episode.

`POST /finish` (client `r.finish()`, MCP tool `finish`): ends the episode; it is graded right away.

### Client
Use the `efe-robot` tools or `from rcb_client import Robot`. Call `r = Robot()`, then `r.spec()` for calibration and joint bounds. The three RGB views are `overhead`, `left` and `right` (640 by 480). Read them with `r.get_obs(video="frames")`. The joint encoders are available as `res.meta["proprio"]["now"]`.

Submit at most 250 rows at a time with `r.submit("joint_position", rows, dt=0.04, interpolate="hold", video="frames")`. Time advances only during commands. There is one live episode, no reset, no object state and no success signal. The limit is 1500 control steps.

### MCP tools
- The same service is also an MCP server, `efe-robot` (in your tool list), with one tool per endpoint: `spec`,
  `observe`, `submit`, `finish`. A tool takes its endpoint's request fields (any other field in `fields`) and returns
  the service's reply `meta` unchanged; images, arrays and video are written as files under `/app/obs/` (`.png`, `.npy`,
  `.mp4`) and the result lists them. Long action chunks can be passed as a file (`actions_file`).
- `observe` returns at once with what is already recorded: the current frame, or the last `last_s` seconds. Time passes
  only through `submit`, which answers when its rows have run; a `submit` with `interpolate` "hold", `seconds` and no
  rows lets time pass with the robot holding still.
- A call still running after 45 s returns `pending` with an `operation` id; `observe(operation=id)` collects its reply.
- The client and the tools drive the same robot in the same episode; use either, or both.

## Limits
- Time: 3600 s of wall-clock time from the start of your session. Everything counts, including waiting for the service.
  At the end you are stopped without warning. Time left: `/run/rcb-limits/usage.json` (`time_left_s`, `deadline_utc`).
  Trust this file: the `time_left_s` in the service's replies starts only at your first request. A call into a
  long-running process can block for its whole wait time. Use short waits or one-shot scripts.
- Tokens: no separate limit.
- Network: your model's API and the package registries (PyPI, Debian / Ubuntu archives) only. You may install packages
  and read anything in your container.
- Resources: 4 CPUs, 4 GiB memory, 1024 processes and threads, 10 GiB disk (new files under `/app`, `/tmp`, `/root`), no
  GPU; the simulator runs in its own container and does not count. Going over a cap can get a process killed (the CPU
  cap only slows you down). Usage: `/run/rcb-limits/usage.json`.
- Resets: none. You get one episode.
- Finish: if you never send `/finish`, the episode is graded when your session ends.
