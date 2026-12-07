import TBG_Classes as tbg_classes
import TBG_Constants as tbg_constants

import random
import csv

# -----------------------------------------------------------------------------------------------------------
# Team Generation Functions ---------------------------------------------------------------------------------
# -----------------------------------------------------------------------------------------------------------


# Function to create a singular player
def generate_player(team_name, systems, position):
    name = f"{team_name} Player 1"
    age = random.randint(18, 35)
    system = random.choice(systems)
    player = tbg_classes.Player(name=name, position=position, age=age, system=system)
    return player
    
# Function to build a team's formation
def build_team_positions_from_formation(defenders, midfielders, attackers):
    return ["GK"] + ["DEF"] * defenders + ["MID"] * midfielders + ["ATT"] * attackers

# Function to assign player position labels based on formation
def build_player_positions_from_formation(defenders, midfielders, attackers):
    player_positions = ["GK"]

    # Defenders
    if defenders == 3:
        player_positions += ["RB", "CB", "LB"]
    elif defenders == 4:
        player_positions += ["RB", "CBR", "CBL", "LB"]
    elif defenders == 5:
        player_positions += ["RB", "CBR", "CBC", "CBL", "LB"]
    else:
        # Generic fallback for unusual numbers
        player_positions += ["DEF"] * defenders

    # Midfielders
    if midfielders == 3:
        player_positions += ["RM", "CMC", "LM"]
    elif midfielders == 4:
        player_positions += ["RM", "CMR", "CML", "LM"]
    elif midfielders == 5:
        player_positions += ["RM", "CMR", "CMC", "CML", "LM"]
    elif midfielders == 6:
        player_positions += ["RM", "CMR", "CMA", "CMD", "CML", "LM"]
    else:
        player_positions += ["MID"] * midfielders

    # Attackers
    if attackers == 1:
        player_positions += ["ST"]
    elif attackers == 2:
        player_positions += ["STR", "STL"]
    elif attackers == 3:
        player_positions += ["RW", "ST", "LW"]
    else:
        player_positions += ["ATT"] * attackers

    return player_positions



# Function to generate a single team
def generate_team(team_name, systems, formation):
    defenders, midfielders, attackers = formation
    starting_positions = build_team_positions_from_formation(defenders, midfielders, attackers)
    starting_player_positions = build_player_positions_from_formation(defenders, midfielders, attackers)

    # Define bench positions: 1 GK, 2 DEF, 2 MID, 1 ATT
    bench_positions = ["GK", "DEF", "DEF", "MID", "MID", "ATT"]
    bench_player_positions = ["GK", "CB", "CB", "CM", "CM", "ST"]  # or randomized if preferred

    all_positions = starting_positions + bench_positions
    all_player_positions = starting_player_positions + bench_player_positions

    players = []
    for i, (pos, player_pos) in enumerate(zip(all_positions, all_player_positions)):
        name = f"{team_name} Player {i}"
        squad = "Bench" if i >= len(starting_positions) else "Starting"
        age = random.randint(18, 35)
        system = random.choice(systems)
        player = tbg_classes.Player(
            name=name,
            sub_team=pos,
            role=player_pos,
            squad=squad,
            age=age,
            system=system
        )
        players.append(player)

    return players

def deactivate_bench_players(team_a, team_b, player_state):
    for i, player in enumerate(team_a):
        if hasattr(player, "squad") and player.squad == "Bench":
            player_state[i][0].active = False

    for i, player in enumerate(team_b):
        if hasattr(player, "squad") and player.squad == "Bench":
            player_state[i][1].active = False


# Function to create two sets of teams
def generate_teams(team_a_name, team_b_name, formations):
    systems_pool = ["Mandalore", "Bespin", "Yavin 4", "Alderaan", "Coruscant", "Naboo", "Hoth", "Scarif"]

    if team_a_name is None and team_b_name is None:
        team_a_name, team_b_name = random.sample(systems_pool, 2)
    elif team_a_name is None:
        available_names = [name for name in systems_pool if name != team_b_name]
        team_a_name = random.choice(available_names)
    elif team_b_name is None:
        available_names = [name for name in systems_pool if name != team_a_name]
        team_b_name = random.choice(available_names)

    # Set formations
    formation_a, formation_b = formations
    formation_a = formation_a or (4, 4, 2)
    formation_b = formation_b or (4, 4, 2)

    # Generate team of players
    team_a = generate_team(team_a_name, systems_pool, formation_a)
    team_b = generate_team(team_b_name, systems_pool, formation_b)

    # Calculate team totals
    totals_a = calculate_team_skill_averages(team_a)
    totals_b = calculate_team_skill_averages(team_b)

    # Create teams data    
    team_a_data, team_b_data = build_teams_data(totals_a, totals_b, None, None, None, None, None)

    return tbg_classes.AllTeamsData(
        team_a_name=team_a_name,
        team_b_name=team_b_name,
        team_a_players=team_a,
        team_b_players=team_b,
        team_a_data=team_a_data,
        team_b_data=team_b_data,
        team_a_formation=formation_a,
        team_b_formation=formation_b
    )

# Function to calculate a team overall skill based on the player skills
def calculate_team_skill_averages(players):
    from TBG_Constants import (
        goalkeeper_skills, defender_skills,
        midfielder_skills, attacker_skills, intelligence_skills, general_skills
    )

    categories = {
        "Goalkeeping Score": {
            "skills": goalkeeper_skills,
            "positions": ["GK"]
        },
        "Defending Score": {
            "skills": defender_skills,
            "positions": ["DEF", "MID"]
        },
        "Midfield Score": {
            "skills": midfielder_skills,
            "positions": ["DEF", "MID", "ATT"]
        },
        "Attacking Score": {
            "skills": attacker_skills,
            "positions": ["MID", "ATT"]
        },
        "Intelligence Score": {
            "skills": intelligence_skills,
            "positions": ["GK", "DEF", "MID", "ATT"]
        },
        "General Score": {
            "skills": general_skills,
            "positions": ["GK", "DEF", "MID", "ATT"]
        }
    }

    totals = {key: 0 for key in categories}
    counts = {key: 0 for key in categories}

    for category, data in categories.items():
        valid_positions = data["positions"]
        skills = data["skills"]

        for player in players:
            if player.sub_team not in valid_positions:
                continue
            skill_sum = sum(player.skills.get(skill, 0) for skill in skills)
            if skills:
                average = skill_sum / len(skills)
                totals[category] += average
                counts[category] += 1

    averages = {
        category: int(round(totals[category] / counts[category], 0)) if counts[category] else 0
        for category in categories
    }

    # Compute overall team score using all five skill categories
    team_score = int(round(
        sum(averages[cat] for cat in categories if cat in averages) / len(categories), 0
    ))
    averages["Team Score"] = team_score

    return averages

# Function to build the teams_data required by TBG
def build_teams_data(totals_a, totals_b, p_style, p_style_level, fk_taker, pk_taker, ck_taker):

    # Default styles if not provided
    if p_style is None:
        p_style = ['balanced', 'balanced']
    if p_style_level is None:
        p_style_level = [1, 1]

    # Extract scores from team skill dictionaries
    t_score = [int(totals_a.get("Team Score", 0)/10), int(totals_b.get("Team Score", 0)/10)]
    gk_score = [int(totals_a.get("Goalkeeping Score", 0)/10), int(totals_b.get("Goalkeeping Score", 0)/10)]
    def_score = [int(totals_a.get("Defending Score", 0)/10), int(totals_b.get("Defending Score", 0)/10)]
    mid_score = [int(totals_a.get("Midfield Score", 0)/10), int(totals_b.get("Midfield Score", 0)/10)]
    att_score = [int(totals_a.get("Attacking Score", 0)/10), int(totals_b.get("Attacking Score", 0)/10)]

    # Placeholder for set pieces score
    sp_score = [5, 5]

    # Random cohesion score between 4 and 10
    c_score = [random.randint(4, 10), random.randint(4, 10)] # Needs to be updated

    # Uniform weights
    default_weight = [0.5, 0.5]
    gk_wt, def_wt, mid_wt, att_wt, sp_wt, c_wt = [default_weight[:] for _ in range(6)]

    # Kick takers
    if fk_taker is None:
        fk_taker = [random.randint(1, 10), random.randint(1, 10)]
    if pk_taker is None:
        pk_taker = [random.randint(1, 10), random.randint(1, 10)]
    if ck_taker is None:
        ck_taker = [random.randint(1, 10), random.randint(1, 10)]

    # Set blanks
    pitch_direction = [None, None]
    score_zone = [0, 0]

    team_a_data = tbg_classes.TeamData(
        t_score=t_score[0],
        gk_score=gk_score[0],
        def_score=def_score[0],
        mid_score=mid_score[0],
        att_score=att_score[0],
        sp_score=sp_score[0],
        c_score=c_score[0],
        gk_wt=gk_wt[0],
        def_wt=def_wt[0],
        mid_wt=mid_wt[0],
        att_wt=att_wt[0],
        sp_wt=sp_wt[0],
        c_wt=c_wt[0],
        p_style=p_style[0],
        p_style_level=p_style_level[0],
        fk_taker=fk_taker[0],
        pk_taker=pk_taker[0],
        ck_taker=ck_taker[0],
        pitch_direction=pitch_direction[0],
        score_zone=score_zone[0],
        is_home=True
    )

    team_b_data = tbg_classes.TeamData(
        t_score=t_score[1],
        gk_score=gk_score[1],
        def_score=def_score[1],
        mid_score=mid_score[1],
        att_score=att_score[1],
        sp_score=sp_score[1],
        c_score=c_score[1],
        gk_wt=gk_wt[1],
        def_wt=def_wt[1],
        mid_wt=mid_wt[1],
        att_wt=att_wt[1],
        sp_wt=sp_wt[1],
        c_wt=c_wt[1],
        p_style=p_style[1],
        p_style_level=p_style_level[1],
        fk_taker=fk_taker[1],
        pk_taker=pk_taker[1],
        ck_taker=ck_taker[1],
        pitch_direction=pitch_direction[1],
        score_zone=score_zone[1],
        is_home=False
    )

    return team_a_data, team_b_data

def split_teams_starting_bench(all_teams_data):
    """
    Function to split the full team sheet into starting and bench players.
    Args:
        all_teams_data (tuple): Contains all data relating to the teams.
    Returns:
        Tuple: starting_a, bench_a, starting_b, bench_b
    """
    starting_a = all_teams_data.team_a_players[:11]
    bench_a = all_teams_data.team_a_players[11:]
    starting_b = all_teams_data.team_b_players[:11]
    bench_b = all_teams_data.team_b_players[11:]

    return starting_a, bench_a, starting_b, bench_b
# -----------------------------------------------------------------------------------------------------------
# Skll Retrieval Functions ----------------------------------------------------------------------------------
# -----------------------------------------------------------------------------------------------------------

# Function to print the average value of a player's specific group of skills
def get_average_skill_group(players, position, skill_group_name):
    skill_groups = {
        "goalkeeper": tbg_constants.goalkeeper_skills,
        "defender": tbg_constants.defender_skills,
        "midfielder": tbg_constants.midfielder_skills,
        "attacker": tbg_constants.attacker_skills,
        "intelligence": tbg_constants.intelligence_skills,
        "general": tbg_constants.general_skills
    }

    if skill_group_name not in skill_groups:
        raise ValueError(f"Skill group '{skill_group_name}' not recognized. Choose from: {', '.join(skill_groups.keys())}")

    if 0 <= position < len(players):
        player = players[position]
        selected_skills = skill_groups[skill_group_name]

        ratings = [player.skills.get(skill) for skill in selected_skills if player.skills.get(skill) is not None]
        return sum(ratings) / len(ratings) if ratings else None
    else:
        raise IndexError(f"Index {position} is out of range. Valid indices: 0 to {len(players) - 1}")

def get_average_skill_group_single(player, skill_group_name):
    skill_groups = {
        "goalkeeper": tbg_constants.goalkeeper_skills,
        "defender": tbg_constants.defender_skills,
        "midfielder": tbg_constants.midfielder_skills,
        "attacker": tbg_constants.attacker_skills,
        "intelligence": tbg_constants.intelligence_skills,
        "general": tbg_constants.general_skills
    }

    if skill_group_name not in skill_groups:
        raise ValueError(f"Skill group '{skill_group_name}' not recognized. Choose from: {', '.join(skill_groups.keys())}")

    selected_skills = skill_groups[skill_group_name]
    ratings = [player.skills.get(skill) for skill in selected_skills if player.skills.get(skill) is not None]
    
    return sum(ratings) / len(ratings) if ratings else None

# Function to print the skill value of a player's specific skill
def get_player_skill(players, position, skill_name):
    if 0 <= position < len(players):
        player = players[position]
        return player.skills.get(skill_name)
    else:
        raise IndexError(f"Index {position} is out of range. Valid indices: 0 to {len(players) - 1}")

# -----------------------------------------------------------------------------------------------------------
# Printing Functions ----------------------------------------------------------------------------------------
# -----------------------------------------------------------------------------------------------------------

# Function to print a team sheet
def print_team(team_name, players):
    print(f"\n=== {team_name} ===")
    for player in players:
        print(f"{player.name} ({player.position})")
        print(f"  Position: {player.position}")
        print(f"  Player Position: {player.player_position}")
        print(f"  Squad: {player.squad}")
        print(f"  Age: {player.age}")
        print(f"  System: {player.system}")
        print(f"  Fitness: {player.fitness}")
        print(f"  Discipline: {player.discipline}")
        print(f"  Height: {player.height} cm")
        print(f"  Preferred Foot: {player.pref_foot}")
        print("  Skills:")
        for skill, rating in sorted(player.skills.items()):
            print(f"    {skill}: {rating}")
        print("")  # Line break between players

# Function to print a singular player
def print_player(players, index):
    if 0 <= index < len(players):
        player = players[index]
        print(f"\n=== Player at Position {index} ===")
        print(f"{player.name} ({player.position})")
        print(f"  Age: {player.age}")
        print(f"  System: {player.system}")
        print(f"  Height: {player.height} cm")
        print("  Skills:")
        for skill, rating in sorted(player.skills.items()):
            print(f"    {skill}: {rating}")
    else:
        print(f"Index {index} is out of range. Valid indices: 0 to {len(players) - 1}")

# Function to print a singular player's specific group of skills
def print_player_skills_by_group(players, index, skill_group_name):
    skill_groups = {
        "goalkeeper": tbg_constants.goalkeeper_skills,
        "defender": tbg_constants.defender_skills,
        "midfielder": tbg_constants.midfielder_skills,
        "attacker": tbg_constants.attacker_skills,
        "intelligence": tbg_constants.intelligence_skills,
        "general": tbg_constants.general_skills
    }

    if skill_group_name not in skill_groups:
        print(f"Skill group '{skill_group_name}' not recognized. Choose from: {', '.join(skill_groups.keys())}")
        return

    if 0 <= index < len(players):
        player = players[index]
        selected_skills = skill_groups[skill_group_name]
        print(f"\n=== Skills for {player.name} ({player.position}) — {skill_group_name.title()} ===")
        for skill in selected_skills:
            rating = player.skills.get(skill)
            if rating is not None:
                print(f"  {skill}: {rating}")
            else:
                print(f"  {skill}: N/A")
    else:
        print(f"Index {index} is out of range. Valid indices: 0 to {len(players) - 1}")

# Function to print a singular player's specific skills
def print_player_skill(players, index, skill_name):
    if 0 <= index < len(players):
        player = players[index]
        rating = player.skills.get(skill_name)
        print(f"\n=== Skill Check for {player.name} ({player.position}) ===")
        if rating is not None:
            print(f"  {skill_name}: {rating}")
        else:
            print(f"  Skill '{skill_name}' not found for this player.")
    else:
        print(f"Index {index} is out of range. Valid indices: 0 to {len(players) - 1}")


# -----------------------------------------------------------------------------------------------------------
# Other Functions -------------------------------------------------------------------------------------------
# -----------------------------------------------------------------------------------------------------------

# Function to export team sheets to CSV
def export_team_wide_format(team_name, players, filename, all_skills):
    headers = ["Name", "Position", "Age", "System", "Height (cm)"] + sorted(all_skills)

    with open(filename, mode='w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow(headers)

        for player in players:
            row = [
                player.name,
                player.position,
                player.age,
                getattr(player, 'system', 'N/A'),
                player.height
            ]
            for skill in sorted(all_skills):
                row.append(player.skills.get(skill, 0))
            writer.writerow(row)









