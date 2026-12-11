"""Scene list for the 30 s world-economy video: (start in the voice, kind, text, caption, person).
Times are from faster-whisper word timestamps of voice_lola.mp3 (words.json)."""
CHANNEL = ("YOUR", "NAME")  # watermark card at the very start: the name split around the person's head
SCENES = [
    (0.00, "intro", "", "", "trump"),
    (1.17, "num", "WORLD ECONOMY", "the global economy", None),
    (1.70, "num", "$110 TRILLION", "world GDP per year, IMF", None),
    (4.62, "num", "EVERY YEAR", "everything the planet produces", None),
    (7.92, "num", "OWES MORE", "", None),
    (9.68, "num", "$300 TRILLION", "global debt, Institute of International Finance", None),
    (12.66, "num", "3X", "almost three times world output", None),
    (15.78, "num", "TWO COUNTRIES", "", None),
    (17.74, "num", "AMERICA", "United States", "trump"),
    (18.72, "num", "26%", "a quarter of the world economy", "trump"),
    (20.76, "num", "CHINA", "People's Republic of China", "xi"),
    (21.62, "num", "17%", "almost a fifth", "xi"),
    (22.96, "num", "BETWEEN THEM", "", None),
    (24.00, "num", "A WALL", "", None),
    (25.06, "num", "TARIFFS", "U.S. import tariffs", "trump"),
    (26.02, "num", "100 YEARS", "highest U.S. tariff level in nearly a century", "trump"),
    (29.17, "num", "EVERYBODY PAYS", "", None),
    (30.64, "num", "WHO WINS?", "", None),
    (32.28, "counter", "", "global debt. the clock keeps running", None),
]
