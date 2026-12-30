import multiprocessing
import serial



def lees_pakket(pakket):
    """hier word het pakket uitgelezen en de data teruggegeven
    :param pakket: het pakket dat gelezen moet worden"""
    pakket = pakket.strip()
    if not pakket.startswith("$PEND"):
        return None
    
    delen = pakket.split("*")
    
    if len(delen) != 2:
        return None

    inhoud = delen[0]
    checksum = delen[1]

    try:
        checksum = int(checksum, 16)
    except ValueError:
        return None
    inhoud = inhoud[1:]
    berekende_checksum = 0

    for teken in inhoud:
        berekende_checksum ^= ord(teken)


    if berekende_checksum != checksum:
        return None
    
    gegevens = inhoud.split(",")

    if len(gegevens) != 4:
        return None

    try:
        tijd = int(gegevens[1])
        adc_waarde = int(gegevens[2])
        status = int(gegevens[3])
    except ValueError:
        return None

    return tijd, adc_waarde, status

class SensorWorker(multiprocessing.Process):
    def __init__(self, poort, wachtrij):
        super().__init__()
        self.poort = poort
        self.wachtrij = wachtrij
        self.stop_event = multiprocessing.Event()
    def run(self):
        try:
            seriele_poort = serial.Serial(self.poort, 115200, timeout=1)
        except serial.SerialException:
            print("Kan seriele poort niet openen")
            return

        try:
            while not self.stop_event.is_set():
                pakket = seriele_poort.readline().decode("utf-8", errors="ignore")
                resultaat = lees_pakket(pakket)

                if resultaat is None:
                    continue

                self.wachtrij.put(resultaat)

        finally:
            seriele_poort.close()

    def stop(self):
        self.stop_event.set()

    