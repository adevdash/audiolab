from PySide6.QtCore import QSize, Qt, QPoint
from PySide6.QtWidgets import (
    QFocusFrame, QFrame, QPushButton, QWidget, QHBoxLayout,
    QVBoxLayout, QLabel, QStackedLayout,
    QComboBox, QTextEdit, QSizePolicy, QPlainTextEdit)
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
class Device(QFrame):
    def __init__(self, device, parent, app):
        super().__init__(parent)

        self.app = app
        self.device = device

        self.myLayout = QVBoxLayout()
        self.setLayout(self.myLayout)

        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet(
            "background-color: black"
        )        

        row1 = QHBoxLayout()
        self.myLayout.addLayout(row1)
        self.grabBar = GrabBar(self)
        row1.addWidget(self.grabBar)
        closeButton = QPushButton("X")
        closeButton.clicked.connect(self.removeDevice)
        row1.addWidget(closeButton)

        self.mouseClickLocation = QPoint(0,0)

        self.powerButton = PowerButton(self.device)
        self.myLayout.addWidget(self.powerButton)

        self.freqSourceSelect = FreqSourceSelect(self.app)
        self.myLayout.addWidget(self.freqSourceSelect)

        self.setMouseTracking(True)
        
        self.setFixedSize(QSize(200, 100))

        self.relativeOffset = QPoint(
            self.parent().width()//2 - self.width()//2,
            self.parent().height()//2 - self.height()//2)

    def updateDeviceList(self):
        self.freqSourceSelect.updateDeviceList()

    def removeDevice(self):
        self.parent().removeDevice(self)
        self.setParent(None)

    def changeFreqSource(self, idx):
        sourceType = globals.FREQUENCY_SOURCE_TYPES[idx]
        self.device.freq_source = sourceType.casefold()
        if sourceType == "Keyboard":
            pass

    def mouseMoveEvent(self, event):
        if self.grabBar.grabMode:
            print(self.parent().mouseLocation)
            self.relativeOffset = self.parent().mouseLocation - self.mouseClickLocation
            self.move(self.relativeOffset)
            # self.parent().drawCanvas()
            # self.relativeOffset = posDelta
        return super().mouseMoveEvent(event)

    def mousePressEvent(self, event):
        self.mouseClickLocation = event.pos()
        return super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        return super().mouseReleaseEvent(event)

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

        self.setSizePolicy(
            QSizePolicy.Policy.MinimumExpanding,
            QSizePolicy.Policy.MinimumExpanding,
        )
        self.layout = QHBoxLayout()
        self.setLayout(self.layout)

        self.freqSourceList = QComboBox()
        self.freqSourceList.addItems(globals.FREQUENCY_SOURCE_TYPES)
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
        self.deviceSelect.currentIndexChanged.connect(self.changeSourceDevice)

        # Constant frequency textbox
        self.constantLayerLayout = QHBoxLayout()
        self.constantLayerLayout.addWidget(QLabel("Frequency (Hz): "))
        self.frequencyTextBox = QPlainTextEdit()
        self.constantLayerLayout.addWidget(self.frequencyTextBox)
        self.constantLayer = QWidget()
        self.constantLayer.setLayout(self.constantLayerLayout)
        self.contentLayout.addWidget(self.constantLayer)
        self.frequencyTextBox.textChanged.connect(self.constFreqChanged)
        #self.frequencyTextBox.setFixedHeight(int(4.0/3.0 * 12 * 1.5))
        

    def changeFreqSource(self, idx):
        self.contentLayout.setCurrentIndex(idx)
        self.parent().device.freq_source = globals.FREQUENCY_SOURCE_TYPES[idx].lower()

    def constFreqChanged(self):
        try:
            self.parent().device.f = float(self.frequencyTextBox.toPlainText())
        except:
            pass

    def changeSourceDevice(self, idx):
        pass

    def updateDeviceList(self):
        self.deviceSelect.clear()
        self.deviceSelect.addItems([None] + [d.name for d in self.app.allDevices if d and d != self.parent()])
        pass

    def sizeHint(self):
        return QSize(200, 100)

class GrabBar(QWidget):
    def __init__(self, parent):
        super().__init__(parent)

        layout = QVBoxLayout()
        self.setLayout(layout)
        self.displayText = QLabel("#")
        layout.addWidget(self.displayText)

        self.grabMode = False

        # self.setMouseTracking(True)

    def mousePressEvent(self, event):
        self.grabMode = True
        return super().mousePressEvent(event)

    def mouseReleaseEvent(self, event):
        self.grabMode = False
        return super().mouseReleaseEvent(event)