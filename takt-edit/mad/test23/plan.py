# Test 22: Er ist im ersten Bild, gemischte Uebergaenge (Grunge, Wackeln und Einrasten, Negativ, nur die Person in Farbe), Startknopf, Auto wischt die naechste Szene herein, ein Kopf an vier Orten, Taxi vom Tag in die Nacht, Stange, Licht aus, Tueren zu. (Schlag von, bis, Clip, Startbild, Tempo: 1 = Echtzeit)
import json,os
T0,DT=.44,.42857
fr=lambda j:0 if j<0 else round((T0+DT*j)*30)
MAD=[(102,113,122,132,142),(307,322,335,347,354)]      # gesungenes "mad": der laufende Clip stottert
M1,M2=6,22      # der Clip laeuft schon, bevor das erste mad kommt, und haengt dann auf jedem mad kurz fest
P=[(-1,0,'schau-dior',86,1),(0,2,'schau-dior',99,1),(2,3,'schau-hochhaus',19,1),(3,4,'sportwagen-tag',220,1),(4,5,'sportwagen-tag',414,1),(5,M1,'sportwagen-tag',329,1),(M1,11,'pferd',187,1),
(11,13,'monaco-yacht',233,.85),(13,14,'segelsprung',126,1),(14,14.5,'monaco-yacht',198,1),(14.5,15,'monaco-yacht',289,1),(15,15.5,'ubahn-newyork',84,1),(15.5,16,'feuerwehr',206,1),(16,18,'laufen-anzug',112,1),(18,20,'ubahn-newyork',276,1),(20,21,'feuerwehr',160,1),
(21,22,'feuerwehr',26,1),(M2,27,'morgenroutine',515,1),(27,29,'morgenroutine',598,.9)]
# echte Bilder je Clip: doppelte Bilder aus der Quelle sind ausgelassen, damit nichts ruckelt (einzig.py)
_e=os.path.join(os.path.dirname(os.path.abspath(__file__)),'einzig.json'); EIN=json.load(open(_e)) if os.path.exists(_e) else {}
TAKT=dict(pferd=.8)      # Quelle mit 24 Bildern/s
def takt(p):
    L=EIN[p[2]][str(p[3])]; return TAKT.get(p[2],5/6 if len(L)<(L[-1]-L[0]+1)*.9 else 1)      # Quelle mit 25 echten Bildern/s laeuft in 5/6, sonst waere sie zu schnell
def dauer(p): a,b=p[:2]; return next((max(y-x for x,y in zip(g,g[1:])) for g in MAD if g[0]==fr(a)),fr(b)-fr(a))
def quell(p):
    a,b,c,q,s=p; return EIN[c][str(q)][:int(dauer(p)*s*takt(p))+(9 if p[3]==26 else 4)]
