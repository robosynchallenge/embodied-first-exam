"""Read a bounded numeric trajectory. The verifier never executes a submission."""
import io
import json
from pathlib import Path
import traceback
import sys
import zipfile

import numpy as np

LOG = Path("/logs/verifier")
MAX_BYTES = 1024 * 1024


def read_rows(path, limit):
    if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_BYTES:
        return None
    try:
        with zipfile.ZipFile(path) as archive:
            if archive.namelist() != ["actions.npy"]:
                return None
            entry = archive.infolist()[0]
            if entry.file_size > MAX_BYTES or entry.compress_type != zipfile.ZIP_STORED:
                return None
            data = io.BytesIO(archive.read(entry))
        if np.lib.format.read_magic(data) != (1, 0):
            return None
        shape, fortran, dtype = np.lib.format.read_array_header_1_0(data)
        if (len(shape) != 2 or not 1 <= shape[0] <= limit or shape[1] != 14
                or dtype.kind != "f" or dtype.itemsize not in (4, 8) or fortran):
            return None
        rows = np.frombuffer(data.read(), dtype=dtype).reshape(shape)
        return rows if np.isfinite(rows).all() else None
    except (OSError, EOFError, ValueError, TypeError, RuntimeError, OverflowError,
            RecursionError, SyntaxError, zipfile.BadZipFile):
        return None


def replay(result):
    from episode import Episode, SceneMismatch, film
    instance = json.loads(Path("/tests/instance.json").read_text())
    rows = read_rows(Path("/app/output/trajectory.npz"), instance["horizon"])
    try:
        scene = Episode(instance)
    except SceneMismatch:
        traceback.print_exc()
        result.write_text(json.dumps({"success": 0, "instance_mismatch": 1, "infra_error": 1}))
        return
    try:
        film(scene, rows, LOG / "replay.mp4")
        outcome = dict(success=int(scene.success), state_sha=scene.state_sha())
        result.write_text(json.dumps(outcome))
    finally:
        scene.close()


def grade(repeats):
    import subprocess
    instance = json.loads(Path("/tests/instance.json").read_text())
    rows = read_rows(Path("/app/output/trajectory.npz"), instance["horizon"])
    if rows is None:
        return {"success": 0, "invalid_trajectory": 1, "grader_error": 0}
    for attempt in range(1, repeats + 1):
        result = LOG / f"attempt-{attempt}.json"
        subprocess.run([sys.executable, __file__, str(result)], check=True, timeout=540)
        outcome = json.loads(result.read_text())
        if outcome.get("infra_error"):
            return outcome
        if outcome["success"]:
            break
    return {"success": outcome["success"], "control_steps": len(rows), "grader_error": 0,
            "replays": attempt, "replays_succeeded": outcome["success"]}


if __name__ == "__main__":
    if len(sys.argv) == 2:
        replay(Path(sys.argv[1]))
    else:
        import argparse
        parser = argparse.ArgumentParser()
        parser.add_argument("--repeat", type=int, choices=(3,), default=3)
        try:
            verdict = grade(parser.parse_args().repeat)
        except Exception:
            traceback.print_exc()
            verdict = {"success": 0, "grader_error": 1, "infra_error": 1}
        (LOG / "reward.json").write_text(json.dumps(verdict) + "\n")
        (LOG / "reward.txt").write_text(str(verdict["success"]) + "\n")
