
import csv


class DataLogger:

    def __init__(self, bestandsnaam):
        self.bestandsnaam = bestandsnaam
        self.gegevens = []

    def voeg_toe(self, tijd, adc, hoek, status):

        self.gegevens.append([
            tijd,
            adc,
            hoek,
            status
        ])

    def opslaan(self):

        try:
            with open(
                self.bestandsnaam,
                "w",
                newline="",
                encoding="utf-8"
            ) as bestand:

                schrijver = csv.writer(bestand)

                schrijver.writerow([
                    "Timestamp",
                    "ADC",
                    "Hoek",
                    "Status"
                ])

                schrijver.writerows(self.gegevens)

            return True

        except OSError as fout:
            print(f"Opslaan mislukt: {fout}")
            return False
