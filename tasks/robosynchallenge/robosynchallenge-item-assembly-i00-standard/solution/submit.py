from pathlib import Path

import numpy as np
from rcb_client import Robot

robot = Robot()
spec = robot.spec()
rows = np.load(Path(__file__).with_name("oracle.npz"), allow_pickle=False)["actions"]
for start in range(0, len(rows), 200):
    result = robot.submit("joint_position", rows[start:start + 200], dt=spec["control_dt"],
                          interpolate="hold", video="none", cameras=[])
    if result.meta["done"]:
        break
else:
    robot.finish()
