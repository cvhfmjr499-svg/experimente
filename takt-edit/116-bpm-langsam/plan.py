# Langsamer Edit: alle 2,08 s ein kraeftiger Schlag, auf jedem Schlag eine neue Szene, dazwischen Zeitlupe. Zeiten = gemessene Schlaege in der Aufnahme
import json,os
T0,FPS=.80,30
# Schlag, Clipnummer, erstes Quellbild, letztes erlaubtes Quellbild
Q=[(.80,1,57,92),(2.194,4,106,152),(4.271,3,10,48),(6.347,5,146,216),(8.424,15,76,126),(10.501,2,204,298),(12.577,8,80,126),(14.654,7,14,112),(16.731,11,46,92),(18.805,4,166,196)]
TEMPO=.72                       # alle Szenen laufen in Zeitlupe
K_=len(Q); DROP=6; STOPP=19.86; ENDE=round((STOPP-T0)*30); N=ENDE+66
fr=lambda t:max(0,round((t-T0)*FPS+1e-6))
BEAT=[fr(q[0]) for q in Q]
FRUEH={1:2,4:1,7:2}             # Wischer beginnen frueher, damit das neue Bild AUF dem Schlag klar dasteht
CUT=[b-FRUEH.get(k,0) for k,b in enumerate(BEAT)]+[ENDE]
KICK={}
HERE=os.path.dirname(os.path.abspath(__file__)); _e=HERE+'/einzig.json'; EIN=json.load(open(_e)) if os.path.exists(_e) else {}
# wenige gesungene Stellen: (Wort, Anfang, Schreibdauer), wischt weg ab, Groesse, Mitte x, y
TEXT=[([('come',10.37,.24),('with',10.67,.26),('me',10.98,.30)],12.36,125,.5,.82),
([('tonight',15.03,.50)],16.30,125,.5,.82),
([('alright',19.22,.42)],19.83,125,.5,.82)]
