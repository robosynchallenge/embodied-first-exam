# A robot task (privileged)

| | |
|---|---|
| Task ID | `robosynchallenge-items-handover-i00-privileged` |
| Benchmark | [RoboSynChallenge](https://github.com/EDEM-AI/RoboSynChallenge) (EDEM-AI, 2026), upstream `EDEM-AI/RoboSynChallenge@a4522a3aa544fafff59067c9124a6775fc460f9f` |
| Robot | CobotMagic dual arm with two parallel grippers |
| Mode | privileged |
| Instance | `items_handover`, seed 0 |
| Time limit | 1 h |
| Reference solution | Pipeline check only |

## Task
Pick up the pen, hand it over to the other arm and then place it into the pen holder.

## Success criteria
Finish with the pen upright in its holder. The check uses orientation, horizontal proximity (3 cm) and vertical overlap where available. It does not score the handover separately.

The verifier reads the finite absolute targets in trajectory.npz and replays them from the fixed scene in up to three fresh processes. The first successful replay passes. Missing or invalid trajectories score zero.

## Resource requirements
Caps per container.

| Container | CPUs | Memory | Processes | GPU memory | Disk |
|---|---|---|---|---|---|
| `main` (the agent's) | 8 | 24 GiB | 2048 | 16 GiB | 30 GiB |
| verifier | no cap | no cap | no cap | 16 GiB | no cap |

- GPU: an RTX-class NVIDIA GPU (ray-tracing cores), one of the models in `gpu_types`: RTX 4090, L40S, held by `main`.
- Recommended GPU: RTX 4090 (24 GiB).

## Others
One clear-scene instance. The step cap is the upstream demonstration horizon. Predicate limitations are shared by both modes.

## License
RoboSynChallenge source is Apache-2.0. EmbodiChain, DexSim Engine and third-party assets retain their own terms. Build locally with licensed dependencies. No engine binary or prebuilt image is distributed here.
