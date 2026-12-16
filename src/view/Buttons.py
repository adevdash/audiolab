from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QPushButton, QWidget, QHBoxLayout,
    QVBoxLayout, QLabel, QStackedLayout,
    QComboBox, QTextEdit, QSizePolicy)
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
class Device(QWidget):
    def __init__(self, device, app):
        super().__init__()

        self.app = app
        self.device = device

        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        row1 = QHBoxLayout()
        self.layout.addLayout(row1)
        row1.addWidget(QLabel(device.name))
        closeButton = QPushButton("X")
        closeButton.clicked.connect(self.removeDevice)
        row1.addWidget(closeButton)

        row2 = QHBoxLayout()
        self.layout.addLayout(row2)
        row2.addWidget(PowerButton(device))
        self.deviceList = QComboBox()
        row2.addWidget(self.deviceList)

        self.freqSourceSelect = FreqSourceSelect(self.app)
        self.freqSourceSelect = FreqSourceSelect(self.app)
        self.layout.addWidget(self.freqSourceSelect)
        
        self.setMinimumSize(QSize(200, 100))

    def updateDeviceList(self):
        self.deviceList.clear()
        self.deviceList.addItems([None] + [d.name for d in self.app.allDevices if d and d != self])

    def removeDevice(self):
        self.setParent(None)
        self.app.removeDevice(self)

    def changeFreqSource(self, idx):
        sourceType = globals.FREQUENCY_SOURCE_TYPES[idx]
        self.device.freq_source = sourceType.casefold()
        if sourceType == "Keyboard":
            pass

    @property
    def name(self):
        return self.device.name
class VDevicePanel(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        self.allDevices = app.allDevices
        self.devices = []

        self.layout = QVBoxLayout()

        self.addDeviceButton = QPushButton("+")
        self.addDeviceButton.clicked.connect(self.addDevice)

        self.layout.addWidget(self.addDeviceButton)
        self.setLayout(self.layout)

    def addDevice(self):
        newDevice = self.app.createDevice()
        self.layout.addWidget(newDevice)
        self.devices.append(newDevice)

class FreqSourceSelect(QWidget):


    def __init__(self, app):
        super().__init__()

        self.app = app
        self.freq = None
        self.sourceDevice = None
        self.app = app

        self.setSizePolicy(
            QSizePolicy.Policy.MinimumExpanding,
            QSizePolicy.Policy.MinimumExpanding,
        )
        self.layout = QHBoxLayout()
        self.setLayout(self.layout)

        self.freqSourceList = QComboBox()
        self.freqSourceList.addItems(["Keyboard", "Constant frequency"] + self.app.getDeviceNames())
        self.freqSourceList.currentIndexChanged.connect(self.changeFreqSource)
        self.layout.addWidget(self.freqSourceList)

        self.contentLayout = QStackedLayout()
        self.layout.addLayout(self.contentLayout)

        # Keyboard cent adjustment
        # TODO
        self.contentLayout.addWidget(QLabel("Keyboard layer"))

        # Device select
        # TODO
        self.deviceSelect = QComboBox()
        self.contentLayout.addWidget(self.deviceSelect)
        self.deviceSelect.addItems(self.app.allDevices)

        # Constant frequency textbox
        self.constantLayerLayout = QHBoxLayout()
        self.constantLayerLayout.addWidget(QLabel("Frequency (Hz): "))
        self.frequencyTextBox = QTextEdit()
        self.constantLayerLayout.addWidget(self.frequencyTextBox)
        self.constantLayer = QWidget()
        self.constantLayer.setLayout(self.constantLayerLayout)
        self.contentLayout.addWidget(self.constantLayer)
        

    def changeFreqSource(self, idx):
        self.contentLayout.setCurrentIndex(idx)
        if idx == 0:
            freq_source = 'keyboard'
        elif idx == 1:
            freq_source = 'constant'
        else:
            print("not implemented")
        self.parent().device.freq_source = freq_source

    def sizeHint(self):
        return QSize(200, 100)