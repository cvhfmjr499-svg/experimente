# Palantir, ~44 s, clean cut: 3D busts of the two people the voice names, logos, few cards, type on the red stage.
CHANNEL = ("c", "k"); HANDLE = "@ck"
SCENES = [
    # reference structure: a new word on (almost) every spoken key word, each cut on a beat;
    # a person holds for several words beside them, the frame steps in on each beat; logos and photos between
    (0.00, "open", "Palantir", "", None),
    (1.24, "num", "ALL-SEEING", "", None),
    (2.56, "num", "STONES", "", None),
    (3.42, "num", "THE LORD\nOF THE RINGS", "", None),
    (4.76, "num", "FOUNDED", "", None),
    (5.46, "name", "PETER\nTHIEL", "co-founder, chairman", "thiel"),
    (6.34, "name", "ALEX\nKARP", "co-founder, CEO", "karp"),
    (7.54, "duo", "", "", "thiel,karp"),   # refs r01 F234-263: left, then right on the next beat, then both dark
    (8.44, "plogo", "cia", "", "thiel"),
    (9.28, "card", "IN-Q-TEL|The CIA's venture fund was one of Palantir's first investors", "", "thiel"),
    (10.64, "num", "SOFTWARE", "", None),
    (11.80, "pnum", "DATA", "", "servers"),
    (12.28, "pnum", "ARMIES", "", "army_soldiers"),
    (13.06, "pnum", "SPIES", "", "nsa"),
    (13.72, "pnum", "POLICE", "", "police"),
    (14.92, "clogo", "army", "U.S. Army", None),
    (16.08, "num", "DEAL", "", "karp"),
    (17.02, "num", "$10\nBILLION", "up to 10 years", "karp"),
    (19.04, "clogo", "ice", "U.S. Immigration and Customs Enforcement", None),
    (20.40, "card", "ICE · 2025|ICE pays Palantir $30 million to build “ImmigrationOS”", "", "karp"),
    (22.00, "pnum", "MAVEN", "", "pentagon"),
    (22.98, "pnum", "PENTAGON", "", "pentagon"),
    (23.56, "num", "AI\nTARGETING", "", None),
    (25.10, "behind", "PALANTIR", "", "karp"),   # refs r01 CNEWS F403-422: giant word behind the person
    (26.57, "num", "2023", "", "karp"),
    (28.34, "num", "$10", "per share", "karp"),
    (30.40, "num", "TODAY", "", "thiel"),
    (31.18, "num", "$10|$175", "per share", "thiel"),   # refs r01 F224: old number struck, new below
    (33.60, "num", "COMPANY\nVALUE", "", "thiel"),
    (34.94, "num", "$400\nBILLION", "", "thiel"),
    (37.44, "name", "PATRIOTIC", "Alex Karp", "karp"),
    (39.76, "num", "CRITICS", "", None),
    (40.62, "num", "SURVEILLANCE", "", None),
    (41.92, "num", "EITHER\nWAY", "", None),
    (43.12, "num", "WATCHING", "", "karp"),
    (43.92, "type", "@ck", "", None),
    (45.20, "end", "", "", None),
]
