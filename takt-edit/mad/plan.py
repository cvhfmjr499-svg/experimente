# Schlaege: 0 = erster harter Schlag (0,44 s), jeder gerade Schlag ist hart. (Schlag von, bis, Clip, Startbild, fps der Quelle)
P=[(-1,0,'anzug',48,30),(0,2,'noir',67,30),(2,4,'prag',15,30),(4,5,'noir',268,30),(5,6,'zebra',198,30),(6,8,'mantel',136,30),(8,9,'prag',240,30),(9,10,'anzug',122,30),(10,12,'paar',341,30),(12,13,'valencia',814,30),(13,14,'garten',258,30),(14,16,'hand',300,30),(16,18,'garten',510,30),(18,19,'valencia',58,30),(19,20,'garten',428,30),(20,22,'cabrio',350,30),(22,24,'gasse',126,30),(24,26,'noir',331,30),(26,29,'noir',461,30)]
T0,DT=.44,.42857
fr=lambda j:0 if j<0 else round((T0+DT*j)*30)
def quell(p):
    a,b,c,q,s=p; n=fr(b)-fr(a); return q,q+int(n*s/30*.98)+3
