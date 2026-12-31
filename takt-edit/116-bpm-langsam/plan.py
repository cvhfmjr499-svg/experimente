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
# gesungene Stellen. EINSATZ = gemessener Beginn jedes Wortes in der Aufnahme (Wort-Ausrichtung auf der reinen Stimme, verglichen mit den Einsaetzen im Klang)
# Der Stift faengt frueher an: Jedes Wort steht fertig da, wenn es gesungen wird
def zeile(w,ende,g,x,y,frueh=0):
    r=[]
    for n,(a,z) in enumerate(w): d=.12 if n==0 else min(.22,max(.10,.045*len(a))); b=max(frueh,z+.02-d); r.append((a,b,z+.02-b if z+.02-b>.05 else .06))
    return r,ende,g,x,y
WORTE=json.load(open(HERE+'/worte.json'))      # Zeilen: [[Wort, Einsatz], ...], wischt weg ab, Groesse, Mitte x, y (der Songtext liegt nicht im Repo)
TEXT=[zeile(*z) for z in WORTE]
