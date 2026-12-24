# A robot task (standard)

| | |
|---|---|
| Task ID | `robosynchallenge-water-pouring-i00-standard` |
| Benchmark | [RoboSynChallenge](https://github.com/EDEM-AI/RoboSynChallenge) (EDEM-AI, 2026), upstream `EDEM-AI/RoboSynChallenge@a4522a3aa544fafff59067c9124a6775fc460f9f` |
| Robot | CobotMagic dual arm with two parallel grippers |
| Mode | standard |
| Instance | `water_pouring`, seed 1 |
| Time limit | 1 h |
| Reference solution | Pipeline check only |

## Task
Pick the cup and the bottle with the other arm, pour the water from bottle to cup.

## Success criteria
Tilt the grasped bottle over the cup through the allowed pouring range (45 to 120 degrees) and return it upright without dropping it. The check uses poses rather than fluid volume.

The isolated live episode is graded at finish or the control-step limit. No online success signal is exposed. There is no grading replay.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Processes | GPU memory | Disk |
|---|---|---|---|---|---|
| `main` (the agent's) | 4 | 4 GiB | 1024 | no GPU | 10 GiB |
| `sim` | 8 | 24 GiB | 2048 | 16 GiB | — |
| verifier | no cap | no cap | no cap | no GPU | no cap |

- GPU: an RTX-class NVIDIA GPU (ray-tracing cores), one of the models in `gpu_types`: RTX 4090, L40S, held by `sim`.
- Recommended GPU: RTX 4090 (24 GiB).

## Others
One clear-scene instance. The step cap is the upstream demonstration horizon. Predicate limitations are shared by both modes.

## License
RoboSynChallenge source is Apache-2.0. EmbodiChain, DexSim Engine and third-party assets retain their own terms. Build locally with licensed dependencies. No engine binary or prebuilt image is distributed here.
