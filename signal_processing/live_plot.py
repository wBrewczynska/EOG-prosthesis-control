#  Szkielet GUI (tkinter + matplotlib FuncAnimation) pochodzi z repozytorium:
#  https://github.com/AndresCdo/tkinter-real-time-graphs
#  author Andres Caicedo, Copyright (c) 2023 Andres Caicedo
#  license : MIT

import tkinter as tk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.animation import FuncAnimation
import numpy as np


import subprocess                           
import threading                            
from collections import deque               
from stream_filter import EOGStreamFilter   
from detection import EOGDetectorA, EOGDetectorB
from hand_GUI import HandVisualizerApp

#ustawienia
EXE_DIR = r"C:\Users\weron\EOG_proteza\neurobit_runtime\NeurobitRunTime"
EXE = EXE_DIR + r"\main_run_time.exe"
WINDOW_S = 10          
FS_DEFAULT = 250.0     # wstepne fs

class RealtimeGraphApp:
    def __init__(self, master):
        self.master = master
        master.title("EOG na zywo")                       

        # Create and pack the label
        self.label = tk.Label(master, text="Przefiltrowany sygnal EOG")  
        self.label.pack()

        # Create Matplotlib figure and axes
        self.fig, (self.ax1, self.ax2) = plt.subplots(2, 1, sharex=True, figsize=(10, 6))
        self.canvas = FigureCanvasTkAgg(self.fig, master=master)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # bufory kolowe 
        self.fs = FS_DEFAULT
        self.flt = None   
        self.detektor_a = None
        self.detektor_b = None    

        # wizualizacja komend 
        self.hands = HandVisualizerApp(tk.Toplevel(master))   # drugie okno z rękami

        self.buf_a = deque(maxlen=int(WINDOW_S * self.fs))   # kanal A po filtracji
        self.buf_b = deque(maxlen=int(WINDOW_S * self.fs))   # kanal B po filtracji

        # Create initial plots 
        self.line1, = self.ax1.plot([], [], label='A: kanal poziomy')   
        self.line2, = self.ax2.plot([], [], label='B: kanal pionowy')

        # Add legends to the plots
        self.ax1.legend()
        self.ax2.legend()

        #uruchomienie programu w C i watku, ktory czyta  dane
        self.proc = subprocess.Popen([EXE], cwd=EXE_DIR, stdout=subprocess.PIPE, text=True, bufsize=1)
        threading.Thread(target=self.reader, daemon=True).start()

        # Animation function
        self.ani = FuncAnimation(self.fig, self.update_graph, interval=33, blit=False, cache_frame_data=False)

        # Protocol handler for closing the window
        master.protocol("WM_DELETE_WINDOW", self.on_closing)

    # wydzielanie danych i filtracja
    def reader(self):
        for line in self.proc.stdout:                     
            parts = line.strip().split("\t")              

            # linia naglowka z czestotliwoscia probkowania
            if parts[0] == "SR" and len(parts) > 1:
                self.fs = float(parts[1])
                self.buf_a = deque(maxlen=int(WINDOW_S * self.fs))
                self.buf_b = deque(maxlen=int(WINDOW_S * self.fs))
                self.flt = EOGStreamFilter(fs=self.fs, low=0.05, high=15.0, order=2)

                self.detektor_a = EOGDetectorA(fs=self.fs, prog_a=400)
                self.detektor_b = EOGDetectorB(fs=self.fs, prog_b=400)
                continue

            if self.flt is None:                          # jeszcze nie znamy fs
                continue

            try:
                a, b = float(parts[0]), float(parts[1])   # "A<TAB>B"
            except (ValueError, IndexError):
                continue                                  # inne linie naglowka, puste linie

            ya = self.flt.process(0, a)                   # filtracja jednej probki kanalu A
            yb = self.flt.process(1, b)                   # filtracja jednej probki kanalu B
            self.buf_a.append(ya)
            self.buf_b.append(yb)

            # detekcja ruchu na przefiltrowanych próbkach
            ruch_a = self.detektor_a.state_machine(ya)
            ruch_b = self.detektor_b.state_machine(yb)

            if ruch_a is not None:
                print("Ruch:", ruch_a)
                komenda = self.detektor_a.sekwencja(ruch_a)
                if komenda is not None:
                     print(">>> KOMENDA:", komenda)
                     self.hands.wyslij_komende(komenda)

            if ruch_b is not None:
                 print("Ruch:", ruch_b)
                 komenda = self.detektor_b.sekwencja(ruch_b)
                 if komenda is not None:
                    print(">>> KOMENDA:", komenda)
                    self.hands.wyslij_komende(komenda)

            #if self.detektor_a.n % 250 == 0:
            #   print("surowe a =", a, " b =", b)

    def on_closing(self):
        self.proc.terminate()                             
        self.master.quit()
        self.master.destroy()

    def update_graph(self, frame):
        a = np.array(list(self.buf_a))   
        b = np.array(list(self.buf_b))
        n = min(len(a), len(b))
        if n < 2:                                         
            return self.line1, self.line2
        a, b = a[:n], b[:n]
        t = np.arange(n) / self.fs                        

        # Update plot data
        self.line1.set_data(t, a)
        self.line2.set_data(t, b)

        # Adjust axis limits dynamically
        self.ax1.relim()
        self.ax1.autoscale_view(True, True, True)         
        self.ax2.relim()
        self.ax2.autoscale_view(True, True, True)

        return self.line1, self.line2


if __name__ == "__main__":
    root = tk.Tk()
    app = RealtimeGraphApp(root)
    root.mainloop()