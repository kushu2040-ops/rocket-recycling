"""
MainWindow – top-level QMainWindow that wires SimEngine ↔ ControlPanel ↔ Canvas.
"""
from __future__ import annotations

import sys
from pathlib import Path

from .qt_compat import (
    QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
    QFileDialog, QStatusBar, QMessageBox, QSplitter,
    Qt, QTimer, QIcon, QKeySequence, QShortcut
)

from .control_panel import ControlPanel
from .render_canvas  import RenderCanvas
from .stats_panel    import StatsPanel
from .sim_engine     import SimEngine
from .styles         import APP_STYLESHEET, BG_DEEP, BG_PANEL, ACCENT, BORDER

_ROOT = Path(__file__).resolve().parent.parent


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Rocket Recycling  ·  RL Control Center")
        self.resize(1400, 860)
        self.setMinimumSize(900, 600)
        self.setStyleSheet(APP_STYLESHEET)

        # ── load icon if available ────────────────────────────────────────────
        icon_path = _ROOT / "assets" / "rocket.png"
        if icon_path.exists():
            self.setWindowIcon(QIcon(str(icon_path)))

        # ── engine ───────────────────────────────────────────────────────────
        self._engine  = SimEngine(self)
        self._running = False
        self._paused  = False
        self._ckpt_path: str | None = None

        self._build_ui()
        self._connect_signals()
        self._setup_shortcuts()

        self._status_bar.showMessage(
            f"Ready  ·  Device: {self._engine.device}  ·  Python {sys.version.split()[0]}"
        )

    # ═════════════════════════════════════════════════════════════════════════
    # UI construction
    # ═════════════════════════════════════════════════════════════════════════

    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        root_layout = QVBoxLayout(central)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # ── main horizontal splitter ──────────────────────────────────────────
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.setStyleSheet(
            f"QSplitter::handle {{ background-color: {BORDER}; width: 2px; }}"
        )

        # left: control panel
        self._ctrl = ControlPanel()
        splitter.addWidget(self._ctrl)

        # right: simulation canvas
        self._canvas = RenderCanvas()
        splitter.addWidget(self._canvas)

        splitter.setSizes([290, 1100])
        splitter.setCollapsible(0, False)
        splitter.setCollapsible(1, False)

        root_layout.addWidget(splitter, stretch=1)

        # ── bottom: stats panel ────────────────────────────────────────────────
        self._stats = StatsPanel()
        root_layout.addWidget(self._stats)

        # ── status bar ────────────────────────────────────────────────────────
        self._status_bar = QStatusBar()
        self._status_bar.setStyleSheet(
            f"background-color: {BG_PANEL}; color: #8A8AA0; font-size: 11px;"
        )
        self.setStatusBar(self._status_bar)

    # ═════════════════════════════════════════════════════════════════════════
    # Signal wiring
    # ═════════════════════════════════════════════════════════════════════════

    def _connect_signals(self):
        ctrl = self._ctrl
        eng  = self._engine

        # ── control panel → engine ────────────────────────────────────────────
        ctrl.param_changed.connect(self._on_param_changed)
        ctrl.btn_train.connect(self._on_train_clicked)
        ctrl.btn_pause.connect(self._on_pause_clicked)
        ctrl.btn_reset.connect(self._on_reset_clicked)
        ctrl.btn_save.connect(eng.request_save)
        ctrl.btn_load.connect(self._on_load_clicked)
        ctrl.btn_inference.connect(self._on_inference_clicked)
        ctrl.task_changed.connect(self._on_task_changed)

        # ── engine → UI ───────────────────────────────────────────────────────
        eng.frame_ready.connect(self._on_frame_ready)
        eng.stats_updated.connect(self._on_stats_updated)
        eng.episode_done.connect(self._on_episode_done)
        eng.status_msg.connect(self._status_bar.showMessage)
        eng.training_stopped.connect(self._on_training_stopped)
        eng.checkpoint_saved.connect(self._on_checkpoint_saved)

    def _setup_shortcuts(self):
        # Space  → pause/resume
        QShortcut(QKeySequence("Space"), self).activated.connect(self._on_pause_clicked)
        # R      → reset episode
        QShortcut(QKeySequence("R"),     self).activated.connect(self._on_reset_clicked)
        # S      → save
        QShortcut(QKeySequence("Ctrl+S"),self).activated.connect(self._engine.request_save)
        # I      → inference
        QShortcut(QKeySequence("I"),     self).activated.connect(self._on_inference_clicked)
        # T      → start/stop training
        QShortcut(QKeySequence("T"),     self).activated.connect(self._on_train_clicked)

    # ═════════════════════════════════════════════════════════════════════════
    # Slots
    # ═════════════════════════════════════════════════════════════════════════

    def _on_param_changed(self, key: str, value):
        # int cast for discrete params
        int_params = {"ppo_epochs", "minibatch_size", "rollout_steps", "num_envs", "max_steps"}
        if key in int_params:
            value = int(round(value))
        self._engine.set_param(key, value)

    def _on_train_clicked(self):
        if self._running:
            # stop
            self._engine.stop()
            self._running = False
            self._paused  = False
            self._ctrl.set_training_state(False, False)
            self._canvas.set_status("IDLE")
            self._status_bar.showMessage("Training stopped.")
        else:
            # start
            self._running = True
            self._paused  = False
            self._stats.reset_chart()
            self._ctrl.set_training_state(True, False)
            self._canvas.set_status("TRAINING")
            self._engine.start_training(ckpt_path=self._ckpt_path)
            self._status_bar.showMessage("Training started…")

    def _on_pause_clicked(self):
        if not self._running:
            return
        if self._paused:
            self._paused = False
            self._engine.resume()
            self._ctrl.set_training_state(True, False)
            self._canvas.set_status("TRAINING")
            self._status_bar.showMessage("Resumed.")
        else:
            self._paused = True
            self._engine.pause()
            self._ctrl.set_training_state(True, True)
            self._canvas.set_status("PAUSED")
            self._status_bar.showMessage("Paused — press Space or Resume to continue.")

    def _on_reset_clicked(self):
        # just restart: stop → start
        if self._running:
            self._engine.stop()
            self._engine.wait(2000)
            self._running = False
            self._paused  = False
        self._stats.reset_chart()
        self._running = True
        self._ctrl.set_training_state(True, False)
        self._canvas.set_status("TRAINING")
        self._engine.start_training(ckpt_path=None)   # fresh
        self._status_bar.showMessage("Episode reset — training fresh.")

    def _on_load_clicked(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Load Checkpoint", str(_ROOT), "PyTorch Checkpoint (*.pt)"
        )
        if path:
            self._ckpt_path = path
            self._ctrl.enable_inference(True)
            self._status_bar.showMessage(f"Checkpoint loaded: {Path(path).name}")

    def _on_inference_clicked(self):
        # pick checkpoint
        if self._ckpt_path is None:
            # auto-detect
            task = self._engine.get_param("task")
            auto = _ROOT / (task + "_ppo_quadratic_v1_ckpt") / "ppo_latest.pt"
            if auto.exists():
                self._ckpt_path = str(auto)
            else:
                path, _ = QFileDialog.getOpenFileName(
                    self, "Select Checkpoint", str(_ROOT), "PyTorch Checkpoint (*.pt)"
                )
                if not path:
                    return
                self._ckpt_path = path

        if self._running:
            self._engine.stop()
            self._engine.wait(2000)
            self._running = False
            self._paused  = False

        self._running = True
        self._ctrl.set_training_state(False, False)
        self._canvas.set_status("INFERENCE")
        self._engine.start_inference(self._ckpt_path)
        self._status_bar.showMessage(f"Inference: {Path(self._ckpt_path).name}")

    def _on_task_changed(self, task: str):
        # auto-find checkpoint for new task
        auto = _ROOT / (task + "_ppo_quadratic_v1_ckpt") / "ppo_latest.pt"
        if auto.exists():
            self._ckpt_path = str(auto)
            self._ctrl.enable_inference(True)

    def _on_frame_ready(self, frame):
        self._canvas.update_frame(frame)

    def _on_stats_updated(self, stats: dict):
        self._stats.update_stats(stats)
        # pass state to canvas HUD
        self._canvas.update_hud(stats)

    def _on_episode_done(self, reward: float, success: bool):
        ep = self._engine.completed_episodes
        self._stats.add_reward(ep, reward)
        # enable inference once we have weights
        if ep >= 1:
            self._ctrl.enable_inference(True)
            if self._ckpt_path is None:
                task = self._engine.get_param("task")
                auto = _ROOT / (task + "_ppo_quadratic_v1_ckpt") / "ppo_latest.pt"
                if auto.exists():
                    self._ckpt_path = str(auto)

    def _on_training_stopped(self):
        self._running = False
        self._paused  = False
        self._ctrl.set_training_state(False, False)
        self._canvas.set_status("IDLE")

    def _on_checkpoint_saved(self, path: str):
        if self._ckpt_path is None:
            self._ckpt_path = path
        self._ctrl.enable_inference(True)

    # ═════════════════════════════════════════════════════════════════════════
    # Close
    # ═════════════════════════════════════════════════════════════════════════

    def closeEvent(self, event):
        if self._running:
            reply = QMessageBox.question(
                self, "Quit",
                "Training is running.\nSave checkpoint before quitting?",
                QMessageBox.StandardButton.Save |
                QMessageBox.StandardButton.Discard |
                QMessageBox.StandardButton.Cancel,
            )
            if reply == QMessageBox.StandardButton.Cancel:
                event.ignore()
                return
            if reply == QMessageBox.StandardButton.Save:
                self._engine.request_save()
                self._engine.stop()
                self._engine.wait(5000)
            else:
                self._engine.stop()
                self._engine.wait(3000)
        event.accept()
