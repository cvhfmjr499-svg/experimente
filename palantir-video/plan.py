"""Plan of the Palantir edit: every time is measured in the sound (seconds), see pruefen.py."""
P, DROP, ENDE, LAENGE = .712, 9.06, 23.258, 24.6   # one beat, drop, last hit, end
Q = {"def": "7ETHEM", "home": "57Nxf", "con": "2YORs", "fc": "6u64B", "ring": "3M9h", "main": "5OJv"}   # files from palantir.com, see CREDITS.txt
# start, clip, first second, size of the cut-out (1 = full height), centre x, y, transition into the shot, glow, speed
VORN = [(0, "def", 23.68, .70, .60, .36, "", 0, .55), (2.0, "def", 9.3, .70, .56, .36, "flick0", 0, .8), (3.5, "def", 16.25, .70, .53, .36, "ruck", 0, .65), (5.2, "home", 2.13, 1., .42, .5, "flick180", 0, .55), (7.48, "def", 14.2, .59, .50, .425, "ruck", 0, .9)]
# after the drop in beats, always the same rhythm: one whole beat, then two halves
B = [(0, "def", 25.50, .70, .58, .36, "grunge", 0, .8), (1, "con", 20.05, .86, .60, .43, "flick0", 0, .9), (1.5, "con", 10.3, 1., .5, .5, "ruck", .6, .7), (2, "def", 20.5, .70, .60, .36, "flick180", 0, 1),
     (3, "con", 109.0, .80, .42, .45, "invert", 0, 1), (3.5, "con", 15.15, 1., .46, .5, "ruck", .5, .8), (4, "fc", 27.5, .84, .58, .42, "flick90", 0, 1), (5, "def", 18.3, .70, .53, .36, "grunge", 0, .6), (5.5, "main", 6.15, 1., .5, .5, "ruck", 0, 1),
     (6, "def", 4.3, .70, .53, .36, "flick0", 0, 1), (7, "home", 21.6, 1., .60, .5, "ruck", 0, 1), (7.5, "fc", 39.62, 1., .42, .5, "flick180", 0, .7), (8, "con", 32.85, .86, .62, .43, "grunge", 0, .9), (9, "con", 62.05, .60, .60, .5, "ruck", 0, .5), (9.5, "fc", 54.9, 1., .5, .5, "flick0", 0, .8),
     (10, "def", 7.1, .70, .62, .36, "ruck", 0, .9), (11, "fc", 16.3, 1., .45, .5, "blitz", 0, .7), (11.5, "def", 11.1, .70, .56, .36, "ruck", 0, 1), (12, "con", 17.2, .86, .52, .43, "flick180", 0, 1), (13, "con", 81.05, 1., .38, .5, "invert", .8, 1), (13.5, "con", 94.7, 1., .5, .5, "ruck", 0, .9),
     (14, "fc", 30.35, .84, .50, .42, "flick0", 0, .8), (15, "fc", 49.42, 1., .46, .5, "ruck", 0, .6), (15.5, "con", 123.88, 1., .55, .5, "blitz", 0, .7), (16, "ring", 4.2, 1., .55, .5, "flick90", 0, 1), (17, "con", 39.66, 1., .5, .5, "ruck", 0, .8), (17.5, "fc", 43.77, 1., .45, .5, "flick0", 0, .4),
     (18, "def", 12.9, .59, .50, .425, "grunge", 0, 1), (19, "con", 138.0, .80, .5, .5, "ruck", 0, 1)]
auf = lambda b: round(DROP + b * P, 3)
E = VORN + [(auf(b[0]),) + b[1:] for b in B]
VOR = {"flick": 2, "ruck": 2, "invert": 1}   # frames by which these transitions start earlier, so that the new picture is clear ON the beat
SHAKE = {auf(b[0]): .014 if b[0] == 0 else .011 for b in B if b[6] in ("grunge", "invert", "blitz")}
ONE = {auf(2.5): 0, auf(14.5): 0}     # one framers: two frames in two cold tones on the half beat inside a longer shot
LIFT = {"home21.6": .1, "def7.1": .5, "def9.3": .4, "def11.1": .4, "def20.5": .4, "con81.05": .5, "con20.05": .2, "con32.85": .2, "con17.2": .2, "fc39.62": .3, "con94.7": .3}
# words, read off the spectrogram (the start of each word)
TEXT = [[("SUPERIOR", .33), ("FIREPOWER", .97)], [("SUPERIOR", 1.93), ("DEFENSES", 2.57)], [("SUPERIOR", 3.45), ("PERFORMANCE", 4.22)],
        [("NEVER", 5.32), ("SEND", 5.71), ("AN", 6.10), ("ORGANIC", 6.27)], [("TO", 7.61), ("DO", 7.75), ("A", 7.87), ("MACHINE'S", 7.98), ("WORK", 8.68)]]
TEXTENDE = [1.80, 3.32, 5.16, 7.42, 9.05]
DREHEN = [1.06, 2.0, 3.04, 4.25, 5.2, 6.22, 7.48, 8.7]   # low hits of the opening: the sign makes half a turn
