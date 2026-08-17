from datetime import datetime

import seaborn as sns

PHASE3_T0 = datetime.fromisoformat("2026-07-03T08:50Z")

KNOWN_BASELINE_PREFIXES = {"0-0", "0-rM"}

KNOWN_PREF_CODES = {
    "E0",
    "E8",
    "Ea",
    "Ef",
    "P0b",
    "P0e",
    "P1b",
    "P1e",
    "P2b",
    "P2e",
    "P3b",
    "P3e",
}

KNOWN_RATINGS_TO_SCORES = {
    "Strongly Dislike": -3,
    "Dislike": -2,
    "Slightly Dislike": -1,
    "Neutral": 0,
    "Slightly Like": 1,
    "Like": 2,
    "Strongly Like": 3,
}

KNOWN_SCORES = sorted(KNOWN_RATINGS_TO_SCORES.values())

KNOWN_STRATEGIES = [
    "0-0",
    "0-rM",
    "rL",
    "rM",
    "cI",
    "cA",
    "cR",
    "cE",
    "iS",
    "iL",
    "iR",
    "iC",
    "iQ",
    "iX",
    "rLrM",
    "all",
    "rLN3",
    "rLN1",
    "rMN3",
    "rMN1",
    "rLrMN3",
    "rLrMN1",
]

SUPPORTED_STRATEGIES = set(KNOWN_STRATEGIES) - KNOWN_BASELINE_PREFIXES

C_BLUE = sns.color_palette("colorblind").as_hex()[0]
C_GREEN = sns.color_palette("colorblind").as_hex()[2]
C_RED = sns.color_palette("colorblind").as_hex()[3]
CP_NEG = sns.color_palette(f"light:{C_RED}", as_cmap=True)
CP_POS = sns.color_palette(f"light:{C_GREEN}", as_cmap=True)

SCORE_COLORS = {
    -3: CP_NEG(3 / 3),
    -2: CP_NEG(2 / 3),
    -1: CP_NEG(1 / 3),
    0: "#eee",
    1: CP_POS(1 / 3),
    2: CP_POS(2 / 3),
    3: CP_POS(3 / 3),
}
# TODO: add a function to get color from [-3, 3]
