# "chanel charmant" als Mix: unser Stil (Riesenschrift, Farbplakate) plus Tricks aus seinen eigenen Videos: Spiegelungen, Wort-Stapel, geteilte Bilder.
# Material: seine Musikvideos in pv/ (bleiben, sommer, wasser, jackson, sitza, augen, a2000, lounge) und liegen bleiben (MV)
# Wortzeiten: zeiten2.json (gemessen an der getrennten Stimme, Sekunden im Song). z(i) = Bild, auf dem Wort i beginnt
import os,json,math
D=os.environ.get('MATERIAL','material')+'/'; E2=D+'z/'
CACHE=D+'szenen'; CLIPS=D+'pv/'; MV=D+'mv/video.mp4'; BILDER=E2+'bilder/'; OBJEKTE=E2+'obj/'; MODELL=D+'u2h.onnx'
SONG=E2+'song.m4a'; START=9.55; SONG_ENDE=34.88-START; BEAT=E2+'beat.wav'; BEAT_AB=0; EFFEKTE=False; PEGEL=.60; LAUTER=8.4; GRENZE=.79
BPM=96; FPS=24000/1001; RATE='24000/1001'; HEBEN=True; B=60/BPM; ICH=os.environ.get('NAME_IM_VIDEO','name')
Z=json.load(open(E2+'zeiten2.json')); r=lambda s:math.floor((s-START)*FPS+1e-6)/FPS; z=lambda i:r(Z[i]['start'])
def sz(t,clip=None,von=0,**k): return dict(ab=t/B,**(dict(clip=clip,von=von) if clip else {}),**k)
m=lambda t,von,**k:sz(t,'MV',von,**k); foto=lambda t,n,**k:sz(t,'B:'+n,**k); ding=lambda t,n,grund,**k:sz(t,look='objekt',ding=n,grund=grund,wie=k)
wo=lambda *i:[(z(n),Z[n]['wort']) for n in i]
OUT=r(35.31); SCHLUSS=r(37.60); LAENGE=(SCHLUSS+.25)/B; r2=r(14.22)
hb=238/FPS; ob=643/FPS; ht=192/FPS
v=lambda t,clip,von,**k:sz(t,clip,von,**k)
P=lambda t,clip,von,grund,ver,**k:sz(t,clip,von,look='poster',versatz=ver,farben=[(0,grund)],**k)
SZENEN=[
 v(0,'wasser',1345), P(z(2),'wasser',1886,'rot',.24), m(z(4),2650), v(z(6),'bleiben',80,dunkler=.7), m(z(8),688), v(z(10),'augen',922),
 v(z(11),'sitza',1098), v(z(14),'wasser',1389,dunkler=.7), m(z(16),845), v(z(17),'sitza',1160), v(z(19),'lounge',602), P(r2,'jackson',1352,'gelb',-.25),
 m(z(20),388,dunkler=.6), m(z(22),1402), v(z(24),'sitza',2128), P(z(26),'MV',701,'gruen',.12),
 m(z(27),1703), v(z(29),'bleiben',2179,dunkler=.6), sz(z(30),look='objekt',ding='handy',grund='weiss',wie=dict(x=.70,y=.54,h=.98,ry=-17,dreh=2)),
 m(z(33),750), v(z(35),'augen',382,dunkler=.6), v(z(36),'jackson',1448,dunkler=.6), m(hb,1241,dunkler=.7),
 v(z(37),'wasser',1122), m(z(39),2162), m(z(40),85,dunkler=.65), v(z(43),'sommer',3018), m(z(46),1661,dunkler=.5),
 m(z(47),662,eng=1.2), m(z(50),1437), v(z(52),'jackson',1100), m(z(55),2471), P(z(58),'MV',944,'blau',-.22),
 v(z(59),'augen',800,tempo=.72), v(z(62),'sommer',2822), v(z(65),'sommer',2688), m(z(66),2216,eng=1.0),
 v(z(71),'augen',2546,dunkler=.6), m(z(72),1293,dunkler=.6), v(z(74),'jackson',2022,tempo=.78,dunkler=.7), v(z(76),'jackson',1127), P(z(78),'MV',1989,'gelb',.2),
 v(z(81),'jackson',1277), v(z(85),'augen',1244), m(z(87),865), v(z(90),'sommer',2380,tempo=.72),
 v(z(94),'wasser',648,tempo=.84,dunkler=.6), m(z(95),181,dunkler=.6), v(z(96),'jackson',651), m(z(98),2563), sz(z(101),clip='3',teile=[('sitza',1811),('jackson',1840),('lounge',1222)],tempo=.8),
 m(OUT,536,eng=1.04), v(ob,'augen',2515,tempo=.84), sz(SCHLUSS,look='wort',text='.',farben=('schwarz','schwarz'))]
H=dict(hinter=True); S=dict(schatten=1); rot=dict(c='rot',**H)
def w(t,bis,text,b,**k): return dict(t=t,bis=bis,text=text,b=b,**k)
def zeile(von,nach,bis,b,**k): return dict(t=z(von),bis=bis,text=' '.join(Z[n]['wort'] for n in range(von,nach+1)),wann=[z(n) for n in range(von,nach+1)],b=b,art='fest',**{'schatten':1,**k})
flach=dict(h=.13,b=.84,y=.83,art='breit',schatten=1)
def fl(t,bis,text,**k): return dict(t=t,bis=bis,text=text,**{**flach,**k})
def stapel(bis,*L,**k): return [dict(t=z(n),bis=bis,text=Z[n]['wort'],x=x+b/2,y=y+h/2,b=b,h=h,art='unscharf',**k) for n,x,y,b,h in L]      # Wort, links, oben, Breite, Hoehe
glatt=dict(c='schwarz',schatten=0)
TEXTE=[
 zeile(0,1,z(2),.34,y=.82), w(z(2),z(4),'X',.46,x=.24,h=.98,c='schwarz',**H), zeile(3,3,z(4),.12,x=.26,y=.86),
 zeile(4,5,z(6),.40,y=.84), w(z(6),z(8),'RAUCH',.98,h=.80,**H), w(z(7),z(8),'EIN',.16,y=.86,art='fest',**S),
 zeile(8,9,z(10),.30,y=.84), fl(z(10),z(11),'ACTIVATED',b=.94,h=.20,y=.80),
 *stapel(z(14),(11,.05,.50,.20,.20),(12,.27,.58,.13,.12),(13,.05,.72,.56,.17)), w(z(14),z(16),'REISS',.40,x=.21,h=.86,**rot), w(z(15),z(16),'DICH',.37,x=.805,h=.86,**rot), fl(z(16),z(17),'ZUSAMMEN'),
 zeile(17,18,z(19),.40,y=.86), w(z(19),r2,'ESCA',.98,h=.62,y=.5), w(r2,z(20),'LATED',.56,x=.71,h=.98,c='blau',**H),
 w(z(20),z(21),'IN',.50,h=.90,**H), w(z(21),z(22),'CHANEL',.98,h=.44,y=.70), zeile(22,22,z(23),.14,y=.84), fl(z(23),z(24),'CHARMANT',b=.94,h=.20,y=.82),
 zeile(24,25,z(26),.46,y=.5), w(z(26),z(27),'EFENDI',.52,x=.275,h=.98,c='schwarz',**H),
 zeile(27,28,z(29),.42,y=.84), w(z(29),z(30),'GELD',.98,h=.46,y=.74), zeile(30,32,z(33),.40,x=.27,y=.5,**glatt),
 zeile(33,34,z(35),.34,x=.28,y=.82), w(z(35),z(36),'TRAP',.98,h=.90,**H), w(z(36),z(37),'HANDY',.98,h=.94,**H),
 zeile(37,38,z(39),.50,y=.82), fl(z(39),z(40),'RAUCHERSTRAFE',b=.94,y=.85), zeile(40,41,z(42),.36,y=.84), w(z(42),z(43),'KAFA',.98,h=.90,**rot),
 zeile(43,44,z(45),.28,y=.84), fl(z(45),z(46),'HYATT',b=.70), w(z(46),z(47),'AUS',.98,h=.50,y=.72),
 zeile(47,49,z(50),.44,y=.84), zeile(50,50,z(51),.14,y=.84), w(z(51),z(52),'ZUG',.98,h=.94,c='schwarz',**H), zeile(52,54,z(55),.48,y=.84),
 zeile(55,56,z(57),.32,y=.84), fl(z(57),z(58),'DRYTEKK'), w(z(58),z(59),'RAUCH',.56,x=.70,h=.98,**H),
 zeile(59,60,z(61),.40,y=.84), fl(z(61),z(62),'BEAT',b=.62,h=.20,y=.80), zeile(62,64,z(65),.50,y=.84), w(z(65),z(66),'STUNDE',.98,h=.34,y=.78),
 *stapel(z(71),(66,.05,.30,.13,.17),(67,.05,.49,.10,.13),(68,.16,.49,.36,.20),(69,.05,.71,.15,.20),(70,.22,.73,.30,.18)),
 w(z(71),z(72),'FREESTYLE',.98,h=.84,**H), zeile(72,72,z(73),.14,y=.84), w(z(73),z(74),'SHABAB',.98,h=.46,y=.25,**rot), zeile(74,74,z(75),.26,y=.84), w(z(75),z(76),'PART',.66,x=.34,h=.90,**H),
 zeile(76,77,z(78),.30,y=.5), w(z(78),z(81),'SCHREIB',.50,x=.265,h=.74,y=.39,c='blau',**H), zeile(79,80,z(81),.34,x=.24,y=.89,**glatt),
 *stapel(z(85),(81,.05,.32,.10,.26),(82,.16,.42,.17,.16),(83,.05,.62,.28,.12),(84,.05,.77,.28,.18)), zeile(85,85,z(86),.14,y=.84), w(z(86),z(87),'PARTY',.98,h=.46,y=.74), zeile(87,89,z(90),.54,y=.82),
 *stapel(z(94),(90,.05,.40,.20,.20),(91,.27,.47,.10,.13),(92,.05,.62,.50,.20),(93,.05,.84,.50,.11)),
 w(z(94),z(96),'26',.90,h=.94,**rot), fl(z(95),z(96),'JAHRE',b=.60),
 zeile(96,96,z(97),.32,y=.84), fl(z(97),z(98),'STRASSE',b=.72), zeile(98,100,z(101),.60,y=.84), w(z(101),OUT,'HAUS',.98,h=.90),
 w(OUT,SCHLUSS,ICH,.96,h=.28,y=.83,c='rot',weg=False)]
for e in TEXTE:
    if e.get('f','V')=='V': e['text']=e['text'].replace('ß','ss').upper()
# Vorlauf: der Text kommt mit Schwung oder aus der Unschaerfe. Damit man ihn liest, wenn das Wort gesprochen wird, startet seine Bewegung 1 bis 2 Bilder frueher.
# Beginnt mit dem Wort auch die Szene, bleibt er bis zum Schnitt unsichtbar (ab) und ist im ersten Bild schon mitten in der Bewegung
CUT={round(s['ab']*B*FPS) for s in SZENEN}
for e in TEXTE:
    v0=(1 if e.get('art')=='fest' else 2)/FPS; e['ab']=e['t'] if round(e['t']*FPS) in CUT else e['t']-v0; e['t']-=v0
    if 'wann' in e: e['wann']=[t-v0 for t in e['wann']]
FRUEH={round((e['t']+(1 if e.get('art')=='fest' else 2)/FPS)*FPS):e['ab'] for e in TEXTE}      # wer Platz macht, geht genauso viel frueher, sonst liegen zwei Texte uebereinander
for e in TEXTE: e['bis']=min(e['bis'],FRUEH.get(round(e['bis']*FPS),e['bis']))
