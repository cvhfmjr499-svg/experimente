"""Plan of the Palantir edit: every time is measured in the sound (seconds), see pruefen.py."""
DROP, ENDE, LAENGE = 9.066, 23.258, 24.6
Q = {"def": "7ETHEM", "home": "57Nxf", "con": "2YORs", "fc": "6u64B", "ring": "3M9h", "main": "5OJv"}   # files from palantir.com, see CREDITS.txt
# start, clip, first second, size of the cut-out (1 = full height), centre x, y, transition into the shot, glow, speed
E = [(0, "def", 23.68, .70, .60, .36, "", 0, .55), (1.93, "def", 9.3, .70, .56, .36, "flick0", 0, .8), (3.47, "def", 16.25, .70, .53, .36, "ruck", 0, .65), (5.32, "home", 2.08, 1., .42, .5, "flick180", 0, .55), (7.49, "def", 14.2, .59, .50, .425, "ruck", 0, .9),
     (9.066, "def", 25.50, .70, .58, .36, "grunge", 0, .8), (9.782, "con", 20.05, .86, .60, .43, "flick0", 0, .9), (10.49, "con", 10.3, 1., .5, .5, "ruck", .6, .7), (10.824, "con", 109.0, .80, .42, .45, "flick180", 0, 1),
     (11.205, "con", 15.15, 1., .46, .5, "invert", .5, .8), (11.922, "def", 20.5, .70, .60, .36, "ruck", 0, 1), (12.634, "fc", 27.5, .84, .58, .42, "flick90", 0, 1), (13.35, "def", 18.3, .70, .53, .36, "grunge", 0, .6),
     (13.886, "main", 6.15, 1., .5, .5, "ruck", 0, 1), (14.287, "def", 4.3, .70, .53, .36, "flick0", 0, 1), (14.778, "home", 21.6, 1., .60, .5, "ruck", 0, 1), (15.49, "con", 32.85, .86, .62, .43, "grunge", 0, .9),
     (15.836, "con", 62.05, .60, .60, .5, "ruck", 0, .5), (16.207, "def", 7.1, .70, .62, .36, "flick180", 0, .9), (16.918, "fc", 16.3, 1., .45, .5, "blitz", 0, .7), (17.63, "con", 17.2, .86, .52, .43, "ruck", 0, 1),
     (18.341, "con", 81.05, 1., .38, .5, "invert", .8, 1), (19.058, "fc", 30.35, .84, .50, .42, "flick180", 0, .8), (19.594, "fc", 49.42, 1., .46, .5, "ruck", 0, .6),
     (20.126, "con", 123.88, 1., .55, .5, "blitz", 0, .7), (20.486, "ring", 4.2, 1., .55, .5, "flick90", 0, 1), (21.198, "con", 39.66, 1., .5, .5, "ruck", 0, .8), (21.539, "fc", 43.77, 1., .45, .5, "flick0", 0, .4),
     (21.915, "def", 12.9, .59, .50, .425, "grunge", 0, 1), (22.626, "con", 138.0, .80, .5, .5, "ruck", 0, 1)]
SHAKE = {9.066: .014, 11.205: .010, 13.35: .012, 15.49: .012, 18.341: .010, 21.915: .012}
ONE = {12.353: 0, 18.777: 0}     # one framers: two frames in two cold tones on a bass hit inside a longer shot
LIFT = {"home21.6": .1, "def7.1": .5, "def9.3": .4, "def20.5": .4, "con81.05": .5, "con20.05": .2, "con32.85": .2, "con17.2": .2}
# words, read off the spectrogram (the start of each word)
TEXT = [[("SUPERIOR", .33), ("FIREPOWER", .97)], [("SUPERIOR", 1.93), ("DEFENSES", 2.57)], [("SUPERIOR", 3.45), ("PERFORMANCE", 4.22)],
        [("NEVER", 5.32), ("SEND", 5.71), ("AN", 6.10), ("ORGANIC", 6.27)], [("TO", 7.61), ("DO", 7.75), ("A", 7.87), ("MACHINE'S", 7.98), ("WORK", 8.68)]]
TEXTENDE = [1.86, 3.38, 5.22, 7.38, 9.03]
