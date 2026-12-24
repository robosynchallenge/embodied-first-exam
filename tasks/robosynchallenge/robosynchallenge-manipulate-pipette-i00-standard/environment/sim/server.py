"""Only the isolated live service owns the scene and the outcome."""
import json
import os
from pathlib import Path

import numpy as np

from episode import CAMERAS, Episode, LAYOUT, SceneMismatch, film
from rcb_service import InstanceMismatch, main

ACTION = "joint_position"


class Sim(Episode):
    def spec(self):
        cameras = {}
        for key, sensor in CAMERAS.items():
            cfg = self.calibration[sensor]
            cameras[key] = dict(hw=[cfg["height"], cfg["width"]],
                                intrinsics=cfg["intrinsics"], mount=cfg["extrinsics"])
        return {
            "robot": "Two six-axis arms with parallel-jaw grippers",
            "task_text": os.environ["RCB_TASK_TEXT"],
            "episode": os.environ["RCB_EPISODE"],
            "action_types": {ACTION: {
                "dim": self.raw_dim, "layout": LAYOUT, "lower": self.lo.tolist(),
                "upper": self.hi.tolist(), "units": "radians, finger travel in metres",
                "semantics": "Absolute targets. A larger finger value opens the gripper. "
                             "Out-of-range targets are clipped. Hold repeats the last target."
            }},
            "cameras": cameras,
            "proprio": {"units": "radians, finger travel in metres", "source": "joint encoders"},
        }

    def interpolable(self, typ):
        return True

    def clip(self, typ, rows):
        bounded = np.clip(rows, self.lo, self.hi)
        reports = [{"row": int(i), "index": int(j), "reason": "joint limit"}
                   for i, j in np.argwhere(rows != bounded)]
        return bounded.astype(np.float32).astype(float), reports

    def to_sim(self, typ, row):
        return np.asarray(row, dtype=np.float32).astype(float)

    def command(self, typ):
        return self.cmd.copy()

    def hold(self):
        return ACTION, self.cmd.copy()

    def save_trajectory(self, rows, path, meta):
        np.savez(path, actions=rows, layout=np.array(LAYOUT), meta=json.dumps(meta))

    def render_video(self, rows, path):
        self.reset()
        film(self, rows, Path(path))


def build():
    try:
        return Sim(json.loads(Path(os.environ["RCB_INSTANCE"]).read_text()))
    except SceneMismatch as exc:
        raise InstanceMismatch(str(exc)) from exc


if __name__ == "__main__":
    main(build)
