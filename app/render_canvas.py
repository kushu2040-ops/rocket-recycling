"""
RenderCanvas – displays simulation frames inside the app window.
Receives RGB numpy arrays and paints them scaled to widget size.
"""
from __future__ import annotations

import numpy as np
from .qt_compat import (
    QWidget, QLabel, QVBoxLayout, QSizePolicy,
    Qt, QSize, QImage, QPixmap, QPainter, QColor, QFont, QPen
)

from .styles import BG_DEEP, ACCENT, SUCCESS, WARNING, DANGER, TEXT_PRI


class RenderCanvas(QWidget):
    """
    Full-size canvas that shows the simulation frame.
    Also draws a slim HUD overlay (top-right corner) with live telemetry.
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(400, 350)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setStyleSheet(f"background-color: {BG_DEEP};")

        self._pixmap: QPixmap | None = None
        self._hud: dict = {}
        self._status: str = "IDLE"   # IDLE | TRAINING | INFERENCE | PAUSED

        # ── placeholder label shown before first frame ─────────────────────
        self._placeholder = QLabel(self)
        self._placeholder.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self._placeholder.setStyleSheet(
            "color: #2A2A55; background: transparent;"
        )
        self._placeholder.setText(
            "🚀\n\n"
            "Press  ▶ Start Training  to begin\n\n"
            "Keyboard shortcuts:\n"
            "  T  — Start / Stop training\n"
            "  Space  — Pause / Resume\n"
            "  R  — Reset episode\n"
            "  I  — Run Inference\n"
            "  Ctrl+S  — Save checkpoint"
        )
        self._placeholder.setFont(QFont("Consolas", 14))
        lay = QVBoxLayout(self)
        lay.addWidget(self._placeholder)

    # ─────────────────────────────────────────────────────────────────────────
    # Public API
    # ─────────────────────────────────────────────────────────────────────────

    def update_frame(self, rgb_array: np.ndarray):
        """Convert RGB numpy array → QPixmap and schedule a repaint."""
        if rgb_array is None:
            return
        if self._placeholder.isVisible():
            self._placeholder.setVisible(False)
        rgb_array = np.ascontiguousarray(rgb_array)
        h, w, ch = rgb_array.shape
        qimg = QImage(rgb_array.data, w, h, ch * w, QImage.Format.Format_RGB888).copy()
        self._pixmap = QPixmap.fromImage(qimg)
        self.update()

    def update_hud(self, hud: dict):
        """Store the latest telemetry dict for HUD overlay."""
        self._hud = hud
        self.update()

    def set_status(self, status: str):
        """IDLE | TRAINING | INFERENCE | PAUSED"""
        self._status = status
        self.update()

    # ─────────────────────────────────────────────────────────────────────────
    # Paint
    # ─────────────────────────────────────────────────────────────────────────

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # ── background ────────────────────────────────────────────────────────
        painter.fillRect(self.rect(), QColor(BG_DEEP))

        if self._pixmap is not None:
            # scale maintaining aspect ratio
            scaled = self._pixmap.scaled(
                self.size(),
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            )
            x = (self.width()  - scaled.width())  // 2
            y = (self.height() - scaled.height()) // 2
            painter.drawPixmap(x, y, scaled)

            # ── HUD overlay ───────────────────────────────────────────────────
            self._draw_hud(painter, x, y, scaled.width(), scaled.height())

        # ── status badge ──────────────────────────────────────────────────────
        self._draw_status_badge(painter)

        painter.end()

    def _draw_hud(self, painter: QPainter, ox: int, oy: int, w: int, h: int):
        """Draw telemetry text in top-left corner of the scaled frame."""
        state = self._hud.get("state")
        if not state:
            return

        lines = [
            f"Alt  : {state.get('y', 0):>8.1f} m",
            f"Vx   : {state.get('vx', 0):>8.1f} m/s",
            f"Vy   : {state.get('vy', 0):>8.1f} m/s",
            f"Angle: {state.get('theta', 0) * 180 / 3.14159:>7.1f} °",
            f"ω    : {state.get('vtheta', 0) * 180 / 3.14159:>7.1f} °/s",
        ]

        font = QFont("Consolas", 9)
        painter.setFont(font)
        pad = 10
        line_h = 16

        # semi-transparent background pill
        box_w = 160
        box_h = len(lines) * line_h + 8
        painter.fillRect(ox + pad, oy + pad, box_w, box_h,
                         QColor(0, 0, 0, 150))

        painter.setPen(QColor(SUCCESS))
        for i, line in enumerate(lines):
            painter.drawText(ox + pad + 4,
                             oy + pad + 4 + (i + 1) * line_h,
                             line)

    def _draw_status_badge(self, painter: QPainter):
        """Draw a small coloured badge in the top-right corner."""
        colours = {
            "IDLE":      "#444466",
            "TRAINING":  ACCENT,
            "INFERENCE": SUCCESS,
            "PAUSED":    WARNING,
        }
        c = colours.get(self._status, "#444466")
        bw, bh = 100, 24
        x = self.width()  - bw - 10
        y = 10

        painter.setBrush(QColor(c))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(x, y, bw, bh, 6, 6)

        painter.setPen(QColor(BG_DEEP))
        font = QFont("Consolas", 9, QFont.Weight.Bold)
        painter.setFont(font)
        painter.drawText(x, y, bw, bh,
                         Qt.AlignmentFlag.AlignCenter,
                         f"● {self._status}")
