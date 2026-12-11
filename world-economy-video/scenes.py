"""Scene list for the 30 s world-economy video: (start in the voice, kind, text, caption, person).
Times are from faster-whisper word timestamps of voice_lola.mp3 (words.json).
Built on the reference grammar: mostly a relevant person on the left with one big word or number,
a two-line name card when a person comes in, eye strips, two people side by side, and now and then
a red photo with a source card. People: Georgieva (head of the IMF, world GDP and debt figures),
Trump (America, tariffs), Xi (China), Hoover (signed the 1930 tariffs).
Kinds: closeup, intro, num, name, broll ("photo|source|headline"), split, counter, end."""
CHANNEL = ("YOUR", "NAME")  # watermark card at the start: the name split around the Earth
HANDLE = "YOUR NAME"        # small red text on the black end card
SCENES = [
    (0.00, "closeup", "The world economy", "", "globe"),
    (0.753, "intro", "", "", "globe"),
    (1.70, "name", "KRISTALINA\nGEORGIEVA", "head of the International Monetary Fund", "georgieva"),
    (2.40, "num", "$110 TRILLION", "world GDP per year", "georgieva"),
    (3.235, "broll", "port|IMF  ·  WORLD ECONOMIC OUTLOOK|World GDP reaches about $117 trillion in 2025", "", None),
    (4.62, "num", "EVERYTHING", "the planet produces", "georgieva"),
    (6.18, "num", "1 YEAR", "in a single year", "georgieva"),
    (7.92, "num", "OWES MORE", "but the world owes more", None),          # Georgieva eye strips land here
    (9.68, "num", "$300 TRILLION", "global debt", "georgieva"),
    (11.30, "broll", "nyse|INSTITUTE OF INTERNATIONAL FINANCE|Global debt hits a record of nearly $338 trillion", "", None),
    (12.66, "num", "3X", "almost three times", "georgieva"),
    (13.84, "num", "OUTPUT", "its entire output", "georgieva"),
    (15.78, "split", "", "", "trump,xi"),                                 # "Two countries carry the weight"
    (17.74, "name", "DONALD\nTRUMP", "United States", "trump"),          # "America"
    (18.72, "num", "26%", "a quarter of the world economy", "trump"),
    (20.76, "name", "XI\nJINPING", "People's Republic of China", "xi"),  # "China"
    (21.62, "num", "17%", "almost a fifth", "xi"),
    (22.96, "num", "BETWEEN THEM", "", None),                             # Xi eye columns land here
    (24.00, "num", "A WALL", "", "trump"),
    (25.06, "num", "TARIFFS", "U.S. import tariffs", "trump"),
    (26.02, "name", "HERBERT\nHOOVER", "signed the 1930 tariffs", "hoover"),
    (26.90, "num", "100 YEARS", "the highest level in nearly a century", "hoover"),
    (27.56, "broll", "smoot|U.S. TARIFFS  ·  2025|Average effective U.S. tariff rate climbs to its highest since the 1930s", "", None),
    (29.17, "num", "EVERYBODY PAYS", "", "trump"),
    (30.64, "split", "", "", "xi,trump"),                                 # "Nobody knows who wins"
    (32.28, "counter", "", "global debt. the clock keeps running", None),
    (34.40, "end", "", "", None),
]
