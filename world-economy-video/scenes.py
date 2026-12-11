"""Scene list for the 30 s world-economy video: (start in the voice, kind, text, caption, person).
Times are from faster-whisper word timestamps of voice_lola.mp3 (words.json).
Kinds: closeup (cold open), intro (channel-name card), num (big line), card (source card over a person),
split (two people side by side), counter, end (black card, name small in red)."""
CHANNEL = ("YOUR", "NAME")  # watermark card at the start: the name split around the person's head
HANDLE = "YOUR NAME"        # small red text on the black end card
SCENES = [
    (0.00, "closeup", "Donald Trump", "", "trump"),
    (0.753, "intro", "", "", "trump"),
    (1.70, "num", "$110 TRILLION", "world GDP per year", "xi"),
    (3.235, "card", "IMF  ·  WORLD ECONOMIC OUTLOOK|World GDP reaches about $117 trillion in 2025", "", "xi"),
    (4.62, "num", "EVERYTHING", "the planet produces", "trump"),
    (6.18, "num", "ONE YEAR", "in a single year", "trump"),
    (7.92, "num", "OWES MORE", "the world owes more", "xi"),
    (9.68, "num", "$300 TRILLION", "global debt", "trump"),
    (11.30, "card", "INSTITUTE OF INTERNATIONAL FINANCE|Global debt hits a record of nearly $338 trillion", "", "trump"),
    (12.66, "num", "3X", "almost three times", "xi"),
    (13.84, "num", "OUTPUT", "its entire output", "xi"),
    (15.78, "split", "", "", "trump,xi"),
    (17.74, "num", "AMERICA", "United States", "trump"),
    (18.72, "num", "26%", "a quarter of the world economy", "trump"),
    (20.76, "num", "CHINA", "People's Republic of China", "xi"),
    (21.62, "num", "17%", "almost a fifth", "xi"),
    (22.96, "num", "BETWEEN THEM", "", None),
    (24.00, "num", "A WALL", "", None),
    (25.06, "num", "TARIFFS", "U.S. import tariffs", "trump"),
    (26.02, "num", "100 YEARS", "the highest level in nearly a century", "trump"),
    (27.56, "card", "U.S. TARIFFS  ·  2025|Average effective U.S. tariff rate climbs to its highest since the 1930s", "", "xi"),
    (29.17, "num", "EVERYBODY PAYS", "", "trump"),
    (30.64, "split", "", "", "xi,trump"),
    (32.28, "counter", "", "global debt. the clock keeps running", None),
    (34.40, "end", "", "", None),
]
