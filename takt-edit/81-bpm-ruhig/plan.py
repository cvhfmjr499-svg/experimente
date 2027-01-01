# Ruhiger Edit, rund 81 BPM: abwechselnd Kick und Snare, alle 1,48 s eine neue Szene in Zeitlupe. Zeiten = gemessene Schlaege in der Aufnahme
import json,os
T0,FPS=.80,30
# Schlag, Clipnummer, erstes Quellbild, letztes erlaubtes Quellbild
Q=[(.80,13,164,207),(2.284,9,32,65),(3.804,1,42,84),(5.254,11,8,58),(6.755,12,148,182),(8.238,2,1,44),(9.728,6,60,112),(11.197,13,64,101),(12.681,10,122,164),(14.132,4,264,303),(15.640,13,390,441)]
TEMPO=.72                       # alle Szenen laufen in Zeitlupe
K_=len(Q); DROP=7; STOPP=17.10; ENDE=round((STOPP-T0)*30); N=ENDE+60
fr=lambda t:max(0,round((t-T0)*FPS+1e-6))
BEAT=[fr(q[0]) for q in Q]
FRUEH={1:2,4:1,8:2}             # Wischer beginnen frueher, damit das neue Bild AUF dem Schlag klar dasteht
CUT=[b-FRUEH.get(k,0) for k,b in enumerate(BEAT)]+[ENDE]
KICK={}
HERE=os.path.dirname(os.path.abspath(__file__)); _e=HERE+'/einzig.json'; EIN=json.load(open(_e)) if os.path.exists(_e) else {}
TEXT=[]                         # der Sound ist rein instrumental, deshalb kein Text
