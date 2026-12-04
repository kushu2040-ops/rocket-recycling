"""
StatsPanel – bottom strip showing live reward chart + key metrics.
Uses pyqtgraph for fast OpenGL-accelerated plotting.
"""
from __future__ import annotations

import numpy as np
from .qt_compat import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QFrame, QSizePolicy,
    Qt, QFont
)

from .styles import (
    BG_PANEL, BG_CARD, ACCENT, SUCCESS, WARNING, TEXT_PRI, TEXT_SEC,
    BORDER, BG_DEEP,
)

try:
    import pyqtgraph as pg
    pg.setConfigOption("background", BG_DEEP)
    pg.setConfigOption("foreground", TEXT_SEC)
    _HAS_PG = True
except ImportError:
    _HAS_PG = False


# ══════════════════════════════════════════════════════════════════════════════

class MetricCard(QWidget):
    """A small labelled stat card."""
    def __init__(self, key: str, default: str = "—", parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"background-color: {BG_CARD}; border-radius: 6px;")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(10, 6, 10, 6)
        lay.setSpacing(2)

        self._key_lbl = QLabel(key)
        self._key_lbl.setObjectName("stat_key")
        self._key_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self._val_lbl = QLabel(default)
        self._val_lbl.setObjectName("stat_value")
        self._val_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._val_lbl.setFont(QFont("Consolas", 13, QFont.Weight.Bold))

        lay.addWidget(self._key_lbl)
        lay.addWidget(self._val_lbl)
        self.setFixedHeight(64)

    def set_value(self, text: str, color: str = TEXT_PRI):
        self._val_lbl.setText(text)
        self._val_lbl.setStyleSheet(f"color: {color};")


# ══════════════════════════════════════════════════════════════════════════════

class StatsPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(140)
        self.setStyleSheet(f"background-color: {BG_PANEL}; border-top: 1px solid {BORDER};")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(10)

        # ── metric cards ──────────────────────────────────────────────────────
        self._episode_card   = MetricCard("EPISODE")
        self._reward_card    = MetricCard("AVG REWARD (100)")
        self._best_card      = MetricCard("BEST REWARD")
        self._success_card   = MetricCard("SUCCESS RATE")
        self._speed_card     = MetricCard("STEPS / SEC")
        self._device_card    = MetricCard("DEVICE")

        cards_layout = QVBoxLayout()
        row1 = QHBoxLayout()
        row2 = QHBoxLayout()
        for card in [self._episode_card, self._reward_card, self._best_card]:
            row1.addWidget(card)
        for card in [self._success_card, self._speed_card, self._device_card]:
            row2.addWidget(card)
        cards_layout.addLayout(row1)
        cards_layout.addLayout(row2)
        layout.addLayout(cards_layout, 2)

        # ── vertical separator ────────────────────────────────────────────────
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.VLine)
        sep.setStyleSheet(f"color: {BORDER};")
        layout.addWidget(sep)

        # ── reward chart (pyqtgraph) ───────────────────────────────────────────
        if _HAS_PG:
            self._chart = pg.PlotWidget(title="Reward Curve")
            self._chart.setLabel("left", "Reward")
            self._chart.setLabel("bottom", "Episode")
            self._chart.showGrid(x=True, y=True, alpha=0.15)
            self._chart.setBackground(BG_DEEP)
            self._raw_curve = self._chart.plot(
                pen=pg.mkPen(color=(80, 120, 200), width=1), name="Raw"
            )
            self._avg_curve = self._chart.plot(
                pen=pg.mkPen(color=ACCENT, width=2), name="Avg-50"
            )
            self._chart.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            layout.addWidget(self._chart, 3)
        else:
            # fallback if pyqtgraph not installed
            fallback = QLabel("Install pyqtgraph for live chart\n(pip install pyqtgraph)")
            fallback.setAlignment(Qt.AlignmentFlag.AlignCenter)
            fallback.setStyleSheet(f"color: {TEXT_SEC}; font-size: 11px;")
            layout.addWidget(fallback, 3)

        self._rewards: list[float] = []
        self._episodes: list[int]  = []

    # ─────────────────────────────────────────────────────────────────────────
    # Public API
    # ─────────────────────────────────────────────────────────────────────────

    def update_stats(self, stats: dict):
        ep  = stats.get("episode", 0)
        avg = stats.get("mean_reward", 0.0)
        best = stats.get("best_reward", 0.0)
        sr  = stats.get("success_rate", 0.0)
        sps = stats.get("steps_per_s", 0.0)
        dev = stats.get("device", "cpu")

        self._episode_card.set_value(f"{ep:,}")
        self._reward_card.set_value(
            f"{avg:.2f}",
            color=SUCCESS if avg > 0 else WARNING,
        )
        self._best_card.set_value(f"{best:.2f}", color=ACCENT)
        self._success_card.set_value(
            f"{sr:.1f}%",
            color=SUCCESS if sr > 50 else (WARNING if sr > 20 else TEXT_PRI),
        )
        self._speed_card.set_value(f"{sps:,.0f}")
        self._device_card.set_value(
            dev.upper(),
            color=SUCCESS if "cuda" in dev else TEXT_SEC,
        )

    def add_reward(self, episode: int, reward: float):
        self._rewards.append(reward)
        self._episodes.append(episode)
        if _HAS_PG and len(self._rewards) > 1:
            eps = np.array(self._episodes)
            rws = np.array(self._rewards)
            stride = max(1, len(rws) // 3000)
            self._raw_curve.setData(eps[::stride], rws[::stride])
            # moving average
            w = 50
            cumsum = np.r_[0.0, np.cumsum(rws)]
            ends   = np.arange(1, len(rws) + 1)
            starts = np.maximum(0, ends - w)
            avg    = (cumsum[ends] - cumsum[starts]) / (ends - starts)
            self._avg_curve.setData(eps[::stride], avg[::stride])

    def reset_chart(self):
        self._rewards.clear()
        self._episodes.clear()
        if _HAS_PG:
            self._raw_curve.setData([], [])
            self._avg_curve.setData([], [])
