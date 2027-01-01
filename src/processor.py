
import json
import queue
import numpy as np

from collections import deque


class DataProcessor:

    def __init__(self, wachtrij):

        self.wachtrij = wachtrij

        # Programma-status
        self.mode = "IDLE"
        self.sensor_status = 0
        self.vorige_sensor_status = 0
        self.histogram_hoeken = []

        # Hoekberekening
        self.offset = 0.0
        self.huidige_adc = 2048
        self.huidige_hoek = 0.0

        # Kalibratie
        self.kalibratie_metingen = []
        self.aantal_kalibratie_metingen = 100
        self.kalibratie_offset = None
        self.kalibratie_klaar = False
        self.offset_ingesteld = False

        # Meetbuffers
        self.tijden = deque(maxlen=1500)
        self.hoeken = deque(maxlen=1500)

        # Nieuwe meetpunten voor logging
        self.verwerkte_metingen = []

        self.laadt_kalibratie()

    def bereken_hoek(self, adc):
        ruwe_hoek = (adc / 4095) * 180 - 90
        return ruwe_hoek - self.offset

    def verwerk_data(self):

        self.verwerkte_metingen = []

        while True:

            try:
                tijd, adc, status = self.wachtrij.get_nowait()

            except queue.Empty:
                break

            self.huidige_adc = adc

            # Nieuwe push herkennen
            if status == 1 and self.vorige_sensor_status == 0:
                self.histogram_hoeken.clear()

            self.vorige_sensor_status = status
            self.sensor_status = status

            ruwe_hoek = (adc / 4095) * 180 - 90

            # Kalibratiemodus
            if self.mode == "CALIBRATING":

                if not self.kalibratie_klaar:

                    if status == 0:

                        self.kalibratie_metingen.append(ruwe_hoek)

                        if len(self.kalibratie_metingen) >= self.aantal_kalibratie_metingen:

                            self.kalibratie_offset = float(
                                np.mean(self.kalibratie_metingen)
                            )

                            self.kalibratie_klaar = True

                    else:
                        # Alleen onafgemaakte metingen wissen
                        self.kalibratie_metingen.clear()

                continue

            # Normale meetmodus
            hoek = self.bereken_hoek(adc)
            self.huidige_hoek = hoek

            if status == 1:
                self.mode = "MEASURING"
            else:
                self.mode = "IDLE"

            self.tijden.append(tijd)
            self.hoeken.append(hoek)

            if status == 1:
                self.histogram_hoeken.append(hoek)

            meetstatus = "MEASURING" if status == 1 else "IDLE"

            self.verwerkte_metingen.append(
                [tijd, adc, hoek, meetstatus]
            )

    def start_kalibratie(self):

        if self.mode == "CALIBRATING":
            return

        self.mode = "CALIBRATING"

        self.kalibratie_metingen.clear()
        self.kalibratie_offset = None
        self.kalibratie_klaar = False
        self.offset_ingesteld = False

        self.tijden.clear()
        self.hoeken.clear()

    def stel_nul_in(self):

        if not self.kalibratie_klaar:
            return

        self.offset = self.kalibratie_offset
        self.offset_ingesteld = True

        self.huidige_hoek = self.bereken_hoek(
            self.huidige_adc
        )

    def stop_kalibratie(self):

        if self.mode != "CALIBRATING":
            return

        if self.offset_ingesteld:
            if self.sensor_status == 1:
                self.mode = "MEASURING"
            else:
                self.mode = "IDLE"
        else:
            self.mode = "IDLE"

        self.tijden.clear()
        self.hoeken.clear()

    def save_kalibratie(self):

        if not self.offset_ingesteld:
            return False

        gegevens = {
            "offset": self.offset
        }

        try:
            with open("kalibratie.json", "w") as bestand:
                json.dump(gegevens, bestand, indent=4)

            return True

        except OSError as fout:
            print(f"Opslaan mislukt: {fout}")
            return False

    def laadt_kalibratie(self):

        try:
            with open("kalibratie.json", "r") as bestand:
                gegevens = json.load(bestand)

            self.offset = float(gegevens["offset"])

        except (FileNotFoundError, ValueError, KeyError, json.JSONDecodeError):
            self.offset = 0.0

        except OSError:
            self.offset = 0.0

    def bereken_statistieken(self):

        if not self.hoeken:
            return 0.0, 0.0, 0.0

        minimum = min(self.hoeken)
        maximum = max(self.hoeken)

        rms = float(
            np.sqrt(np.mean(np.array(self.hoeken) ** 2))
        )

        return minimum, maximum, rms

    def bereken_histogram(self):
        histogram, grenzen = np.histogram(
            self.histogram_hoeken,
            bins=20,
            range=(-30, 30)
        )
        return histogram, grenzen
