# faehre und valencia: Clips ohne Personen aus der Sammlung
# (Schlag von, bis, Clip, Startbild, fps der Quelle)
P=[(0,2,2,14,30),(2,3,1,227,30),(3,5,7,380,24),(5,6,8,374,24),(6,8,2,345,30),(8,9,3,332,30),(9,11,4,4,30),(11,12,8,172,24),(12,13,7,268,24),(13,14,6,514,30),(14,15,'faehre',52,25),(15,17,5,340,30),(17,18,5,308,30),(18,19,5,375,30),(19,20,5,418,30),(20,21,'valencia',150,30),(21,23,4,463,30),(23,24,4,448,30)]
T0,DT=.1745,.53222
fr=lambda j:0 if j<=0 else round((T0+DT*j)*30)
def quell(p):
    a,b,c,q,s=p; n=fr(b)-fr(a); return q,q+int(n*s/30*.98)+3
