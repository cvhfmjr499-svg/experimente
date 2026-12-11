"""Scene list for the 30 s world-economy video: (start in the voice, kind, text, caption, person).
Times are from faster-whisper word timestamps of voice_lola.mp3 (words.json).
Each line gets a picture that fits what is said; people only where they are the subject.
Kinds: closeup (cold open), intro (channel-name card), num (big line), broll ("photo|source|headline"),
split (two people side by side), counter, end (black card, name small in red)."""
CHANNEL = ("YOUR", "NAME")  # watermark card at the start: the name split around the Earth
HANDLE = "YOUR NAME"        # small red text on the black end card
SCENES = [
    (0.00, "closeup", "The world economy", "", "globe"),
    (0.753, "intro", "", "", "globe"),
    (1.70, "broll", "money", "", None),                                   # "Over $110 trillion"
    (2.40, "num", "$110 TRILLION", "world GDP per year", None),
    (3.235, "broll", "port|IMF  ·  WORLD ECONOMIC OUTLOOK|World GDP reaches about $117 trillion in 2025", "", None),
    (4.62, "broll", "ship", "", None),                                    # "everything the planet produces"
    (6.18, "num", "ONE YEAR", "in a single year", None),
    (7.92, "broll", "shreds", "", None),                                  # "but the world owes more"
    (9.68, "num", "$300 TRILLION", "global debt", None),
    (11.30, "broll", "nyse|INSTITUTE OF INTERNATIONAL FINANCE|Global debt hits a record of nearly $338 trillion", "", None),
    (12.66, "num", "3X", "almost three times its entire output", None),
    (15.78, "split", "", "", "trump,xi"),                                 # "two countries carry the weight"
    (17.74, "broll", "usflag", "", None),                                 # "America": Capitol and flag
    (18.72, "num", "26%", "a quarter of the world economy", None),
    (20.76, "broll", "cnflag", "", None),                                 # "China": the flag
    (21.62, "num", "17%", "almost a fifth", None),
    (22.96, "num", "BETWEEN THEM", "", None),                             # Xi / Trump eye strips
    (24.00, "broll", "greatwall", "", None),                              # "a wall"
    (25.06, "broll", "tariffboard", "", None),                            # "Tariffs"
    (26.02, "num", "100 YEARS", "the highest level in nearly a century", None),
    (27.56, "broll", "smoot|U.S. TARIFFS  ·  2025|Average effective U.S. tariff rate climbs to its highest since the 1930s", "", None),
    (29.17, "broll", "checkout", "", None),                               # "Everybody pays"
    (30.64, "broll", "trumpxi", "", None),                                # "Nobody knows who wins"
    (32.28, "counter", "", "global debt. the clock keeps running", None),
    (34.40, "end", "", "", None),
]
