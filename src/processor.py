import numpy as np
from collections import deque

class DataProcessor:
    def __init__(self, wachtrij):
        self.wachtrij = wachtrij
        self.status = "IDLE"
        self.offset = 0
        self.huidige_hoek = 0
        self.huidige_adc = 0
        self.nieuwe_meting = False
        self.tijden = deque(maxlen=500)
        self.hoeken = deque(maxlen=500)

    def bereken_hoek(self, adc_waarde):
        hoek = (adc_waarde / 4095) * 180 - 90
        hoek = hoek - self.offset
        return hoek
    
    def verwerk_data(self):
        if self.status == "CALIBRATING" or self.wachtrij.empty():
            return

        tijd, adc_waarde, status = self.wachtrij.get()
        self.huidige_adc = adc_waarde
        self.nieuwe_meting = True

        hoek = self.bereken_hoek(adc_waarde)

        self.huidige_hoek = hoek
        self.tijden.append(tijd)
        self.hoeken.append(hoek)

        if status == 1:
            self.status = "MEASURING"
        else:
            self.status = "IDLE"

    def bereken_statistieken(self):
        if len(self.hoeken) == 0:
            return 0, 0, 0

        minimum = min(self.hoeken)
        maximum = max(self.hoeken)
        rms = np.sqrt(np.mean(np.array(self.hoeken) ** 2))

        return minimum, maximum, rms
    
    def bereken_histogram(self):
        histogram, grenzen = np.histogram(self.hoeken, bins=20)
        return histogram, grenzen
    
    def stel_nul_in(self):
        self.offset = self.huidige_hoek

    def start_kalibratie(self):
        self.status = "CALIBRATING"

    def stop_kalibratie(self):
        self.status = "IDLE"