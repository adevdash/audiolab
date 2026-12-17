from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import QWidget
import audio.tuning
from audio.source import AudioSource
import globals

defaultKeyMapping = []
cIdx = audio.tuning.scale.index('C')
for i in range(5):
    for kIdx in range(12):
        k = audio.tuning.scale[(cIdx + kIdx) % 12]
        if 'A' in k or 'B' in k: # Since we start at C, the A-B will be the following octave
            note = k + str(i + 2)
        else:
            note = k + str(i + 1)
        defaultKeyMapping.append({
            'color': 'B' if '#' in k else 'W',
            'note': note
        })

pressed_color = "blue"

class Keyboard(QWidget):
    def __init__(self, app, keyMapping = defaultKeyMapping):
        super().__init__()
        self.keys = []
        self.whiteKeys = []
        self.blackKeys = []
        self.app = app
        for k in keyMapping:
            key = WhiteKey(k, self) if k["color"] == 'W' else BlackKey(k, self)
            self.keys.append(key)
            if k["color"] == 'W':
                self.whiteKeys.append(key)
            else:
                key.whiteIndex = len(self.whiteKeys)
                self.blackKeys.append(key)

        self.setMinimumSize(QSize(280, 100))

    def sizeHint(self):
        return QSize(max(280, len(self.whiteKeys) * 24), 180)

    def resizeEvent(self, event):
        whiteCount = len(self.whiteKeys)
        if whiteCount:
            width = self.width()
            height = self.height()
            blackHeight = round(height * 0.62)
            for index, key in enumerate(self.whiteKeys):
                left = round(index * width / whiteCount)
                right = round((index + 1) * width / whiteCount)
                key.setGeometry(left, 0, right - left, height)

            for key in self.blackKeys:
                boundary = round(key.whiteIndex * width / whiteCount)
                blackWidth = max(1, round(width / whiteCount * 0.62))
                key.setGeometry(boundary - blackWidth // 2, 0, blackWidth, blackHeight)
                key.raise_()

        super().resizeEvent(event)

class Key(QWidget):
    def __init__(self, params, parent=None):
        super().__init__(parent)
        self.params = params
        self.setMouseTracking(True)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.pressed = False

    def mousePressEvent(self, e):
        print(self.params['note'])
        self.pressed = True
        self.setStyleSheet(
            f"background-color: {pressed_color}"
        )
        globals.keyboard_note.append(self.params["note"])
        for d in self.parent().app.allDevices:
            if isinstance(d.device, AudioSource) and d.device.freq_source == 'keyboard':
                d.device.f = audio.tuning.equalTemperament(self.params["note"])
                d.device.isRunning = True

    def mouseReleaseEvent(self, e):
        print("off")
        self.pressed = False
        self.setStyleSheet(
            f"background-color: {self.color}"
        )
        globals.keyboard_note.remove(self.params["note"])
        for d in self.parent().app.allDevices:
            if isinstance(d.device, AudioSource) and d.device.freq_source == 'keyboard':
                d.device.isRunning = False

    def mouseMoveEvent(self, e):
        pass

class WhiteKey(Key):
    def __init__(self, params, parent=None):
        super().__init__(params, parent)
        self.color = "white"
        self.setStyleSheet(
            f"background-color: {self.color}; border: 1px solid #c8cbd0; border-top: 0;"
        )

class BlackKey(Key):
    def __init__(self, params, parent=None):
        super().__init__(params, parent)
        self.color = "#17191c" # near-black
        self.setStyleSheet(
            f"background-color: {self.color}; border: 1px solid #050607;"
            "border-bottom-left-radius: 3px; border-bottom-right-radius: 3px;"
        )