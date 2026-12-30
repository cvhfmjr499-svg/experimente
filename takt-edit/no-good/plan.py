# Edit "No Good": Schnitte liegen auf den gemessenen Trommelschlaegen des Sounds (Sekunden in der Aufnahme)
import json,os
T0,FPS=.95,30
# Schlag, Clip, erstes Quellbild, letztes erlaubtes Quellbild
Q=[(.95,'feuerwerk',368,401),(1.840,'freunde-bar',273,325),(3.019,'lederjacke-ziegel',105,124),(3.587,'feuerwerk',349,367),(4.203,'feuerwerk',113,140),(5.375,'lederjacke-ziegel',266,306),(6.536,'anzug-rolltreppe',266,285),
(7.413,'freunde-bar',22,72),(8.887,'lederjacke-ziegel',42,75),(9.758,'anzug-rolltreppe',44,64),(10.333,'lederjacke-ziegel',172,208),(11.227,'anzug-rolltreppe',180,201),(12.011,'anzug-rolltreppe',288,324),(12.997,'lederjacke-ziegel',354,402),
(14.478,'freunde-bar',344,361),(15.052,'lederjacke-ziegel',446,473),(15.958,'freunde-bar',405,472),(16.834,'lederjacke-ziegel',127,149),(17.421,'lederjacke-ziegel',404,444)]
ENDE=round((18.30-T0)*30); N=ENDE+40
fr=lambda t:max(0,round((t-T0)*FPS+1e-6))
CUT=[fr(q[0]) for q in Q]+[ENDE]
HERE=os.path.dirname(os.path.abspath(__file__)); _e=HERE+'/einzig.json'; EIN=json.load(open(_e)) if os.path.exists(_e) else {}
# Text: Zeile = (Woerter mit Beginn in der Aufnahme und Schreibdauer, wischt weg ab, Groesse, Mitte x, y)
TEXT=[([('I',1.55,.15),('cheated',1.80,.36),('myself',2.20,.55)],3.40,97,.42,.76),
([('like',5.22,.32),('I',5.65,.16),('knew',5.89,.42)],7.18,128,.5,.76),
([('I',7.42,.30),('would',7.97,.62)],9.58,144,.5,.76),
([('I',10.33,.17),('told',10.58,.30),('you',10.93,.36)],11.90,134,.5,.76),
([('I',12.08,.28),('was',12.70,.26),('trouble',13.02,.62)],14.28,110,.42,.76),
([('you',15.10,.24),('know',15.37,.42),('that',16.28,.22)],16.36,103,.61,.76),
([("I'm",16.52,.26),('no',16.82,.34),('good',17.42,.50)],18.13,134,.5,.76)]
