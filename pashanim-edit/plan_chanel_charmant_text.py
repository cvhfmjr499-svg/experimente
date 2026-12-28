# "chanel charmant" im Stil des ersten Edits: Riesenschrift hinter der Person, Farbplakate, 3D-Karten, kleine Zeilen. Nur harte Schnitte, nur der Song.
# Wortzeiten: zeiten2.json (gemessen an der getrennten Stimme, Sekunden im Song). z(i) = Bild, auf dem Wort i beginnt
import os,json,math
D=os.environ.get('MATERIAL','material')+'/'; E2=D+'z/'
CACHE=D+'szenen'; CLIPS=D+'clips/'; MV=D+'mv/video.mp4'; BILDER=E2+'bilder/'; OBJEKTE=E2+'obj/'; MODELL=D+'u2h.onnx'
SONG=E2+'song.m4a'; START=9.55; SONG_ENDE=34.88-START; BEAT=E2+'beat.wav'; BEAT_AB=0; EFFEKTE=False; PEGEL=.60; LAUTER=8.4; GRENZE=.79
BPM=96; FPS=24000/1001; RATE='24000/1001'; HEBEN=True; B=60/BPM; ICH=os.environ.get('NAME_IM_VIDEO','name')
Z=json.load(open(E2+'zeiten2.json')); r=lambda s:math.floor((s-START)*FPS+1e-6)/FPS; z=lambda i:r(Z[i]['start'])
def sz(t,clip=None,von=0,**k): return dict(ab=t/B,**(dict(clip=clip,von=von) if clip else {}),**k)
m=lambda t,von,**k:sz(t,'MV',von,**k); foto=lambda t,n,**k:sz(t,'B:'+n,**k); ding=lambda t,n,grund,**k:sz(t,look='objekt',ding=n,grund=grund,wie=k)
wo=lambda *i:[(z(n),Z[n]['wort']) for n in i]
OUT=r(35.31); SCHLUSS=r(37.60); LAENGE=(SCHLUSS+.25)/B; r2=r(14.22)
hb=238/FPS; ob=643/FPS      # Schnitte im Beat ohne neues Wort
P=lambda t,von,grund,v,**k:m(t,von,look='poster',versatz=v,farben=[(0,grund)],**k)
SZENEN=[      # alles aus dem Musikvideo, einzige Karte ist der Anruf
 m(0,2128), P(z(2),1861,'rot',.18), m(z(4),2650), m(z(6),2595,dunkler=.7), m(z(8),688), m(z(10),2004),
 m(z(11),371), m(z(14),1875,dunkler=.75), m(z(16),845), m(z(17),2277), m(z(19),887,dunkler=.7), P(r2,1584,'gelb',-.31,tempo=.75),
 m(z(20),388,dunkler=.6), m(z(22),1402), m(z(24),2850,eng=1.18), P(z(26),701,'gruen',.12),
 m(z(27),1703), m(z(29),1833,dunkler=.6), sz(z(30),look='objekt',ding='handy',grund='weiss',wie=dict(x=.70,y=.54,h=.98,ry=-17,dreh=2)),
 m(z(33),750), m(z(35),2661), m(z(36),1282,maske='hell',ziel=.1), m(hb,1241,dunkler=.7),
 m(z(37),814), m(z(39),2162), m(z(40),85,dunkler=.65), m(z(43),201), m(z(46),1661,dunkler=.5),
 m(z(47),662,eng=1.2), m(z(50),1437), m(z(52),2766,look='super8',eng=1.5), m(z(55),2471), P(z(58),2615,'blau',-.27),
 m(z(59),224), m(z(62),463,dunkler=.6), m(z(66),2216,eng=1.0),
 m(z(71),2182,dunkler=.65), m(z(72),1293,dunkler=.6), m(z(74),1135,dunkler=.7), m(z(76),2291,look='fischauge'), P(z(78),1989,'gelb',.2),
 m(z(81),135), m(z(85),918,dunkler=.6), m(z(87),865), m(z(90),2739,eng=1.42),
 m(z(94),163,dunkler=.6), m(z(95),181,dunkler=.6), m(z(96),2071), m(z(98),2563), m(z(101),1568),
 m(OUT,536,eng=1.04), m(ob,342), sz(SCHLUSS,look='wort',text='.',farben=('schwarz','schwarz'))]
H=dict(hinter=True); S=dict(schatten=1); rot=dict(c='rot',**H)
def w(t,bis,text,b,**k): return dict(t=t,bis=bis,text=text,b=b,**k)
def zeile(von,nach,bis,b,**k): return dict(t=z(von),bis=bis,text=' '.join(Z[n]['wort'] for n in range(von,nach+1)),wann=[z(n) for n in range(von,nach+1)],b=b,art='fest',**{'schatten':1,**k})
flach=dict(h=.13,b=.84,y=.83,art='breit',schatten=1)
def fl(t,bis,text,**k): return dict(t=t,bis=bis,text=text,**{**flach,**k})
glatt=dict(c='schwarz',schatten=0)
TEXTE=[
 zeile(0,1,z(2),.34,y=.82), w(z(2),z(4),'X',.50,x=.26,h=.98,c='schwarz',**H), zeile(3,3,z(4),.12,x=.26,y=.86),
 zeile(4,5,z(6),.40,y=.84), w(z(6),z(8),'RAUCH',.98,h=.80,**H), w(z(7),z(8),'EIN',.16,y=.86,art='fest',**S),
 zeile(8,9,z(10),.30,y=.84), fl(z(10),z(11),'ACTIVATED',b=.90),
 zeile(11,12,z(13),.36,y=.84), fl(z(13),z(14),'FREUND',b=.66), w(z(14),z(16),'REISS',.40,x=.21,h=.86,**rot), w(z(15),z(16),'DICH',.37,x=.805,h=.86,**rot), fl(z(16),z(17),'ZUSAMMEN'),
 zeile(17,18,z(19),.40,y=.90), w(z(19),r2,'ESCA',.98,h=.62,y=.5), w(r2,z(20),'LATED',.56,x=.71,h=.98,c='blau',**H),
 w(z(20),z(21),'IN',.50,h=.90,**H), w(z(21),z(22),'CHANEL',.98,h=.90,**H), zeile(22,22,z(23),.18,y=.84), fl(z(23),z(24),'CHARMANT',b=.94,h=.20,y=.84),
 zeile(24,25,z(26),.40,x=.54,y=.82), w(z(26),z(27),'EFENDI',.52,x=.275,h=.98,c='schwarz',**H),
 zeile(27,28,z(29),.42,y=.84), w(z(29),z(30),'GELD',.70,x=.36,h=.90,**H), zeile(30,32,z(33),.40,x=.27,y=.5,**glatt),
 zeile(33,34,z(35),.34,x=.28,y=.82), w(z(35),z(36),'TRAP',.98,h=.80,**S), w(z(36),z(37),'HANDY',.98,h=.94,**H),
 zeile(37,38,z(39),.50,y=.82), fl(z(39),z(40),'RAUCHERSTRAFE',b=.94,y=.85), zeile(40,41,z(42),.36,y=.84), w(z(42),z(43),'KAFA',.98,h=.90,**rot),
 zeile(43,44,z(45),.28,y=.84), fl(z(45),z(46),'HYATT',b=.70), w(z(46),z(47),'AUS',.98,h=.98,**H),
 zeile(47,49,z(50),.44,x=.34,y=.82), zeile(50,50,z(51),.14,y=.5), w(z(51),z(52),'ZUG',.98,h=.94,c='schwarz',**H), zeile(52,54,z(55),.48,x=.53,y=.84),
 zeile(55,56,z(57),.32,y=.84), fl(z(57),z(58),'DRYTEKK'), w(z(58),z(59),'RAUCH',.56,x=.70,h=.98,**H),
 zeile(59,60,z(61),.40,y=.84), fl(z(61),z(62),'BEAT',b=.62,h=.20), zeile(62,64,z(65),.50,y=.84), w(z(65),z(66),'STUNDE',.98,h=.98,**H),
 zeile(66,68,z(69),.50,y=.42), zeile(69,70,z(71),.36,y=.42),
 w(z(71),z(72),'FREESTYLE',.98,h=.84,**H), zeile(72,72,z(73),.14,y=.84), w(z(73),z(74),'SHABAB',.98,h=.46,y=.25,**rot), zeile(74,74,z(75),.26,y=.84), w(z(75),z(76),'PART',.98,h=.90,**H),
 zeile(76,77,z(78),.30,y=.5), w(z(78),z(81),'SCHREIB',.50,x=.265,h=.74,y=.39,c='blau',**H), zeile(79,80,z(81),.34,x=.24,y=.89,**glatt),
 zeile(81,84,z(85),.62,y=.84), zeile(85,85,z(86),.14,y=.84), w(z(86),z(87),'PARTY',.98,h=.90,**rot), zeile(87,89,z(90),.54,y=.82),
 zeile(90,91,z(92),.34,y=.84), w(z(92),z(93),'SCHEISSE',.98,h=.70), w(z(93),z(94),'AUS',.98,h=.94),
 w(z(94),z(96),'26',.90,h=.94,**rot), fl(z(95),z(96),'JAHRE',b=.60),
 zeile(96,96,z(97),.32,y=.84), fl(z(97),z(98),'STRASSE',b=.72), zeile(98,100,z(101),.60,y=.84), w(z(101),OUT,'HAUS',.98,h=.90),
 w(OUT,SCHLUSS,ICH,.96,h=.28,y=.83,c='rot',weg=False)]
for e in TEXTE:
    if e.get('f','V')=='V': e['text']=e['text'].replace('ß','ss').upper()
