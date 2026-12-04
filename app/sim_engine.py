"""
SimEngine – QThread that owns the PPO training/inference loop.
Emits signals to the UI thread; never touches any Qt widget directly.
"""
from __future__ import annotations

import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
import sys
import time
import random
import threading
from pathlib import Path
from collections import deque
from typing import Optional

import numpy as np
import torch
import cv2

from .qt_compat import QThread, pyqtSignal, QMutex, QMutexLocker

# ── make sure parent dir is on path ──────────────────────────────────────────
_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from ppo import PPOActorCritic, PPOCollector, update_ppo


class SimEngine(QThread):
    """
    Runs the PPO training loop (or inference) in a background thread.
    All communication back to the UI is through pyqtSignals.
    """

    # ── Signals ───────────────────────────────────────────────────────────────
    frame_ready   = pyqtSignal(object)        # np.ndarray  (H, W, 3) RGB frame
    stats_updated = pyqtSignal(dict)          # live telemetry dict
    episode_done  = pyqtSignal(float, bool)   # (reward, success)
    status_msg    = pyqtSignal(str)           # status bar message
    training_stopped = pyqtSignal()          # emitted when loop exits
    checkpoint_saved = pyqtSignal(str)       # path that was saved

    def __init__(self, parent=None):
        super().__init__(parent)

        # ── live-tunable parameters (written from UI thread, read by worker) ─
        self._mutex = QMutex()
        self._params = {
            # Environment
            "task":             "hover",
            "rocket_type":      "falcon",
            "max_steps":        800,
            "drag_model":       "quadratic",
            "drag_coefficient": 0.004,
            "landing_reward":   "shaped_v1",
            "hover_reward":     "legacy",
            # PPO hypers
            "learning_rate":    3e-4,
            "gamma":            0.99,
            "gae_lambda":       0.95,
            "ppo_epochs":       4,
            "minibatch_size":   256,
            "entropy_coef":     0.01,
            "clip_ratio":       0.2,
            "num_envs":         32,
            "rollout_steps":    128,
            # Simulation control
            "sim_speed":        1.0,   # 1 = normal; >1 skips render frames
        }
        self._params_dirty = False   # true when params changed mid-run

        # ── control flags ─────────────────────────────────────────────────────
        self._running   = False
        self._paused    = False
        self._mode      = "train"   # "train" | "inference"
        self._ckpt_path: Optional[Path] = None
        self._save_requested = False

        # ── device ────────────────────────────────────────────────────────────
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

        # ── state exposed for the UI (read-only outside this thread) ──────────
        self.net: Optional[PPOActorCritic] = None
        self.completed_episodes = 0
        self.reward_history: list[float] = []
        self.success_history: list[bool] = []

    # ═════════════════════════════════════════════════════════════════════════
    # Public API (called from the UI thread)
    # ═════════════════════════════════════════════════════════════════════════

    def set_param(self, key: str, value):
        with QMutexLocker(self._mutex):
            self._params[key] = value
            self._params_dirty = True

    def get_param(self, key):
        with QMutexLocker(self._mutex):
            return self._params[key]

    def _snapshot_params(self) -> dict:
        with QMutexLocker(self._mutex):
            snap = dict(self._params)
            self._params_dirty = False
            return snap

    def start_training(self, ckpt_path: Optional[str] = None):
        self._mode = "train"
        self._running = True
        self._paused = False
        self._ckpt_path = Path(ckpt_path) if ckpt_path else None
        if not self.isRunning():
            self.start()

    def start_inference(self, ckpt_path: str):
        self._mode = "inference"
        self._running = True
        self._paused = False
        self._ckpt_path = Path(ckpt_path)
        if not self.isRunning():
            self.start()

    def pause(self):
        self._paused = True

    def resume(self):
        self._paused = False

    def stop(self):
        self._running = False
        self._paused  = False

    def request_save(self):
        self._save_requested = True

    # ═════════════════════════════════════════════════════════════════════════
    # QThread.run  –  entry point (background thread)
    # ═════════════════════════════════════════════════════════════════════════

    def run(self):
        try:
            os.chdir(_ROOT)
            if self._mode == "train":
                self._training_loop()
            else:
                self._inference_loop()
        except Exception as exc:
            self.status_msg.emit(f"❌ Error: {exc}")
        finally:
            self._running = False
            self.training_stopped.emit()

    # ─────────────────────────────────────────────────────────────────────────
    # Training loop
    # ─────────────────────────────────────────────────────────────────────────

    def _training_loop(self):
        p = self._snapshot_params()
        task       = p["task"]
        env_kwargs = {
            "drag_model":       p["drag_model"],
            "drag_coefficient": p["drag_coefficient"],
            "landing_reward":   p["landing_reward"],
            "hover_reward":     p["hover_reward"],
        }

        self.net = PPOActorCritic(task=task, learning_rate=p["learning_rate"]).to(self.device)
        last_ep = -1

        # ── try loading a checkpoint ──────────────────────────────────────────
        ckpt_folder = Path(_ROOT / (task + "_ppo_quadratic_v1_ckpt"))
        ckpt_folder.mkdir(exist_ok=True)
        ckpt_path   = ckpt_folder / "ppo_latest.pt"

        if self._ckpt_path and self._ckpt_path.exists():
            ckpt_path = self._ckpt_path

        if ckpt_path.exists():
            try:
                ck = torch.load(ckpt_path, map_location="cpu", weights_only=False)
                if ck.get("algorithm") == "ppo" and ck.get("task") == task:
                    self.net.load_state_dict(ck["model_G_state_dict"])
                    last_ep = ck.get("episode_id", -1)
                    self.reward_history  = list(ck.get("REWARDS",   []))
                    self.success_history = list(ck.get("SUCCESSES", []))
                    self.completed_episodes = last_ep + 1
                    self.status_msg.emit(f"✅ Resumed from episode {last_ep + 1}")
            except Exception as e:
                self.status_msg.emit(f"⚠️  Checkpoint load failed: {e}  — starting fresh")

        self.net.train()
        collector = PPOCollector(task, p["num_envs"], p["max_steps"], **env_kwargs)
        ep_base   = self.completed_episodes
        started   = time.perf_counter()
        update_id = 0
        next_save = 1000

        # ── render env (single, for frame capture) ────────────────────────────
        from rocket import Rocket
        bg_path = str(_ROOT / (task + ".jpg"))
        render_env = Rocket(p["max_steps"], task, viewport_h=600,
                            path_to_bg_img=bg_path, **env_kwargs)
        render_state = render_env.reset()
        render_done  = False
        render_ep_reward = 0.0
        frame_skip   = max(1, int(p["sim_speed"]))

        while self._running:
            # ── pause ─────────────────────────────────────────────────────────
            while self._paused and self._running:
                self.msleep(100)

            if not self._running:
                break

            # ── reload params if changed ──────────────────────────────────────
            if self._params_dirty:
                p = self._snapshot_params()
                for group in self.net.optimizer.param_groups:
                    group["lr"] = p["learning_rate"]
                frame_skip = max(1, int(p["sim_speed"]))

            # ── PPO rollout + update ──────────────────────────────────────────
            gamma      = p["gamma"]
            gae_lambda = p["gae_lambda"]

            batch = collector.collect(self.net, p["rollout_steps"], gamma, gae_lambda)
            update_ppo(self.net, batch,
                       epochs=int(p["ppo_epochs"]),
                       minibatch_size=int(p["minibatch_size"]),
                       clip_ratio=float(p["clip_ratio"]),
                       entropy_coef=float(p["entropy_coef"]))

            rewards   = batch[-1]
            successes = collector.finished_successes
            self.reward_history.extend(rewards)
            self.success_history.extend(successes)
            self.completed_episodes = ep_base + collector.completed
            update_id += 1

            for r, s in zip(rewards, successes):
                self.episode_done.emit(float(r), bool(s))

            # ── telemetry ─────────────────────────────────────────────────────
            elapsed = time.perf_counter() - started
            steps_s = collector.steps / max(elapsed, 1e-6)
            rec_rewards = self.reward_history[-100:]
            rec_suc     = self.success_history[-100:]
            self.stats_updated.emit({
                "episode":      self.completed_episodes,
                "mean_reward":  float(np.mean(rec_rewards)) if rec_rewards else 0.0,
                "best_reward":  float(max(self.reward_history)) if self.reward_history else 0.0,
                "success_rate": float(np.mean(rec_suc)) * 100 if rec_suc else 0.0,
                "steps_per_s":  steps_s,
                "device":       str(self.device),
                "task":         p["task"],
                "state":        render_env.state,   # live telemetry for HUD
            })

            # ── render steps of the render_env ────────────────────────────────
            # Step the visual rocket so animation flows smoothly at real-time rate
            render_steps = max(1, min(6, int(3 * p["sim_speed"])))
            for _ in range(render_steps):
                if render_done:
                    render_state = render_env.reset()
                    render_done  = False
                    render_ep_reward = 0.0

                with torch.no_grad():
                    action, _, _ = self.net.get_action(render_state, deterministic=False)
                render_state, ep_r, render_done, _ = render_env.step(action)
                render_ep_reward += ep_r

                frame = self._get_frame(render_env)
                if frame is not None:
                    self.frame_ready.emit(frame)

            # ── auto-save ─────────────────────────────────────────────────────
            if self.completed_episodes >= next_save or self._save_requested:
                self._save_requested = False
                self._do_save(ckpt_folder, ckpt_path, task, env_kwargs, p)
                next_save = self.completed_episodes + 1000

        # ── final save ────────────────────────────────────────────────────────
        self._do_save(ckpt_folder, ckpt_path, task, env_kwargs, p)

    # ─────────────────────────────────────────────────────────────────────────
    # Inference loop
    # ─────────────────────────────────────────────────────────────────────────

    def _inference_loop(self):
        p    = self._snapshot_params()
        task = p["task"]
        env_kwargs = {
            "drag_model":       p["drag_model"],
            "drag_coefficient": p["drag_coefficient"],
            "landing_reward":   p["landing_reward"],
            "hover_reward":     p["hover_reward"],
        }

        # load checkpoint
        ck = torch.load(str(self._ckpt_path), map_location=self.device, weights_only=False)
        self.net = PPOActorCritic(task=task).to(self.device)
        self.net.load_state_dict(ck["model_G_state_dict"])
        self.net.eval()

        from rocket import Rocket
        bg_path = str(_ROOT / (task + ".jpg"))
        env = Rocket(p["max_steps"], task, viewport_h=600,
                     path_to_bg_img=bg_path, **env_kwargs)
        state = env.reset()
        total_reward = 0.0
        step_ms = max(10, int(1000 / 60 * p["sim_speed"]))

        with torch.no_grad():
            for _ in range(p["max_steps"]):
                while self._paused and self._running:
                    self.msleep(50)
                if not self._running:
                    break

                action, _, _ = self.net.get_action(state, deterministic=True)
                state, reward, done, _ = env.step(action)
                total_reward += reward

                frame = self._get_frame(env)
                if frame is not None:
                    self.frame_ready.emit(frame)

                self.stats_updated.emit({
                    "episode":      1,
                    "mean_reward":  total_reward,
                    "best_reward":  total_reward,
                    "success_rate": 0.0,
                    "steps_per_s":  0.0,
                    "device":       str(self.device),
                    "task":         task,
                    "state":        env.state,
                })

                self.msleep(step_ms)
                if done:
                    break

        self.episode_done.emit(total_reward, env.already_landing)
        self.status_msg.emit(f"Inference complete — total reward: {total_reward:.2f}")

    # ─────────────────────────────────────────────────────────────────────────
    # Helpers
    # ─────────────────────────────────────────────────────────────────────────

    def _get_frame(self, env) -> Optional[np.ndarray]:
        """Render one frame from the environment and return as RGB numpy array."""
        try:
            canvas = np.copy(env.bg_img)
            polys  = env.create_polygons()
            for poly in polys["target_region"]:
                env.draw_a_polygon(canvas, poly)
            for poly in polys["rocket"]:
                env.draw_a_polygon(canvas, poly)
            frame0 = canvas.copy()
            for poly in polys["engine_work"]:
                env.draw_a_polygon(canvas, poly)
            frame1 = canvas.copy()

            frame0 = env.crop_alongwith_camera(frame0, crop_scale=0.4)
            frame1 = env.crop_alongwith_camera(frame1, crop_scale=0.4)
            env.draw_trajectory(frame0)
            env.draw_trajectory(frame1)
            env.draw_text(frame0, color=(220, 220, 220))
            return np.ascontiguousarray(frame1)
        except Exception as e:
            import traceback
            traceback.print_exc()
            return None

    def _do_save(self, ckpt_folder, ckpt_path, task, env_kwargs, p):
        try:
            tmp = ckpt_path.with_suffix(".tmp")
            torch.save({
                "format_version": 3, "algorithm": "ppo", "task": task,
                "environment": env_kwargs,
                "hyperparameters": {
                    "gamma": p["gamma"], "gae_lambda": p["gae_lambda"],
                    "learning_rate": p["learning_rate"],
                    "ppo_epochs": p["ppo_epochs"],
                    "minibatch_size": p["minibatch_size"],
                    "entropy_coef": p["entropy_coef"],
                },
                "landing_reward": p["landing_reward"],
                "episode_id": self.completed_episodes - 1,
                "REWARDS":    self.reward_history,
                "SUCCESSES":  self.success_history,
                "model_G_state_dict":   self.net.state_dict() if self.net else {},
                "optimizer_state_dict": self.net.optimizer.state_dict() if self.net else {},
            }, tmp)
            tmp.replace(ckpt_path)
            self.checkpoint_saved.emit(str(ckpt_path))
            self.status_msg.emit(f"💾 Saved → {ckpt_path.name}")
        except Exception as e:
            self.status_msg.emit(f"⚠️  Save failed: {e}")
