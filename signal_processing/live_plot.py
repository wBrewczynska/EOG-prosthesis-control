#  Szkielet GUI (tkinter + matplotlib FuncAnimation) pochodzi z repozytorium:
#  https://github.com/AndresCdo/tkinter-real-time-graphs
#  author Andres Caicedo, Copyright (c) 2023 Andres Caicedo
#  license : MIT

import tkinter as tk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.animation import FuncAnimation
import numpy as np


class RealtimeGraphApp:
    def __init__(self, master, procesor):
        self.master = master
        self.procesor = procesor
        master.title("EOG na zywo")                       

        # Create and pack the label
        self.label = tk.Label(master, text="Przefiltrowany sygnal EOG")  
        self.label.pack()

        #--------------------------------------------------------
        # poczatkowe wartosci progow  w [uV]
        self.prog_a_gorny = 400
        self.prog_a_dolny = -400
        self.prog_b_gora = 400
        self.prog_b_dol = -400

        #do recznego ustawiania progów detekcji
        panel= tk.Frame(master)
        panel.pack()

        self.wpis_a_gorny = self._pole(panel, "A gora (+):", self.prog_a_gorny)
        self.wpis_a_dolny = self._pole(panel, "A dol (-):", self.prog_a_dolny)
        self.wpis_b_gora = self._pole(panel, "B gora (+):", self.prog_b_gora)
        self.wpis_b_dol = self._pole(panel, "B dol (-):", self.prog_b_dol)
        tk.Button(panel, text="Ustaw progi", command=self.ustaw_progi).pack(side=tk.LEFT, padx=10)
        #--------------------------------------------------------------

        # Create Matplotlib figure and axes
        self.fig, (self.ax1, self.ax2) = plt.subplots(2, 1, sharex=True, figsize=(10, 6))
        self.canvas = FigureCanvasTkAgg(self.fig, master=master)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Create initial plots 
        self.line1, = self.ax1.plot([], [], label='A: kanal poziomy')   
        self.line2, = self.ax2.plot([], [], label='B: kanal pionowy')

        self.linia_a_gorna = self.ax1.axhline(self.prog_a_gorny, color="pink", linestyle="--")
        self.linia_a_dolna = self.ax1.axhline(self.prog_a_dolny, color="pink", linestyle="--")
        self.linia_b_gorna = self.ax2.axhline(self.prog_b_gora, color="pink", linestyle="--")
        self.linia_b_dolna = self.ax2.axhline(self.prog_b_dol, color="pink", linestyle="--")

        # Add legends to the plots
        self.ax1.legend()
        self.ax2.legend()

        # Animation function
        self.ani = FuncAnimation(self.fig, self.update_graph, interval=33, blit=False, cache_frame_data=False)

#        # Protocol handler for closing the window
#        master.protocol("WM_DELETE_WINDOW", self.on_closing)

    def _pole(self, panel, tekst, wartosc):
        tk.Label(panel, text=tekst).pack(side=tk.LEFT)
        pole = tk.Entry(panel, width=6)
        pole.insert(0, str(wartosc))
        pole.pack(side=tk.LEFT, padx=5)
        return pole

    
    def ustaw_progi(self):
        #zamiana tekstu z pol na liczby
        try:
            a_gorny = float(self.wpis_a_gorny.get())
            a_dolny = float(self.wpis_a_dolny.get())
            b_gora = float(self.wpis_b_gora.get())
            b_dol = float(self.wpis_b_dol.get())
        except ValueError:
            print("Blad: wpisz same liczby np. 400")
            return

        # gorne maja byc dodatnie, dolne ujemne
        if a_gorny <= 0 or b_gora <= 0 or a_dolny >= 0 or b_dol >= 0:
            print("Blad: progi gorne maja byc dodatnie, dolne ujemne")
            return

        # nowe wartosci
        self.prog_a_gorny, self.prog_a_dolny = a_gorny, a_dolny
        self.prog_b_gora, self.prog_b_dol = b_gora, b_dol

        
        self.linia_a_gorna.set_ydata([a_gorny, a_gorny])
        self.linia_a_dolna.set_ydata([a_dolny, a_dolny])
        self.linia_b_gorna.set_ydata([b_gora, b_gora])
        self.linia_b_dolna.set_ydata([b_dol, b_dol])

        #  przekaz progi procesorowi (on zaktualizuje detektory)
        self.procesor.ustaw_progi(a_gorny, a_dolny, b_gora, b_dol)


    def on_closing(self):                             
        self.master.quit()
        self.master.destroy()

    def update_graph(self, frame):
        # kopie danych od procesora (bezpieczne wzgledem watku czytajacego)
        a, b, fs = self.procesor.pobierz_bufory()
        n = min(len(a), len(b))
        if n < 2:                                         
            return self.line1, self.line2
        a, b = a[:n], b[:n]
        t = np.arange(n) / fs                        

        # Update plot data
        self.line1.set_data(t, a)
        self.line2.set_data(t, b)

        # Adjust axis limits dynamically
        self.ax1.relim()
        self.ax1.autoscale_view(True, True, True)         
        self.ax2.relim()
        self.ax2.autoscale_view(True, True, True)

        return self.line1, self.line2


#if __name__ == "__main__":
#    root = tk.Tk()
#    app = RealtimeGraphApp(root)
#    root.mainloop()