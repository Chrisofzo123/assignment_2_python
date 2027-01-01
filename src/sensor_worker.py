
import multiprocessing
import serial


def lees_pakket(pakket):
    """Controleert en leest een ESP32-datapakket."""

    pakket = pakket.strip()

    if not pakket.startswith("$PEND,"):
        return None

    delen = pakket.split("*")

    if len(delen) != 2:
        return None

    inhoud = delen[0][1:]
    ontvangen_checksum = delen[1]

    try:
        ontvangen_checksum = int(ontvangen_checksum, 16)
    except ValueError:
        return None

    berekende_checksum = 0

    for teken in inhoud:
        berekende_checksum ^= ord(teken)

    if berekende_checksum != ontvangen_checksum:
        return None

    gegevens = inhoud.split(",")

    if len(gegevens) != 4 or gegevens[0] != "PEND":
        return None

    try:
        tijd = int(gegevens[1])
        adc = int(gegevens[2])
        status = int(gegevens[3])
    except ValueError:
        return None

    if not 0 <= adc <= 4095:
        return None

    if status not in (0, 1):
        return None

    return tijd, adc, status


class SensorWorker(multiprocessing.Process):

    def __init__(self, poort, wachtrij):
        super().__init__()

        self.poort = poort
        self.wachtrij = wachtrij
        self.stop_event = multiprocessing.Event()

    def run(self):
        try:
            seriele_poort = serial.Serial(
                self.poort,
                115200,
                timeout=1
            )
        except serial.SerialException as fout:
            print(f"Kan seriële poort niet openen: {fout}")
            return

        try:
            while not self.stop_event.is_set():

                pakket = seriele_poort.readline().decode(
                    "utf-8",
                    errors="ignore"
                )

                resultaat = lees_pakket(pakket)

                if resultaat is not None:
                    self.wachtrij.put(resultaat)

        finally:
            seriele_poort.close()

    def stop(self):
        self.stop_event.set()
