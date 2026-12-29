# Schlaege: 0 = erster harter Schlag (0,44 s), jeder gerade Schlag ist hart. (Schlag von, bis, Clip, Startbild, fps der Quelle)
# MAD: die zehn gemessenen Stellen, an denen "mad" gesungen wird. Auf jeder liegt ein Schnitt.
MAD=[6.93,7.76,8.47,9.26,10,22.92,24,25,26,26.53]
P=[(-1,0,'kopf',8,30),(0,2,'treppe',171,30),(2,4,'uhren',36,30),(4,5,'tiramisu',62,30),(5,6.93,'hotel',2,30),(6.93,7.76,'platten',298,30),(7.76,8.47,'rosen',132,30),(8.47,9.26,'buch',104,30),(9.26,10,'schiffsaufzug',28,25),(10,12,'spiegel',44,25),
(12,13,'hotel',178,30),(13,14,'autofaehre',50,25),(14,15,'mercedes',100,25),(15,16,'segel',12,25),(16,18,'berg',137,30),(18,19,'kaffee',28,25),(19,20,'scheibe',20,25),(20,21,'glitzer',4,25),(21,22.92,'notiz',62,25),
(22.92,24,'uhren',263,30),(24,25,'treppe',5,30),(25,26,'kopf',104,30),(26,26.53,'glitzer',30,25),(26.53,29,'lesen',54,25)]
T0,DT=.44,.42857
fr=lambda j:0 if j<0 else round((T0+DT*j)*30)
def quell(p):
    a,b,c,q,s=p; n=fr(b)-fr(a); return q,q+int(n*s/30*.98)+3
