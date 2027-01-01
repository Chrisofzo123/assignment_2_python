
from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton
)

from PyQt6.QtCore import QTimer

import pyqtgraph as pg

from logger import DataLogger
from gui.pendulum_view import PendulumWidget


class MainWindow(QMainWindow):

    def __init__(self, processor):
        super().__init__()

        self.processor = processor
        self.logger = DataLogger("metingen.csv")

        self.logging_actief = False

        self.setWindowTitle("Real-time Pendulum Dashboard")
        self.setMinimumSize(950, 850)

        self.widget = QWidget()
        self.setCentralWidget(self.widget)

        self.layout = QVBoxLayout(self.widget)

        # Digitale slinger
        self.pendulum = PendulumWidget()
        self.layout.addWidget(self.pendulum)

        # Hoek versus tijd
        self.grafiek = pg.PlotWidget()

        self.grafiek.setTitle("Hoek versus tijd")
        self.grafiek.setLabel("left", "Hoek", units="°")
        self.grafiek.setLabel("bottom", "Tijd", units="s")

        self.grafiek.setMouseEnabled(x=False, y=False)
        self.grafiek.showGrid(x=True, y=True, alpha=0.3)

        self.grafiek.getViewBox().setRange(
            xRange=(0, 15),
            yRange=(-20, 20),
            padding=0,
            disableAutoRange=True
        )

        self.lijn = self.grafiek.plot(
            pen=pg.mkPen("r", width=1)
        )

        self.layout.addWidget(self.grafiek)

        # Histogram
        self.histogram = pg.PlotWidget()

        self.histogram.setTitle("Hoekverdeling")
        self.histogram.setLabel("left", "Aantal metingen")
        self.histogram.setLabel("bottom", "Hoek", units="°")

        self.histogram.setMouseEnabled(x=False, y=False)
        self.histogram.showGrid(x=True, y=True, alpha=0.3)

        self.histogram.getViewBox().setRange(
            xRange=(-30, 30),
            yRange=(0, 500),
            padding=0,
            disableAutoRange=True
        )

        self.histogram_lijn = self.histogram.plot(
            pen=pg.mkPen("r", width=1),
            symbol="o"
        )

        self.layout.addWidget(self.histogram)

        # Meetwaarden
        self.hoek_label = QLabel("Huidige hoek: 0°")
        self.layout.addWidget(self.hoek_label)

        self.statistiek_label = QLabel(
            "Min: 0° | Max: 0° | RMS: 0°"
        )
        self.layout.addWidget(self.statistiek_label)

        self.status_label = QLabel("Modus: IDLE")
        self.layout.addWidget(self.status_label)

        # Kalibratieknoppen
        self.kalibratie_knop = QPushButton("Start kalibratie")
        self.kalibratie_knop.clicked.connect(
            self.processor.start_kalibratie
        )
        self.layout.addWidget(self.kalibratie_knop)

        self.nul_knop = QPushButton("Stel nulpositie in")
        self.nul_knop.clicked.connect(
            self.processor.stel_nul_in
        )
        self.layout.addWidget(self.nul_knop)

        self.stop_kalibratie_knop = QPushButton(
            "Stop kalibratie"
        )
        self.stop_kalibratie_knop.clicked.connect(
            self.processor.stop_kalibratie
        )
        self.layout.addWidget(self.stop_kalibratie_knop)

        self.save_kalibratie_knop = QPushButton(
            "Save kalibratie"
        )
        self.save_kalibratie_knop.clicked.connect(
            self.save_kalibratie
        )
        self.layout.addWidget(self.save_kalibratie_knop)

        # Loggingknoppen
        self.logging_start_knop = QPushButton("Start logging")
        self.logging_start_knop.clicked.connect(
            self.start_logging
        )
        self.layout.addWidget(self.logging_start_knop)

        self.logging_stop_knop = QPushButton("Stop logging")
        self.logging_stop_knop.clicked.connect(
            self.stop_logging
        )
        self.layout.addWidget(self.logging_stop_knop)

        # Timer
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_dashboard)
        self.timer.start(10)

        self.update_knoppen()

    def update_dashboard(self):

        self.processor.verwerk_data()

        # Slinger bijwerken
        self.pendulum.update_hoek(
            self.processor.huidige_hoek
        )

        # Grafiekgegevens
        tijden = list(self.processor.tijden)
        hoeken = list(self.processor.hoeken)

        if tijden:
            eerste_tijd = tijden[0]

            tijden = [
                (tijd - eerste_tijd) / 1000
                for tijd in tijden
            ]

        self.lijn.setData(tijden, hoeken)

        # Vaste grafiekschaal
        self.grafiek.getViewBox().setRange(
            xRange=(0, 15),
            yRange=(-20, 20),
            padding=0,
            disableAutoRange=True
        )

        # Statistieken
        minimum, maximum, rms = (
            self.processor.bereken_statistieken()
        )

        self.hoek_label.setText(
            f"Huidige hoek: "
            f"{self.processor.huidige_hoek:.2f}°"
        )

        self.statistiek_label.setText(
            f"Min: {minimum:.2f}° | "
            f"Max: {maximum:.2f}° | "
            f"RMS: {rms:.2f}°"
        )

        # Kalibratiestatus
        if self.processor.mode == "CALIBRATING":

            aantal = len(
                self.processor.kalibratie_metingen
            )

            totaal = (
                self.processor.aantal_kalibratie_metingen
            )

            if self.processor.kalibratie_klaar:

                self.status_label.setText(
                    f"Kalibratie klaar. Offset: "
                    f"{self.processor.kalibratie_offset:.2f}°"
                )

            else:

                self.status_label.setText(
                    f"Kalibreren: {aantal}/{totaal} rustmetingen"
                )

        else:

            self.status_label.setText(
                f"Modus: {self.processor.mode} | "
                f"Sensorstatus: {self.processor.sensor_status}"
            )

        # Histogram
        histogram, grenzen = (
            self.processor.bereken_histogram()
        )

        middens = (grenzen[:-1] + grenzen[1:]) / 2

        self.histogram_lijn.setData(
            middens,
            histogram
        )

        # Histogram vaste schaal
        self.histogram.getViewBox().setRange(
            xRange=(-30, 30),
            yRange=(0, 1000),
            padding=0,
            disableAutoRange=True
        )

        # Logging
        if self.logging_actief:

            for meting in self.processor.verwerkte_metingen:

                self.logger.voeg_toe(
                    meting[0],
                    meting[1],
                    meting[2],
                    meting[3]
                )

        self.update_knoppen()

    def update_knoppen(self):

        kalibreren = (
            self.processor.mode == "CALIBRATING"
        )

        self.kalibratie_knop.setEnabled(
            not kalibreren
        )

        self.stop_kalibratie_knop.setEnabled(
            kalibreren
        )

        self.nul_knop.setEnabled(
            kalibreren
            and self.processor.kalibratie_klaar
            and not self.processor.offset_ingesteld
        )

        self.save_kalibratie_knop.setEnabled(
            self.processor.offset_ingesteld
        )

        self.logging_start_knop.setEnabled(
            not kalibreren and not self.logging_actief
        )

        self.logging_stop_knop.setEnabled(
            not kalibreren and self.logging_actief
        )

    def save_kalibratie(self):

        opgeslagen = self.processor.save_kalibratie()

        if opgeslagen:

            self.status_label.setText(
                f"Kalibratie opgeslagen: "
                f"offset {self.processor.offset:.2f}°"
            )

    def start_logging(self):

        self.logging_actief = True
        self.logger.gegevens = []

        self.update_knoppen()

    def stop_logging(self):

        self.logging_actief = False
        self.logger.opslaan()

        self.update_knoppen()
