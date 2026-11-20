from PyQt6.QtWidgets import QWidget, QHBoxLayout
from PyQt6.QtGui import QPalette, QColor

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