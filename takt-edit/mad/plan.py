# Schnitte nur auf den harten Schlaegen (gerade Zahlen, alle 0,857 s). (Schlag von, bis, Clip, Startbild, Bilder/s der Quelle, kleiner = leichte Zeitlupe)
P=[(-1,0,'morgenroutine',455,30),(0,2,'schau-hochhaus',10,30),(2,4,'sportwagen-tag',406,30),(4,6,'sportwagen-tag',328,30),(6,8,'schau-hochhaus',96,27),(8,10,'pferd',198,24),(10,12,'monaco-yacht',233,25),(12,14,'monaco-yacht',198,30),
(14,16,'eiffelturm',776,22),(16,18,'ubahn-newyork',123,28),(18,20,'ubahn-newyork',276,30),(20,22,'feuerwehr',214,30),(22,24,'schau-hochhaus',192,30),(24,26,'morgenroutine',515,28),(26,29,'morgenroutine',598,17)]
T0,DT=.44,.42857
fr=lambda j:0 if j<0 else round((T0+DT*j)*30)
def quell(p):
    a,b,c,q,s=p; n=fr(b)-fr(a); return q,q+int(n*s/30*.98)+3
