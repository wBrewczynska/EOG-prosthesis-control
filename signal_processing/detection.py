"""
Detekcja ruchów galek ocznych : prawo/lewo kanal A , /gora/dol/2xmruganie - kanal B
"""
from collections import deque


class EOGDetectorA:
    def __init__(self, fs, 
                 prog_a_gorny=400,  #kanal poziomy [uV]
                 prog_a_dolny=-400,
                 refrakcja_s=0.7,
                 max_zdarzenie_s =3.0,  #ZABEZPIECZENIE-aby nie bylo ciaglego zdarzenia
                 okno_sekwencji_s = 4.0 ):    
        
        self.prog_a_gorny = prog_a_gorny
        self.prog_a_dolny = prog_a_dolny
        self.refrakcja_n = int(refrakcja_s * fs)
        self.max_zdarzenie_n = int(max_zdarzenie_s * fs)


        #maszyna stanow
        self.n =0     #numer probki == czas
        self.w_zdarzeniu = False     #czy sygnal ponad progiem
        self.start_n =0     #start zdarzenia
        self.pauza = 0        #do kiedy czas refrakcji trwa


         #do rozpoznawania komend sterujacych
        self.okno_n = int(okno_sekwencji_s *fs)
        self.ostatnie = deque(maxlen=3)


    def state_machine(self,a):
        self.n=self.n + 1

        #Zdarzenie == False - czekanie na przekorczenie progu
        if self.w_zdarzeniu == False:
            if self.n<self.pauza:          #ciagle trwa refrakcja
                return None
            
            if a > self.prog_a_gorny:        # start zdarzenia: ruch PRAWO
                self.w_zdarzeniu = True
                self.start_n = self.n
                return "PRAWO"

            if a < self.prog_a_dolny:        # start zdarzenia: ruch w LEWO
                self.w_zdarzeniu = True
                self.start_n = self.n
                return "LEWO"
              
            return None

        # Zdarzenie == True - sprawdznie czy sie skonczylo
        czas_n = self.n-self.start_n

        # sprawdzamy czy sygnal wraca do poziomu bazowego : TRUE == koniec zdarzenia
        sygnal_wraca = (self.prog_a_dolny / 2 < a < self.prog_a_gorny / 2)
      
        if sygnal_wraca==True or czas_n >self.max_zdarzenie_n:
            self.w_zdarzeniu = False
            self.pauza= self.n + self.refrakcja_n
        return None

    # funkcja kalibracyjna dopasowujaca progi do uzytkownika
    def nowe_progi(self, gorny, dolny):
        self.prog_a_gorny =gorny
        self.prog_a_dolny = dolny

    def sekwencja(self, ruch):
    # ruchy zbyt stare
        while len(self.ostatnie) > 0 and self.n - self.ostatnie[0][0] > self.okno_n:
            self.ostatnie.popleft()

        self.ostatnie.append((self.n, ruch))      # przy 4. elemencie najstarszy wypada sam
        trzy_ostatnie = [z[1] for z in self.ostatnie]

        if trzy_ostatnie == ["PRAWO", "LEWO", "PRAWO"]:
            self.ostatnie.clear()
            return "FIST"
        return None


class EOGDetectorB:
    def __init__(self, fs, 
                 prog_b_gora=400,  #kanal pionowy [uV]
                 prog_b_dol=-400,
                 refrakcja_s=0.2,
                 max_zdarzenie_s =3.0,   #ZABEZPIECZENIE-aby nie bylo ciaglego zdarzenia
                 max_mrugniecie_s = 0.4,
                 podwojne_max_s = 0.7,
                 okno_sekwencji_s = 4.0  ):    
        
        self.prog_b_gora = prog_b_gora
        self.prog_b_dol = prog_b_dol
        self.refrakcja_n = int(refrakcja_s * fs)
        self.zdarzenie_max_n = int(max_zdarzenie_s * fs)
        self.mrugniecie_max_n = int(max_mrugniecie_s * fs)
        self.podwojne_max_n = int(podwojne_max_s * fs)

        #maszyna stanow
        self.n =0     #numer probki == czas
        self.w_zdarzeniu = False     #czy sygnal ponad progiem
        self.start_n =0     #start zdarzenia
        self.pauza = 0        #do kiedy czas refrakcji trwa

        self.szczyt = 0.0
        self.ostatnie_mrugniecie = None

        #do rozpoznawania komend sterujacych
        self.okno_n = int(okno_sekwencji_s *fs)
        self.ostatnie = deque(maxlen=3)


    def state_machine(self,b):
        self.n=self.n + 1

        #Zdarzenie == False - czekanie na przekorczenie progu
        if self.w_zdarzeniu == False:
            if self.n<self.pauza:          #ciagle trwa refrakcja
                return None
            
            if b > self.prog_b_gora or b < self.prog_b_dol :      #start zdarzenia
                self.w_zdarzeniu = True
                self.start_n = self.n
                self.szczyt = b
            return None

        # Zdarzenie == True 

        if abs(b)> abs(self.szczyt):
            self.szczyt = b

        czas_n = self.n-self.start_n
        # sygnal wrocil, gdy jest miedzy progami 
        sygnal_wraca = (self.prog_b_dol / 2 < b < self.prog_b_gora / 2)
      
        if sygnal_wraca==True or czas_n >self.zdarzenie_max_n:
            self.w_zdarzeniu = False
            self.pauza= self.n + self.refrakcja_n
            print(f"B zdarzenie: czas={czas_n/250:.2f} s, szczyt={self.szczyt:.0f} uV")
            return self.klasyfikuj(czas_n)
        return None

    def klasyfikuj(self, czas_n):
        # zdarzenie krotkie == mrugniecie
        if czas_n <= self.mrugniecie_max_n:
            poprzednie = self.ostatnie_mrugniecie
            if poprzednie is not None and self.n - poprzednie <= self.podwojne_max_n:
                self.ostatnie_mrugniecie = None
                return "PODWOJNE MRUGNIECIE"
            else:
                self.ostatnie_mrugniecie=self.n
                return None

        if self.szczyt > 0:
            return "GORA"
        else:
            return "DOL"

        # funkcja kalibracyjna dopasowujaca progi do uzytkownika
    def nowe_progi(self, gorny, dolny):
        self.prog_b_gora =gorny
        self.prog_b_dol = dolny

    def sekwencja(self, ruch):
        if ruch == "PODWOJNE MRUGNIECIE":
            self.ostatnie.clear()
            return "POINT"

        while len(self.ostatnie) > 0 and self.n - self.ostatnie[0][0] > self.okno_n:
            self.ostatnie.popleft()

        self.ostatnie.append((self.n, ruch))
        trzy_ostatnie = [z[1] for z in self.ostatnie]

        if trzy_ostatnie == ["GORA", "DOL", "GORA"]:
            self.ostatnie.clear()
            return "OPEN"
        return None

