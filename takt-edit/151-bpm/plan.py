# Edit auf dem Sound "2010": 151 BPM, Klatscher alle 1,59 s, davor je ein Schlag eine Achtel frueher. Zeiten = gemessene Schlaege in der Aufnahme
import json,os
T0,FPS=.88,30
# Schlag, Clipnummer, erstes Quellbild, letztes erlaubtes Quellbild
Q=[(.88,4,166,204),(1.90,7,36,94),(2.702,8,14,46),(3.497,6,0,16),(3.895,12,16,39),(4.49,5,36,70),(5.087,15,80,106),(5.685,3,16,54),(6.675,4,204,226),(7.075,11,538,564),(7.669,1,64,92),(8.264,5,284,318),(8.86,2,228,298),(9.854,10,33,52),(10.25,8,118,147)]
K_=len(Q); DROP=2; STOPP=10.85; ENDE=round((STOPP-T0)*30); N=ENDE+66
fr=lambda t:max(0,round((t-T0)*FPS+1e-6))
BEAT=[fr(q[0]) for q in Q]      # hier sitzt der Schlag
FRUEH={1:1,4:2,6:1,7:1,9:2,11:1,12:2}      # so viele Bilder frueher beginnt der Uebergang, damit das neue Bild AUF dem Schlag klar dasteht
CUT=[b-FRUEH.get(k,0) for k,b in enumerate(BEAT)]+[ENDE]
KICK={3.298:.0050,4.692:.0040,5.285:.0045,5.885:.0045,7.875:.0045,8.468:.0045}      # starke Schlaege mitten in einer Szene: kleiner Ruck im Bild
HERE=os.path.dirname(os.path.abspath(__file__)); _e=HERE+'/einzig.json'; EIN=json.load(open(_e)) if os.path.exists(_e) else {}
# gesprochene Woerter mit gemessenen Zeiten (Wort, Anfang, Dauer zum Schreiben), Ende, Groesse, Mitte x, y
TEXT=[([('this',1.90,.18),('is',2.11,.09),('swag',2.22,.30)],2.56,125,.5,.80)]
