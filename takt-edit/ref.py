"""Uebergaenge wie in den Referenzen: rund 0,3 s lang und ueber beide Szenen. Nur alte und neue Szene, nie fremde Bilder.
reissen  altes Bild reisst schraeg los (4 Bilder), neues kommt gekippt und verwischt an und rastet ein
flick    neue Szene blitzt gekippt auf, zurueck zur alten, dann kommt die neue im Schwung
flacker  hell, normal, hell, Schnitt, neue Szene ueberbelichtet
stotter  schwarz, Bild, schwarz, Schnitt
leck     altes Bild brennt warm aus, neue Szene kommt aus dem warmen Licht
dunkel   altes Bild sackt verwischt ins Dunkel, neue Szene kommt aus den Schatten"""
import numpy as np,cv2
import uebergaenge as U
r=lambda t:.90*np.exp(-t/.068)+.10*np.exp(-t/.28)
AUS={4:(.012,26,.4),3:(.045,90,1.2),2:(.14,230,2.6),1:(.34,430,4.5)}      # Bilder bis zum Schnitt: Weg, Unschaerfe, Kippen
def hinein(art,t):       # Weg, Unschaerfe in Pixeln, Kippen in Grad
    if t>1.1: return 0,0,0
    g={'reissen':(.40,-6.),'flick':(.24,7.),'dunkel':(.07,0.)}.get(art)
    if not g: return 0,0,0
    return g[0]*r(t),g[0]*(r(max(0,t-1/60))-r(t+1/60))*1620*(1.7 if t<.02 else 1.05),g[1]*np.exp(-t/.075)
def heraus(art,c):
    if art=='reissen' and c in AUS: return AUS[c]
    if art=='dunkel' and c<=4: return {4:(.004,8,0),3:(.012,40,0),2:(.03,95,0),1:(.06,150,0)}[c]
    return 0,0,0
def hell(i,x): x=np.clip(i,0,1)**2.2*x; return (x/(1+x**5)**.2)**(1/2.2)
def schleier(i,h,seite=1):       # warmes, helles Licht, von einer Seite staerker
    H,W=i.shape[:2]; x=np.linspace(0,1,W,dtype=np.float32)[None,:,None]; x=x if seite>0 else 1-x; y=np.linspace(0,1,H,dtype=np.float32)[:,None,None]; u=np.clip(.65*x+.35*y,0,1); f=np.float32([.74,.93,1.])*(1-u)+np.float32([.42,.74,1.])*u; m=np.clip(h*(1.25-.5*u),0,1); return i*(1-m)+f*m
def licht_heraus(art,i,c):
    if art=='flacker': return hell(i,{6:2.8,5:2.4,2:4.6,1:5.4}[c]) if c in(6,5,2,1) else i
    if art=='stotter': return {7:i*0,6:i*0,5:hell(i,1.5),4:i,3:i*.22,2:i*0,1:i*0}.get(c,i)
    if art=='leck': return {3:lambda:schleier(hell(i,2.4),.04),2:lambda:schleier(hell(i,6.),.16),1:lambda:schleier(hell(i,14.),.42)}.get(c,lambda:i)()
    if art=='dunkel': return i*{4:.80,3:.50,2:.22,1:.05}.get(c,1.)
    if art=='reissen': return i*{2:.92,1:.74}.get(c,1.)
    return i
def licht_hinein(art,i,t,eintritt=None):
    if art=='leck': return schleier(hell(i,U.belichtung(t)*(1+1.6*np.exp(-t/.06))),.46*np.exp(-t/.09)) if t<1.2 else i
    if art=='flacker' or eintritt=='hell': return U.licht_ab(i,t) if t<1.2 else i
    if art in('dunkel','stotter'): return U.schatten(i,t+.03)
    if art=='reissen': return i*(1-.26*np.exp(-t/.035))
    return i
