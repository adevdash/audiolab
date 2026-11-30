from PySide6.QtCore import QSize
from PySide6.QtWidgets import QWidget, QHBoxLayout
from PySide6.QtGui import QPalette, QColor
import audio.tuning

defaultKeyMapping = []
cIdx = audio.tuning.scale.index('C')
for i in range(5):
    for kIdx in range(12):
        k = audio.tuning.scale[(cIdx + kIdx) % 12]
        defaultKeyMapping.append({
            'color': 'B' if '#' in k else 'W',
            'note': k + str(i + 1)
        })

class Keyboard(QWidget):
    def __init__(self, keyMapping = defaultKeyMapping):
        super().__init__()
        self.layout = QHBoxLayout()
        self.keys = []
        for k in keyMapping:
            key = WhiteKey(k) if k["color"] == 'W' else BlackKey(k)
            self.keys.append(key)
            self.layout.addWidget(key)

        self.setLayout(self.layout)

class Key(QWidget):
    def __init__(self, params):
        super().__init__()
        self.params = params
        self.setMouseTracking(True)
        self.setAutoFillBackground(True)

    def mousePressEvent(self, e):
        print(self.params['note'])

    def mouseReleaseEvent(self, e):
        print("off")

    def mouseMoveEvent(self, e):
        pass

class WhiteKey(Key):
    def __init__(self, params):
        super().__init__(params)
        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor("white"))
        self.setPalette(palette)
        self.setFixedSize(QSize(10, 80))

class BlackKey(Key):
    def __init__(self, params):
        super().__init__(params)
        palette = self.palette()
        palette.setColor(QPalette.ColorRole.Window, QColor("black"))
        self.setPalette(palette)
        self.setFixedSize(QSize(10, 40))