"""
app.py – Entry point for the Rocket Recycling desktop application.
Double-click this file (or run: python app.py) to launch the GUI.
"""
import sys
import os
os.environ["KMP_DUPLICATE_LIB_OK"] = "TRUE"
from pathlib import Path

# ── make sure we import from this directory ──────────────────────────────────
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
os.chdir(ROOT)

# ── DPI-awareness (Windows HiDPI) ────────────────────────────────────────────
try:
    from ctypes import windll
    windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

from app.qt_compat import (
    QApplication, QSplashScreen, QLabel, Qt, QTimer,
    QPixmap, QColor, QPainter, QFont, QIcon
)

from app.main_window import MainWindow


def make_splash_pixmap(w: int = 600, h: int = 300) -> QPixmap:
    """Generate a simple programmatic splash screen."""
    px = QPixmap(w, h)
    px.fill(QColor("#0D0D1A"))

    painter = QPainter(px)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)

    # gradient accent bar at top
    for i in range(4):
        painter.fillRect(0, i, w, 1, QColor(0, 191, 255, int(255 * (i + 1) / 4)))

    # rocket emoji / title
    painter.setFont(QFont("Consolas", 36, QFont.Weight.Bold))
    painter.setPen(QColor("#00BFFF"))
    painter.drawText(0, 0, w, h - 60, Qt.AlignmentFlag.AlignCenter, "🚀")

    painter.setFont(QFont("Consolas", 20, QFont.Weight.Bold))
    painter.setPen(QColor("#F0F0F5"))
    painter.drawText(0, 60, w, h, Qt.AlignmentFlag.AlignHCenter, "ROCKET RECYCLING")

    painter.setFont(QFont("Consolas", 11))
    painter.setPen(QColor("#8A8AA0"))
    painter.drawText(0, 110, w, h, Qt.AlignmentFlag.AlignHCenter,
                     "Reinforcement Learning  ·  PPO  ·  PyTorch  ·  CUDA")

    painter.setFont(QFont("Consolas", 10))
    painter.setPen(QColor("#444466"))
    painter.drawText(0, h - 40, w, 30, Qt.AlignmentFlag.AlignCenter,
                     "College Major Project  ·  Initialising…")

    # gradient accent bar at bottom
    for i in range(4):
        painter.fillRect(0, h - 4 + i, w, 1,
                         QColor(0, 191, 255, int(255 * (4 - i) / 4)))

    painter.end()
    return px


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Rocket Recycling")
    app.setApplicationVersion("1.0.0")
    app.setOrganizationName("RL Lab")

    # ── splash ────────────────────────────────────────────────────────────────
    splash_px = make_splash_pixmap()
    splash = QSplashScreen(splash_px, Qt.WindowType.WindowStaysOnTopHint)
    splash.show()
    app.processEvents()

    # ── main window ───────────────────────────────────────────────────────────
    window = MainWindow()

    # close splash, show window after short delay
    QTimer.singleShot(1800, splash.close)
    QTimer.singleShot(1800, window.show)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
