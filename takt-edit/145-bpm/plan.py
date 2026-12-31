# Edit "145 BPM": 145 BPM, Schnitte auf den gemessenen Schlaegen des Sounds (Sekunden in der Aufnahme), Klatscher alle 1,655 s
import json,os
T0,FPS=.82,30
# Schlag, Clipnummer, erstes Quellbild, letztes erlaubtes Quellbild
Q=[(.82,4,166,190),(1.40,12,26,42),(1.81,6,0,20),(2.436,5,36,68),(3.067,1,64,96),(3.895,8,16,46),(4.722,2,238,298),(5.55,4,192,222),(6.382,7,36,96),(7.209,15,80,112),(8.042,5,200,226),(8.455,9,398,430),
(8.866,8,84,126),(10.112,2,0,34),(10.52,3,16,50),(11.771,4,54,72),(12.185,4,236,266),(13.012,5,284,324),(13.836,1,150,182),(14.668,6,38,54),(15.079,10,33,50),(15.495,8,118,147)]
K_=len(Q); ENDE=round((16.327-T0)*30); N=round((18.44-T0)*30)
fr=lambda t:max(0,round((t-T0)*FPS+1e-6))
CUT=[fr(q[0]) for q in Q]+[ENDE]
HERE=os.path.dirname(os.path.abspath(__file__)); _e=HERE+'/einzig.json'; EIN=json.load(open(_e)) if os.path.exists(_e) else {}
TEXT=[]      # der Sound hat keinen Gesang, also auch keinen Text
