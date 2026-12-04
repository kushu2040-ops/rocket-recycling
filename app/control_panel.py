"""
ControlPanel – left sidebar with all sliders, radio buttons, and action buttons.
"""
from __future__ import annotations

from .qt_compat import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSlider,
    QPushButton, QGroupBox, QRadioButton, QButtonGroup,
    QScrollArea, QFrame, QComboBox, QSizePolicy,
    Qt, pyqtSignal, QFont,
)

from .styles import ACCENT, TEXT_SEC, SUCCESS, WARNING, DANGER


# ══════════════════════════════════════════════════════════════════════════════
# LabeledSlider  –  one row: name | slider | value
# ══════════════════════════════════════════════════════════════════════════════

class LabeledSlider(QWidget):
    """
    A slider with a label on the left and the live value on the right.
    Supports linear and log-scale mapping.
    """
    value_changed = pyqtSignal(float)   # emits the mapped float value

    def __init__(self, label: str, min_val: float, max_val: float,
                 default: float, unit: str = "", fmt: str = "{:.4g}",
                 log_scale: bool = False, tooltip: str = "",
                 steps: int = 200, parent=None):
        super().__init__(parent)
        self._min = min_val
        self._max = max_val
        self._log = log_scale
        self._fmt = fmt
        self._unit = unit
        self._steps = steps

        layout = QVBoxLayout(self)
        layout.setContentsMargins(2, 2, 2, 2)
        layout.setSpacing(2)

        # ── header row ───────────────────────────────────────────────────────
        header = QHBoxLayout()
        self._name_lbl = QLabel(label)
        self._name_lbl.setObjectName("section_title")
        self._val_lbl  = QLabel()
        self._val_lbl.setObjectName("value_label")
        self._val_lbl.setAlignment(Qt.AlignmentFlag.AlignRight)
        header.addWidget(self._name_lbl)
        header.addStretch()
        header.addWidget(self._val_lbl)
        layout.addLayout(header)

        # ── slider ────────────────────────────────────────────────────────────
        self._slider = QSlider(Qt.Orientation.Horizontal)
        self._slider.setRange(0, steps)
        self._slider.setSingleStep(1)
        if tooltip:
            self._slider.setToolTip(tooltip)
            self._name_lbl.setToolTip(tooltip)
        layout.addWidget(self._slider)

        # set default
        self._slider.setValue(self._to_slider(default))
        self._update_label(default)

        self._slider.valueChanged.connect(self._on_slider_changed)

    # ── conversion helpers ────────────────────────────────────────────────────

    def _to_slider(self, value: float) -> int:
        import math
        if self._log:
            if self._min <= 0 or value <= 0:
                return 0
            t = (math.log10(value) - math.log10(self._min)) / \
                (math.log10(self._max) - math.log10(self._min))
        else:
            t = (value - self._min) / (self._max - self._min)
        return int(max(0, min(self._steps, round(t * self._steps))))

    def _from_slider(self, pos: int) -> float:
        import math
        t = pos / self._steps
        if self._log:
            return 10 ** (math.log10(self._min) + t * (math.log10(self._max) - math.log10(self._min)))
        else:
            return self._min + t * (self._max - self._min)

    def _update_label(self, value: float):
        txt = self._fmt.format(value)
        if self._unit:
            txt += f" {self._unit}"
        self._val_lbl.setText(txt)

    def _on_slider_changed(self, pos: int):
        v = self._from_slider(pos)
        self._update_label(v)
        self.value_changed.emit(v)

    # ── public API ────────────────────────────────────────────────────────────

    def set_value(self, value: float):
        self._slider.blockSignals(True)
        self._slider.setValue(self._to_slider(value))
        self._update_label(value)
        self._slider.blockSignals(False)

    def get_value(self) -> float:
        return self._from_slider(self._slider.value())


# ══════════════════════════════════════════════════════════════════════════════
# ControlPanel
# ══════════════════════════════════════════════════════════════════════════════

class ControlPanel(QWidget):
    # signals forwarded to MainWindow → SimEngine
    param_changed    = pyqtSignal(str, object)   # (key, value)
    btn_train        = pyqtSignal()
    btn_pause        = pyqtSignal()
    btn_reset        = pyqtSignal()
    btn_save         = pyqtSignal()
    btn_load         = pyqtSignal()
    btn_inference    = pyqtSignal()
    task_changed     = pyqtSignal(str)           # "hover" | "landing"
    rocket_changed   = pyqtSignal(str)           # "falcon" | "starship"

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(290)

        # ── outer scroll area ─────────────────────────────────────────────────
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        outer.addWidget(scroll)

        inner_w = QWidget()
        self._layout = QVBoxLayout(inner_w)
        self._layout.setContentsMargins(10, 10, 10, 10)
        self._layout.setSpacing(10)
        scroll.setWidget(inner_w)

        self._sliders: dict[str, LabeledSlider] = {}
        self._build_ui()

    # ─────────────────────────────────────────────────────────────────────────
    # UI construction
    # ─────────────────────────────────────────────────────────────────────────

    def _build_ui(self):
        L = self._layout

        # ── App title ─────────────────────────────────────────────────────────
        title = QLabel("🚀  ROCKET RECYCLING")
        title.setStyleSheet(f"color: {ACCENT}; font-size: 14px; font-weight: bold; padding: 4px 0;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        L.addWidget(title)

        subtitle = QLabel("Reinforcement Learning Control")
        subtitle.setStyleSheet(f"color: {TEXT_SEC}; font-size: 10px; letter-spacing: 1px;")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        L.addWidget(subtitle)

        L.addWidget(self._hline())

        # ── Task & Rocket type ────────────────────────────────────────────────
        task_box = QGroupBox("MISSION")
        tb_lay   = QVBoxLayout(task_box)

        task_lbl = QLabel("Task Mode")
        task_lbl.setObjectName("section_title")
        tb_lay.addWidget(task_lbl)

        self._task_grp = QButtonGroup(self)
        h1 = QHBoxLayout()
        for label, val in [("🛸  Hovering", "hover"), ("🚀  Landing", "landing")]:
            rb = QRadioButton(label)
            rb.setChecked(val == "hover")
            self._task_grp.addButton(rb)
            rb.setProperty("task_val", val)
            rb.toggled.connect(self._on_task_toggled)
            h1.addWidget(rb)
        tb_lay.addLayout(h1)

        rocket_lbl = QLabel("Rocket Type")
        rocket_lbl.setObjectName("section_title")
        tb_lay.addWidget(rocket_lbl)

        self._rocket_combo = QComboBox()
        self._rocket_combo.addItems(["Falcon 9", "Starship"])
        self._rocket_combo.currentIndexChanged.connect(self._on_rocket_changed)
        tb_lay.addWidget(self._rocket_combo)

        L.addWidget(task_box)

        # ── Simulation controls ────────────────────────────────────────────────
        ctrl_box = QGroupBox("SIMULATION CONTROL")
        cb_lay   = QVBoxLayout(ctrl_box)

        self._btn_train = QPushButton("▶  Start Training")
        self._btn_train.setObjectName("btn_primary")
        self._btn_train.clicked.connect(self.btn_train)

        self._btn_pause = QPushButton("⏸  Pause")
        self._btn_pause.setEnabled(False)
        self._btn_pause.clicked.connect(self.btn_pause)

        self._btn_inference = QPushButton("🎞  Run Inference")
        self._btn_inference.setObjectName("btn_success")
        self._btn_inference.setEnabled(False)
        self._btn_inference.setToolTip("Load a checkpoint and watch the trained agent")
        self._btn_inference.clicked.connect(self.btn_inference)

        row1 = QHBoxLayout()
        row1.addWidget(self._btn_train)
        row1.addWidget(self._btn_pause)
        cb_lay.addLayout(row1)
        cb_lay.addWidget(self._btn_inference)

        row2 = QHBoxLayout()
        btn_reset = QPushButton("🔄  Reset")
        btn_reset.setToolTip("Restart the episode (keeps model weights)")
        btn_reset.clicked.connect(self.btn_reset)

        btn_save  = QPushButton("💾  Save")
        btn_save.setToolTip("Save checkpoint now")
        btn_save.clicked.connect(self.btn_save)

        btn_load  = QPushButton("📂  Load")
        btn_load.setToolTip("Load an existing checkpoint")
        btn_load.clicked.connect(self.btn_load)

        row2.addWidget(btn_reset)
        row2.addWidget(btn_save)
        row2.addWidget(btn_load)
        cb_lay.addLayout(row2)

        # Sim speed
        spd = self._add_slider(cb_lay, "sim_speed", "Simulation Speed",
                               0.25, 8.0, 1.0, "×", "{:.2g}", steps=32,
                               tooltip="Scale rendering speed (higher = faster, fewer frames drawn)")
        L.addWidget(ctrl_box)

        # ── Environment parameters ────────────────────────────────────────────
        env_box = QGroupBox("ENVIRONMENT  ·  PHYSICS")
        eb_lay  = QVBoxLayout(env_box)

        self._add_slider(eb_lay, "drag_coefficient", "Drag Coefficient",
                         0.0, 0.02, 0.004, "m⁻¹", "{:.4f}", steps=200,
                         tooltip="Quadratic air drag; terminal speed ≈ √(g/k)")
        self._add_slider(eb_lay, "max_steps", "Max Episode Steps",
                         200, 2000, 800, "", "{:.0f}", steps=180,
                         tooltip="Maximum steps before an episode times out")
        L.addWidget(env_box)

        # ── Reward shaping ────────────────────────────────────────────────────
        rwd_box = QGroupBox("REWARD  ·  SHAPING")
        rb_lay  = QVBoxLayout(rwd_box)

        rwd_lbl = QLabel("Reward Mode")
        rwd_lbl.setObjectName("section_title")
        rb_lay.addWidget(rwd_lbl)

        self._hover_rwd_combo = QComboBox()
        self._hover_rwd_combo.addItems(["Legacy (original)", "Shaped v1 (precision)"])
        self._hover_rwd_combo.currentIndexChanged.connect(self._on_hover_reward_changed)
        rb_lay.addWidget(QLabel("Hover reward:"))
        rb_lay.addWidget(self._hover_rwd_combo)

        self._land_rwd_combo = QComboBox()
        self._land_rwd_combo.addItems(["Shaped v1 (recommended)", "Legacy (original)"])
        self._land_rwd_combo.currentIndexChanged.connect(self._on_land_reward_changed)
        rb_lay.addWidget(QLabel("Landing reward:"))
        rb_lay.addWidget(self._land_rwd_combo)

        L.addWidget(rwd_box)

        # ── PPO Hyperparameters ───────────────────────────────────────────────
        ppo_box = QGroupBox("PPO  ·  HYPERPARAMETERS")
        pb_lay  = QVBoxLayout(ppo_box)

        self._add_slider(pb_lay, "learning_rate", "Learning Rate",
                         1e-5, 1e-2, 3e-4, "", "{:.2e}", log_scale=True, steps=200,
                         tooltip="Adam optimizer learning rate (log scale)")
        self._add_slider(pb_lay, "gamma", "Discount γ",
                         0.90, 0.9999, 0.99, "", "{:.4f}", steps=200,
                         tooltip="Reward discount factor (higher = longer horizon)")
        self._add_slider(pb_lay, "gae_lambda", "GAE λ",
                         0.80, 1.00, 0.95, "", "{:.3f}", steps=200,
                         tooltip="Generalized Advantage Estimation smoothing")
        self._add_slider(pb_lay, "clip_ratio", "Clip ε",
                         0.05, 0.50, 0.20, "", "{:.3f}", steps=200,
                         tooltip="PPO clipping ratio — controls policy update size")
        self._add_slider(pb_lay, "entropy_coef", "Entropy Coeff",
                         0.0, 0.10, 0.01, "", "{:.4f}", steps=200,
                         tooltip="Exploration bonus coefficient")
        self._add_slider(pb_lay, "ppo_epochs", "PPO Epochs",
                         1, 16, 4, "", "{:.0f}", steps=15,
                         tooltip="Number of gradient update passes per rollout")
        self._add_slider(pb_lay, "minibatch_size", "Mini-batch Size",
                         32, 1024, 256, "", "{:.0f}", steps=32,
                         tooltip="Gradient mini-batch size")
        self._add_slider(pb_lay, "rollout_steps", "Rollout Steps",
                         64, 2048, 128, "", "{:.0f}", steps=31,
                         tooltip="Steps collected per environment per update")
        self._add_slider(pb_lay, "num_envs", "Parallel Envs",
                         1, 64, 32, "", "{:.0f}", steps=63,
                         tooltip="Number of parallel simulation environments")

        L.addWidget(ppo_box)
        L.addStretch()

    def _add_slider(self, layout: QVBoxLayout, key: str, label: str,
                    min_val: float, max_val: float, default: float,
                    unit: str = "", fmt: str = "{:.4g}",
                    log_scale: bool = False, tooltip: str = "",
                    steps: int = 200) -> LabeledSlider:
        sl = LabeledSlider(label, min_val, max_val, default, unit, fmt,
                           log_scale, tooltip, steps)
        sl.value_changed.connect(lambda v, k=key: self.param_changed.emit(k, v))
        self._sliders[key] = sl
        layout.addWidget(sl)
        return sl

    def _hline(self) -> QFrame:
        f = QFrame()
        f.setFrameShape(QFrame.Shape.HLine)
        f.setStyleSheet("color: #2A2A45;")
        return f

    # ─────────────────────────────────────────────────────────────────────────
    # Slots
    # ─────────────────────────────────────────────────────────────────────────

    def _on_task_toggled(self, checked: bool):
        if not checked:
            return
        for btn in self._task_grp.buttons():
            if btn.isChecked():
                val = btn.property("task_val")
                self.param_changed.emit("task", val)
                self.task_changed.emit(val)
                break

    def _on_rocket_changed(self, idx: int):
        val = "falcon" if idx == 0 else "starship"
        self.param_changed.emit("rocket_type", val)
        self.rocket_changed.emit(val)

    def _on_hover_reward_changed(self, idx: int):
        val = "legacy" if idx == 0 else "shaped_v1"
        self.param_changed.emit("hover_reward", val)

    def _on_land_reward_changed(self, idx: int):
        val = "shaped_v1" if idx == 0 else "legacy"
        self.param_changed.emit("landing_reward", val)

    # ─────────────────────────────────────────────────────────────────────────
    # Public API for MainWindow
    # ─────────────────────────────────────────────────────────────────────────

    def set_training_state(self, running: bool, paused: bool):
        if running:
            self._btn_train.setText("⏹  Stop Training")
            self._btn_train.setObjectName("btn_danger")
            self._btn_pause.setEnabled(True)
            self._btn_pause.setText("▶  Resume" if paused else "⏸  Pause")
        else:
            self._btn_train.setText("▶  Start Training")
            self._btn_train.setObjectName("btn_primary")
            self._btn_pause.setEnabled(False)
            self._btn_pause.setText("⏸  Pause")
        # force stylesheet refresh
        self._btn_train.style().unpolish(self._btn_train)
        self._btn_train.style().polish(self._btn_train)

    def enable_inference(self, enabled: bool):
        self._btn_inference.setEnabled(enabled)
