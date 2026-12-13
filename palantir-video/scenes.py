# Palantir, ~44 s, clean cut: 3D busts of the two people the voice names, logos, few cards, type on the red stage.
CHANNEL = ("c", "k"); HANDLE = "@ck"
SCENES = [
    # every cut lands on a beat of the music (reference: a change on every beat, 10 frames at 24 fps);
    # a person stays on the left through a run of lines and flips lit / silhouette on each beat, the words change on the right
    (0.00, "open", "Palantir", "", None),
    (1.24, "num", "ALL-SEEING", "named after the seeing stones of The Lord of the Rings", None),
    (4.76, "name", "PETER\nTHIEL", "co-founder, chairman", "thiel"),
    (6.34, "name", "ALEX\nKARP", "co-founder, CEO", "karp"),
    (8.44, "plogo", "cia", "", "thiel"),
    (9.28, "card", "IN-Q-TEL|The CIA's venture fund was one of Palantir's first investors", "", "thiel"),
    (10.64, "pnum", "DATA", "", "servers"),
    (12.28, "pnum", "ARMIES", "", "army_soldiers"),
    (13.06, "pnum", "SPIES", "", "nsa"),
    (13.72, "pnum", "POLICE", "", "police"),
    (14.92, "plogo", "army", "", "karp"),
    (17.02, "num", "$10\nBILLION", "U.S. Army deal, up to 10 years", "karp"),
    (19.04, "plogo", "ice", "", "thiel"),
    (20.40, "card", "ICE · 2025|ICE pays Palantir $30 million to build “ImmigrationOS”", "", "thiel"),
    (22.00, "pnum", "MAVEN", "the Pentagon's AI targeting system", "pentagon"),
    (25.10, "plogo", "palantir_logo", "", "karp"),
    (26.57, "num", "$10", "per share, 2023", "karp"),
    (30.40, "num", "$175", "per share today", "thiel"),
    (33.60, "num", "$400\nBILLION", "company value", "thiel"),
    (37.44, "name", "PATRIOTIC", "Alex Karp", "karp"),
    (39.76, "num", "SURVEILLANCE", "", None),
    (41.92, "num", "WATCHING", "", None),
    (43.92, "type", "@ck", "", None),
    (45.20, "end", "", "", None),
]
