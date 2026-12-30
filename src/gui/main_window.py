from PyQt6.QtWidgets import QMainWindow, QWidget, QVBoxLayout, QLabel, QPushButton
from PyQt6.QtCore import QTimer
from logger import DataLogger
import pyqtgraph as pg

from gui.pendulum_view import PendulumWidget

class MainWindow(QMainWindow):
    def __init__(self, processor):
        super().__init__()

        self.processor = processor
        self.logger = DataLogger("metingen.csv")
        self.logging_actief = False
        self.setWindowTitle("Real-time Pendulum Dashboard")
        self.setMinimumSize(900, 600)

        self.widget = QWidget()
        self.setCentralWidget(self.widget)

        self.layout = QVBoxLayout(self.widget)

        self.pendulum = PendulumWidget()
        self.layout.addWidget(self.pendulum)

        self.grafiek = pg.PlotWidget()
        self.grafiek.setTitle("Hoek versus tijd")
        self.grafiek.setLabel("left", "Hoek", units="°")
        self.grafiek.setLabel("bottom", "Tijd", units="ms")
        self.lijn = self.grafiek.plot(pen="r")

        self.layout.addWidget(self.grafiek)
        self.histogram = pg.PlotWidget()
        self.histogram.setTitle("Hoekverdeling")
        self.histogram.setLabel("left", "Aantal metingen")
        self.histogram.setLabel("bottom", "Hoek", units="°")

        self.layout.addWidget(self.histogram)

        self.hoek_label = QLabel("Huidige hoek: 0°")
        self.layout.addWidget(self.hoek_label)
        self.statistiek_label = QLabel("Min: 0° | Max: 0° | RMS: 0°")
        self.layout.addWidget(self.statistiek_label)

        self.start_knop = QPushButton("Start kalibratie")
        self.start_knop.clicked.connect(self.processor.start_kalibratie)
        self.layout.addWidget(self.start_knop)

        self.stop_knop = QPushButton("Stop kalibratie")
        self.stop_knop.clicked.connect(self.processor.stop_kalibratie)
        self.layout.addWidget(self.stop_knop)

        self.nul_knop = QPushButton("Stel nulpositie in")
        self.nul_knop.clicked.connect(self.processor.stel_nul_in)
        self.layout.addWidget(self.nul_knop)

        self.logging_start_knop = QPushButton("Start logging")
        self.logging_start_knop.clicked.connect(self.start_logging)
        self.layout.addWidget(self.logging_start_knop)

        self.logging_stop_knop = QPushButton("Stop logging")
        self.logging_stop_knop.clicked.connect(self.stop_logging)
        self.layout.addWidget(self.logging_stop_knop)


        self.timer = QTimer()
        self.timer.timeout.connect(self.update_dashboard)
        self.timer.start(10)

    def update_dashboard(self):
        self.processor.verwerk_data()

        self.pendulum.update_hoek(self.processor.huidige_hoek)

        self.lijn.setData(
            list(self.processor.tijden),
            list(self.processor.hoeken)
            )
        minimum, maximum, rms = self.processor.bereken_statistieken()

        self.hoek_label.setText(f"Huidige hoek: {self.processor.huidige_hoek:.2f}°")
        self.statistiek_label.setText(
            f"Min: {minimum:.2f}° | Max: {maximum:.2f}° | RMS: {rms:.2f}°"
        )

        histogram, grenzen = self.processor.bereken_histogram()
        middens = (grenzen[:-1] + grenzen[1:]) / 2

        self.histogram.clear()
        self.histogram.plot(middens, histogram, pen="r", symbol="o")
        if self.logging_actief and self.processor.nieuwe_meting and self.processor.status == "MEASURING":
            self.logger.voeg_toe(
                self.processor.tijden[-1],
                self.processor.huidige_adc,
                self.processor.huidige_hoek,
                self.processor.status)
        self.processor.nieuwe_meting = False

    def start_logging(self):
        self.logging_actief = True
        self.logger.gegevens = []

    def stop_logging(self):
        self.logging_actief = False
        self.logger.opslaan()
    