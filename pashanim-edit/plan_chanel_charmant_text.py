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
SZENEN=[
 m(0,2128), foto(z(2),'p_15',look='poster',y=.12,versatz=.21,farben=[(0,'rot')]), m(z(4),2650), m(z(6),2595,dunkler=.7),
 sz(z(8),look='schalter',an=z(10)),
 m(z(11),371), m(z(14),1875,dunkler=.75), m(z(16),845), foto(z(17),'p_468',y=.22,person=False), foto(z(19),'w_feuer_2',y=.55,person=False), foto(r2,'p_513',look='poster',y=.12,versatz=-.27,farben=[(0,'gelb')]),
 ding(z(20),'flakon','weiss',x=.5,y=.50,h=.93), foto(z(22),'p_603',y=.62,person=False), m(z(24),2850,eng=1.18), foto(z(26),'w_efendi_9',look='poster',y=.14,versatz=.27,farben=[(0,'gruen')]),
 foto(z(27),'p_317',y=.6,person=False), ding(z(29),'geld','schwarz',x=.83,y=.52,h=.94,dreh=6), sz(z(30),look='objekt',ding='handy',grund='weiss',wie=dict(x=.70,y=.54,h=.98,ry=-17,dreh=2)),
 m(z(33),750), foto(z(35),'p_634',y=.762,person=False), ding(z(36),'nokia','gelb',x=.5,y=.56,h=.62,dreh=-6),
 m(z(37),814), ding(z(39),'verbot','gelb',x=.5,y=.42,h=.66,ry=-14), foto(z(40),'p_450',y=.5,dunkler=.6), foto(z(43),'w_hyatt_0',y=.5,person=False), m(z(46),1661,dunkler=.5),
 foto(z(47),'w_frau_0',y=.6,person=False), foto(z(50),'w_sbahn_9',y=.6,person=False,look='super8'), foto(z(52),'p_118',y=.35), foto(z(55),'p_410',y=.7,person=False), foto(z(58),'p_463',look='poster',y=.08,versatz=-.20,farben=[(0,'blau')]),
 foto(z(59),'p_557',look='chat',y=.72,person=False,wer='beat_96bpm.wav',woerter=[wo(59,60),wo(61)]), ding(z(62),'uhr','rot',x=.5,y=.44,h=.74), sz(z(66),look='notiz',titel='chanel charmant',woerter=[wo(66,67,68),wo(69,70)]),
 foto(z(71),'p_180',y=.16,dunkler=.6), foto(z(72),'p_649',y=.62,dunkler=.75), foto(z(74),'p_415',y=.4,dunkler=.7), m(z(76),2291,look='fischauge'), foto(z(78),'p_23',look='poster',y=.35,versatz=.33,farben=[(0,'gelb')]),
 sz(z(81),look='player',cover=E2+'cover2.png',titel='chanel charmant',name='Pashanim',p=.24,woerter=[wo(81,82),wo(83,84)]), foto(z(85),'p_280',y=.35,dunkler=.65), m(z(87),1241), sz(z(90),look='regler',an=z(92)),
 sz(z(94),look='nummer'), foto(z(95),'p_605',look='poster',y=.30,versatz=.24,farben=[(0,'rot')]), m(z(96),2071), foto(z(97),'p_368',person=False), foto(z(98),'w_nkz_7',y=.0,maske='himmel'),
 foto(OUT,'p_306',y=.50), sz(SCHLUSS,look='wort',text='.',farben=('schwarz','schwarz'))]
H=dict(hinter=True); S=dict(schatten=1); rot=dict(c='rot',**H)
def w(t,bis,text,b,**k): return dict(t=t,bis=bis,text=text,b=b,**k)
def zeile(von,nach,bis,b,**k): return dict(t=z(von),bis=bis,text=' '.join(Z[n]['wort'] for n in range(von,nach+1)),wann=[z(n) for n in range(von,nach+1)],b=b,art='fest',**{'schatten':1,**k})
flach=dict(h=.13,b=.84,y=.83,art='breit',schatten=1)
def fl(t,bis,text,**k): return dict(t=t,bis=bis,text=text,**{**flach,**k})
glatt=dict(c='schwarz',schatten=0)
TEXTE=[
 zeile(0,1,z(2),.34,y=.82), w(z(2),z(4),'X',.50,x=.26,h=.98,c='schwarz',**H), zeile(3,3,z(4),.12,x=.26,y=.86),
 zeile(4,5,z(6),.40,y=.84), w(z(6),z(8),'RAUCH',.98,h=.80,**H), w(z(7),z(8),'EIN',.16,y=.86,art='fest',**S),
 zeile(8,9,z(10),.30,y=.84,**glatt), fl(z(10),z(11),'ACTIVATED',b=.90,y=.84,**glatt),
 zeile(11,12,z(13),.36,y=.84), fl(z(13),z(14),'FREUND',b=.66), w(z(14),z(16),'REISS',.40,x=.21,h=.86,**rot), w(z(15),z(16),'DICH',.37,x=.805,h=.86,**rot), fl(z(16),z(17),'ZUSAMMEN'),
 zeile(17,18,z(19),.40,y=.90), w(z(19),r2,'ESCA',.98,h=.62,y=.5), w(r2,z(20),'LATED',.60,x=.68,h=.98,c='blau',**H),
 w(z(20),z(21),'IN',.50,h=.98,c='schwarz',**H), w(z(21),z(22),'CHANEL',.98,h=.86,c='schwarz',**H), zeile(22,22,z(23),.18,y=.84), fl(z(23),z(24),'CHARMANT',b=.94,h=.20,y=.84),
 zeile(24,25,z(26),.40,x=.54,y=.82), w(z(26),z(27),'EFENDI',.52,x=.275,h=.98,c='schwarz',**H),
 zeile(27,28,z(29),.42,y=.84), w(z(29),z(30),'GELD',.70,x=.37,h=.98,c='gruen',**H), zeile(30,32,z(33),.40,x=.27,y=.5,**glatt),
 zeile(33,34,z(35),.34,x=.28,y=.82), w(z(35),z(36),'TRAP',.62,h=.20,y=.87,**S), w(z(36),z(37),'HANDY',.98,h=.98,c='blau',**H),
 zeile(37,38,z(39),.50,y=.82), fl(z(39),z(40),'RAUCHERSTRAFE',b=.94,y=.88,**glatt), zeile(40,41,z(42),.36,y=.84), w(z(42),z(43),'KAFA',.98,h=.90,**rot),
 zeile(43,44,z(45),.28,y=.84), fl(z(45),z(46),'HYATT',b=.70), w(z(46),z(47),'AUS',.98,h=.98,**H),
 zeile(47,49,z(50),.44,x=.34,y=.82), zeile(50,50,z(51),.14,x=.56,y=.5), w(z(51),z(52),'ZUG',.52,h=.72,x=.56,y=.5), zeile(52,54,z(55),.48,x=.60,y=.86),
 zeile(55,56,z(57),.32,y=.84), fl(z(57),z(58),'DRYTEKK'), w(z(58),z(59),'RAUCH',.56,x=.70,h=.98,**H),
 zeile(62,64,z(65),.50,y=.91), w(z(65),z(66),'STUNDE',.98,h=.98,**H),
 w(z(71),z(72),'FREESTYLE',.98,h=.84,**H), zeile(72,72,z(73),.14,x=.34,y=.88), w(z(73),z(74),'SHABAB',.98,h=.46,y=.25,**rot), zeile(74,74,z(75),.26,y=.84), w(z(75),z(76),'PART',.98,h=.90,**H),
 zeile(76,77,z(78),.30,y=.5), w(z(78),z(81),'SCHREIB',.50,x=.265,h=.74,y=.39,c='blau',**H), zeile(79,80,z(81),.34,x=.24,y=.89,**glatt),
 zeile(85,85,z(86),.14,y=.84), w(z(86),z(87),'PARTY',.98,h=.90,**rot), zeile(87,89,z(90),.54,y=.82),
 zeile(90,91,z(92),.34,x=.32,y=.36), w(z(92),z(94),'SCHEISSE',.52,h=.30,x=.32,y=.56,art='breit'), w(z(93),z(94),'AUS',.24,x=.32,y=.80,art='fest'),
 w(z(94),z(95),'26',.66,h=.66,f='N',y=.5), w(z(95),z(96),'26',.42,x=.24,h=.72,y=.38,**H), w(z(95),z(96),'JAHRE',.30,x=.18,h=.17,y=.88,**H),
 zeile(96,96,z(97),.32,y=.84), fl(z(97),z(98),'STRASSE',b=.72), zeile(98,100,z(101),.60,y=.88), w(z(101),OUT,'HAUS',.98,h=.46,y=.25,**H),
 w(OUT,SCHLUSS,ICH,.96,h=.28,y=.83,c='rot',weg=False)]
for e in TEXTE:
    if e.get('f','V')=='V': e['text']=e['text'].replace('ß','ss').upper()
