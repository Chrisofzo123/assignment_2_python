import csv

class DataLogger:
    def __init__(self, bestandsnaam):
        self.bestandsnaam = bestandsnaam
        self.gegevens = []

    def voeg_toe(self, tijd, adc_waarde, hoek, status):
        self.gegevens.append([tijd, adc_waarde, hoek, status])

    def opslaan(self):
        with open(self.bestandsnaam, "w", newline="") as bestand:
            schrijver = csv.writer(bestand)
            schrijver.writerow(["Timestamp", "ADC", "Hoek", "Status"])
            schrijver.writerows(self.gegevens)