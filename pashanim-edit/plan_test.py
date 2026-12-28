# Stilprobe ohne Song: Testtakt 100 bpm, Clips aus der eigenen Sammlung. ab = Schlag
D='/tmp/claude-0/s/431333740412/scratchpad/'
CACHE=D+'szenen'; CLIPS=D+'clips/'; MODELL=D+'u2h.onnx'; BPM=100; FPS=30; START=0; LAENGE=17; TESTTAKT_BIS=15
SZENEN=[
 dict(ab=0,clip='neon',von=8,look='kachel',text='zwei neue Songs',titel='Pashanim',raus='l'),
 dict(ab=2,clip='ubahn-newyork',von=109,look='riese',text=['BERLIN','BERLIN','030'],rein='l',raus='stotter',eng=1.12),
 dict(ab=3.5,clip='can-tankstelle',von=8,look='fischauge',rein='schatten'),
 dict(ab=4.5,clip='sportwagen-selfie',von=150,look='riese',text='030',farbe='rot',rein='schlag',blitz=[9,10],raus='r'),
 dict(ab=5.5,clip='can-tankstelle',von=170,eng=1.3,y=.1,rein='r'),
 dict(ab=6,look='wort',text='21',breit=.2), dict(ab=6.5,look='wort',text='Uhr',farben=('schwarz','weiss'),breit=.3),
 dict(ab=7,clip='sportwagen-selfie',von=172,look='plakat',text=['PA','SHA','NIM','030'],farben=[('gelb','blau'),('gelb','schwarz'),('rot','weiss'),('gruen','blau')],rein='schlag'),
 dict(ab=9,clip='lederjacke-ziegel',von=350,look='super8',raus='dunkel'),
 dict(ab=10,clip='jeans-guertel',von=110,rein='schatten'),
 dict(ab=10.5,clip='jeans-guertel',von=160,rein='h',raus='l'),
 dict(ab=11,clip='sportwagen-selfie',von=270,look='teppich',text='PASHANIM',rein='l',blitz=[12],raus='brennt'),
 dict(ab=12,clip='party-rot',von=150,rein='hell',raus='r'),
 dict(ab=12.5,clip='ubahn-newyork',von=182,rein='r'),
 dict(ab=13.5,clip='can-tankstelle',von=385,look='fischauge',rein='schlag',raus='stotter'),
 dict(ab=15,look='zeichen')]
