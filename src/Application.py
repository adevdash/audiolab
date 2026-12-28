from PySide6.QtCore import QPoint, QSize, Qt
from PySide6.QtGui import QAction, QColor, QPalette
from PySide6 import QtGui
from PySide6.QtWidgets import QApplication, QWidget, QMainWindow, \
    QPushButton, QLabel, QLineEdit, QVBoxLayout, QMenu, QHBoxLayout, QComboBox, QSizePolicy
import sys
import random
import numpy as np

from matplotlib.backends.backend_qtagg import FigureCanvas
from matplotlib.backends.backend_qtagg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.backends.qt_compat import QtWidgets
from matplotlib.figure import Figure

import sounddevice as sd

import globals
from view.Buttons import PlayPause, PowerButton, Device, VDevicePanel
from view.Keyboard import Keyboard
from audio.source import AudioSource
from audio.components import Mixer, Speaker, SpeakerWidget
from view.visualizers import WaveformVisualizer

class Color(QWidget):
    def __init__(self, color):
        super().__init__()
        self.setAutoFillBackground(True)

        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor(color))
        self.setPalette(palette)

class Application(QMainWindow):
    def __init__(self):
        super().__init__()
        self.allDevices = []
        self.deviceCounter = 1

    def createDevice(self):
        newDevice = Device(AudioSource("SIN", name = f"Audio Source {self.deviceCounter}"), self)
        self.allDevices.append(newDevice)
        self.deviceCounter += 1
        self.updateDeviceLists()
        return newDevice

    def removeDevice(self, device):
        del self.deviceOffsets[device.name]
        del self.allDevices[device.name]
        self.updateDeviceLists()

    def updateDeviceLists(self):
        for d in self.allDevices:
            if d:
                d.updateDeviceList()

    def getDeviceNames(self):
        return [x.name for x in self.allDevices]


class DeviceWrapper(object):
    def __init__(self, x):
        self.name = x.name
        self.device = x

    def updateDeviceList(self):
        pass

# Subclass QMainWindow to customize your application's main window
class MainWindow(Application):
    def __init__(self):
        super().__init__()

        self.setMouseTracking(True)
        self.setWindowTitle("My App")
        self.label = QLabel("Click on this window")
        self.label.setMouseTracking(True)


        self.mainLayout = QHBoxLayout()
        self.setLayout(self.mainLayout)

        self.leftSidebar = DeviceSidebar(self)
        self.mainLayout.addWidget(self.leftSidebar)
        self.centerLayout = QVBoxLayout()
        self.mainLayout.addLayout(self.centerLayout)
        self.canvas = Canvas(self)
        self.keyboard = Keyboard(self)
        self.centerLayout.addWidget(self.canvas)
        self.centerLayout.addWidget(self.keyboard)
        self.rightSidebar = GlobalsSidebar(self)
        self.mainLayout.addWidget(self.rightSidebar)

        # self.audioSource1 = AudioSource("SIN", 440)
        # self.audioSource2 = AudioSource("SIN", 480)
        # audioSourceDevices = [DeviceWrapper(self.audioSource1), DeviceWrapper(self.audioSource2)]
        # self.allDevices += audioSourceDevices
        # self.mixer = Mixer([self.audioSource1, self.audioSource2])
        # self.allDevices.append(self.mixer)
        # self.speaker = Speaker(self.mixer.device, self)

        # # this is the Canvas Widget that displays the `figure`
        # # it takes the `figure` instance as a parameter to __init__
        # self.canvas = WaveformVisualizer()
        # # Just some button connected to `plot` method
        # self.button = QPushButton('Plot')
        # self.button.clicked.connect(self.canvas.plot)

        # # set the layout
        # # layout = QtGui.QVBoxLayout()
        # # layout.addWidget(self.toolbar)
        # # layout.addWidget(self.canvas)
        # # layout.addWidget(self.button)
        # # self.setLayout(layout)

        # layout2.addWidget(QLabel("440 Hz"))
        # layout2.addWidget(PowerButton(self.audioSource1))
        # layout2.addWidget(QLabel("480 Hz"))
        # layout2.addWidget(PowerButton(self.audioSource2))
        # layout2.addWidget(QLabel("Mixer"))
        # layout2.addWidget(PowerButton(self.mixer))
        # layout2.addWidget(QLabel("Speaker"))
        # layout2.addWidget(PowerButton(self.speaker))
        # layout2.addWidget(Color("purple"))

        # layout1.addLayout(layout2)

        # devicePanel = VDevicePanel(self)
        # layout1.addWidget(devicePanel)
        # devicePanel.addDevice()
        # self.mixer.device.addInput(self.allDevices[-1].device)

        # layout3.addWidget(PowerButton(self.audioSource1))
        # layout3.addWidget(self.button)
        # layout3.addWidget(self.canvas)
        # layout3.addWidget(Keyboard(self))

        # layout1.addLayout(layout3)

        container = QWidget()
        container.setLayout(self.mainLayout)
        self.setCentralWidget(container)
        self.setMinimumSize(QSize(800, 600))

    def contextMenuEvent(self, e):
        context = QMenu(self)
        context.addAction(QAction("test 1", self))
        context.addAction(QAction("test 2", self))
        context.addAction(QAction("test 3", self))
        context.exec(e.globalPos())

    def plot(self):
        ''' plot some random stuff '''
        data = [random.random() for i in range(10)]
        # create an axis
        ax = self.figure.add_subplot(111)
        # discards the old graph
        ax.clear()

        ax.plot(data, '*-')
        # refresh canvas
        self.canvas.draw()

class DeviceSidebar(QWidget):
    def __init__(self, app):
        super().__init__()

        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        self.app = app

        self.setSizePolicy(
            QSizePolicy.Policy.Fixed,
            QSizePolicy.Policy.Minimum
        )

        self.device = None

        # Device controls
        self.layout.addWidget(QLabel("Device controls placeholder"))

        # Time-domain visualizer
        self.layout.addWidget(QLabel("Time-domain visualizer placeholder"))

        # Real-time frequency-domain visualizer
        self.layout.addWidget(QLabel("Frequency-domain visualizer placeholder"))

        # Waterfall visualizer
        self.layout.addWidget(QLabel("Waterfall visualizer"))

    def setDevice(self, device):
        pass

    def sizeHint(self):
        return QSize(200, 400)

class GlobalsSidebar(QWidget):
    def __init__(self, app):
        super().__init__()

        self.sidebarLayout = QVBoxLayout()
        self.setLayout(self.sidebarLayout)

        self.app = app

        self.setSizePolicy(
            QSizePolicy.Policy.Fixed,
            QSizePolicy.Policy.Minimum
        )

        self.device = None

        # Device controls
        self.speaker = SpeakerWidget(self.app)
        self.sidebarLayout.addWidget(self.speaker)

        # Time-domain visualizer
        self.sidebarLayout.addWidget(QLabel("Global 2"))

        # Real-time frequency-domain visualizer
        self.sidebarLayout.addWidget(QLabel("Global 3"))

        # Waterfall visualizer
        self.sidebarLayout.addWidget(QLabel("Global 4"))

class Canvas(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        self.allDevices = {}
        self.deviceAdder = DeviceAdder(app, self)
        self.deviceOffset = [0, 0]
        self.deviceCounter = 0
        self.newDeviceCounter = 0
        self.mouseLocation = QPoint(0, 0)

    def resizeEvent(self, event):
        w, h = self.width(), self.height()
        for d in self.allDevices.values():
            d.setGeometry(
                d.relativeOffset.x(), d.relativeOffset.y(),
                d.width(), d.height()
            )
        self.deviceAdder.setGeometry(
            w - 10 - self.deviceAdder.width(), 10,
            self.deviceAdder.width(), self.deviceAdder.height())

    def createDevice(self):
        newDevice = Device(AudioSource("SIN", name = f"Audio Source {self.deviceCounter}"), self, self.app)
        newDevice.relativeOffset = QPoint(
            newDevice.relativeOffset.x() + 5*self.newDeviceCounter,
            newDevice.relativeOffset.y() + 5*self.newDeviceCounter
        )
        self.allDevices[newDevice.name] = newDevice
        self.deviceCounter += 1
        self.newDeviceCounter += 1
        self.app.updateDeviceLists()
        self.resizeEvent(None)
        newDevice.show()
        return newDevice

    def removeDevice(self, device):
        del self.deviceOffsets[device.name]
        del self.allDevices[device.name]
        self.app.updateDeviceLists()


    def mousePressEvent(self, event):
        self.mouseLocation = event.pos()
        return super().mousePressEvent(event)
    
    def mouseMoveEvent(self, event):
        self.mouseLocation = event.pos()
        # print(event.pos())
        return super().mouseMoveEvent(event)

    def moveDevice(self, deviceName, childPos):
        print(self.mouseLocation)
        print(childPos)
        self.newDeviceCounter = 0
        self.deviceOffsets[deviceName] = self.mouseLocation - childPos
        self.allDevices[deviceName].move(self.mouseLocation - childPos)


class DeviceAdder(QPushButton):
    def __init__(self, app, parent):
        super().__init__(parent)

        self.setFixedSize(QSize(40, 40))
        self.setText("+")

        self.clicked.connect(parent.createDevice)


if __name__ == '__main__':
    pass