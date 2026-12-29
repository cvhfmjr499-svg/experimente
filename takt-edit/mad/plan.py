# Schnitte nur auf den harten Schlaegen (gerade Zahlen, alle 0,857 s). (Schlag von, bis, Clip, Startbild, Bilder/s der Quelle, kleiner = leichte Zeitlupe)
P=[(-1,0,'hotel',30,30),(0,2,'uhren',40,30),(2,4,'hotel',192,30),(4,6,'kopf',8,30),(6,8,'uhren',166,30),(8,10,'platten',296,30),(10,12,'hotel',0,30),(12,14,'berg',137,30),(14,16,'glitzer',8,25),(16,18,'autofaehre',50,25),
(18,20,'hotel',111,24),(20,22,'segel',12,25),(22,24,'uhren',230,30),(24,26,'hotel',174,20),(26,29,'uhren',272,30)]
T0,DT=.44,.42857
fr=lambda j:0 if j<0 else round((T0+DT*j)*30)
def quell(p):
    a,b,c,q,s=p; n=fr(b)-fr(a); return q,q+int(n*s/30*.98)+3
