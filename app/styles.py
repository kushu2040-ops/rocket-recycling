"""
Aerospace dark theme stylesheet and colour constants.
"""

# ── Palette ────────────────────────────────────────────────────────────────────
BG_DEEP    = "#0D0D1A"   # window background
BG_PANEL   = "#13132B"   # sidebar / panel surface
BG_CARD    = "#1A1A35"   # inner card / group box
ACCENT     = "#00BFFF"   # electric blue – active elements
ACCENT2    = "#0080CC"   # darker blue – hover
SUCCESS    = "#39FF14"   # neon green
WARNING    = "#FFA500"   # amber
DANGER     = "#FF4444"   # red – crash / error
TEXT_PRI   = "#F0F0F5"   # primary text
TEXT_SEC   = "#8A8AA0"   # secondary / label text
BORDER     = "#2A2A45"   # subtle border
SLIDER_TRK = "#1E1E3A"   # slider groove

FONT_FAMILY = "Consolas, 'JetBrains Mono', 'Courier New', monospace"

APP_STYLESHEET = f"""
/* ── Global ──────────────────────────────────────────────────────── */
QWidget {{
    background-color: {BG_DEEP};
    color: {TEXT_PRI};
    font-family: {FONT_FAMILY};
    font-size: 12px;
}}

QMainWindow {{
    background-color: {BG_DEEP};
}}

/* ── Scroll Area ─────────────────────────────────────────────────── */
QScrollArea {{
    border: none;
    background-color: {BG_PANEL};
}}
QScrollBar:vertical {{
    background: {BG_PANEL};
    width: 8px;
    border-radius: 4px;
}}
QScrollBar::handle:vertical {{
    background: {BORDER};
    border-radius: 4px;
    min-height: 20px;
}}
QScrollBar::handle:vertical:hover {{
    background: {ACCENT};
}}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
    height: 0px;
}}

/* ── Group Box (collapsible section) ────────────────────────────── */
QGroupBox {{
    background-color: {BG_CARD};
    border: 1px solid {BORDER};
    border-radius: 8px;
    margin-top: 16px;
    padding: 8px 6px 6px 6px;
    font-size: 11px;
    font-weight: bold;
    color: {TEXT_SEC};
    letter-spacing: 1px;
    text-transform: uppercase;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 2px 10px;
    color: {ACCENT};
}}

/* ── Labels ──────────────────────────────────────────────────────── */
QLabel {{
    background: transparent;
    color: {TEXT_SEC};
    font-size: 11px;
}}
QLabel#value_label {{
    color: {ACCENT};
    font-size: 12px;
    font-weight: bold;
}}
QLabel#section_title {{
    color: {TEXT_SEC};
    font-size: 10px;
    letter-spacing: 2px;
    text-transform: uppercase;
}}
QLabel#hud_label {{
    color: {SUCCESS};
    font-size: 11px;
    font-family: {FONT_FAMILY};
}}
QLabel#stat_value {{
    color: {TEXT_PRI};
    font-size: 13px;
    font-weight: bold;
}}
QLabel#stat_key {{
    color: {TEXT_SEC};
    font-size: 10px;
}}

/* ── Sliders ─────────────────────────────────────────────────────── */
QSlider::groove:horizontal {{
    height: 4px;
    background: {SLIDER_TRK};
    border-radius: 2px;
}}
QSlider::handle:horizontal {{
    background: {ACCENT};
    border: 2px solid {BG_DEEP};
    width: 14px;
    height: 14px;
    margin: -5px 0;
    border-radius: 7px;
}}
QSlider::handle:horizontal:hover {{
    background: white;
}}
QSlider::sub-page:horizontal {{
    background: {ACCENT2};
    border-radius: 2px;
}}

/* ── Buttons ─────────────────────────────────────────────────────── */
QPushButton {{
    background-color: {BG_CARD};
    color: {TEXT_PRI};
    border: 1px solid {BORDER};
    border-radius: 6px;
    padding: 8px 14px;
    font-size: 12px;
    font-weight: bold;
}}
QPushButton:hover {{
    background-color: {ACCENT2};
    border-color: {ACCENT};
    color: white;
}}
QPushButton:pressed {{
    background-color: {ACCENT};
    color: {BG_DEEP};
}}
QPushButton:disabled {{
    color: {TEXT_SEC};
    border-color: {BORDER};
    background-color: {BG_PANEL};
}}
QPushButton#btn_primary {{
    background-color: {ACCENT};
    color: {BG_DEEP};
    border: none;
    font-size: 13px;
}}
QPushButton#btn_primary:hover {{
    background-color: white;
    color: {BG_DEEP};
}}
QPushButton#btn_danger {{
    background-color: {DANGER};
    color: white;
    border: none;
}}
QPushButton#btn_success {{
    background-color: #1a3a1a;
    color: {SUCCESS};
    border: 1px solid {SUCCESS};
}}
QPushButton#btn_success:hover {{
    background-color: {SUCCESS};
    color: {BG_DEEP};
}}

/* ── Radio Buttons ───────────────────────────────────────────────── */
QRadioButton {{
    color: {TEXT_SEC};
    font-size: 12px;
    spacing: 8px;
}}
QRadioButton::indicator {{
    width: 14px;
    height: 14px;
    border-radius: 7px;
    border: 2px solid {BORDER};
    background: {BG_CARD};
}}
QRadioButton::indicator:checked {{
    background: {ACCENT};
    border-color: {ACCENT};
}}
QRadioButton:checked {{
    color: {ACCENT};
    font-weight: bold;
}}

/* ── ComboBox ────────────────────────────────────────────────────── */
QComboBox {{
    background-color: {BG_CARD};
    border: 1px solid {BORDER};
    border-radius: 5px;
    padding: 5px 10px;
    color: {TEXT_PRI};
    min-width: 100px;
}}
QComboBox:hover {{
    border-color: {ACCENT};
}}
QComboBox::drop-down {{
    border: none;
    width: 20px;
}}
QComboBox QAbstractItemView {{
    background-color: {BG_CARD};
    border: 1px solid {BORDER};
    color: {TEXT_PRI};
    selection-background-color: {ACCENT2};
}}

/* ── Tooltip ─────────────────────────────────────────────────────── */
QToolTip {{
    background-color: {BG_CARD};
    color: {TEXT_PRI};
    border: 1px solid {ACCENT};
    border-radius: 4px;
    padding: 5px 8px;
    font-size: 11px;
}}

/* ── Status Bar ──────────────────────────────────────────────────── */
QStatusBar {{
    background-color: {BG_PANEL};
    color: {TEXT_SEC};
    font-size: 11px;
    border-top: 1px solid {BORDER};
}}

/* ── Separator ───────────────────────────────────────────────────── */
QFrame[frameShape="4"], QFrame[frameShape="5"] {{
    color: {BORDER};
}}

/* ── Progress Bar ────────────────────────────────────────────────── */
QProgressBar {{
    background-color: {SLIDER_TRK};
    border-radius: 4px;
    border: none;
    text-align: center;
    color: {TEXT_PRI};
    font-size: 10px;
    height: 8px;
}}
QProgressBar::chunk {{
    background-color: {ACCENT};
    border-radius: 4px;
}}
"""
