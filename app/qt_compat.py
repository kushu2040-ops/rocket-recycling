"""
Qt compatibility layer supporting qtpy / PyQt5 / PyQt6 seamlessly.
"""
import os
import sys

# Ensure pyqtgraph and qtpy select PyQt5 to avoid PyQt6 DLL conflicts on Windows/Anaconda
if "PYQTGRAPH_QT_LIB" not in os.environ:
    os.environ["PYQTGRAPH_QT_LIB"] = "PyQt5"
if "QT_API" not in os.environ:
    os.environ["QT_API"] = "pyqt5"

try:
    import qtpy
    from qtpy import QtCore, QtGui, QtWidgets
    from qtpy.QtCore import (
        Qt, QThread, Signal, QTimer, QSize, QPointF, QMutex, QMutexLocker
    )
    from qtpy.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
        QLabel, QSlider, QPushButton, QGroupBox, QRadioButton, QButtonGroup,
        QScrollArea, QFrame, QComboBox, QSizePolicy, QFileDialog, QStatusBar,
        QMessageBox, QSplitter, QSplashScreen, QShortcut
    )
    from qtpy.QtGui import (
        QPixmap, QColor, QPainter, QFont, QIcon, QImage, QPen, QRadialGradient,
        QKeySequence
    )
    pyqtSignal = Signal
except Exception as e:
    from PyQt6 import QtCore, QtGui, QtWidgets
    from PyQt6.QtCore import (
        Qt, QThread, pyqtSignal, QTimer, QSize, QPointF, QMutex, QMutexLocker
    )
    from PyQt6.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
        QLabel, QSlider, QPushButton, QGroupBox, QRadioButton, QButtonGroup,
        QScrollArea, QFrame, QComboBox, QSizePolicy, QFileDialog, QStatusBar,
        QMessageBox, QSplitter, QSplashScreen
    )
    from PyQt6.QtGui import (
        QPixmap, QColor, QPainter, QFont, QIcon, QImage, QPen, QRadialGradient,
        QKeySequence, QShortcut
    )
    Signal = pyqtSignal
