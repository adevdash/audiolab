from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QPushButton, QWidget, QHBoxLayout,
    QVBoxLayout, QLabel,
    QComboBox)
from PySide6.QtGui import QAction, QColor, QPalette

import sounddevice as sd
import globals
import time

from PySide6.QtCore import QRunnable, QThreadPool, QTimer, Slot
# ...

class AudioProcess(QRunnable):
    """Worker thread."""

    def __init__(self, parent, latency):
        super().__init__()
        self.parent = parent
        self.latency = latency

    @Slot()
    def run(self):
        """Your long-running job goes in this method."""
        print("Thread start")
        with sd.OutputStream(
                #device=args.device,
                channels=1,
                callback=self.parent.audioSource.genAudioCallback(),
                samplerate=globals.Fs):
            while self.parent.isChecked():
                time.sleep(self.latency)
        print("Thread complete")

class PowerButton(QPushButton):
    # Simple Button to start or stop a device
    def __init__(self, device):
        super().__init__()
        self.setText("OFF")
        self.setCheckable(True)
        self.setChecked(False)
        self.clicked.connect(self.onClick)
        self.device = device

    def onClick(self):
        if self.isChecked():
            self.device.start()
            self.setText("ON")
        else:
            self.device.stop()
            self.setText("OFF")

class PlayPause(QPushButton):
    def __init__(self, audioSource):
        super().__init__()
        self.setText("Play")
        self.setCheckable(True)
        self.clicked.connect(self.onClick)
        self.setMinimumSize(QSize(100, 50))
        self.audioSource = audioSource
        self.threadpool = QThreadPool()
        thread_count = self.threadpool.maxThreadCount()
        print(f"Multithreading with maximum {thread_count} threads")

    def onClick(self):
        if self.isChecked():
            self.setText("Pause")
            self.threadpool.start(AudioProcess(self, .1))
        else:
            self.setText("Play")

class Keyboard(QWidget):
    def __init__(self, keyMapping):
        self.layout = QHBoxLayout()
        self.keys = []
        for k in keyMapping:
            key = WhiteKey(k) if k["color"] == 'W' else BlackKey(k)
            self.keys.append(key)
            self.layout.addWidget(key)
        self.setLayout(self.layout)

class Key(QWidget):
    def __init__(self):
        super().__init__()
        self.setMouseTracking(True)

    def mousePressEvent(self, e):
        pass

    def mouseReleaseEvent(self, e):
        pass

    def mouseMoveEvent(self, e):
        pass

class WhiteKey(Key):
    def __init__(self):
        super().__init__()
        self.AutoFillBackground(True)
        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor("white"))

class BlackKey(Key):
    def __init__(self):
        super().__init__()
        self.AutoFillBackground(True)
        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor("black"))