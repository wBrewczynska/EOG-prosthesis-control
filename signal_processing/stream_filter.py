"""
Filtr EOG: Butterworth pasmowy 0.01 - 20 Hz, rzad 2.
Dziala na pojedynczych probkach i pamieta swoj stan miedzy probkami.
"""
from scipy.signal import butter, sosfilt, sosfilt_zi


class EOGStreamFilter:
    def __init__(self, fs, low=0.05, high=15.0, order=2):
        self.sos = butter(order, [low, high], btype="bandpass", fs=fs, output="sos")
        self.zi_start = sosfilt_zi(self.sos)
        self.zi = [None, None]       # pamiec filtra dla kanalu A (0) i B (1)

    def process(self, kanal, x):
        if self.zi[kanal] is None:
            self.zi[kanal] = self.zi_start * x

        wynik, self.zi[kanal] = sosfilt(self.sos, [x], zi=self.zi[kanal])
        return float(wynik[0])