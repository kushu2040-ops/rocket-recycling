"""
generate_icon.py – Creates the app icon assets/rocket.png
Run once: python generate_icon.py
"""
import sys
from pathlib import Path

try:
    from app.qt_compat import (
        QApplication, QPixmap, QPainter, QColor, QFont, QRadialGradient,
        Qt, QPointF
    )
except ImportError as e:
    print(f"Qt not available: {e}")
    sys.exit(0)

ROOT = Path(__file__).resolve().parent
assets = ROOT / "assets"
assets.mkdir(exist_ok=True)

app = QApplication.instance() or QApplication(sys.argv)

SIZE = 256
px = QPixmap(SIZE, SIZE)
px.fill(QColor(0, 0, 0, 0))

painter = QPainter(px)
painter.setRenderHint(QPainter.RenderHint.Antialiasing)

# ── background circle ─────────────────────────────────────────────────────────
grad = QRadialGradient(QPointF(SIZE/2, SIZE/2), SIZE/2)
grad.setColorAt(0.0, QColor("#1A1A35"))
grad.setColorAt(1.0, QColor("#0D0D1A"))
painter.setBrush(grad)
painter.setPen(QColor("#00BFFF"))
painter.drawEllipse(2, 2, SIZE-4, SIZE-4)

# ── rocket emoji ──────────────────────────────────────────────────────────────
painter.setFont(QFont("Segoe UI Emoji", 120))
painter.setPen(Qt.GlobalColor.white)
painter.drawText(0, 0, SIZE, SIZE, Qt.AlignmentFlag.AlignCenter, "🚀")

painter.end()

out_png = assets / "rocket.png"
px.save(str(out_png), "PNG")
print(f"Icon saved → {out_png}")
