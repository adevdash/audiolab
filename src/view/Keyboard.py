from PySide6.QtCore import QSize
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import QWidget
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
        self.keys = []
        self.whiteKeys = []
        self.blackKeys = []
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

    def mousePressEvent(self, e):
        print(self.params['note'])

    def mouseReleaseEvent(self, e):
        print("off")

    def mouseMoveEvent(self, e):
        pass

class WhiteKey(Key):
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), QColor("white"))
        painter.setPen(QPen(QColor("#c8cbd0"), 1))
        painter.drawLine(0, 0, 0, self.height() - 1)
        painter.drawLine(self.width() - 1, 0, self.width() - 1, self.height() - 1)
        painter.drawLine(0, self.height() - 1, self.width() - 1, self.height() - 1)

class BlackKey(Key):
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        painter.setPen(QPen(QColor("#050607"), 1))
        painter.setBrush(QColor("#17191c"))
        painter.drawRoundedRect(self.rect().adjusted(0, 0, -1, -1), 1, 1)