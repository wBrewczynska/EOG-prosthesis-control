import tkinter as tk
import queue
from PIL import Image, ImageTk

TLO = "#1E1E1E"
KOLOR_RAMKI = "#FF1493"

# komenda musi byc zgodna z tym co jest w detection.py
GESTY = [
    ("FIST","P-L-P", "images/fist_1.png", "Zaciśnięta pięść"),
    ("OPEN","G-D-G", "images/open_hand_1.png","Dłoń otwarta"),
    ("POINT", "M-M", "images/pointing_finger_1.png", "Palec wskazujący"),
]


class HandVisualizerApp:
    def __init__(self, okno):
        self.okno = okno
        okno.title("Panel EOG")
        okno.configure(bg=TLO)

        self.kolejka = queue.Queue()  #  komendy z innego wątku
        self.ramki = {}     # ramka wokół obrazka
        self.obrazki = []            
        self.aktywna = None            

        tk.Label(okno, text="P – prawo | L – lewo | G – góra | D – dół | M – mrugnięcie",
                 font=("Segoe UI", 14, "bold"), fg="#FFD54F", bg=TLO).pack(pady=10)

        rzad = tk.Frame(okno, bg=TLO)
        rzad.pack()

        for komenda, skrot, plik, opis in GESTY:
            kolumna = tk.Frame(rzad, bg=TLO)
            kolumna.pack(side=tk.LEFT, padx=20, pady=10)

            tk.Label(kolumna, text=skrot, font=("Segoe UI", 20, "bold"),
                     fg="#00E5FF", bg=TLO).pack()

            ramka = tk.Frame(kolumna, bg=TLO, highlightbackground=TLO, highlightthickness=5)
            ramka.pack()

            obraz = ImageTk.PhotoImage(Image.open(plik).resize((256, 256)))
            self.obrazki.append(obraz)
            tk.Label(ramka, image=obraz, bg=TLO).pack()

            tk.Label(kolumna, text=opis, font=("Segoe UI", 12, "bold"),
                     fg="white", bg=TLO).pack()

            self.ramki[komenda] = ramka

        self.sprawdz_kolejke()

    def wyslij_komende(self, komenda):
        # do komunikacji z reader
        self.kolejka.put(komenda)

    def sprawdz_kolejke(self):
        while not self.kolejka.empty():
            self.zapal(self.kolejka.get())
        self.okno.after(50, self.sprawdz_kolejke)

    def zapal(self, komenda):
        if self.aktywna is not None:   # zgaś starą ramkę
            self.ramki[self.aktywna].config(highlightbackground=TLO)
        self.ramki[komenda].config(highlightbackground=KOLOR_RAMKI)   # zapal nową
        self.aktywna = komenda


# jak wyglada
#if __name__ == "__main__":
#   root = tk.Tk()
#    app = HandVisualizerApp(root)
#    root.after(1000, app.wyslij_komende, "FIST")
#    root.mainloop()