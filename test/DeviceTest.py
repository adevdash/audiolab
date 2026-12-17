from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QAction, QColor, QPalette
from PySide6 import QtGui
from PySide6.QtWidgets import QApplication, QWidget, QMainWindow, \
    QPushButton, QLabel, QLineEdit, QVBoxLayout, QMenu, QHBoxLayout, QComboBox
import sys, os

from pathlib import Path
sys.path.append(str(Path('./src').resolve()))

from Application import Application
from view.Buttons import Device, VDevicePanel
from audio.source import AudioSource

class MainWindow(Application):
    def __init__(self):
        super().__init__()

        # self.source = AudioSource("SIN")
        # self.device = Device(self.source, self)

        # self.allDevices.append(self.device)
        # self.updateDeviceLists()

        self.devicePanel = VDevicePanel(self)
        self.setCentralWidget(self.devicePanel)
        self.setFixedSize(QSize(1000, 750))

app = QApplication(sys.argv)
window = MainWindow()
window.show()
app.exec()