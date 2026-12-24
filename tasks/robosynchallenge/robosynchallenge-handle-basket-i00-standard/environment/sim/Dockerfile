# >>> images/robosynchallenge/Dockerfile
# The source stage is discarded. No demonstration or Task Program reaches the runtime layers.
FROM docker.io/library/python:3.11-slim-bookworm AS rsc-source
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl unzip
WORKDIR /build
RUN mkdir upstream && curl -fsSL --retry 3 https://codeload.github.com/EDEM-AI/RoboSynChallenge/tar.gz/a4522a3aa544fafff59067c9124a6775fc460f9f -o source.tar.gz && tar -xzf source.tar.gz --strip-components=1 -C upstream
COPY <<'PYTHON' /build/strip.py
"""Build an evaluation-only source tree from the pinned challenge checkout."""
import ast
import json
import pathlib
Path = pathlib.Path
import shutil
import sys

src, dst = map(Path, sys.argv[1:])
pkg = dst / "robosynchallenge"
pkg.mkdir(parents=True)
shutil.copytree(src / "assets", dst / "assets", ignore=shutil.ignore_patterns("download", "extract"))
for name in ("pyproject.toml", "LICENSE"):
    shutil.copyfile(src / name, dst / name)
metadata = dst / "pyproject.toml"
metadata.write_text("".join(line for line in metadata.read_text().splitlines(True)
                            if not line.startswith(("[project.urls]", "Repository = "))))
(dst / "README.md").write_text("Dual-arm simulation environment.\n")
for name in ("VERSION", "__init__.py", "robot_catalog.py", "managers/__init__.py",
             "managers/actions.py", "managers/events.py", "managers/observations.py"):
    (pkg / name).parent.mkdir(exist_ok=True)
    shutil.copyfile(src / "robosynchallenge" / name, pkg / name)
imports = []
for config in sorted(src.glob("configs/*/clear/gym_config.json")):
    family = config.parents[1].name
    target = dst / "configs" / family
    (target / "clear").mkdir(parents=True)
    cfg = json.loads(config.read_text())
    cfg["env"].pop("dataset", None)
    (target / "clear/gym_config.json").write_text(json.dumps(cfg))
    shutil.copyfile(config.parents[1] / "cobotmagic.yaml", target / "cobotmagic.yaml")
    original = src / "robosynchallenge/tasks" / family
    source = (original / (family + ".py")).read_text()
    lines = source.splitlines(keepends=True)
    module = ast.parse(source)
    # Keep only the environment, its success predicate and required imports.
    for node in ast.walk(module):
        remove = (
            isinstance(node, ast.ImportFrom) and node.level > 0
            or isinstance(node, ast.keyword) and node.arg in {"task_program_registration", "task_program_adapter_factory"}
            or isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "call_motion_presets"
            or isinstance(node, ast.If) and ast.unparse(node.test) == "cfg.task_program is None"
        )
        if remove:
            for line in range(node.lineno - 1, node.end_lineno):
                lines[line] = ""
    source = "".join(lines)
    if "InvocationMotionPolicyEnv" in source:
        source = source.replace("@register_env(", "from embodichain.lab.gym.envs import EmbodiedEnv\n\n@register_env(").replace("InvocationMotionPolicyEnv", "EmbodiedEnv")
    if family in {"item_assembly", "mixer_operating"}:
        tree = ast.parse((original / "action_bank.py").read_text())
        for node in tree.body:
            if (isinstance(node, ast.FunctionDef) and node.name == "tube_contact_distance"
                    or isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "SWITCH_POSITION"):
                source += "\n\n" + ast.unparse(node) + "\n"
        source = source.replace("action_bank.", "")
    assert "action_bank" not in source and "task_program" not in source, family
    compile(source, family, "exec")
    (pkg / "tasks").mkdir(exist_ok=True)
    (pkg / "tasks" / (family + ".py")).write_text(
        "# Modified for EFE: remove demonstrations and planner registration.\n" + source)
    imports.append("from . import " + family)
(pkg / "tasks/__init__.py").write_text("\n".join(imports) + "\n")
PYTHON
RUN python strip.py upstream /opt/scene
WORKDIR /opt/scene/assets
RUN mkdir -p download/PaperCup extract/PaperCup && curl -fsSL --retry 3 https://huggingface.co/datasets/DexForceAI/embodichain_data/resolve/7cebf90f459738f9d597a359553bcb17a3b8794d/obj_assets/PaperCup.zip -o download/PaperCup/PaperCup.zip && echo 'f48b15590fe538c6111530f465c15d15ff5b1a3d08b2b0cc20615eed93bd92f7  download/PaperCup/PaperCup.zip' | sha256sum -c - && unzip -q download/PaperCup/PaperCup.zip -d extract/PaperCup
RUN mkdir -p download/SlidingBoxDrawer extract/SlidingBoxDrawer && curl -fsSL --retry 3 https://huggingface.co/datasets/DexForceAI/embodichain_data/resolve/7cebf90f459738f9d597a359553bcb17a3b8794d/obj_assets/SlidingBoxDrawer.zip -o download/SlidingBoxDrawer/SlidingBoxDrawer.zip && echo '9b898144cb5d122b5ae07fed79fef7e560f600f2f5e602db714d1805831540fd  download/SlidingBoxDrawer/SlidingBoxDrawer.zip' | sha256sum -c - && unzip -q download/SlidingBoxDrawer/SlidingBoxDrawer.zip -d extract/SlidingBoxDrawer
RUN mkdir -p download/TableWare extract/TableWare && curl -fsSL --retry 3 https://huggingface.co/datasets/DexForceAI/embodichain_data/resolve/7cebf90f459738f9d597a359553bcb17a3b8794d/obj_assets/tableware.zip -o download/TableWare/tableware.zip && echo '6ee7f958c9a907652f6267778c773460e2ba9458ee86cc18a2fb575006d5d763  download/TableWare/tableware.zip' | sha256sum -c - && unzip -q download/TableWare/tableware.zip -d extract/TableWare
FROM docker.io/library/python:3.11-slim-bookworm AS robosynchallenge-base
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates libusb-1.0-0 libgl1 libegl1 libvulkan1 libglib2.0-0 libgomp1 libxrender1 libxext6 libsm6 libxkbcommon0 libglfw3 libxrandr2 libxi6 libxcursor1 libxinerama1 libgfortran5 ffmpeg && rm -rf /var/lib/apt/lists/*
COPY --from=rsc-source /opt/scene /opt/scene
WORKDIR /opt/scene
# Use a content-addressed wheel for the vendor's HTTP-only package index.
RUN pip install --no-cache-dir uv==0.9.26 && uv pip install --no-cache --system --no-sources --torch-backend=cu128 --allow-insecure-host pyp.open3dv.site:2345 -e . numpy==2.2.6 torch==2.7.1+cu128 imageio-ffmpeg==0.8.2 'dexsim-engine @ http://pyp.open3dv.site:2345/packages/dexsim_engine-0.6.0-cp311-cp311-manylinux_2_31_x86_64.whl#sha256=f686c605336d50187eff6bacb662314abfeb59d82543d1acec9b8c7ff7531c19'
ENV SDL_VIDEODRIVER=offscreen SDL_VIDEO_DRIVER=offscreen EMBODICHAIN_DATA_ROOT=/opt/scene/assets EMBODICHAIN_SIM_EXIT_PROCESS=0 PYTHONPATH=/opt/tools:/opt/scene OMP_NUM_THREADS=4 MKL_NUM_THREADS=4
COPY <<'PYTHON' /opt/tools/episode.py
"""Frozen dual-arm tabletop scene, shared by both modes."""
import pathlib
Path = pathlib.Path
import hashlib
import json
import os
import random

import gymnasium as gym
import numpy as np
import torch
import yaml

ROOT = Path(os.environ.get("SCENE_ROOT", "/opt/scene"))
CAMERAS = {"overhead": "cam_high", "left": "cam_left_wrist", "right": "cam_right_wrist"}
LAYOUT = [f"{side}_{joint}" for side in ("left", "right")
          for joint in ("j1", "j2", "j3", "j4", "j5", "j6", "finger")]
SETTLED = {
    "water_pouring": ("bottle", "cup"),
    "mixer_operating": ("beaker", "beaker_mixer"),
    "manipulate_pipette": ("beaker1", "pipette"),
}
EVENTS = {"click_bell", "handle_basket", "water_pouring"}


def seed_all(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def array(tensor):
    return tensor.detach().cpu().numpy().copy()


class SceneMismatch(RuntimeError):
    """The physical state differs from the pinned instance."""


class Episode:
    """A step applies absolute joint targets through the native controller."""
    control_dt = 0.04
    raw_dim = 14
    cameras = tuple(CAMERAS)
    depth_cameras = ()
    proprio_layout = LAYOUT

    def __init__(self, instance):
        from embodichain.lab.gym.envs.types import ControllerAction
        from embodichain.lab.gym.utils import gym_utils
        from embodichain.lab.gym.utils.registration import discover_task_packages, execute_init_hooks
        import argparse

        self.action = ControllerAction
        self.instance = instance
        family = instance["family"]
        self.end_judgement = "events" if family in EVENTS else "state"
        root = ROOT / "configs" / family
        self.calibration = {c["uid"]: c for c in yaml.safe_load((root / "cobotmagic.yaml").read_text())["sensor"]}
        discover_task_packages()
        execute_init_hooks()
        parser = argparse.ArgumentParser()
        gym_utils.add_env_launcher_args_to_parser(parser, require_gym_config=True)
        args = parser.parse_args(["--gym_config", str(root / "clear/gym_config.json")])
        args.num_envs = 1
        args.headless = True
        args.seed = 0
        args.gpu_id = 0
        args.filter_dataset_saving = True
        args.filter_visual_rand = False
        seed_all(0)
        cfg, config, _ = gym_utils.build_env_cfg_from_args(args)
        self.env = gym.make(config["id"], cfg=cfg)
        self.core = self.env.unwrapped
        self.core._replay_no_auto_reset = True
        self.max_control_steps = int(config["max_episode_steps"])
        space = self.core.single_action_space
        self.lo, self.hi = space.low.astype(float), space.high.astype(float)
        if self.lo.shape != (14,) or not np.isclose(self.core.step_dt, self.control_dt):
            raise ValueError("Unexpected joint layout or timestep")
        self.reset()
        actual = self.state_sha()
        self.start_sha = instance.get("start_sha", actual)
        if actual != self.start_sha:
            raise SceneMismatch("Frozen scene did not reproduce")

    def reset(self):
        seed = self.instance["seed"]
        seed_all(seed)
        self.core._np_random, self.core._np_random_seed = gym.utils.seeding.np_random(seed)
        self.core._robosyn_episode_seed = seed
        for space in (self.env.action_space, self.env.observation_space, self.core.single_action_space):
            space.seed(seed)
        options = {"save_data": False}
        if self.instance["family"] in SETTLED and "initial" in self.instance:
            options["episode_prepare"] = self._restore_settled_objects
        self.obs, _ = self.env.reset(seed=seed, options=options)
        self.cmd = self.proprio().astype(float)
        self.steps = 0
        self.success = False

    def _restore_settled_objects(self):
        """Restore the pinned object poses at rest before capturing the first observation."""
        ids = torch.tensor([0], device=self.core.device, dtype=torch.long)
        for uid in SETTLED[self.instance["family"]]:
            target = self.instance["initial"][uid + "/pose"]
            pose = torch.tensor(target, dtype=torch.float32, device=self.core.device)
            if uid == "pipette":
                obj = self.core.sim.get_articulation(uid)
                values = self.instance["initial"]["pipette/qpos"]
                qpos = torch.tensor([values], dtype=torch.float32, device=self.core.device)
                obj.set_qpos(qpos, joint_ids=None, env_ids=ids, target=False)
            else:
                obj = self.core.sim.get_rigid_object(uid)
            obj.set_local_pose(pose.reshape(1, 4, 4), env_ids=ids)
            obj.clear_dynamics(env_ids=ids)

    def proprio(self):
        return array(self.core.robot.get_qpos()[0, self.core.active_joint_ids]).astype(np.float32)

    def images(self, cameras, depth=False):
        frames = {}
        for name in cameras:
            data = array(self.obs["sensor"][CAMERAS[name]]["color"][0, ..., :3])
            if np.issubdtype(data.dtype, np.floating) and data.max() <= 1:
                data = data * 255
            frames[name] = data.clip(0, 255).astype(np.uint8)
        return frames, {}

    def physical_state(self):
        state = {}

        def add(key, tensor):
            a = array(tensor).astype("<f4")
            if not np.isfinite(a).all():
                raise RuntimeError("Non-finite scene")
            state[key] = a.ravel().tolist()

        add("robot/qpos", self.core.robot.get_qpos())
        add("robot/qvel", self.core.robot.get_qvel())
        sim = self.core.sim
        for uid in sorted(sim.get_rigid_object_uid_list()):
            obj = sim.get_rigid_object(uid)
            add(uid + "/pose", obj.get_local_pose(to_matrix=True))
            add(uid + "/lin_vel", obj.body_data.lin_vel)
            add(uid + "/ang_vel", obj.body_data.ang_vel)
        for uid in sorted(sim.get_articulation_uid_list()):
            obj = sim.get_articulation(uid)
            add(uid + "/pose", obj.get_local_pose(to_matrix=True))
            add(uid + "/qpos", obj.get_qpos())
            add(uid + "/qvel", obj.get_qvel())
        return state

    def state_sha(self):
        state = self.physical_state()
        if self.steps == 0 and "initial" in self.instance:
            expected = self.instance["initial"]
            if state.keys() != expected.keys():
                raise SceneMismatch("Frozen entity list changed")
            for key, values in state.items():
                tolerance = 0.002 if key.endswith("vel") else 0.0001
                if len(values) != len(expected[key]) or not np.allclose(
                        values, expected[key], atol=tolerance, rtol=0):
                    raise SceneMismatch(f"Frozen scene mismatch at {key}")
            # Only the initial contact-settling noise is canonicalized. Mid-episode
            # journals and final states use the unrounded simulation state.
            state = expected
        digest = hashlib.sha256()
        for key, values in sorted(state.items()):
            digest.update(key.encode() + b"\0")
            digest.update(np.asarray(values, dtype="<f4").tobytes())
        digest.update(bytes([self.success]))
        return digest.hexdigest()

    def step(self, row):
        if self.steps >= self.max_control_steps:
            raise ValueError("Episode exhausted")
        row = np.asarray(row, dtype=float)
        if row.shape != (14,) or not np.isfinite(row).all():
            raise ValueError("Expected 14 finite targets")
        self.cmd = row.clip(self.lo, self.hi).astype(np.float32).astype(float)
        target = torch.tensor(self.cmd[None], dtype=torch.float32, device=self.core.device)
        self.obs, _, _, _, _ = self.env.step(self.action(value=target))
        self.steps += 1
        self.success = bool(self.core.is_task_success().item())
        return False, self.success, {}

    def close(self):
        self.env.close()


def film(scene, rows, path):
    """Record the very same steps used for grading or for a post-verdict review."""
    import traceback

    writer = None
    try:
        import imageio_ffmpeg
        writer = imageio_ffmpeg.write_frames(
            str(path), (640, 480), fps=25, codec="libx264",
            output_params=["-threads", "2", "-preset", "veryfast"])
        writer.send(None)
    except Exception:
        traceback.print_exc()
        writer = None
    try:
        for row in rows:
            scene.step(row)
            if writer is not None:
                try:
                    frame = scene.images(["overhead"])[0]["overhead"]
                    writer.send(frame.tobytes())
                except Exception:
                    traceback.print_exc()
                    writer.close()
                    writer = None
    finally:
        if writer is not None:
            try:
                writer.close()
                from PIL import Image
                Image.fromarray(frame).save(path.with_suffix(".last.png"))
            except Exception:
                traceback.print_exc()
PYTHON
RUN python -m py_compile /opt/tools/episode.py && mkdir -p /app/output
WORKDIR /app
# <<< images/robosynchallenge/Dockerfile
FROM robosynchallenge-base
COPY . /srv/
COPY --from=ghcr.io/mll-lab-nu/efe:standard-files-0.16.0@sha256:311755b2fef8b2f2f80c2ddcda229edae3013eff88a5a0355df6e195c68fb636 /rcb1.py /srv/rcb1.py
COPY --from=ghcr.io/mll-lab-nu/efe:standard-files-0.16.0@sha256:311755b2fef8b2f2f80c2ddcda229edae3013eff88a5a0355df6e195c68fb636 /blind.py /srv/blind.py
COPY --from=ghcr.io/mll-lab-nu/efe:standard-files-0.16.0@sha256:311755b2fef8b2f2f80c2ddcda229edae3013eff88a5a0355df6e195c68fb636 /blind_names.json /srv/blind_names.json
COPY --from=ghcr.io/mll-lab-nu/efe:standard-files-0.16.0@sha256:311755b2fef8b2f2f80c2ddcda229edae3013eff88a5a0355df6e195c68fb636 /sidecar/rcb_service.py /srv/rcb_service.py
