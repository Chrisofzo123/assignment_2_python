from PyQt6.QtWidgets import QWidget
from PyQt6.QtGui import QPainter, QPen
from PyQt6.QtCore import Qt
import math

class PendulumWidget(QWidget):
    def __init__(self):
        super().__init__()
        self.hoek = 0
        self.setMinimumSize(200, 200)