# Test 12: Schnitte auf den gemessenen Trommeln (auch 1,5 / 17,5 / 20,5), eine kleine Geschichte vom Anziehen bis zum Aufzug. (Schlag von, bis, Clip, Startbild, Tempo: 1 = Echtzeit)
import json,os
T0,DT=.44,.42857
fr=lambda j:0 if j<0 else round((T0+DT*j)*30)
MAD=[(102,113,122,132,142),(307,322,335,347,354)]      # gesungenes "mad": derselbe Clip faengt jedes Mal von vorn an
M1,M2=[round((g[0]/30-T0)/DT,3) for g in MAD]
P=[(-1,0,'morgenroutine',455,1),(0,1.5,'schau-hochhaus',11,1),(1.5,2,'sportwagen-tag',296,1),(2,3,'sportwagen-tag',410,1),(3,4,'sportwagen-tag',330,1),(4,5,'sportwagen-tag',362,1),(5,M1,'pferd',14,1),(M1,11,'pferd',187,1),
(11,13,'monaco-yacht',233,.85),(13,14,'segelsprung',126,1),(14,15,'monaco-yacht',198,1),(15,16,'eiffelturm',778,1),(16,17.5,'ubahn-newyork',125,1),(17.5,18,'ubahn-newyork',220,1),(18,20,'ubahn-newyork',276,1),(20,20.5,'feuerwehr',206,1),(20.5,21,'feuerwehr',160,1),
(21,22,'feuerwehr',26,1),(22,M2,'morgenroutine',546,1),(M2,27,'morgenroutine',515,1),(27,29,'morgenroutine',598,.9)]
# echte Bilder je Clip: doppelte Bilder aus der Quelle sind ausgelassen, damit nichts ruckelt (einzig.py)
_e=os.path.join(os.path.dirname(os.path.abspath(__file__)),'einzig.json'); EIN=json.load(open(_e)) if os.path.exists(_e) else {}
TAKT=dict(pferd=.8)      # Quelle mit 24 Bildern/s
def takt(p):
    L=EIN[p[2]][str(p[3])]; return TAKT.get(p[2],5/6 if len(L)<(L[-1]-L[0]+1)*.9 else 1)      # Quelle mit 25 echten Bildern/s laeuft in 5/6, sonst waere sie zu schnell
def dauer(p): a,b=p[:2]; return next((max(y-x for x,y in zip(g,g[1:])) for g in MAD if g[0]==fr(a)),fr(b)-fr(a))
def quell(p):
    a,b,c,q,s=p; return EIN[c][str(q)][:int(dauer(p)*s*takt(p))+(9 if p[3]==26 else 4)]
