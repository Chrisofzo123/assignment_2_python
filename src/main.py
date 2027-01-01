
import sys
import multiprocessing

from PyQt6.QtWidgets import QApplication

from sensor_worker import SensorWorker
from processor import DataProcessor
from gui.main_window import MainWindow


def main():

    multiprocessing.freeze_support()

    wachtrij = multiprocessing.Queue()

    processor = DataProcessor(wachtrij)

    worker = SensorWorker(
        "COM3",
        wachtrij
    )

    app = QApplication(sys.argv)

    venster = MainWindow(processor)
    venster.show()

    worker.start()

    try:
        sys.exit(app.exec())

    finally:
        worker.stop()
        worker.join(timeout=2)

        if worker.is_alive():
            worker.terminate()
            worker.join()

        wachtrij.close()
        wachtrij.join_thread()


if __name__ == "__main__":
    main()
