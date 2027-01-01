
import math

from PyQt6.QtWidgets import QWidget
from PyQt6.QtGui import QPainter, QPen
from PyQt6.QtCore import Qt


class PendulumWidget(QWidget):

    def __init__(self):
        super().__init__()

        self.hoek = 0.0
        self.setMinimumSize(200, 200)

    def update_hoek(self, hoek):
        self.hoek = hoek
        self.update()

    def paintEvent(self, event):

        tekenaar = QPainter(self)

        tekenaar.setRenderHint(
            QPainter.RenderHint.Antialiasing
        )

        midden_x = self.width() // 2
        midden_y = 30
        lengte = 150

        hoek_radialen = math.radians(self.hoek)

        eind_x = midden_x + lengte * math.sin(hoek_radialen)
        eind_y = midden_y + lengte * math.cos(hoek_radialen)

        tekenaar.setPen(
            QPen(Qt.GlobalColor.red, 3)
        )

        tekenaar.drawLine(
            midden_x,
            midden_y,
            int(eind_x),
            int(eind_y)
        )

        tekenaar.drawEllipse(
            int(eind_x) - 10,
            int(eind_y) - 10,
            20,
            20
        )

        tekenaar.end()
