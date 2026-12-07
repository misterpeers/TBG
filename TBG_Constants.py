from itertools import chain
from enum import Enum

# Shared
STANDARD_BASE_LINE = 0.2  # General baseline probability for team influence
CHAOS_RANGE = 0.02 # +/- range when calculating random chaos for factors

# get_yards_gained
BASE_LINE_PROB = 0.1  # Base chance of gaining yards on a play
ADV_BONUS_UNDER_HALF = 0.2  # Bonus if team is in own half (less risky)
ADV_PENALTY_OVER_HALF = -0.2  # Penalty if team is in opponent's half (more risky)
PASS_BACK_THRESHOLD_BASE = 0.3  # Base chance of passing backwards
PASS_BACK_THRESHOLD_SCALE = 0.5  # Scaling factor for pass-back chance based on conditions
BASE_GAIN = 5  # Minimum yard gain on a successful play
MAX_GAIN = 25  # Maximum yard gain on a play
MAX_LOSS = 10  # Maximum yards that can be lost on a failed play
INTERCEPTION_BASE_CHANCE = 0.2  # Base chance of interception
INTERCEPTION_STYLE_SCALE = 0.15  # Modifier for interception based on defensive style

# goalOutcome
ZONE_1_BASE_CHANCE = 0.2  # Chance of goal from Zone 1 (70–79 yards)
ZONE_2_BASE_CHANCE = 0.4  # Chance of goal from Zone 2 (80–89 yards)
ZONE_3_BASE_CHANCE = 0.8  # Chance of goal from Zone 3 (90+ yards)
ZONE_4_BASE_CHANCE = 0.005  # Low chance of goal from Zone 4 (<70 yards)

# corner_kick_outcome
GOAL_KICK_THRESHOLD = 0.20  # Chance the outcome is a goal kick
INTERCEPTION_THRESHOLD = 0.40  # Chance the outcome is an interception
FOUL_DEFENSE_THRESHOLD = 0.60  # Chance the outcome is a foul on the defense
SAVE_THRESHOLD = 0.80  # Chance the outcome is a save

# free_kick_outcome
DIST_PROB_BASE = 0.15       # Base probability of scoring from 70 yards
DIST_PROB_STEP = 0.02       # Increase in scoring probability per yard over 70
DIST_PROB_MIN_YARD = 70     # Minimum yard line where distance-based scoring starts

# get_goal_scorer
GOALSCORER_PLAYERS = ["A1", "A2", "M1", "M2", "M3", "M4", "D1", "D2", "D3", "D4"]

GOALSCORER_WEIGHTS = {
    "Normal":     [0.4, 0.4, 0.075, 0.075, 0.075, 0.075, 0.05, 0.05, 0.05, 0.05],  # Attacker > Midfielders > Defenders
    "Free Kick":  [0.1, 0.1, 0.15, 0.15, 0.15, 0.15, 0.05, 0.05, 0.05, 0.05],      # Increased chance for midfielders
    "Corner Kick":[0.1] * 10,                                                     # Equal chance across all players
    "Penalty":    [0.4, 0.4, 0.075, 0.075, 0.075, 0.075, 0.05, 0.05, 0.05, 0.05],  # Typically attacker or midfielder
}

# get_goal_assist
ASSIST_WEIGHTS = {
    "Normal": {"A1": 0.15, "A2": 0.15, "M1": 0.2, "M2": 0.2, "M3": 0.2, "M4": 0.2, "D1": 0.05, "D2": 0.05, "D3": 0.05, "D4": 0.05},
    "Free Kick": {"A1": 0.1, "A2": 0.1, "M1": 0.15, "M2": 0.15, "M3": 0.15, "M4": 0.15, "D1": 0.1, "D2": 0.1, "D3": 0.05, "D4": 0.05},
    "Corner Kick": {"A1": 0.1, "A2": 0.1, "M1": 0.1, "M2": 0.1, "M3": 0.1, "M4": 0.1, "D1": 0.1, "D2": 0.1, "D3": 0.1, "D4": 0.1},
    "Penalty": None  # No assist for penalty
}

# get_attendance
FINAL_STADIUM_CAPACITY = 140_000
ATTENDANCE_VARIATION = 0.05  # 5% variation

# match_data updates
POSS_DELTA = 0.01
POSS_MULTI = 20

# Player creation
# Group skills by player role
goalkeeper_skills = ["reflexes", "kicking", "distribution", "saving"]
defender_skills = ["tackling", "marking", "interceptions", "awareness"]
midfielder_skills = ["vision", "short_passing", "long_passing", "ball_control"]
attacker_skills = ["finishing", "dribbling", "shot_power", "sprint_speed"]
intelligence_skills = ["decision_making", "anticipation", "game_iq", "adaptability"]
general_skills = ["positioning", "strength", "composure", "agility"]

# Maintain order, remove duplicates
all_skills = []
for group in [goalkeeper_skills, defender_skills, midfielder_skills, attacker_skills, intelligence_skills, general_skills]:
    for skill in group:
        if skill not in all_skills:
            all_skills.append(skill)

# Pitch coordinates based on a 9 x 4 layout where the x axis is 0 to 8 and the y axis is 0 to 3

# Player coordinates
attacker_coords = {
    0: (8, 1),
    1: (6, 0),
    2: (6, 1),
    3: (6, 2),
    4: (6, 3),
    5: (4, 0),
    6: (4, 1),
    7: (4, 2),
    8: (4, 3),
    9: (2, 2),
    10: (2, 1)
}

defender_coords = {
    0: (0, 2),
    1: (2, 3),
    2: (2, 2),
    3: (2, 1),
    4: (2, 0),
    5: (4, 3),
    6: (4, 2),
    7: (4, 1),
    8: (4, 0),
    9: (6, 2),
    10: (6, 1)
}

# Pitch styles
PITCH_STYLES = {
    "short": (90, 60),
    "standard": (110, 72),
    "long": (120, 72),
    "narrow": (110, 60),
    "wide": (110, 80),
}

SCORE_ZONE_MODIFIERS = {
    "short": 0.25,
    "standard": 0.3,
    "long": 0.35,
    "narrow": 0.3,
    "wide": 0.3,
}

# Zones for players (x, y) - x-axis: Horizontal position along the pitch length (goal to goal) and y-axis: Vertical position across the pitch width (sideline to sideline)
#"ROLE": ((x_min, x_max), (y_min, y_max))

POSITION_ZONES = {
    "GK":  (0, 16, 12, 58),

    "RWB": (0, 110, 0, 17),
    "RB":  (0, 55, 0, 17),
    "CBR": (0, 55, 18, 35),
    "CB":  (0, 55, 18, 53),
    "CBC": (0, 55, 27, 44),
    "CBL": (0, 55, 36, 53),
    "LB":  (0, 55, 54, 72),
    "LWB":  (0, 110, 54, 72),

    "RM":  (18, 110, 0, 17),
    "CMR": (18, 92, 18, 35),
    "CMA": (36, 92, 18, 53), 
    "CM":  (18, 92, 18, 53),
    "CMC": (18, 92, 27, 44),
    "CMD": (18, 69, 18, 53), 
    "CML": (18, 92, 36, 53),
    "LM":  (18, 110, 54, 72),

    "RW":  (73, 110, 0, 17),
    "STR": (80, 110, 18, 35),
    "ST":  (80, 110, 18, 53),
    "STL": (80, 110, 36, 53),
    "LW":  (73, 110, 54, 72)
}

DEF_ZONES = {
    "GK":  (0, 16, 12, 58),

    "RWB": (0, 110, 0, 17),
    "RB":  (0, 55, 0, 17),
    "CBR": (0, 55, 18, 35),
    "CB":  (0, 55, 18, 53),
    "CBC": (0, 55, 27, 44),
    "CBL": (0, 55, 36, 53),
    "LB":  (0, 55, 54, 72),
    "LWB":  (0, 110, 54, 72),

    "RM":  (18, 110, 0, 17),
    "CMR": (18, 92, 18, 35),
    "CMA": (36, 92, 18, 53), 
    "CM":  (18, 92, 18, 53),
    "CMC": (18, 92, 27, 44),
    "CMD": (18, 69, 18, 53), 
    "CML": (18, 92, 36, 53),
    "LM":  (18, 110, 54, 72),

    "RW":  (73, 110, 0, 17),
    "STR": (80, 110, 18, 35),
    "ST":  (80, 110, 18, 53),
    "STL": (80, 110, 36, 53),
    "LW":  (73, 110, 54, 72)
}

formations_dict = {
    "Classic": (4, 4, 2),
    "Attacking": (4, 3, 3),
    "Wing-back": (3, 5, 2),
    "Defensive": (5, 3, 2),
    "Packed Midfield": (4, 5, 1),
    "Flexible": (3, 4, 3),
    "Compact": (5, 4, 1),
    "Flooded Midfield": (3, 6, 1)
}

class PitchCondition(Enum):
    NORMAL = "normal"
    HEAVY = "heavy"
    FAST = "fast"
    SLIPPERY = "slippery"
    WET = "wet"


TACTICAL_STYLES = {
    "high_press": {
        "press_factor": 0.8,
        "line_push": 0.75,
        "attack_push": 1.1
    },
    "balanced": {
        "press_factor": 0.5,
        "line_push": 0.6,
        "attack_push": 1.0
    },
    "deep_block": {
        "press_factor": 0.3,
        "line_push": 0.4,
        "attack_push": 0.9
    }
}


TACKLE_TYPES = {
    "stand": {"risk": 0.1, "success_mod": 0.2, "foul_mod": 0.1},
    "poke":  {"risk": 0.2, "success_mod": 0.1, "foul_mod": 0.2},
    "slide": {"risk": 0.4, "success_mod": -0.1, "foul_mod": 0.5}
}


ACTION_PRIORITIES = {
    "Clearance": 1,
    "Interception": 1,
    "Movement": 2,
    "Pass Attempt": 1,
    "Save Attempt": 1,
    "Shot Attempt": 1,
    "Tackle Attempt": 1
}

FORCED_ACTIONS = {
    "at": "Added Time",
    "att": "Attendance",
    "ck": "Corner Kick",
    "fk": "Free Kick",
    "g": "Goal",
    "gk": "Goal Kick",
    "he": "Half End",
    "ko": "Kick Off",
    "pen": "Penalty",
    "ti": "Throw In",
}












