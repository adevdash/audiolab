from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QAction, QColor, QPalette
from PySide6 import QtGui
from PySide6.QtWidgets import QApplication, QWidget, QMainWindow, \
    QPushButton, QLabel, QLineEdit, QVBoxLayout, QMenu, QHBoxLayout, QComboBox
import sys

sys.path.append('../src')
from view.Keyboard import Keyboard, WhiteKey, BlackKey, Key

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.keyboard = Keyboard()
        self.setCentralWidget(self.keyboard)

app = QApplication(sys.argv)
window = MainWindow()
window.show()
app.exec()