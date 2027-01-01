"""Plan of the Palantir edit: every time is measured in the sound (seconds), see pruefen.py."""
P, DROP, ENDE, LAENGE = .712, 9.06, 22.25, 24.25   # one beat, drop, picture black, end
DUNKEL, NAME, STILL = 21.5, ENDE + .27, 23.17   # the last picture goes dark together with the song from here; the name appears; the song has faded out by itself (at 23.23 s the TikTok outro of the upload begins with a low hit: never use anything after it)
Q = {"def": "7ETHEM", "home": "57Nxf", "con": "2YORs", "fc": "6u64B", "ring": "3M9h", "main": "5OJv"}   # files from palantir.com, see CREDITS.txt
# start, clip, first second, size of the cut-out (1 = full height), centre x, y, transition into the shot, glow, speed
VORN = [(0, 'def', 23.68, 0.7, 0.6, 0.36, '', 0, 0.55), (2.0, 'def', 9.3, 0.7, 0.56, 0.36, '', 0, 0.8), (3.5, 'def', 16.25, 0.7, 0.53, 0.36, '', 0, 0.65), (5.2, 'home', 2.13, 1.0, 0.42, 0.5, '', 0, 0.55),
     (7.48, 'def', 14.2, 0.59, 0.5, 0.425, '', 0, 0.9)]   # opening: plain cuts only
# after the drop in beats: one cut per beat, a half beat only once in four; plain cuts, a soft transition only every fourth beat
B = [(0, 'def', 25.5, 0.7, 0.58, 0.36, 'grunge', 0, 0.8), (1, 'con', 20.05, 0.86, 0.6, 0.43, '', 0, 0.9), (2, 'def', 20.5, 0.7, 0.6, 0.36, '', 0, 1), (3, 'con', 109.0, 0.8, 0.42, 0.45, '', 0, 1),
     (3.5, 'con', 15.15, 1.0, 0.46, 0.5, '', 0.5, 0.8), (4, 'fc', 27.5, 0.84, 0.58, 0.42, 'ruck', 0, 1), (5, 'def', 18.3, 0.7, 0.53, 0.36, '', 0, 0.6), (6, 'def', 4.3, 0.7, 0.53, 0.36, '', 0, 1),
     (7, 'home', 21.6, 1.0, 0.6, 0.5, '', 0, 1), (7.5, 'fc', 39.62, 1.0, 0.42, 0.5, '', 0, 0.7), (8, 'con', 32.85, 0.86, 0.62, 0.43, 'flick0', 0, 0.9), (9, 'con', 62.05, 0.6, 0.6, 0.5, '', 0, 0.5),
     (10, 'def', 7.1, 0.7, 0.62, 0.36, '', 0, 0.9), (11, 'fc', 16.3, 1.0, 0.45, 0.5, '', 0, 0.7), (11.5, 'def', 11.1, 0.7, 0.56, 0.36, '', 0, 1), (12, 'con', 17.2, 0.86, 0.52, 0.43, 'ruck', 0, 1),
     (13, 'con', 81.05, 1.0, 0.38, 0.5, '', 0.8, 1), (14, 'fc', 30.35, 0.84, 0.5, 0.42, '', 0, 0.8), (15, 'fc', 49.42, 1.0, 0.46, 0.5, '', 0, 0.6), (15.5, 'con', 123.88, 1.0, 0.55, 0.5, '', 0, 0.7),
     (16, 'ring', 4.2, 1.0, 0.55, 0.5, 'flick180', 0, 1), (17, 'con', 138.0, 0.8, 0.5, 0.5, '', 0, 1)]
auf = lambda b: round(DROP + b * P, 3)
E = VORN + [(auf(b[0]),) + b[1:] for b in B]
VOR = {"flick": 2, "ruck": 2, "invert": 1}   # frames by which these transitions start earlier, so that the new picture is clear ON the beat
SHAKE = {DROP: .006}
LIFT = {"home21.6": .1, "def7.1": .5, "def9.3": .4, "def11.1": .4, "def20.5": .4, "con81.05": .5, "con20.05": .2, "con32.85": .2, "con17.2": .2, "fc39.62": .3, "con94.7": .3}
# words, read off the spectrogram (the start of each word)
TEXT = [[("SUPERIOR", .33), ("FIREPOWER", .97)], [("SUPERIOR", 1.93), ("DEFENSES", 2.57)], [("SUPERIOR", 3.45), ("PERFORMANCE", 4.22)],
        [("NEVER", 5.32), ("SEND", 5.71), ("AN", 6.10), ("ORGANIC", 6.27)], [("TO", 7.61), ("DO", 7.75), ("A", 7.87), ("MACHINE'S", 7.98), ("WORK", 8.68)]]
TEXTENDE = [1.80, 3.32, 5.16, 7.42, 9.05]
HAND = {("con", 20.05), ("con", 32.85), ("con", 17.2), ("fc", 27.5), ("fc", 30.35)}   # fast hands: real frames only, in-between frames bend the background
