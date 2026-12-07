import TBG_Classes as tbg_classes
import TBG_Constants as tbg_constants
import TBG_Team as tbg_team

import random
import math
from typing import Optional, List, Tuple

def sigmoid(x):
    return 1 / (1 + math.exp(-x))

def style_bias(mode, style, level):
    if style == "balanced":
        return 0
    sign = 1 if (mode == "att" and style == "attacking") or (mode == "def" and style == "defensive") else -1
    return sign * STYLE_IMPACT * level

def get_user_choice(prompt, options):
    options = [opt.lower() for opt in options]
    while True:
        choice = input(prompt).strip().lower()
        if choice in options:
            return choice
        print(f"Invalid input. Please choose from: {', '.join(options)}")

def get_yard_line():
    while True:
        try:
            user_input = int(input("Select yard line between 0 and 100: "))
            if 0 <= user_input <= 100:
                print(f"Yard line selected: {user_input}")
                return user_input
            else:
                print("That number's out of range. Try again!")
        except ValueError:
            print("Oops! That wasn't a valid number. Try again!")

def set_team_formations(team_a_formation_name, team_b_formation_name):
    """
    Sets the number of players in each pitch area (DEF, MID and ATT) based on the formation
    type selected. 
    Args:
        team_a_formation_name & team_a_formation_name (str): Formation names
    
    Returns (Tuple(team_a_formation), Tuple(team_b_formation)).
    """
    team_a_formation = tbg_constants.formations_dict.get(team_a_formation_name)
    team_b_formation = tbg_constants.formations_dict.get(team_b_formation_name)

    return team_a_formation, team_b_formation

def coin_toss(all_teams_data, game_state):
    """
    Simulates a coin toss to determine which team chooses pitch direction.
    Returns (home_direction, away_direction).
    """
    toss_winner = random.choice(["home", "away"])
    chosen_direction = random.choice(["ltr", "rtl"])

    if toss_winner == "home":
        home_direction = chosen_direction
        away_direction = "rtl" if chosen_direction == "ltr" else "ltr"
        tip = 0
    else:
        away_direction = chosen_direction
        home_direction = "rtl" if chosen_direction == "ltr" else "ltr"
        tip = 1

    # Set directions
    all_teams_data.team_a_data.pitch_direction = home_direction
    all_teams_data.team_b_data.pitch_direction = away_direction

    # Update game_state
    game_state.tip = tip
    
def create_matrices(all_teams_data, competition, match_id):
    """
    TBC
    """
    total_players = len(all_teams_data.team_a_players)

    player_state = [[tbg_classes.PlayerState() for _ in range(2)] for _ in range(total_players)]
    game_state = tbg_classes.GameState()
    match_stats = tbg_classes.MatchStats()
    ball = tbg_classes.Ball()
    referee = tbg_classes.Referee.generate(style="b", ref_id=1, name=f"Mr Referee")
    stadium = tbg_classes.Stadium(team=all_teams_data.team_a_name, stadium="Test Stadium", capacity=80000, pitch_style="standard")
    event_log =  tbg_classes.EventLog(competition, match_id)

    # Determine tip & nip
    coin_toss(all_teams_data, game_state)

    # Update team score zones
    score_zone = stadium.score_zone
    pitch_length = stadium.pitch_length
    all_teams_data.team_a_data.set_score_zone(pitch_length, score_zone)
    all_teams_data.team_b_data.set_score_zone(pitch_length, score_zone)

    # Deactivate bench players
    tbg_team.deactivate_bench_players(all_teams_data.team_a_players, all_teams_data.team_b_players, player_state)

    return tbg_classes.Matrices(
        player_state = player_state,
        game_state = game_state,
        match_stats = match_stats,
        ball = ball,
        referee = referee,
        stadium = stadium,
        event_log = event_log,
    )

def update_match_context(all_teams_data, matrices):
    """
    Updates MatchContext based on possession (tip/nip).
    """
    # Unpack team data
    teams = [
        {
            "name": all_teams_data.team_a_name,
            "players": all_teams_data.team_a_players,
            "data": all_teams_data.team_a_data,
            "formation": all_teams_data.team_a_formation,
        },
        {
            "name": all_teams_data.team_b_name,
            "players": all_teams_data.team_b_players,
            "data": all_teams_data.team_b_data,
            "formation": all_teams_data.team_b_formation,
        },
    ]

    # Possession index
    tip, nip = matrices.game_state.unpack_possession_context()

    def build_context(index):
        """
        Helper function for building individual team contexts.
        """
        return tbg_classes.TeamContext(
            name=teams[index]["name"],
            data=teams[index]["data"],
            players=teams[index]["players"],
            state=[row[index] for row in matrices.player_state],
            formation=teams[index]["formation"],
        )

    # Create contexts
    att_context = build_context(tip)
    def_context = build_context(nip)

    # Deactivate switch_teams indicator in game_state
    matrices.game_state.switch_teams = False

    return tbg_classes.MatchContext(
        attacking_team=att_context,
        defending_team=def_context,
        player_state=matrices.player_state,
        game_state=matrices.game_state,
        match_stats=matrices.match_stats,
        ball=matrices.ball,
        referee=matrices.referee,
        stadium=matrices.stadium,
        event_log=matrices.event_log,
    )

def kick_off_routine(all_teams_data, matrices):
    """
    Function encapsulatig the functions required at kick off.
    """
    tbg_functions.set_initial_positions_and_targets(all_teams_data, matrices)
    t, p = matrices.ball.possessed_by
    matrices.player_state[p][t].has_ball = True

    # Log outcome
    matrices.game_state.turn_outcome = "KO"

def set_initial_positions_and_targets(all_teams_data, matrices):
    """
    Function to set the initial positions and targets at kick off.
    """
    # Unpack possession context
    tip, nip = matrices.game_state.unpack_possession_context()
    
    # Set non-player positions
    ball = matrices.ball
    pitch_size = matrices.stadium.pitch_size
    ball.move_to_centre_spot(pitch_size)
    matrices.referee.set_initial_position(pitch_size)

    # Ascertain possessing team direction of play
    tip_team = all_teams_data.team_a_data if tip == 0 else all_teams_data.team_b_data
    tip_direction = tip_team.pitch_direction

    # Set referee target
    ball_position = ball.field_position
    matrices.referee.update_target(ball_position)

    # Set player positions and targets
    for i in range(11):
        for j in range(2):
            player = all_teams_data.team_a_players[i] if j == 0 else all_teams_data.team_b_players[i]
            formation = all_teams_data.team_a_formation if j == 0 else all_teams_data.team_b_formation
            direction = all_teams_data.team_a_data.pitch_direction if j == 0 else all_teams_data.team_b_data.pitch_direction
    
            matrices.player_state[i][j].set_initial_position(i, j, direction, pitch_size, formation, ball, tip)
            matrices.player_state[i][j].assign_initial_target(j, tip, tip_direction, ball_position, pitch_size)
            matrices.player_state[i][j].set_field_area(player.role, direction, pitch_size)

def update_player_target(all_teams_data, matrices):
    """
    Function to update player targets (not sure this is needed?)
    """
    # Unpack possession context
    tip, nip = matrices.game_state.unpack_possession_context()

    # Unpack other attributes
    ball = matrices.ball
    pitch_size = matrices.stadium.pitch_size
    ball_position = ball.field_position

    # Update targets
    for j in range (11):
        matrices.player_state[j][nip].update_target(team_id, tip, tip_direction, ball_position, pitch_size)

def goal_line_outcome(side, y, ball, att_team, goal_left_edge, goal_right_edge, game_state):
    """
    Handle ball crossing a goal line (left or right).
    side: "left" or "right"
    """
    # Inside goal mouth
    if goal_left_edge <= y <= goal_right_edge:
        game_state.forced_action = "g"
        return

    # Corner vs Goal Kick
    if ball.last_possessed is not None:
        last_team = ball.last_possessed[0]
        att_index = 0 if att_team.is_home else 1

        # Attacking direction determines which end is attacking
        attacking_right = att_team.pitch_direction == "ltr"
        attacking_left = not attacking_right

        if side == "left":
            is_attacking_end = attacking_left
        else:  # side == "right"
            is_attacking_end = attacking_right

        if last_team == att_index:
            # Attacker last touched
            game_state.forced_action = "gk" if is_attacking_end else "ck"
        else:
            # Defender last touched
            game_state.forced_action = "ck" if is_attacking_end else "gk"
        return

def check_ball_position(match_context):
    """
    Determine whether the ball is inside play, in the goal, or has gone out of bounds.
    """
    ball = match_context.ball
    att_team = match_context.attacking_team
    game_state = match_context.game_state
    stadium = match_context.stadium

    x, y = ball.field_position
    length, width = stadium.pitch_length, stadium.pitch_width
    goal_width = 8.0  # yards
    
    # Sidelines → Throw-in
    if y < 0 or y > width:
        game_state.forced_action = "ti"
        game_state.switch_possession()
        return
    
    # Goal edges
    goal_left_edge = width / 2 - goal_width / 2
    goal_right_edge = width / 2 + goal_width / 2
    
    if x < 0:
        goal_line_outcome("left", y, ball, att_team, goal_left_edge, goal_right_edge, game_state)
        return

    if x > length:
        goal_line_outcome("right", y, ball, att_team, goal_left_edge, goal_right_edge, game_state)
        return

def get_next_action(forced_action=None):
    """
    Determines the next action in the match. Maybe delete this.
    """
    if forced_action:
        action_map = tbg_constants.FORCED_ACTIONS
        forced_action = action_map.get(forced_action)
        action = forced_action
    else:
        action = "Player Actions"

    return action

def player_actions(match_context):
    """
    Loops through the players of each team and determines their next action.
    Sorts all the actions by order of importance. 
    Processes said actions until turn is over or ended intentionally.
    """
    # Unpack match_context
    (
        att_team, def_team, player_state, game_state, match_stats, 
        ball, referee, stadium, event_log
    )= match_context.unpack_context()

    # Unpack possession context
    tip, nip = game_state.unpack_possession_context()

    # Set up actions_log
    actions_log = []

    # Set ball state
    ball_position = ball.field_position
    free_ball = ball.possessed_by is None
    ball_in_air = ball.ball_in_air

    # Set shot mode
    shot_mode = game_state.shot_mode

    # Loop through teams and assign actions & targets - attacking team first
    for team_index in range(2):
        team = [att_team, def_team][team_index]
        direction = team.data.pitch_direction
        players = team.players
        team_data = team.data
        pitch_size = stadium.pitch_size
        teammates, opponents = player_state[0][team_index].get_teammates_and_opponents(
                player_state, team_index, tip
        )
        for player_index in range(11):
            sprint_speed = tbg_team.get_player_skill(players, player_index, "sprint_speed")
            player = players[player_index]
            sub_team = player.sub_team
            #position = player.position
            action, role, priority = player_state[player_index][team_index].get_player_action(
                ball_in_air, ball_position, direction, free_ball, opponents, pitch_size, player, 
                shot_mode, sub_team, teammates, team_data, team_index, tip)
            log_action(actions_log, action, player_index, team_index, role, priority)

    # Sort the actions_log by priority
    sorted_log = sorted(actions_log, key=lambda x: (x["priority"], x["role"]))

    # Check for movements only
    movement_count = sum(1 for entry in sorted_log if entry["action"] == "Movement")
    if movement_count == 12 and free_ball:
        ball_target = ball.target
        ball.move_ball(ball_in_air, ball_target)
    
    # Process the player actions in order
    for entry in sorted_log:
        if game_state.end_turn:
            return
        else:
            action = entry["action"]
            player_id = entry["player_index"]
            team_id = entry["team_index"]
            team = [att_team, def_team][team_id]
            player_data = team.players[player_id]
            team_data = team.data
            teammates, opponents = player_state[player_id][team_id].get_teammates_and_opponents(
                player_state, team_id, tip
            )
            player_state[player_id][team_id].process_player_action(action, match_context, opponents, player_data, player_id, 
                                                                   team_data, team_id, teammates)     


def log_action(actions_log, action, player_index, team_index, role, priority):
    """
    Appends a new action entry to the actions_log.

    Parameters:
        actions_log (list): The list storing all action entries.
        action (str): The name of the action (e.g., "pass", "shoot").
        player_index (int): The player index (0 to 10).
        team_index (int): The team index (0 or 1).
        role (int): The player role priority (0 or 1 for def / att respectively)
        priority (int): A numeric value associated with the action (e.g., priority or outcome).

    Returns:
        None
    """
    actions_log.append({
        "action": action,
        "player_index": player_index,
        "team_index": team_index,
        "role": role,
        "priority": priority,
    })


def calculate_weighting(players, player_state, position, index):
    """
    Calculates player weighting based on fitness, stamina and confidence.

    Args:
        players (dict): Dictionary of players
        player_state (dict): Dictionary of player related statistics
        position (int): Player position
        index (int): team in possession of ball (0/1 - home/away)

    Returns:
        weight (float): respective statistics divided by 100, divided by total number of statistics
    """
    # Retrieve player statistics
    fitness = players[position].fitness
    stamina = player_state[position][index].stamina
    confidence = player_state[position][index].confidence

    # Calculate weight
    weight = ((fitness + stamina + confidence) / 100) / 3

    return weight

def populate_event_context(event_data, game_state, att_team, def_team, tip, nip, roles):
    """
    Populate event_data with attacking and/or defending contexts.
    roles: list of "att" and/or "def"
    """
    if "att" in roles:
        att_player_id = game_state.att_player_id
        att_player_data = att_team.players[att_player_id]
        event_data.update({
            "att_team_name": att_team.name,
            "att_player_index": att_player_id,
            "att_team_index": tip,
            "att_player_name": att_player_data.name,
        })

    if "def" in roles:
        def_player_id = game_state.def_player_id
        def_player_data = def_team.players[def_player_id]
        event_data.update({
            "def_team_name": def_team.name,
            "def_player_index": def_player_id,
            "def_team_index": nip,
            "def_player_name": def_player_data.name,
        })

def process_outcome(match_context):
    """
    Function for updating match_stats, game_state and event_log after a turn. 
    """
    # Unpack match_context
    (
        att_team, def_team, player_state, game_state, match_stats, 
        ball, referee, stadium, event_log
    ) = match_context.unpack_context()

    # Possession index
    tip, nip = game_state.unpack_possession_context()

    # Extract game_state
    minute = game_state.minute
    turn = game_state.turn
    outcome = game_state.turn_outcome
    
    # Extract log_event and secondary_action
    log_event = outcome.split()[0]
    secondary_outcome = outcome.split("-", 1)[1].strip() if "-" in outcome else None

    # Pass specific actions
    if log_event == "Pass":
        pass_direction = game_state.pass_direction
        pass_outcome = secondary_outcome

    # Card specific actions
    card_outcome = game_state.card_result if log_event == "Foul" else None

    # Base event data
    event_data = {
        "action": log_event,
        "minute": minute,
        "turn": turn,
        "card": card_outcome
    }

    # Outcome effects (streamlined, upgraded to nested stat keys)
    outcome_effects = {
        "Attendance": {
            "forced_action": game_state.stored_action
        },
        "Cleared": {
            "stats": {"defense.clearances": "def"},
        },
        "Corner": {
            "stats": {"attack.corner_kicks": "att"},
            "extend_turns": True
        },
        "Foul": {
            "stats": {
                "defense.tackles_attempted": "def",
                "discipline.fouls_committed": "def",
                "attack.penalties": "att" if game_state.set_piece_outcome == "pen" else None,
                "attack.free_kicks": "att" if game_state.set_piece_outcome == "fk" else None
            },
            "extend_turns": True,
            "forced_action": game_state.set_piece_outcome,
            "discipline.yellow_cards": card_outcome == "Yellow Card",
            "discipline.red_cards": card_outcome == "Red Card"
        },
        "GK": {
            "stats": {"goalkeeping.kicks": "def"}
        },
        "Goal": {
            "stats": {
                "attack.shots_on_target": "att",
                "attack.goals": "att"
            },
            "forced_action": "ko",
            "switch_possession": True
        },
        "Intercepted": {
            "stats": {"defense.interceptions": "def"},
            "switch_possession": True
        },
        "KO": {
            "extend_turns": True,
            "ball_state_update": "KO"
        },
        "Missed": {
            "stats": {
                "attack.shots_off_target": "att"
            },
            "forced_action": "gk",
            "switch_possession": True
        },
        "Movement": {
            "ball_state_update": "Movement"
        },
        "Pass": {
            "stats": {
                "passing.unsuccessful_passes": "att" if secondary_outcome == "Fail" else None,
                "passing.backward_passes": "att" if secondary_outcome == "Success" and pass_direction == "b" else None,
                "passing.forward_passes": "att" if secondary_outcome == "Success" and pass_direction == "f" else None,
                "passing.sideways_passes": "att" if secondary_outcome == "Success" and pass_direction == "s" else None,
            }
        },
        "Post": {
            "stats": {
                "attack.shots_off_target": "att"
            }
        },
        "Retention": {
            "stats": {
                "defense.tackles_attempted": "def",
                "defense.tackles_lost": "def"
            },
        },
        "Saved": {
            "stats": {
                "attack.shots_on_target": "att",
                "goalkeeping.saves": "def"
            }
        },
        "Shot": {
            "stats": {
                "attack.shots": "att",
            }
        },
        "Tackle": {
            "stats": {
                "defense.tackles_attempted": "def",
                "defense.tackles_won": "def"
            },
            "switch_possession": True
        },
        "Time": {
            "forced_action": game_state.stored_action
        },
    }


    # Apply effects
    effects = outcome_effects.get(log_event, {})

    # Populate contexts based on event type
    if log_event == "Saved":
        populate_event_context(event_data, game_state, att_team, def_team, tip, nip, ["att", "def"])
    elif log_event == "Foul":
        populate_event_context(event_data, game_state, att_team, def_team, tip, nip, ["att", "def"])
    elif log_event == "Goal Scored":
        populate_event_context(event_data, game_state, att_team, def_team, tip, nip, ["att"])
    elif log_event in ["Interception", "Tackle", "Red Card", "Yellow Card"]:
        populate_event_context(event_data, game_state, att_team, def_team, tip, nip, ["def"])
    else:
        # Default: attacker context if in possession
        populate_event_context(event_data, game_state, att_team, def_team, tip, nip, ["att"])

    # Log secondary action
    event_data["secondary_action"] = secondary_outcome if log_event in ["Post", "Saved"] else None    

    # Log the event
    event_log.log_event(**event_data)

    # Apply stat effects
    stats_to_update = effects.get("stats", {})
    for stat, context in stats_to_update.items():
        if context:
            team_index = tip if context == "att" else nip
            match_stats.increment_stat(stat, team_index)

    # Apply non-stat effects
    if log_event == "Saved":
        if secondary_outcome == "Deflected for corner":
            game_state.forced_action = "ck"
        elif secondary_outcome == "Held by keeper":
            game_state.switch_possession()
    elif log_event == "Post":
        if secondary_outcome == "Rebounded out of play":
            game_state.forced_action = "gk"
            game_state.switch_possession()
    else:
        game_state.forced_action = effects.get("forced_action", None)
        game_state.extend_turns = effects.get("extend_turns", False)
        if effects.get("switch_possession", False):
            game_state.switch_possession()

    # Update ball state
    UPDATE_BALL_LIST = {
        "Movement",
        "KO"
    }
    update_ball_state = log_event if log_event in UPDATE_BALL_LIST else None
    update_ball_state = effects.get("ball_state_update")
    # ^ choose one of the above for final, 1 is simpler but 2 allows for more customisation
    if update_ball_state:
        
        def handle_movement():
            in_air = True if log_event in ["Cleared", "Corner", "GK"] else False
            att_player_id = event_data.att_player_index
            new_x, new_y = player_state[att_player_id][tip].field_position
            ball.move_ball(in_air, new_x, new_y)
        
        def handle_passing():
            player_index = TBC
            ball.update_possessed_by(tip, player_index)
        
        def handle_shooting():
            direction = att_team.data.pitch_direction
            ball.shot_on_goal(direction, stadium.pitch_size)

        def handle_ko():
            ball.move_to_centre_spot(stadium.pitch_size)

        def handle_clearance():
            target = TBC
            field_position = TBC
            ball.clearance(target, field_position)

        def handle_intercept():
            ball.update_possessed_by(nip, opponent_index)
            ball.update_field_position((ox, oy), False)
    
        # Dispatch table
        ACTION_HANDLERS = {
            "Movement": handle_movement,
            "Passing": handle_passing,
            "Shooting": handle_shooting,
            "KO": handle_ko,
            "Clearance": handle_clearance,
            "Intercepted": handle_intercept
        }
        
        # Call handle
        handler = ACTION_HANDLERS.get(update_ball_state, lambda: None)
        handler()

def handle_ball_update(update_type, **kwargs):
    """
    """
    def handle_movement():
        in_air = True if log_event in ["Cleared", "Corner", "GK"] else False
        att_player_id = event_data.att_player_index
        new_x, new_y = player_state[att_player_id][tip].field_position
        ball.move_ball(in_air, new_x, new_y)
    
    def handle_passing():
        player_index = TBC
        ball.update_possessed_by(tip, player_index)
    
    def handle_shooting(ball_target):
        shot_target = ball_target["shot_target"]
        in_air = ball_target["in_air"]
        ball.shot_on_goal(shot_target, in_air)

    def handle_ko():
        ball.move_to_centre_spot(stadium.pitch_size)

    def handle_clearance(target_pos, origin_pos):
        ball.clearance(target_pos, origin_pos)

    def handle_intercept(nip, opponent_index, opponent_position):
        ball.update_possessed_by(nip, opponent_index)
        ball.update_field_position((opponent_position), False)

    # Dispatch table
    ACTION_HANDLERS = {
        "Movement": handle_movement,
        "Passing": handle_passing,
        "Shot": handle_shooting,
        "KO": handle_ko,
        "Cleared": handle_clearance,
        "Intercepted": handle_intercept
    }
    
    # Call handle
    handler = ACTION_HANDLERS.get(update_type, lambda **_: None)
    handler(**kwargs)

    







    

    