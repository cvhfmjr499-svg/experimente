# "liegen bleiben freestyle": 8 Takte, 102 bpm, nur harte Schnitte und nur der Song.
# zeiten.json (gemessen an der getrennten Stimme) ist die einzige Quelle fuer die Woerter: z(i) = Bild, auf dem Wort i beginnt
import os,json,math
D=os.environ.get('MATERIAL','material')+'/'
CACHE=D+'szenen'; CLIPS=D+'clips/'; MV=D+'mv/video.mp4'; MODELL=D+'u2h.onnx'; SONG=MV; START=47.12; SONG_ENDE=19.15; BEAT=D+'beat2.wav'; BEAT_AB=60; EFFEKTE=False; PEGEL=.60; LAUTER=6.5
BPM=102; FPS=24000/1001; RATE='24000/1001'; HEBEN=True; B=60/BPM; ICH=os.environ.get('NAME_IM_VIDEO','name')
Z=json.load(open(D+'zeiten.json')); z=lambda i:math.floor(Z[i]['start']*FPS+1e-6)/FPS; T=lambda s:round(s*4)/4*B   # T = Schlag
def sz(t,clip=None,von=0,**k): return dict(ab=t/B,**(dict(clip=clip,von=von) if clip else {}),**k)
m=lambda t,von,**k:sz(t,'MV',von,**k); wo=lambda *i:[(z(n),Z[n]['wort']) for n in i]
SZENEN=[
 m(0,2341), m(T(1),181),
 m(z(5),2213,look='chat',eng=1.0,wer=ICH,woerter=[wo(5,6),wo(7,8,9,10)]),
 m(T(4),341,ziel=.36), sz(z(15),look='wecker',woerter=wo(15,16,17)),
 m(z(18),506,eng=1.1,dunkler=.5), m(T(8),902,dunkler=.6),
 m(z(26),1703,look='poster',farben=[(0,'gruen'),(5.755,'gelb')]), m(z(27),1833), m(z(29),2563),
 m(T(12),2838,look='super8',eng=1.36), m(z(31),1427),
 sz(z(34),look='linie',linie=('U6',('Alt-Mariendorf','Alt-Tegel'),'u6')), m(z(35),1322), sz(z(36),look='linie',linie=('U7',('Rudow','Rathaus Spandau'),'u7')),
 m(z(37),1339), m(T(16),1483,dunkler=.55),
 sz(T(17),'can-tankstelle',318,eng=1.3,y=.25), m(z(42),2766,look='super8',eng=1.5), m(T(20),790),
 sz(z(47),look='beleg',wer=ICH), m(z(51),163), m(z(52),2670), m(z(54),1401,dunkler=.6),
 sz(z(56)+.16,look='player',cover=D+'cover.png',titel='liegen bleiben freestyle',name='Pashanim',p=.5,woerter=[wo(57,58,59),wo(60,61,62)]),
 m(z(63),2113), m(z(66),2255,look='blau',ziel=.24), m(z(66)+.625,2180), m(z(70),220,look='fischauge'), m(z(72),1569,look='fischauge'), m(z(73),1861),
 m(z(75)-.042,486,look='poster',versatz=.24,farben=[(0,'gelb')]), m(z(76),942,look='poster',versatz=-.22,farben=[(0,'rot')]),
 # Outro: Wecker auf Schlummern, dann der Name
 sz(19.15,look='wecker',druck=T(34),woerter=[(19.15,'liegen'),(19.15,'bleiben'),(19.15,'freestyle')]),
 m(T(36),1293,eng=1.12,dunkler=.6), m(T(37),536,eng=1.04,dunkler=.4),
 sz(T(40),look='wort',text='.',farben=('schwarz','schwarz'))]
LAENGE=T(41)/B
H=dict(hinter=True); S=dict(schatten=1)
def w(t,bis,text,b,**k): return dict(t=t,bis=bis,text=text,b=b,**k)
def zeile(von,nach,bis,b,**k): return dict(t=z(von),bis=bis,text=' '.join(Z[n]['wort'] for n in range(von,nach+1)),wann=[z(n) for n in range(von,nach+1)],b=b,art='fest',**{'schatten':1,**k})
flach=dict(h=.13,b=.84,y=.83,art='breit',schatten=1)      # dieselbe Schrift, nur flach und breit gezogen
def fl(t,bis,text,**k): return dict(t=t,bis=bis,text=text,**{**flach,**k})
NAME=[w(T(16)+n*2/FPS,z(39),ICH,.98,h=.18,x=.5,y=.11+n*.205,c='rot',art='breit',ri=1-2*(n%2),weg=False,**H) for n in range(3)]
rot=dict(c='rot',**H)
# Eine Hauptschrift fuer alles (V), nur anders gestreckt. N gibt es nur auf Karten und Schildern
TEXTE=[
 w(z(0),z(1),'DENKST',.98,h=.62,**H), w(z(1),z(3),'DU',.9,h=1.,**rot), zeile(2,3,z(4),.40,y=.82), fl(z(4),z(5),'ZEIT',b=.66),
 zeile(11,12,z(13),.44,x=.64,y=.42), zeile(13,14,z(15),.48,x=.64,y=.42),
 zeile(18,20,z(21),.56,y=.82), w(z(21),z(22),'LIEGEN',.98,h=.86,weg=False,**H), w(z(22),T(8),'BLEIBEN',.98,h=.86,art='umfallen',nach=.10,**rot),
 w(z(23),z(26),'WIR',.98,h=.98,**H), zeile(24,25,z(26),.54,y=.84),
 w(z(26),5.755,'MATE',.98,h=.98,c='schwarz',**H), w(5.755,z(27),'RIAL',.98,h=.98,c='blau',**H),
 zeile(27,28,z(29),.46,y=.82), fl(z(29),T(12),'KRISENZEITEN'),
 w(z(30),z(31),'WOLLT',.40,x=.56,y=.24,art='fest',**S), dict(w(z(31),z(33),'NIE WIEDER',.98,h=.50,**H),wann=[z(31),z(32)]), w(z(33),z(34),'IN',.60,h=.80),
 w(z(34),z(35),'U6',.86,h=.60,f='N',y=.42), w(z(35),z(36),'ODER',.98,h=.80,c='rot'), w(z(36),z(37),'U7',.86,h=.60,f='N',y=.42), fl(z(37),T(16),'STEIGEN'),
 *NAME, fl(z(38),z(39),'MANCHMAL',ri=-1), zeile(39,40,z(41),.42,y=.82), fl(z(41),z(42),'MITTLERWEILE'),
 zeile(42,43,z(44),.34,x=.54,y=.50), zeile(44,45,T(20),.56,x=.54,y=.50),
 w(z(46),z(47),'BAHN',.98,h=.98,c='schwarz'),
 fl(z(47),z(51),'KONTROLLEUR',b=.94,h=.30,y=.22,c='schwarz',schatten=0,weg=False), zeile(48,50,z(51),.36,x=.225,y=.68,c='schwarz',schatten=0),
 fl(z(51),z(52),'LAUFEN',ri=-1), fl(z(52),z(53),'DAMALS',b=.62), zeile(53,54,z(55),.40,x=.27,y=.82),
 w(z(55),z(56)+.16,'13',.94,h=.98,**rot), w(z(56),z(56)+.16,'JAHREN',.40,y=.84,art='fest',**S),
 zeile(63,65,z(66),.66,x=.60,y=.82), fl(z(66),z(66)+.625,'STREIFENWAGEN',b=.94,y=.5),
 zeile(67,69,z(70),.62,y=.84), zeile(70,71,z(72),.34,y=.5), w(z(72),z(73),'WELT',.50,h=.62,y=.5), zeile(73,74,z(75)-.042,.48,y=.82),
 w(z(75),z(76),'NEUE',.49,x=.26,h=.98,c='blau',**H), w(z(76),z(77),'NIKES',.62,x=.68,h=.98,**H), w(z(77),19.15,'TRAGEN',.62,x=.68,h=.98,**H),
 w(T(36),T(37),'MADE BY',.98,h=.44,y=.25,**H), w(T(37),T(40),ICH,.98,h=.40,y=.22,weg=False,**rot)]
for e in TEXTE:
    if e.get('f','V')=='V': e['text']=e['text'].replace('ß','\0').upper().replace('\0','ß')
