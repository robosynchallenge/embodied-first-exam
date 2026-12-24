# RoboSynChallenge GPU review

RoboSynChallenge at `a4522a3aa544fafff59067c9124a6775fc460f9f` with EmbodiChain 0.3.3, DexSim 0.6.0, Python 3.11 and RTX 5090. These trials call the EFE service with real RCB1 requests in process. The verifier runs in separate processes with local artifact paths. Docker, Harbor and frontier agents have not been tested here.

Each row covers a single seed and control sequence. Fresh replays show how often the native predicate passed in two independent processes. For the same commands, the standard verdict comes from the live episode. Privileged scoring uses up to three fresh attempts and stops at the first success. A zero denotes a completed miss. A dash means no final verdict. Nop submits no actions.

The [trial log](validation.json) includes prior candidates, sampled state hashes, raw replay results and infrastructure errors. The pilot used the same commands before freezing. A preempted worker can have an incomplete record. For the basket and tube placement we prefer a candidate passing more modes, then more fresh replays, keeping the first on ties. These reference-solution trials measure solvability, not model performance.

| Family | Seed | Steps | Fresh | Standard | Nop | Privileged | Video |
|---|---:|---:|---:|---:|---:|---:|---|

The Nop column is the live no-action verdict. All ten [empty privileged submissions](priv-nop.json) also scored zero in the local verifier process. Only filesystem paths were redirected for this test.
| click_bell | 0 | 212 | 2/2 | 1 | 0 | 1 | [graded privileged replay](click_bell.mp4) |
| drawer_open_place | 2 | 546 | 2/2 | 1 | 0 | 1 | [graded privileged replay](drawer_open_place.mp4) |
| handle_basket | 0 | 706 | 2/2 | 1 | 0 | 1 | [graded privileged replay](handle_basket.mp4) |
| item_assembly | 0 | 1127 | 1/2 | 1 | 0 | 1 | [graded privileged replay](item_assembly.mp4) |
| items_handover | 0 | 1225 | 2/2 | 1 | 0 | 1 | [graded privileged replay](items_handover.mp4) |
| manipulate_pipette | 0 | 616 | 2/2 | 1 | 0 | 1 | [graded privileged replay](manipulate_pipette.mp4) |
| mixer_operating | 0 | 604 | 2/2 | 1 | 0 | 1 | [graded privileged replay](mixer_operating.mp4) |
| sample_loading | 1 | 660 | 2/2 | 1 | 0 | 1 | [graded privileged replay](sample_loading.mp4) |
| table_rearrangement | 0 | 632 | 2/2 | 1 | 0 | 1 | [graded privileged replay](table_rearrangement.mp4) |
| water_pouring | 1 | 666 | 2/2 | 1 | 0 | 1 | [graded privileged replay](water_pouring.mp4) |

The extended_hold trial repeats the final target of the seed 0 basket demonstration for another 75 steps within the same horizon. All scoring rules are identical.

[Candidate trials](candidates.json) list the additional native basket and tube-placement seed searches. A task program may stop before it produces a valid trajectory. The reference execution for each row is identified by the selected entry in the trial log.

Cold starts on other workers exposed pose mismatches for the bottle and two beakers. The settled_objects trials use the recorded poses with motion cleared before the first observation. The scoring predicates and step budgets are unchanged.
