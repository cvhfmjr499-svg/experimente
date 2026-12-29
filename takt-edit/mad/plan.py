# Schnitte auf den harten Schlaegen (gerade Zahlen, alle 0,857 s) oder dazwischen auf dem Taktschlag. (Schlag von, bis, Clip, Startbild, Bilder/s der Quelle, kleiner = leichte Zeitlupe)
T0,DT=.44,.42857
fr=lambda j:0 if j<0 else round((T0+DT*j)*30)
# Gesungenes "mad" (gemessen 3,40 3,77 4,08 4,41 4,75 und 10,25 10,76 11,16 11,61 11,81 s): bei jedem faengt derselbe Clip von vorn an, der Song laeuft einfach weiter
MAD=[(102,113,122,132,142),(307,322,335,347,354)]
M1,M2=[round((g[0]/30-T0)/DT,3) for g in MAD]
P=[(-1,0,'morgenroutine',455,30),(0,2,'schau-hochhaus',10,30),(2,4,'sportwagen-tag',406,30),(4,6,'sportwagen-tag',328,30),(6,M1,'schau-hochhaus',96,27),(M1,11,'pferd',187,24),(11,13,'monaco-yacht',233,25),(13,14,'monaco-yacht',198,30),
(14,16,'eiffelturm',776,22),(16,18,'ubahn-newyork',123,28),(18,20,'ubahn-newyork',276,30),(20,21,'feuerwehr',214,30),(21,M2,'schau-hochhaus',192,30),(M2,27,'morgenroutine',515,28),(27,29,'morgenroutine',598,24)]
def quell(p):
    a,b,c,q,s=p; n=next((max(y-x for x,y in zip(g,g[1:])) for g in MAD if g[0]==fr(a)),fr(b)-fr(a)); return q,q+int(n*s/30*.98)+3
