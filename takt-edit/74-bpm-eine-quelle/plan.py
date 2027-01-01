# Langsamer Edit, 74 BPM: Kick und Snare im Wechsel alle 0,81 s, alle Szenen aus einem einzigen Clip. Zeiten = gemessene Schlaege in der Aufnahme
import json,os
T0,FPS=.78,30
# Schlag, Clip, erstes Quellbild, letztes erlaubtes Quellbild
Q=[(0.8, 'clip', 175, 191), (1.56, 'clip', 111, 131), (2.39, 'clip', 367, 385), (3.2, 'clip', 387, 409), (4.02, 'clip', 237, 254), (4.84, 'clip', 193, 218), (5.66, 'clip', 154, 173), (6.46, 'clip', 338, 351), (7.27, 'clip', 290, 308), (8.06, 'clip', 410, 427), (8.9, 'clip', 83, 109), (9.71, 'clip', 30, 51), (10.53, 'clip', 273, 289), (11.33, 'clip', 134, 152), (12.15, 'clip', 447, 479), (13.76, 'clip', 428, 445), (14.56, 'clip', 255, 268), (15.38, 'clip', 57, 81)]
TEMPO=.78                       # alle Szenen laufen in Zeitlupe
K_=len(Q); DROP=8; STOPP=16.95; ENDE=round((STOPP-T0)*30); N=ENDE+60
fr=lambda t:max(0,round((t-T0)*FPS+1e-6))
BEAT=[0]+[fr(q[0]) for q in Q[1:]]
FRUEH={1:2,3:1,5:2,7:1,9:2,11:2,13:1,17:2}    # Wischer beginnen frueher, damit das neue Bild AUF dem Schlag klar dasteht
CUT=[b-FRUEH.get(k,0) for k,b in enumerate(BEAT)]+[ENDE]
KICK={}
HERE=os.path.dirname(os.path.abspath(__file__)); _e=HERE+'/einzig.json'; EIN=json.load(open(_e)) if os.path.exists(_e) else {}
def zeile(w,ende,g=86,x=.5,y=.915):     # jedes Wort steht fertig da, wenn es gesungen wird
    r=[]; vor=0
    for n,(a,z) in enumerate(w): d=.12 if n==0 else min(.22,max(.10,.045*len(a))); b=max(vor,z+.02-d); r.append((a,b,z+.02-b if z+.02-b>.05 else .06))
    return r,ende,g,x,y
TEXT=[zeile(*z) for z in json.load(open(HERE+'/worte.json'))]      # der Songtext liegt nicht im Repo
