import TBG_Classes as tbg_classes
import TBG_Functions as tbg_functions
import TBG_Team as tbg_team
import TBG_Constants as tbg_constants

import random
import math

# =========================================================================================================================
# Shooting Outcome ========================================================================================================
# =========================================================================================================================     

def shoot_outcome(att_team, ball, def_team, direction, event_log, game_state, match_stats, pitch_length, pitch_width, player_data, 
                  player_id, player_state, player_weighting, sx, sy, tip, shot_type=None):
    """
    Determines the outcome of a shot event based on player traits & match context, and tactical decisions.
    Args:
        def_team (dict): Defending team combined data (Class: TeamContext)
        direction (str): Attacking team direction of play (ltr or rtl)
        pitch_length (int): Length of pitch
        pitch_width (int): Width of pitch
        player_data (dict): Attacker's player data (Class: Player)
        player_state (dict): Dictionary of player related statistics for both sets of players
        player_weighting (float): Attacker's efficiency weighting (fitness + confidence + stamina)
        shot_type (str): Type of shot being performed
        sx (int): Attacker's current x axis position on pitch
        sy (int): Attacker's current y axis position on pitch
        tip (int): Team in possession, 0/1, home/away team. 
    Returns:
        outcome (str): Representing the result of the shot ("Missed", "Saved", "Goal", etc.).
    """  
    # Extract defensive players
    def_players = def_team.players

    # Set nip
    nip = 1 if tip == 0 else 0

    # Determine size of wall if free kick
    wall_positions = []
    if shot_type == "Free Kick":
        wall_positions = generate_wall(def_players, direction, nip, pitch_length, player_state, sx)
        is_free_kick = True
    else:
        wall_positions = None
        is_free_kick = False

    # Determine shot target
    target_zone = calculate_shot_target(direction, is_free_kick, pitch_length, player_data, player_state, player_weighting,
                                        sx, wall_positions)

    # Calculate foot effectiveness
    preferred_foot = player_data.pref_foot
    foot_effectiveness = 1.0 if shot_type != "Normal" else calculate_foot_effectiveness(direction, sy, pitch_width, preferred_foot)

    # Calculate kick power
    finishing = player_data.skills.get("finishing")
    shot_power = player_data.skills.get("shot_power")
    kick_power = calculate_kick_power(finishing, shot_power, player_weighting, foot_effectiveness)

    # Determine outcome
    valid_zones = [(x, y) for x in range(5) for y in range(3)]
    if target_zone not in valid_zones:
        outcome = "Missed"
    else:
        outcome = goalkeeper_reaction(def_players, direction, nip, pitch_length, player_state, target_zone,
                                     shot_power, sx)

    # Update ball state
    ball_target = get_shot_target(target_zone, outcome, direction, pitch_length, pitch_width)
    coords = {"ball_target": ball_target}          
    tbg_functions.handle_ball_update("Shot", **coords)
           
    # Log outcome
    game_state.shot_outcome = outcome
    game_state.turn_outcome = "Shot"
    game_state.shot_mode = True

def calculate_foot_effectiveness(direction, sy, pitch_width, preferred_foot):
    """
    Estimates the effectiveness of a shot based on foot usage and pitch position.
    
    Args:
        direction (str): 'ltr' or 'rtl' indicating attacking direction.
        sy (int): Y-axis position of the ball on the pitch.
        pitch_width (int): Total width of the pitch.
        preferred_foot (str): Player's preferred foot ('left' or 'right').

    Returns:
        float: Effectiveness multiplier (typically between 0.85 and 1.0).
    """
    # Normalize side of pitch based on direction
    attacking_right_side = (direction == "ltr" and sy < pitch_width / 2) or \
                           (direction == "rtl" and sy > pitch_width / 2)

    # Infer likely foot used
    likely_foot = "R" if attacking_right_side else "L"

    # Random chance to use opposite foot (simulate variability)
    if random.random() < 0.15:  # 15% chance to switch foot
        likely_foot = "L" if likely_foot == "R" else "R"

    # Determine effectiveness
    if likely_foot == preferred_foot:
        return 1.0  # No penalty
    else:
        # Penalty scales with distance from center
        distance_from_center = abs(sy - pitch_width / 2) / (pitch_width / 2)
        penalty = 0.05 + 0.1 * distance_from_center  # 5–15% penalty
        return max(0.85, 1.0 - penalty)


def calculate_kick_power(*skills, player_weighting, foot_effectiveness):
    """
    Calculates kick power based on up to 4 skill values or a single pre-averaged score,
    with contextual weighting from player attributes and foot preference.
    
    Args:
        *skills (float): Skill ratings (0–100 scale), e.g. passing, shooting, strength.
                         Can be one pre-averaged score or multiple individual ratings.
        player_weighting (float): Attacker's efficiency weighting (fitness + confidence + stamina)
        foot_effectiveness (float): Foot effectiveness based on which foot has been used.
    
    Returns:
        int: Kick power rating (1, 2, or 3).
    """
    if not skills:
        return 1  # Minimum power fallback

    # Handle single pre-averaged skill
    if len(skills) == 1 and isinstance(skills[0], (int, float)):
        avg_skill = skills[0]
    else:
        avg_skill = sum(skills) / len(skills)

    # Apply weight to average skill
    weighted_skill = avg_skill * player_weighting * foot_effectiveness

    # Exponential model
    raw_power = math.exp(weighted_skill / 100) - 1

    # Clamp to tiers
    if raw_power < 0.5:
        return 1
    elif raw_power < 1.0:
        return 2
    else:
        return 3


# Function to generate a defensive wall if free kick
def generate_wall(def_players, direction, nip, pitch_length, player_state, sx):
    """
    Builds a reactive wall from goalkeeper input and updates defender positions
    based on individual jump outcomes.
    Args:
        def_players (dict): Dictionary of defensive players
        direction (str): Attacking team direction of play (ltr or rtl)
        nip (int): Team not in possession, 0/1, home/away team. 
        pitch_length (int): Length of pitch
        player_state (dict): Dictionary of player related statistics for both sets of players
        sx (int): Attacker's current x axis position on pitch
    Returns:
        wall_positions: List of (x, y) coordinates for each defender's coverage
    """
    # Calculate gk_score
    gk_iq = tbg_team.get_player_skill(def_players, 0, "game_iq")
    gk_decision = tbg_team.get_player_skill(def_players, 0, "decision_making")
    gk_positioning = tbg_team.get_player_skill(def_players, 0, "positioning")
    gk_adapt = tbg_team.get_player_skill(def_players, 0, "adaptability")
    gk_score = ((gk_iq + gk_decision + gk_positioning + gk_leadership) / 100) / 4

    # Calculate weights
    gk_weight = tbg_functions.calculate_weighting(def_players, player_state, 0, nip)

    # Update gk_score
    gk_score *= gk_weight

    # Candidate selection for wall - best 4 players
    candidates = []
    for pid, player in def_players.items():
        if pid == goalkeeper_id:
            continue  # Goalkeeper not in scope
    
        state = player_state.get(pid, {}).get(nip, {})
        red_cards = state.get("red card", 0)
        if red_cards == 1:
            continue  # Player has been sent off
    
        fitness = player.fitness
        height = player.height 
        stamina = state.get("stamina")
        confidence = state.get("confidence")
        skills = tbg_team.get_average_skill_group(def_players, pid, "general")
    
        # Weighted score
        weight = ((fitness + stamina + confidence) / 100) / 3
        score = (skills / 100) * weight * (height / MAX_HEIGHT)
    
        candidates.append((pid, score))

    # =====================================================================================
    # Helper function to get pitch zone where free kick is taken ==========================
    def get_zone(direction, pitch_length, sx):
        """
        Retrieves the 'zone' of the pitch where the free kick is being taken from.
        Args:
            direction (str): Attacking team direction of play (ltr or rtl)
            pitch_length (int): Length of pitch
            sx (int): Attacker's current x axis position on pitch
        Returns:
            str: Zone name ("box_area", "midfield", "deep_field", "no_threat")
        """
        
        if direction == "ltr":
            if px >= pitch_length - 23:
                return "box_area"
            elif px >= pitch_length - 28:
                return "midfield"
            elif px >= pitch_length - 30:
                return "deep_field"
        elif direction == "rtl":
            if px <= 23:
                return "box_area"
            elif px <= 28:
                return "midfield"
            elif px <= 30:
                return "deep_field"
        
        return "no_threat"

    # =====================================================================================

    # =====================================================================================
    # Helper function to determin the number of wall columns ==============================       
    def get_wall_columns(direction, gk_score, pitch_length, sx):
        """
        Determines the number of columns the goalkeeper needs for cover.
        Args:
            direction (str): Attacking team direction of play (ltr or rtl)
            gk_score (float): Goalkeeper's intelligence score
            pitch_length (int): Length of pitch
            sx (int): Attacker's current x axis position on pitch
        Returns:
            wall_columns (int): The number of columns for the wall
        """
        # Retreive zone
        zone = get_zone(direction, pitch_length, sx)

        # Use zone and gk_score to determine number of columns
        if zone == "box_area":
            wall_columns = [1, 2, 3, 4]  # High threat — max coverage
        elif zone == "midfield":
            if gk_score > 80:
                wall_columns = [1, 2, 3, 4]
            elif gk_score > 60:
                wall_columns = [2, 3, 4]
            else:
                wall_columns = [2, 3]
        elif zone == "deep_field":
            wall_columns = [2, 3]  # Only partial wall needed
        else:
            wall_columns = []  # Too far for realistic wall setup
    
        return wall_columns
    # =====================================================================================

    # Determine number of columns and players for the wall
    wall_columns = get_wall_columns(direction, gk_score, pitch_length, sx)
    wall_size = len(wall_columns)
    wall_players = [pid for pid, _ in sorted(candidates, key=lambda x: -x[1])[:wall_size]]

    # Determine if wall players jump
    wall_positions = []
    for col, pid in zip(wall_columns, wall_players):
        fitness = def_players[pid].fitness
        comp = tbg_team.get_player_skill(def_players, pid, "composure")
        dec_mak = tbg_team.get_player_skill(def_players, pid, "decision_making")
        state = player_state.get(pid, {}).get(nip, {})
        stamina = state.get("stamina")
        confidence = state.get("confidence")
        jump_score = (((comp + dec_mak) / 100) / 2) * (((fitness + stamina + confidence) / 100) / 3)
        did_jump = random.random() < jump_score

        # Coverage rows: jumped blocks top, stayed covers low
        coverage_rows = [1, 2] if did_jump else [0, 1]
        wall_positions.extend((col, y) for y in coverage_rows)

    return wall_positions

# Function to determine attacking player's target
def calculate_shot_target(direction, is_free_kick, pitch_length, player_data, player_state, player_weighting,
                          sx, wall_positions):
    """
    Calculates shot target based on attacker profile, wall layout, and match context.
    Args:
        direction (str): Attacking team direction of play (ltr or rtl)
        is_free_kick: bool — is this a free kick?
        pitch_length (int): Length of pitch
        player_data (dict): Attacker's player data (Class: Player)
        player_state (dict): Dictionary of player related statistics for both sets of players
        player_weighting (float): Attacker's efficiency weighting (fitness + confidence + stamina)
        sx (int): Attacker's current x axis position on pitch
        wall_positions: optional list of (x, y) positions blocked by the wall
    Returns:
    - (x, y): coordinates of selected shot target
    """

    goal_zones = [(x, y) for x in range(5) for y in range(3)]  # full 5x3 grid

    # Remove blocked zones if free kick
    available_zones = [
        zone for zone in goal_zones
        if zone not in wall_positions
    ] if is_free_kick and wall_positions else goal_zones

    # Attacker skill and decision factors
    decision_making = player_data.skills.get("decision_making")
    game_iq = player_data.skills.get("game_iq")
    composure = player_data.skills.get("composure")
    finishing = player_data.skills.get("finishing")

    # Calculate distance to goal based on direction
    if direction == "ltr": 
        distance_to_goal = pitch_length - sx
        box_edge = pitch_length - 18
        mid_range_edge = pitch_length - 35
    else: 
        distance_to_goal = sx
        box_edge = 18
        mid_range_edge = 35
    
    # Apply penalty based on distance to goal
    if distance_to_goal <= box_edge:
        distance_penalty = 0
    elif distance_to_goal <= mid_range_edge:
        distance_penalty = (distance_to_goal - box_edge) * 0.05
    else:
        distance_penalty = (mid_range_edge - box_edge) * 0.05 + (distance_to_goal - mid_range_edge) * 0.15

    # Decision logic
    decision_score = ((decision_making + finishing + game_iq) / 100) / 3 * player_weighting - distance_penalty

    # Zone selection
    target_zone = random.choice(available_zones) if random.random() < decision_score and available_zones else random.choice(goal_zones)

    # Composure shake-up
    if random.random() > composure / 100:
        target_zone = (
            max(0, min(4, target_zone[0] + random.choice([-1, 0, 1]))),
            max(0, min(2, target_zone[1] + random.choice([-1, 0, 1])))
        )

    # Apply deviation using shooting accuracy
    shooting_accuracy = max(0, (finishing / 100) * player_weighting - distance_penalty)
    target_zone = apply_deviation(shooting_accuracy, target_zone)
    target_zone = (
        max(0, min(4, target_zone[0])),
        max(0, min(2, target_zone[1])),
    )
    if available_zones and target_zone not in available_zones:
        deviated_zone = target_zone
        target_zone = min(
            available_zones,
            key=lambda zone: (zone[0] - deviated_zone[0]) ** 2
            + (zone[1] - deviated_zone[1]) ** 2,
        )

    return target_zone

# Function to apply a deviation to the current target_zone
def apply_deviation(accuracy, target_zone):
    """
    Applies deviation to a target zone based on player's accuracy.
    May result in a shot drifting off-target.
    Args:
        accuracy (int): player's shooting accuracy (0–100)
        target_zone (tuple): original shot coordinates (x, y)
    Returns:
        tuple: possibly off-target coordinates
    """
    max_deviation = 2
    deviation_chance = 1 - (accuracy / 100)

    if random.random() < deviation_chance:
        dx = random.randint(-max_deviation, max_deviation)
        dy = random.randint(-max_deviation, max_deviation)
        return (target_zone[0] + dx, target_zone[1] + dy)
    else:
        return target_zone

# Function to check the goalkeeper's reaction
def goalkeeper_reaction(def_players, direction, nip, pitch_length, player_state, target_zone, shot_power, sx):
    """
    Determines goalkeeper reaction to shot on goal.
    Args:
        def_players (dict): Dictionary of defensive players
        direction (str): Attacking team direction of play (ltr or rtl)
        nip (int): Team not in possession, 0/1, home/away team. 
        pitch_length (int): Length of pitch
        player_state (dict): Dictionary of player related statistics for both sets of players
        target_zone (tuple): Coordinates of selected shot target (x, y)
        shot_power (int): Shot power grading (1 to 3)
        sx (int): Attacker's current x axis position on pitch
    Returns:
        str: Outcome of shot on goal based on goalkeeper reaction
    """  
    # Obtain goalkeeper skills
    reflexes = tbg_team.get_player_skill(def_players, 0, "reflexes")
    saving = tbg_team.get_player_skill(def_players, 0, "saving")
    anticipation = tbg_team.get_player_skill(def_players, 0, "anticipation")
    gk_score = (reflexes + saving + anticipation) / 3 / 100  # Normalized score

    # Apply weighting with clamp
    gk_weight = tbg_functions.calculate_weighting(def_players, player_state, 0, nip)
    gk_weight = max(0.5, min(gk_weight, 1.5))  # Clamp between 0.5 and 1.5
    gk_score *= gk_weight

    # Reaction challenge using nonlinear model
    distance_to_goal = pitch_length - sx if direction == "ltr" else sx
    reaction_challenge = shot_power / (math.sqrt(distance_to_goal + 1))

    # Define zone difficulties
    centre = [(2, y) for y in range(3)]
    off_centre = [(1, y) for y in range(3)] + [(3, y) for y in range(3)]
    outside = [(0, y) for y in range(3)] + [(4, y) for y in range(3)]

    if target_zone in centre:
        zone_difficulty = 1.0
    elif target_zone in off_centre:
        zone_difficulty = 1.25
    elif target_zone in outside:
        zone_difficulty = 1.5  
    else:
        zone_difficulty = 2.0  # Shouldn't happen now, but safe fallback

    # Final save probability
    save_probability = gk_score / (reaction_challenge * zone_difficulty * 10)

    # Roll for outcome
    roll = random.random()

    # Check roll vs save_probability
    if roll < min(1.0, save_probability):
        
        # Determine save type
        save_roll = random.random()
        held_threshold = min(0.6, gk_score)  # Better GK means better chance to hold
        corner_threshold = 0.9 if shot_power == 3 else 0.85  # More power = higher chance of deflection

        # Check save_roll vs thresholds
        if save_roll < held_threshold:
            outcome = "Saved - Held by keeper"
        elif save_roll < corner_threshold:
            outcome = "Saved - Deflected for corner"
        else:
            outcome = "Saved - Rebounded into play"
    
    elif roll > 0.95:
        x, y = target_zone
        if x in [0, 4] or y == 2:
            if random.random < 0.5:
                outcome = "Post - Rebounded into play"
            else:
                outcome = "Post - Rebounded out of play" 
            
        else:
            outcome = "Goal"
    else:
        outcome = "Goal"
    
    return outcome

def get_shot_target(target_zone, outcome, direction, pitch_length, pitch_width):
    """
    Converts abstract goal-face target_zone + outcome into a real pitch coordinate (shot_target),
    and determines if the ball is in_air.
    Args:
        target_zone (tuple): (x, y) zone on goal face grid (0–4, 0–2).
        outcome (str): Shot outcome ("Goal", "Missed", "Saved", "Post", etc.).
        direction (str): 'ltr' or 'rtl' attacking direction.
        pitch_length (int): Length of pitch.
        pitch_width (int): Width of pitch.
    Returns:
        dict: {
            "shot_target": (px, py),
            "in_air": bool
        }
    """
    # Hard coded goal dimensions
    goal_width = 8.0
    goal_height = 2.67

    # Set target zone
    gx, gy = target_zone

    # --- Step 1: Map target_zone to goal mouth coordinates ---
    zone_width = goal_width / 5
    zone_height = goal_height / 3

    local_x = gx * zone_width + zone_width / 2
    local_y = gy * zone_height + zone_height / 2

    # Goal line position depends on direction
    px = pitch_length if direction == "ltr" else 0

    # Goal centered vertically in pitch
    goal_left_edge = pitch_width / 2 - goal_width / 2
    py = goal_left_edge + local_x

    # --- Step 2: Adjust based on outcome ---
    if "Post" in outcome:
        if gx == 0:
            py = goal_left_edge  # left post
        elif gx == 4:
            py = goal_left_edge + goal_width  # right post
        else:
            py += random.choice([-goal_width/2, goal_width/2])
    elif "Missed" in outcome:
        miss_offset = random.uniform(1.0, 2.0)
        py += random.choice([-miss_offset, miss_offset])
        if gy == 2:  # high miss
            local_y += random.uniform(1.0, 2.0)
    elif "Saved" in outcome:
        py = pitch_width / 2
    elif "Goal" in outcome:
        pass
    else:
        py += random.uniform(-0.5, 0.5)

    # --- Step 3: Determine if ball is in_air ---
    in_air = gy > 0  # y=1 or y=2 means ball is airborne

    return {
        "shot_target": (px, py),
        "in_air": in_air
    }

# =========================================================================================================================
# Tackling Outcome ========================================================================================================
# =========================================================================================================================

def tackle_outcome(att_team, ball, direction, event_log, game_state, match_stats, player_data, player_id, player_state, 
                   player_weighting, referee):
    """
    Determines if a tackle is successful based on player attributes, position, and tackle type.
    Code needs to:
        Find the attacking who has the ball. Ball class has possessed_by attribute
        Calculate the urgency based on match context
        Determine the type of tackle based on urgency
        Defender vs attacker match up with weightings
        Include positional & random factors
        
    """
    # Extract player in possession of ball
    att_players = att_team.players
    tip, att_id = ball.possessed_by
    attacker = att_players[att_id]
    bx, by = ball.field_position
    nip = 0 if tip == 1 else 1
    attacker_weight = tbg_functions.calculate_weighting(att_players, player_state, att_id, tip)

    # Defensive skill score
    defensive_score = (
        player_data.skills.get("tackling", 0) * 0.3 +
        player_data.skills.get("awareness", 0) * 0.2 +
        player_data.skills.get("positioning", 0) * 0.2 +
        player_data.skills.get("decision_making", 0) * 0.2 +
        player_data.skills.get("composure", 0) * 0.1
    )

    # Attacker skill score
    attacker_score = (
        attacker.skills.get("dribbling", 0) * 0.3 +
        attacker.skills.get("anticipation", 0) * 0.2 +
        attacker.skills.get("sprint_speed", 0) * 0.2 +
        attacker.skills.get("agility", 0) * 0.2 +
        attacker.skills.get("composure", 0) * 0.1
    )

    # Normalize scores
    defensive_score = min(defensive_score * player_weighting, 1.0)
    attacker_score = min(attacker_score * attacker_weight, 1.0)

    # Determine urgency & tackle type
    urgency_level = calculate_urgency(bx, player_data, direction, match_stats, pitch_length, tip)
    tackle_type = choose_tackle_type(bx, defensive_score, direction, pitch_length, player_weighting, urgency_level)
    
    # Get tackle type modifiers
    tackle_profile = tbg_constants.TACKLE_TYPES.get(tackle_type, TACKLE_TYPES["stand"])
    success_mod = tackle_profile["success_mod"]

    # Base skill matchup
    skill_diff = max(min(attacker_score - defensive_score, 1.0), -1.0)

    # Positional influence
    if direction == "ltr":
        position_factor = (pitch_length - bx) / pitch_length
    else:
        position_factor = bx / pitch_length

    # Chaos & tactical bias
    chaos = random.uniform(-0.1, 0.1)
    tactic_bias = 1 # 0.1 if match_state.team_style == "pressing" else -0.05 << needs adjusting later

    # Raw success score
    raw_score = (
        0.8 * skill_diff +
        position_factor +
        tactic_bias +
        success_mod +
        chaos
    )

    # Calculate final success_chance
    success_chance = tbg_functions.sigmoid(raw_score)

    # Test if success_chance wins
    if random.random() < success_chance:  

        # Set default card_result value
        game_state.card_result = None

        # Successful tackle, determine if foul is committed
        foul_score, in_pen_box = calculate_foul_score(bx, direction, match_stats, nip, pitch_length, referee, tackle_type, tip)
        foul_level = random.random()
        if foul_score > foul_level:
            
            # A foul is called, determine if card is shown and set piece type
            game_state.card_result = handle_card_decision(bx, nip, pitch_length, player_state, player_id, referee)
            game_state.set_piece_type = "pen" if in_pen_box else "fk"
            outcome = "Foul"
            
            game_state.terminate_turn()
            
        else:
            
            # no foul, successful tackle
            outcome = "Tackle"
            game_state.terminate_turn()
    else:
        
        # Unsuccessful tackle, attacker keeps ball
        outcome = "Retention"
            
    # Log outcome
    game_state.turn_outcome = outcome
    

def calculate_urgency(bx, defender, direction, match_stats, pitch_length, tip):
    """
    TBC
    """
    # Set nip based on tip
    nip = 0 if tip == 1 else 1
    
    # Apply positional pressure
    proximity_urgency = (pitch_length - bx) if direction == "ltr" else bx
    proximity_urgency /=100

    # Apply pressures based on score & time remaining
    tip_score = match_stats.score[tip]
    nip_score = match_stats.score[nip]
    score_pressure = 0.2 if tip_score > nip_score else 0.00
    time_pressure = 0.2 if match_time > 75 else 0.0

    # Check if defender has support
    has_support = bool(defender.find_support_players(self, teammates, direction))
    support_penalty = 0.2 if has_support else 0.0
    chaos = random.uniform(-0.05, 0.05)

    # Final urgency calculation
    urgency = (
        0.6 * proximity_urgency +
        score_pressure +
        time_pressure -
        support_penalty +
        chaos
    )

    return min(max(urgency, 0), 1)  # clamp between 0 and 1


def choose_tackle_type(bx, defensive_score, direction, pitch_length, player_weighting, urgency_level):
    """
    Determines the type of tackle based on ball position, defender attributes, urgency level, 
    and player's current efficiency.
    """

    # Calculate danger zone proximity (scaled but not absolute)
    if direction == "ltr":
        danger_zone = pitch_length - 20
        proximity_factor = max(0, (bx - danger_zone) / 20)
    else:
        danger_zone = 20
        proximity_factor = max(0, (danger_zone - bx) / 20)

    # Apply player weighting to defensive score
    adjusted_defensive_score = defensive_score * player_weighting

    # Composite decision score
    decision_score = (
        urgency_level * 0.4 +
        proximity_factor * 0.2 +
        adjusted_defensive_score * 0.4
    )

    # Tackle type thresholds
    if decision_score > 0.75:
        return "slide"
    elif decision_score > 0.5:
        return "poke"
    else:
        return "stand"


def calculate_foul_score(bx, direction, match_stats, nip, pitch_length, referee, tackle_type, tip):
    """
    Decides the foul score used to determine if a referee calls a foul on a tackle.
    """
    # Set foul_mod based on tackle_type
    tackle_profile = TACKLE_TYPES.get(tackle_type, TACKLE_TYPES["stand"])
    foul_mod = tackle_profile["foul_mod"]

    # Chaos factor
    chaos = random.uniform(-0.05, 0.05)

    # Positional influence
    if direction == "ltr":
        position_factor = (pitch_length - bx) / pitch_length
        in_pen_box = bx >= pitch_length - 18
    else:
        position_factor = bx / pitch_length
        in_pen_box = bx <= 18
    
    # Calculate base_score
    base_score = referee.foul_detection * (0.3 + 0.5 * position_factor + foul_mod)

    if in_pen_box:
        penalties_given = sum(match_stats.penalties)
        tip_penalties = match_stats.penalties[tip]
        nip_penalties = match_stats.penalties[nip]

        # Diminishing returns: each penalty reduces the ref's willingness
        fatigue_factor = 0.85 ** penalties_given

        # Balance pressure: if one team has had more penalties, increase chance for the other
        balance_bias = 1.0
        if tip_penalties < nip_penalties:
            balance_bias += 0.1 * (nip_penalties - tip_penalties)
        elif tip_penalties > nip_penalties:
            balance_bias -= 0.1 * (tip_penalties - nip_penalties)

        # Clamp balance_bias to avoid extreme swings
        balance_bias = max(0.1, min(1.2, balance_bias))

        # Calculate 
        penalty_box_adjustment = referee.penalty_tendency * fatigue_factor * balance_bias
        base_score *= penalty_box_adjustment

    # Add chaos & clamp
    foul_score = min(base_score + chaos, 2)

    # Calculate sigmoid
    sigmoid_score = tbg_functions.sigmoid(foul_score)

    # Dampen further in penalty box situations
    if yard_line >= 90:
        sigmoid_score *= penalty_box_adjustment
    
    return sigmoid_score, in_pen_box


def handle_card_decision(bx, nip, pitch_length, player_state, player_id, referee):
    """
    Decide if a yellow or red card is issued after a foul.
    """
    # Unpack player state
    player = player_state[player_id][nip]
    fouls = player.fouls
    yellow_cards = player.yellow_cards
    red_card = player.red_card

    # Compute position factor (more likely card in dangerous area)
    if direction == "ltr":
        position_factor = (pitch_length - bx) / pitch_length
    else:
        position_factor = bx / pitch_length

    # Base discipline score
    base_chance = 1.0 - referee.leniency

    # Calculate chaos
    chaos = random.uniform(-0.05, 0.05)

    # Yellow card logic
    yellow_prob = base_chance * referee.yellow_card_rate * (0.5 + 0.5 * position_factor) + chaos
    
    # Red card logic
    red_prob = base_chance * referee.red_card_rate * (0.1 + 0.5 * position_factor) + chaos

    # Adjust based on number of fouls
    if fouls >= 5:
        yellow_prob += 0.1 
        red_prob += 0.1 

    # Generate ref_base
    ref_base = random.random()

    # Check for red
    if red_card == 0:
        if ref_base < red_prob:
            card_result =  "Red Card"
        
    # Check for yellow
    if ref_base < yellow_prob:
        if yellow_cards == 1:
            card_result = "Red Card"  # 2nd yellow
        else:
            card_result = "Yellow Card"
    else:
        # No card
        card_result = "Foul"  # No card, just foul

    # Update player_state - DO WE MOVE THIS TO ANOTHER FUNCTION TO BE CALLED WHEN NEEDED
    if card_result in ["Yellow Card", "Red Card"]:

        # Update player cards statistics
        match card_result:
    
            case "Yellow Card":
                if player.yellow_cards == 0:
                    player.give_yellow()
                else:
                    player.second_yellow()
    
            case "Red Card":
                if player.red_card == 0:
                    player.give_red()
                else:
                    player.second_yellow()

    return card_result


# =========================================================================================================================
# Passing Outcome =========================================================================================================
# =========================================================================================================================

def pass_outcome(att_team, direction, game_state, opponents, player_data, player_state, player_weighting, 
                 sx, sy, target_data, tip):
    """
    Evaluates whether a pass from passer to receiver is successful.
    Returns: "Pass Success" or "Pass Fail"
    """
    nip = 1 if tip == 0 else 0
    rx, ry, ri = target_data
    receiver = player_state[tip][ri]
    receiver_data = att_team.players[ri]
    receiver_weighting = tbg_functions.calculate_weighting(att_team.players, player_state, ri, tip)
    INTERCEPTION_RADIUS=10

    # --- 1. Distance, Pass Type & Direction ---
    distance = ((rx - sx)**2 + (ry - sy)**2)**0.5
    if distance <= 15:
        pass_type = "short"
        difficulty_modifier = 0.8
        threshold = 0.4
    elif distance <= 30:
        pass_type = "medium"
        difficulty_modifier = 1.0
        threshold = 0.5
    else:
        pass_type = "long"
        difficulty_modifier = 1.2
        threshold = 0.7

    tolerance = 2  # buffer to avoid misclassification
    if direction == "ltr":  # attacking right
        if rx > sx + tolerance:
            pass_direction = "f"  # forwards
        elif rx < sx - tolerance:
            pass_direction = "b"  # backwards
        else:
            pass_direction = "s"  # sideways
    elif direction == "rtl":  # attacking left
        if rx < sx - tolerance:
            pass_direction = "f"  # forwards (since left is forward)
        elif rx > sx + tolerance:
            pass_direction = "b"  # backwards
        else:
            pass_direction = "s"  # sideways
    else:
        pass_direction = "s"  # fallback if unknown
        
    # --- 2. Skill Evaluation ---
    if pass_type == "short":
        passer_skill = (
            player_data.skills.get("short_passing", 50) +
            player_data.skills.get("vision", 50)
        ) / 2
    else:
        passer_skill = (
            player_data.skills.get("long_passing", 50) +
            player_data.skills.get("vision", 50)
        ) / 2

    receiver_skill = (
        receiver_data.skills.get("ball_control", 50) +
        receiver_data.skills.get("anticipation", 50) +
        receiver_data.skills.get("positioning", 50)
    ) / 3

    # Apply weightings and confidence
    passer_score = (passer_skill / 100) * player_weighting
    receiver_score = (receiver_skill / 100) * receiver_weighting

    # --- 3. Distance Penalty ---
    distance_penalty = max(0, (distance - 10)) * 0.05 * difficulty_modifier

    # --- 4. Interception Risk ---
    interception_risk = 0
    for opp in opponents:
        ox, oy = opp.field_position
        opp_distance = ((rx - ox)**2 + (ry - oy)**2)**0.5
        if opp_distance <= INTERCEPTION_RADIUS:
            interception_risk += 0.2  # Each close opponent adds risk

    # --- 5. Randomness ---
    randomness = random.uniform(-0.1, 0.1)

    # --- 6. Final Score ---
    raw_score = passer_score + receiver_score - distance_penalty - interception_risk + randomness
    final_score = tbg_functions.sigmoid(raw_score)

    outcome = "Pass - Success" if final_score >= threshold else "Pass - Fail"
    game_state.pass_direction = pass_direction
    
    # Log outcome
    game_state.turn_outcome = outcome

    # Update ball state

# =========================================================================================================================
# Movement ================================================================================================================
# =========================================================================================================================



# =========================================================================================================================
# Goal Kick/Clearance =====================================================================================================
# =========================================================================================================================

def goal_kick_outcome(match_context):
    """
    Simulate a goal kick: determine origin based on keeper's foot,
    calculate travel, update ball state, and log outcome.
    """
    # Unpack match_context
    (
        att_team, def_team, player_state, game_state, match_stats, 
        ball, referee, stadium, event_log
    )= match_context.unpack_context()

    # Possession index
    tip, nip = game_state.unpack_possession_context()

    # Unpack variables requied
    direction = att_team.data.pitch_direction
    pitch_length = stadium.pitch_length
    pitch_width = stadium.pitch_width
    player_data = att_team.players[0]
    preferred_foot = player_data.pref_foot

    # Determine origin of ball prior to kick
    origin_x, origin_y = goal_kick_origin(direction, pitch_length, pitch_width, preferred_foot)
    
    # Determine travel of ball post kick
    tx, ty = calculate_ball_travel(origin_x, origin_y, direction, pitch_length, pitch_width,
                                   min_distance=30, max_distance=60, lateral_range=15)

    # Process outcome
    ball.clearance((tx, ty), (origin_x, origin_y))

    # Log outcome
    game_state.turn_outcome = "GK"

    

def goal_kick_origin(direction, pitch_length, pitch_width, preferred_foot="R"):
    """
    Determine the starting position of the ball for a goal kick.
    """

    # X coordinate: depends on which side is defending
    if direction == "ltr":
        x = 0  # left goal line
    else:
        x = pitch_length  # right goal line

    # Y coordinate: depends on goalkeeper's preferred foot
    if preferred_foot == "L":
        # Slightly offset to the left side of the goal area
        y = pitch_width // 2 - 5
    else:
        # Slightly offset to the right side of the goal area
        y = pitch_width // 2 + 5

    return x, y

def clearance_outcome(att_team, ball, def_team, direction, nip, opponent, opponent_index, pitch_length, pitch_width, sx, sy):
    """
    Simulates the outcome of a clearance, factoring in direction and opponent proximity.
    """
    ox, oy = opponent.field_position

    # Use Euclidean distance for interception modeling
    distance = math.hypot(ox - sx, oy - sy)

    # Interception chance using exponential decay
    interception_chance = math.exp(-distance / 5)
    intercepted = random.random() < interception_chance

    if intercepted:
        tx = ox + random.randint(-2, 2)
        ty = oy + random.randint(-2, 2)
        outcome = "Intercepted"
    else:
        tx, ty = calculate_ball_travel(sx, sy, direction, pitch_length, pitch_width)
        outcome = "Cleared"

    # Clamp to pitch boundaries
    tx = max(0, min(pitch_length, tx))
    ty = max(0, min(pitch_width, ty))

    # Randomize clearance origin slightly to simulate imperfect kicks
    origin_x = sx + random.randint(1, 3) if direction == "ltr" else sx - random.randint(1, 3)
    origin_y = sy + random.randint(-2, 2)

    # Update ball state
    match outcome:
        case "Cleared":
            coords = {"target_pos": (tx, ty), "origin_pos": (origin_x, origin_y)}
        case "Intercepted":
            coords = {"nip": nip, "opponent_index": opponent_index, "opponent_position": (ox, oy)}
        case _:
            coords = {}
            
    tbg_functions.handle_ball_update(outcome, **coords)

    # Log outcome
    game_state.turn_outcome = outcome


def calculate_ball_travel(sx, sy, direction, pitch_length, pitch_width,
                          min_distance=20, max_distance=40, lateral_range=10):
    """
    Calculate where the ball lands after being kicked downfield.
    """
    travel_distance = random.randint(min_distance, max_distance)
    tx = sx + travel_distance if direction == "ltr" else sx - travel_distance
    ty = sy + random.randint(-lateral_range, lateral_range)

    # Clamp to pitch boundaries
    tx = max(0, min(pitch_length, tx))
    ty = max(0, min(pitch_width, ty))

    return tx, ty


# =========================================================================================================================
# Corner kicks ============================================================================================================
# =========================================================================================================================
def corner_kick_outcome(attack_style, att_team, ball, defensive_style, def_team, direction, kicker_id, nip,
                       player_state, stadium, tip):
    """
    Simulates a corner kick scenario in a football match by positioning players and delivering the ball.

    This function orchestrates the setup and execution of a corner kick, including:
    1. Determining the corner side and placing the ball.
    2. Selecting and positioning attacking players based on the team's strategy.
    3. Selecting and positioning defending players using man-marking or zonal defense.
    4. Simulating jostling movements between attackers and defenders.
    5. Delivering the ball into the penalty box.

    Parameters:
        attack_style (str): Strategy of the attacking team ('aggressive', 'balanced', or 'conservative').
        att_team (Team): The attacking team object containing player data.
        ball (Ball): The ball object with position and movement attributes.
        defensive_style (str): Strategy of the defending team ('man_marking' or 'zonal').
        def_team (Team): The defending team object containing player data.
        direction (str): Direction of play ('ltr' for left-to-right or 'rtl' for right-to-left).
        kicker_id (int): Index of the player taking the corner kick.
        nip (int): Index representing the defending team's current state snapshot.
        player_state (dict): Nested dictionary of player states indexed by player and team snapshot.
        stadium (Stadium): Object containing pitch dimensions and penalty box configuration.
        tip (int): Index representing the attacking team's current state snapshot.

    Returns:
        None. The function modifies `ball` and `player_state` in-place to reflect the corner kick setup and execution.
    """    
    # Stage 0: Box creation and ball placement based on current ball location
    bx, by = ball.field_position
    if direction == "ltr":
        corner_side = "right" if by <= stadium.pitch_width / 2 else "left"
        corner_x = 0 if corner_side == "left" else stadium.pitch_length
        corner_y = 0 if corner_side == "right" else stadium.pitch_width
    else:
        corner_side = "left" if by <= stadium.pitch_width / 2 else "right"
        corner_x = stadium.pitch_length if corner_side == "left" else 0
        corner_y = 0 if corner_side == "left" else stadium.pitch_width

    ball.field_position = (corner_x, corner_y)

    box_depth, box_y_range = stadium.penalty_box
    box_x = stadium.pitch_length - box_depth if corner_side == "right" else box_depth

    if corner_side == "right":
        box_x_range = (stadium.pitch_length - box_depth, stadium.pitch_length)
    else:
        box_x_range = (0, box_depth)
    
    # Stage 1: Select and position attackers
    def select_attackers(attack_style, kicker_id, tip):
        pool = []
        temp_defenders = []
        six_yard_depth = 6
        near_goal_x = stadium.pitch_length - six_yard_depth if direction == "ltr" else six_yard_depth
        def_limit = 0
        mid_included = 0
    
        if attack_style == "aggressive":
            def_limit = len([p for p in att_team.players if p.sub_team == "DEF"])  # allow all
        elif attack_style == "balanced":
            def_limit = 2  # allow up to 2
        # conservative: no defenders
    
        for i, player in enumerate(att_team.players):
            if i == kicker_id or not player_state[i][tip].active:
                continue
    
            include = False
            if player.sub_team == "GK" and attack_style == "aggressive":
                include = True
            elif player.sub_team == "ATT":
                include = True
            elif player.sub_team == "MID":
                if attack_style in ["balanced", "aggressive"]:
                    include = True
                elif mid_included < 2:
                    include = True
                    mid_included += 1
            elif player.sub_team == "DEF":
                temp_defenders.append((i, player))  # defer selection
    
            if include:
                pool.append((i, player))
    
        # Sort defenders by height and add only the allowed number
        temp_defenders = sorted(temp_defenders, key=lambda x: x[1].height, reverse=True)
        pool.extend(temp_defenders[:def_limit])
    
        # Shuffle final pool
        random.shuffle(pool)
    
        # Assign positions
        for i, player in pool:
            x = random.randint(min(box_x, near_goal_x), max(box_x, near_goal_x))
            y = random.randint(*box_y_range)
            player_state[i][tip].field_position = (x, y)
    
        return pool

    attackers_in_box = select_attackers(attack_style, kicker_id, tip)

    # Stage 2: Select defenders and assign marking
    def select_defenders(attackers, defensive_style, nip):
        pool = sorted(
            [(i, player) for i, player in enumerate(def_team.players)
             if player.sub_team != "GK" and player_state[i][nip].active],
            key=lambda x: x[1].height,
            reverse=True  # tallest first
        )
        selected = []
        marking_assignments = {}
    
        if defensive_style == "man_marking":
            num_defenders = min(len(pool), len(attackers))
            selected = pool[:num_defenders]
    
            for i, (def_id, _) in enumerate(selected):
                attacker_id, _ = attackers[i % len(attackers)]
                marking_assignments[def_id] = attacker_id
    
                ax, ay = player_state[attacker_id][tip].field_position
                dx = random.randint(-1, 1)
                dy = random.randint(-2, 2)
                player_state[def_id][nip].field_position = (
                    max(0, min(ax + dx, stadium.pitch_length)),
                    max(0, min(ay + dy, stadium.pitch_width))
                )
    
        elif defensive_style == "zonal":
            max_zonal_defenders = 5
            num_defenders = min(len(pool), max_zonal_defenders)
            selected = pool[:num_zonal]
    
            zone_positions = [
                (box_x_range[0] + 2, box_y_range[0] + 5),  # near post
                (box_x_range[0] + 5, box_y_range[1] - 5),  # far post
                ((box_x_range[0] + box_x_range[1]) // 2, box_y_range[0] + 3),  # center
                ((box_x_range[0] + box_x_range[1]) // 2, box_y_range[1] - 3),  # center back
                (box_x_range[1] - 2, (box_y_range[0] + box_y_range[1]) // 2),  # edge of box
            ]
    
            for i, (def_id, _) in enumerate(selected):
                zx, zy = zone_positions[i % len(zone_positions)]
                player_state[def_id][nip].field_position = (zx, zy)
    
        # Overload detection: assign roaming defenders if attackers > defenders
        if len(attackers) > num_defenders:
            num_roamers = min(len(pool) - num_zonal, len(attackers) - num_zonal)
            for j in range(num_roamers):
                def_id, _ = pool[num_defenders + j]
                rx = (box_x_range[0] + box_x_range[1]) // 2
                ry = stadium.pitch_width // 2  # Central roaming position
                player_state[def_id][nip].field_position = (rx, ry)
                selected.append((def_id, def_team.players[def_id]))
    
        return selected, marking_assignments

    defenders_in_box, marking = select_defenders(attackers_in_box, defensive_style, nip)

    # Stage 3: Jostling movement
    def jostle(player_state, attackers, defenders, marking, team_id_att, team_id_def, defensive_style):
        box_depth, box_y_range = stadium.penalty_box
        box_x_min = stadium.pitch_length - box_depth if direction == "ltr" and corner_side == "right" else 0
        box_x_max = stadium.pitch_length if direction == "ltr" and corner_side == "right" else box_depth
        box_y_min, box_y_max = box_y_range
    
        for attacker_id, _ in attackers:
            x, y = player_state[attacker_id][team_id_att].field_position
            dx = random.randint(-3, 3)
            dy = random.randint(-5, 5)
            new_x = max(box_x_min, min(x + dx, box_x_max))
            new_y = max(box_y_min, min(y + dy, box_y_max))
            player_state[attacker_id][team_id_att].field_position = (new_x, new_y)
    
        for defender_id, _ in defenders:
            if defensive_style == "man_marking":
                attacker_id = marking[defender_id]
                ax, ay = player_state[attacker_id][team_id_att].field_position
                dx = random.randint(-1, 1)
                dy = random.randint(-2, 2)
                new_x = max(box_x_min, min(ax + dx, box_x_max))
                new_y = max(box_y_min, min(ay + dy, box_y_max))
            elif defensive_style == "zonal":
                # Find nearest attacker within zone bounds
                zx, zy = player_state[defender_id][team_id_def].field_position
                closest = None
                min_dist = float("inf")
                for attacker_id, _ in attackers:
                    ax, ay = player_state[attacker_id][team_id_att].field_position
                    if box_x_min <= ax <= box_x_max and box_y_min <= ay <= box_y_max:
                        dist = ((ax - zx) ** 2 + (ay - zy) ** 2) ** 0.5
                        if dist < min_dist:
                            min_dist = dist
                            closest = (ax, ay)
    
                if closest:
                    ax, ay = closest
                    dx = int((ax - zx) * 0.2)  # small shift toward attacker
                    dy = int((ay - zy) * 0.2)
                    new_x = max(box_x_min, min(zx + dx, box_x_max))
                    new_y = max(box_y_min, min(zy + dy, box_y_max))
                else:
                    new_x, new_y = zx, zy  # stay put
    
            player_state[defender_id][team_id_def].field_position = (new_x, new_y)


    # Run jostling for multiple turns
    for turn in range(1, 3):
        jostle(player_state, attackers_in_box, defenders_in_box, marking, tip, nip)

    # Stage 4: Ball Delivery into the box
    target_x = random.randint(*box_x_range)
    target_y = random.randint(*box_y_range)
    ball.target = (target_x, target_y)
    ball.ball_in_air = True
    ball.speed = 5
    ball.possessed_by = None

    # Log outcome
    game_state.turn_outcome = "Corner"


# =========================================================================================================================
# Set piece setup =========================================================================================================
# =========================================================================================================================
def set_piece_setup(match_context, sp_type):
    """
    Function that prepares data required for the 'shoot_outcome' function, specifically for set pieces.
    """
    # Unpack match_context
    (
        att_team, def_team, player_state, game_state, match_stats, 
        ball, referee, stadium, event_log
    )= match_context.unpack_context()

    # Possession index
    tip, nip = game_state.unpack_possession_context()

    # Unpack variables requied for shooting function
    direction = att_team.data.pitch_direction
    pitch_length = stadium.pitch_length
    pitch_width = stadium.pitch_width
    bx, by = ball.field_position

    def select_player(att_team, set_piece_type):
        """
        Sub function for determining index number of player taking the set piece.
        """
        team_data = att_team.data
        return team_data.fk_taker if set_piece_type == "fk" else team_data.pk_taker
            
    # Determine plater tacking set piece
    players = att_team.players
    player_id = select_player(att_team, sp_type)
    player_data = players[player_id]

    # Calculate weighting
    player_weighting = tbg_functions.calculate_weighting(players, player_state, player_id, tip)

    # Determine shot_type
    shot_type_map = {
        "fk": "Free Kick",
        "pen": None, 
    }
    shot_type = shot_type_map.get(sp_type)

    # Process set piece
    tbg_actions.shoot_outcome(att_team, def_team, direction, event_log, game_state, match_stats, pitch_length, 
                              pitch_width, player_data, player_id, player_state, player_weighting, bx, by, tip, 
                              shot_type)


# =========================================================================================================================
# Throw ins ===============================================================================================================
# =========================================================================================================================
def find_closest_player(ball_position, players, radius=None, include_goalkeeper=False, exclude_index=None):
    """
    Finds the closest player to the ball's position.
    - Optionally excludes the goalkeeper (row 0).
    - Optionally excludes a specific player index (e.g. the throw taker).
    - Optionally applies a radius cutoff if provided.
    
    Returns (row_index, PlayerState) or (None, None) if no player is found.
    """
    bx, by = ball_position
    closest_player = None
    closest_index = None
    closest_distance_sq = float("inf") if radius is None else radius * radius

    for idx, player in enumerate(players):
        # Skip goalkeeper if not included
        if not include_goalkeeper and idx == 0:
            continue
        # Skip throw taker if specified
        if exclude_index is not None and idx == exclude_index:
            continue

        px, py = player.field_position   # ✅ fixed here
        dx = px - bx
        dy = py - by
        distance_sq = dx * dx + dy * dy

        if distance_sq < closest_distance_sq:
            closest_distance_sq = distance_sq
            closest_player = player
            closest_index = idx

    return closest_index, closest_player

def place_player_near(target_pos, min_dist, max_dist, pitch_size):
    """
    Returns a new (x, y) position located between min_dist and max_dist
    from target_pos, in a random direction, clamped to pitch boundaries.
    
    pitch_size = (length_x, width_y) in yards.
    """
    tx, ty = target_pos
    pitch_x, pitch_y = pitch_size

    # Random angle
    angle = random.uniform(0, 2 * math.pi)

    # Random distance within range
    dist = random.uniform(min_dist, max_dist)

    # New coordinates
    nx = tx + math.cos(angle) * dist
    ny = ty + math.sin(angle) * dist

    # Clamp to pitch boundaries
    nx = max(0, min(nx, pitch_x))
    ny = max(0, min(ny, pitch_y))

    return nx, ny

def player_in_position(player, threshold=0.5):
    """
    Returns True if the player is within `threshold` yards of their target.
    """
    px, py = player.field_position
    tx, ty = player.target

    dx = px - tx
    dy = py - ty
    distance_sq = dx*dx + dy*dy

    return distance_sq <= (threshold * threshold)

def run_throw_in_micro_loop(receiver, opponent):
    """
    Runs a micro-simulation loop inside a single turn.
    Moves players toward their targets until the receiver and opponent
    are in position, or until a safety limit is reached.
    """

    MAX_STEPS = 20  # prevents infinite loops
    step = 0

    while step < MAX_STEPS:

        # Move all players toward their targets using your existing logic
        # (You already have something like this in your engine)
        tbg_functions.move_players_toward_targets(match_context)
        # ^ THIS NEEDS ATTENTION

        # Check if both players are in position
        if (
            player_in_position(receiver) and
            player_in_position(opponent)
        ):
            break

        step += 1

def perform_throw(ball, game_state, thrower, receiver):
    """
    Moves the ball from the thrower to the receiver and updates possession.
    """
    # Move ball to receiver
    ball.field_position = receiver.field_position

    # Optional: clear temporary targets !!PERHAPS UPDATE WITH DEFAULTS, WITH RECEIVER'S TARGET BEING GOAL LINE - CHECK EXISTING CODE AS PER WORKING NOTES
    receiver.target = None
    thrower.target = None

        
def throw_in_outcome(match_context):
    """
    Executes a full throw-in sequence inside a single game turn.
    """

    # Unpack
    (
        att_team, def_team, player_state, game_state, match_stats, 
        ball, referee, stadium, event_log
    ) = match_context.unpack_context()

    tip, nip = game_state.unpack_possession_context()

    teammates = [row[tip] for row in player_state]
    opponents = [row[1 - tip] for row in player_state]

    ball_position = ball.field_position
    pitch_size = stadium.pitch_size

    # Identify players
    tt_idx, thrower = find_closest_player(ball_position, teammates)
    tr_idx, receiver = find_closest_player(
        ball_position, teammates,
        include_goalkeeper=True,
        exclude_index=tt_idx
    )
    opp_idx, opponent = find_closest_player(ball_position, opponents)

    # Thrower stands at the ball
    thrower.field_position = ball_position

    # Assign targets
    throw_min, throw_max = 8, 15 #!!UPDATE TO BE BASED ON PLAYER SKILL?
    receiver.target = place_player_near(ball_position, throw_min, throw_max, pitch_size)

    mark_min, mark_max = 1, 3 #!!UPDATE TO BE BASED ON PLAYER SKILL?
    opponent.target = place_player_near(receiver.target, mark_min, mark_max, pitch_size)

    # Run micro-loop
    run_throw_in_micro_loop(receiver, opponent)

    # Perform the throw
    perform_throw(ball, game_state, thrower, receiver)




    

    

    

    

    