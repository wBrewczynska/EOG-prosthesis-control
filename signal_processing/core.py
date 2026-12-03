"""
Uruchamianie:  python core.py   (z folderu signal_processing)
"""
import subprocess
import threading
import tkinter as tk
from collections import deque

from stream_filter import EOGStreamFilter
from detection import EOGDetectorA, EOGDetectorB
from hand_GUI import HandVisualizerApp
from live_plot import RealtimeGraphApp

# ---------------- ustawienia ----------------
EXE_DIR = r"C:\Users\weron\EOG_proteza\neurobit_runtime\NeurobitRunTime"
EXE = EXE_DIR + r"\main_run_time.exe"
WINDOW_S = 10     # ile sekund sygnalu pokazuje wykres
FS_DEFAULT = 250.0  # wstepne fs (zostanie nadpisane linia "SR")


class Procesor:

    def __init__(self, hands):
        self.hands = hands                 # okno z rekami (do wysylania komend)
        self.fs = FS_DEFAULT

        # Lock pilnuje, zeby watek czytajacy i watek wykresu nie dotykaly buforow w tej samej chwili
        self.lock = threading.Lock()
        self.buf_a = deque(maxlen=int(WINDOW_S * self.fs)) # kanal A po filtracji
        self.buf_b = deque(maxlen=int(WINDOW_S * self.fs))  # kanal B po filtracji

        # poczatkowe progi [uV]
        self.progi_a = (400, -400)
        self.progi_b = (400, -400)

        self.flt = None
        self.detektor_a = None
        self.detektor_b = None
        self.proc = None

    # start i stop
    def start(self):
        self.proc = subprocess.Popen([EXE], cwd=EXE_DIR, stdout=subprocess.PIPE,
                                     text=True, bufsize=1)
        threading.Thread(target=self._reader, daemon=True).start()

    def zatrzymaj(self):
        if self.proc is not None:
            self.proc.terminate()
            try:
                self.proc.wait(timeout=2)
            except subprocess.TimeoutExpired:
                self.proc.kill()

    # to wywoluje okno z wykresem 
    def pobierz_bufory(self):
        with self.lock:
            return list(self.buf_a), list(self.buf_b), self.fs

    def ustaw_progi(self, a_gorny, a_dolny, b_gora, b_dol):
        self.progi_a = (a_gorny, a_dolny)
        self.progi_b = (b_gora, b_dol)
        if self.detektor_a is not None:
            self.detektor_a.nowe_progi(a_gorny, a_dolny)
        if self.detektor_b is not None:
            self.detektor_b.nowe_progi(b_gora, b_dol)


    def _reader(self):
        for line in self.proc.stdout:
            try:
                self._przetworz_linie(line)
            except Exception as e:
                # blad w jednej linii nie moze zabic calego watku
                print("Blad w reader:", e)

    def _przetworz_linie(self, line):
        parts = line.strip().split("\t")

        # linia naglowka z czestotliwoscia probkowania
        if parts[0] == "SR" and len(parts) > 1:
            fs = float(parts[1])
            with self.lock:
                self.fs = fs
                self.buf_a = deque(maxlen=int(WINDOW_S * fs))
                self.buf_b = deque(maxlen=int(WINDOW_S * fs))
            self.flt = EOGStreamFilter(fs=fs, low=0.05, high=15.0, order=2)
            self.detektor_a = EOGDetectorA(fs=fs, prog_a_gorny=self.progi_a[0], prog_a_dolny=self.progi_a[1])
            self.detektor_b = EOGDetectorB(fs=fs,prog_b_gora=self.progi_b[0], prog_b_dol=self.progi_b[1])
            return

        if self.flt is None:  # jeszcze nie znamy fs
            return

        try:
            a, b = float(parts[0]), float(parts[1])   # A<TAB>"
        except (ValueError, IndexError):
            return    # inne linie poczatkowe

        ya = self.flt.process(0, a)       # filtracja jednej probki kanalu A
        yb = self.flt.process(1, b)       # filtracja jednej probki kanalu B

        with self.lock:
            self.buf_a.append(ya)
            self.buf_b.append(yb)

        # detekcja ruchu na przefiltrowanych probkach
        self._obsluz_ruch(self.detektor_a, self.detektor_a.state_machine(ya))
        self._obsluz_ruch(self.detektor_b, self.detektor_b.state_machine(yb))

    def _obsluz_ruch(self, detektor, ruch):
        if ruch is None:
            return
        print("Ruch:", ruch)
        komenda = detektor.sekwencja(ruch)
        if komenda is not None:
            print(">>> KOMENDA:", komenda)
            self.hands.wyslij_komende(komenda)


def main():
    root = tk.Tk()
    hands = HandVisualizerApp(tk.Toplevel(root))   # drugie okno z rekami
    procesor = Procesor(hands)
    RealtimeGraphApp(root, procesor)               # okno z wykresem
    procesor.start()

    def zamknij():
        procesor.zatrzymaj()
        root.quit()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", zamknij)
    root.mainloop()


if __name__ == "__main__":
    main()
