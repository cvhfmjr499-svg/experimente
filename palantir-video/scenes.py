# Palantir, ~44 s, clean cut: 3D busts of the two people the voice names, logos, few cards, type on the red stage.
CHANNEL = ("c", "k"); HANDLE = "@ck"
SCENES = [
    # structure: logo open -> name -> the two founders (always left, text right) -> who pays (logos centred)
    # -> the numbers (centred) -> Karp's word -> surveillance -> black sign-off
    (0.00, "open", "Palantir", "", None),
    (1.24, "num", "ALL-SEEING", "named after the seeing stones of The Lord of the Rings", None),
    (4.76, "name", "PETER\nTHIEL", "co-founder, chairman", "thiel"),
    (6.34, "name", "ALEX\nKARP", "co-founder, CEO", "karp"),
    (8.44, "clogo", "cia", "early money from In-Q-Tel, the CIA's venture fund", None),
    (10.64, "num", "DATA", "armies · spies · police", None),
    (14.92, "clogo", "army", "U.S. Army", None),
    (17.02, "num", "$10 BILLION", "Army deal, up to 10 years", None),
    (19.04, "clogo", "ice", "ICE pays Palantir $30 million for “ImmigrationOS” (2025)", None),
    (22.00, "num", "MAVEN", "the Pentagon's AI targeting system", None),
    (25.10, "clogo", "palantir_logo", "runs on Palantir", None),
    (26.57, "num", "$10", "per share, 2023", None),
    (30.40, "num", "$175", "per share today", None),
    (33.60, "num", "$400 BILLION", "company value", None),
    (37.44, "name", "PATRIOTIC", "Alex Karp", "karp"),
    (39.76, "num", "SURVEILLANCE", "the critics", None),
    (41.92, "num", "WATCHING", "", None),
    (43.92, "type", "@ck", "", None),
    (45.20, "end", "", "", None),
]
