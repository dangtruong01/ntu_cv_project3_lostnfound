"""
constants.py — Colors, layout, building data, categories
Shared integration work — all team members
GPS coordinates sourced from MazeMap API (campusid=2123) — powers maps.ntu.edu.sg
"""

# === Screen & Layout ===
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS = 60
TITLE = "NTU Lost & Found — CV1014 Mini Project"

LEFT_PANEL_W = 300
RIGHT_PANEL_W = 320
CENTER_PANEL_W = SCREEN_WIDTH - LEFT_PANEL_W - RIGHT_PANEL_W  # 660px
TOP_BAR_H = 48

# === NEW COLOR PALETTE — Dark mode, electric blue accent ===

# Backgrounds
BG           = (13,  17,  23)    # near-black, GitHub dark tone
PANEL_BG     = (22,  27,  34)    # slightly lighter panel
SIDEBAR_BG   = (30,  35,  44)    # sidebar / cards
BORDER       = (48,  54,  61)    # subtle dark border
BORDER_LIGHT = (40,  46,  54)    # lighter border variant
CARD_BG      = (22,  27,  34)    # same as panel
OVERLAY_BG   = (13,  17,  23, 220)  # semi-transparent dark overlay for floating panels

# Electric blue accent
BLUE         = (88,  166, 255)   # electric blue — primary accent
BLUE_LIGHT   = (20,  40,  70)    # tinted blue background for hover/active
BLUE_DARK    = (56,  130, 220)   # darker blue for pressed state

# Semantic colors — keep same hex, just redefine for clarity
LOST_RED     = (255,  85, 100)   # brighter red for dark bg visibility
LOST_LIGHT   = (50,   20,  24)   # dark red tint background
FOUND_GREEN  = ( 63, 185, 119)   # bright green for dark bg
FOUND_LIGHT  = ( 15,  45,  28)   # dark green tint background
MATCHED_GOLD = (210, 153,  34)   # amber/gold
CLAIMED_GRAY = ( 88,  96, 107)   # muted gray

# Text
TEXT_DARK    = (230, 237, 243)   # near-white body text
TEXT_MID     = (139, 148, 158)   # secondary text
TEXT_DIM     = ( 88,  96, 107)   # placeholder / disabled
TEXT_LABEL   = (160, 170, 180)   # form labels
WHITE        = (255, 255, 255)
BLACK        = (  0,   0,   0)

# Keep this alias so ui.py can use ORANGE references if needed for map button only
ORANGE       = BLUE              # remap orange → blue in this theme
ORANGE_LIGHT = BLUE_LIGHT
ORANGE_DARK  = BLUE_DARK

# === Categories and statuses ===
CATEGORIES = [
    "Electronics", "Cards & IDs", "Keys", "Bags",
    "Clothing", "Stationery", "Sports", "Others",
]
STATUSES = ["open", "matched", "claimed", "resolved"]
REPORT_TYPES = ["lost", "found"]

# === NTU Buildings — verified GPS coordinates from MazeMap API (campusid=2123) ===
NTU_BUILDINGS = [
    # ===== SCHOOLS & COLLEGES =====
    # --- Nanyang Business School ---
    {"id": "NBS",     "name": "Nanyang Business School",                                    "short": "NBS",           "lat": 1.34169, "lon": 103.68360},
    # --- College of Computing and Data Science ---
    {"id": "CCDS",    "name": "College of Computing and Data Science",                      "short": "CCDS",          "lat": 1.34619, "lon": 103.68139},
    # --- College of Engineering ---
    {"id": "CCEB",    "name": "School of Chemistry, Chemical Engineering and Biotechnology", "short": "CCEB",          "lat": 1.34533, "lon": 103.67998},
    {"id": "CEE",     "name": "School of Civil and Environmental Engineering",              "short": "CEE",           "lat": 1.34576, "lon": 103.68030},
    {"id": "MAE",     "name": "School of Mechanical and Aerospace Engineering",             "short": "MAE",           "lat": 1.34704, "lon": 103.68137},
    {"id": "EEE",     "name": "School of Electrical and Electronic Engineering",            "short": "EEE",           "lat": 1.34289, "lon": 103.67974},
    {"id": "MSE",     "name": "School of Materials Science and Engineering",                "short": "MSE",           "lat": 1.34653, "lon": 103.68289},
    # --- College of Humanities, Arts and Social Sciences ---
    {"id": "ADM",     "name": "School of Art, Design and Media",                            "short": "ADM",           "lat": 1.34936, "lon": 103.68384},
    {"id": "SSS",     "name": "School of Social Sciences",                                  "short": "SSS",           "lat": 1.34402, "lon": 103.68337},
    {"id": "SOH",     "name": "School of Humanities",                                       "short": "SOH",           "lat": 1.34390, "lon": 103.68356},
    {"id": "WKWSCI",  "name": "Wee Kim Wee School of Communication and Information",        "short": "WKWSCI",        "lat": 1.34216, "lon": 103.67983},
    # --- LKC Medicine ---
    {"id": "LKC",     "name": "Lee Kong Chian School of Medicine",                          "short": "LKCMedicine",   "lat": 1.34439, "lon": 103.67844},
    # --- College of Science ---
    {"id": "SBS",     "name": "School of Biological Sciences",                              "short": "SBS",           "lat": 1.34471, "lon": 103.67940},
    {"id": "SPMS",    "name": "School of Physical and Mathematical Sciences",               "short": "SPMS",          "lat": 1.34201, "lon": 103.68180},
    {"id": "ASE",     "name": "Asian School of the Environment",                            "short": "ASE",           "lat": 1.34662, "lon": 103.67930},
    # --- National Institute of Education ---
    {"id": "NIE",     "name": "National Institute of Education",                            "short": "NIE",           "lat": 1.34911, "lon": 103.68064},
    # --- S. Rajaratnam School of International Studies ---
    {"id": "RSIS",    "name": "S. Rajaratnam School of International Studies",              "short": "RSIS",          "lat": 1.34440, "lon": 103.68207},

    # ===== CAMPUS LANDMARKS =====
    {"id": "HIVE",    "name": "The Hive",                                                   "short": "The Hive",      "lat": 1.34320, "lon": 103.68273},
    {"id": "NSPINE",  "name": "North Spine",                                                "short": "North Spine",   "lat": 1.34656, "lon": 103.68080},
    {"id": "SSPINE",  "name": "South Spine",                                                "short": "South Spine",   "lat": 1.34312, "lon": 103.68169},
    {"id": "LIB",     "name": "Lee Wee Nam Library",                                        "short": "Library",       "lat": 1.34749, "lon": 103.68086},
    {"id": "ADMIN",   "name": "Administration Building",                                    "short": "Admin",         "lat": 1.34451, "lon": 103.68090},
    {"id": "NYAUD",   "name": "Nanyang Auditorium",                                         "short": "NY Auditorium", "lat": 1.34399, "lon": 103.68011},
    {"id": "CHC",     "name": "Chinese Heritage Centre",                                    "short": "CHC",           "lat": 1.34389, "lon": 103.68416},
    {"id": "YUNNAN",  "name": "Yunnan Garden",                                               "short": "Yunnan Garden", "lat": 1.34258, "lon": 103.68505},

    # ===== FOOD & DINING =====
    {"id": "NSFOOD",  "name": "North Spine Food Court (Koufu)",                             "short": "NS Food Court", "lat": 1.34699, "lon": 103.68005},
    {"id": "SSFOOD",  "name": "South Spine Food Court (Fine Food)",                         "short": "SS Food Court", "lat": 1.34243, "lon": 103.68236},

    # ===== SPORTS & RECREATION =====
    {"id": "SRC",     "name": "Sports and Recreation Centre",                               "short": "SRC",           "lat": 1.34921, "lon": 103.68771},
    {"id": "WAVE",    "name": "The Wave",                                                   "short": "The Wave",      "lat": 1.34869, "lon": 103.68925},

    # ===== HEALTH =====
    {"id": "UHS",     "name": "University Health Service (Raffles Medical)",                 "short": "Health Centre", "lat": 1.34535, "lon": 103.68268},

    # ===== TRANSPORT =====
    {"id": "JW4",     "name": "JW4 MRT Station (North Spine)",                              "short": "JW4 MRT",      "lat": 1.34854, "lon": 103.68112},
    {"id": "JW5",     "name": "JW5 MRT Station (Pioneer / Nanyang Link)",                   "short": "JW5 MRT",      "lat": 1.34287, "lon": 103.67859},

    # ===== HALLS OF RESIDENCE — Individual (1-16) =====
    {"id": "HALL1",   "name": "Hall 1",                                                     "short": "Hall 1",        "lat": 1.34784, "lon": 103.68619},
    {"id": "HALL2",   "name": "Hall 2",                                                     "short": "Hall 2",        "lat": 1.34781, "lon": 103.68617},
    {"id": "HALL3",   "name": "Hall 3",                                                     "short": "Hall 3",        "lat": 1.35069, "lon": 103.68199},
    {"id": "HALL4",   "name": "Hall 4",                                                     "short": "Hall 4",        "lat": 1.34406, "lon": 103.68579},
    {"id": "HALL5",   "name": "Hall 5",                                                     "short": "Hall 5",        "lat": 1.34425, "lon": 103.68683},
    {"id": "HALL6",   "name": "Hall 6",                                                     "short": "Hall 6",        "lat": 1.34791, "lon": 103.68700},
    {"id": "HALL7",   "name": "Hall 7",                                                     "short": "Hall 7",        "lat": 1.35471, "lon": 103.68450},
    {"id": "HALL8",   "name": "Hall 8",                                                     "short": "Hall 8",        "lat": 1.35075, "lon": 103.68511},
    {"id": "HALL9",   "name": "Hall 9",                                                     "short": "Hall 9",        "lat": 1.35256, "lon": 103.68553},
    {"id": "HALL10",  "name": "Hall 10",                                                    "short": "Hall 10",       "lat": 1.35422, "lon": 103.68565},
    {"id": "HALL11",  "name": "Hall 11",                                                    "short": "Hall 11",       "lat": 1.35470, "lon": 103.68635},
    {"id": "HALL12",  "name": "Hall 12",                                                    "short": "Hall 12",       "lat": 1.35127, "lon": 103.68085},
    {"id": "HALL13",  "name": "Hall 13",                                                    "short": "Hall 13",       "lat": 1.35139, "lon": 103.68048},
    {"id": "HALL14",  "name": "Hall 14",                                                    "short": "Hall 14",       "lat": 1.35323, "lon": 103.68243},
    {"id": "HALL15",  "name": "Hall 15",                                                    "short": "Hall 15",       "lat": 1.35303, "lon": 103.68245},
    {"id": "HALL16",  "name": "Hall 16",                                                    "short": "Hall 16",       "lat": 1.35023, "lon": 103.68102},

    # ===== HALLS OF RESIDENCE — Named =====
    {"id": "PIONEER", "name": "Pioneer Hall",                                               "short": "Pioneer Hall",  "lat": 1.34614, "lon": 103.68933},
    {"id": "CRESCENT","name": "Crescent Hall",                                              "short": "Crescent Hall", "lat": 1.34600, "lon": 103.68800},
    {"id": "BINJAI",  "name": "Binjai Hall",                                                "short": "Binjai Hall",   "lat": 1.35429, "lon": 103.68769},
    {"id": "TANJONG", "name": "Tanjong Hall",                                               "short": "Tanjong Hall",  "lat": 1.35400, "lon": 103.68800},
    {"id": "BANYAN",  "name": "Banyan Hall",                                                "short": "Banyan Hall",   "lat": 1.35417, "lon": 103.68846},
    {"id": "SARACA",  "name": "Saraca Hall",                                                "short": "Saraca Hall",   "lat": 1.35518, "lon": 103.68489},
    {"id": "TAMARIND","name": "Tamarind Hall",                                              "short": "Tamarind Hall", "lat": 1.35488, "lon": 103.68499},

    # ===== HALLS OF RESIDENCE — Graduate =====
    {"id": "GHALL1",  "name": "Graduate Hall 1",                                            "short": "Grad Hall 1",   "lat": 1.35545, "lon": 103.68725},
    {"id": "GHALL2",  "name": "Graduate Hall 2",                                            "short": "Grad Hall 2",   "lat": 1.35563, "lon": 103.68608},
]

NTU_CENTER = (1.34700, 103.68300)  # Adjusted for expanded campus coverage
MAP_HTML_PATH = "data/map.html"
