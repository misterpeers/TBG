from dataclasses import dataclass, field
import TBG_Constants as tbg_constants
import TBG_Functions as tbg_functions
import TBG_Team as tbg_team
import TBG_Actions as tbg_actions
import TBG_Commentary as tbg_commentary
from typing import Optional, Tuple
import random
import math
import numpy as np

# =======================================================================================================================
# AllTeamsData ==========================================================================================================
# =======================================================================================================================
@dataclass
class AllTeamsData:
    team_a_name: str
    team_b_name: str
    team_a_players: list
    team_b_players: list
    team_a_data: dict
    team_b_data: dict
    team_a_formation: tuple
    team_b_formation: tuple


# =======================================================================================================================
# TeamGroup =============================================================================================================
# =======================================================================================================================
@dataclass
class TeamGroup:
    name: str
    players: list
    state: list

# =======================================================================================================================
# TeamData =============================================================================================================
# =======================================================================================================================
@dataclass
class TeamData:
    t_score: float
    gk_score: float
    def_score: float
    mid_score: float
    att_score: float
    sp_score: float
    c_score: float
    gk_wt: float
    def_wt: float
    mid_wt: float
    att_wt: float
    sp_wt: float
    c_wt: float
    p_style: str  
    p_style_level: int 
    fk_taker: int
    pk_taker: int 
    ck_taker: int 
    pitch_direction: str 
    score_zone: Tuple[int, int]
    is_home: bool

    def set_score_zone(self, pitch_length: int, score_zone_distance: int):
        """
        Returns the scoring zone boundaries based on pitch length, score zone distance, and team direction.
        """
        self.score_zone = self.get_score_zone(pitch_length, score_zone_distance, self.pitch_direction)

    @staticmethod
    def get_score_zone(length: int, score_zone: int, direction: str = "ltr") -> Tuple[int, int]:
        """
        Returns the scoring zone boundaries based on pitch length, score zone distance, and team direction.
        """
        if direction == "ltr":
            return (length - score_zone, length)
        elif direction == "rtl":
            return (0, score_zone)
        else:
            raise ValueError("Direction must be 'ltr' or 'rtl'")

    def in_score_zone(self, x: int) -> bool:
        min_zone, max_zone = self.score_zone
        return min_zone <= x <= max_zone



# =======================================================================================================================
# Player ================================================================================================================
# =======================================================================================================================
@dataclass
class Player:
    name: str
    sub_team: str  # "GK", "DEF", "MID", or "ATT"
    role: str
    squad: str
    age: int
    system: str
    fitness: int = None
    discipline: int = None
    height: int = None  # in centimeters
    pref_foot: str = None
    skills: dict = None
    
    def __post_init__(self):
        """
        Post initialisation of player; sets height, skills, fitness,
        discipline and preferred foot.
        """
        if self.height is None:
            self.height = {
                "GK": random.randint(185, 200),
                "DEF": random.randint(180, 195),
                "MID": random.randint(170, 185),
                "ATT": random.randint(170, 190),
            }.get(self.sub_team, random.randint(170, 190))

        # Generate skills based on position
        if self.skills is None:
            self.skills = {}
            for skill in tbg_constants.all_skills:
                if self.sub_team == "GK":
                    if skill in tbg_constants.goalkeeper_skills:
                        self.skills[skill] = random.randint(80, 99)
                    elif skill in tbg_constants.general_skills or skill in tbg_constants.intelligence_skills:
                        self.skills[skill] = random.randint(60, 90)
                    else:
                        self.skills[skill] = random.randint(10, 40)

                elif self.sub_team == "DEF":
                    if skill in tbg_constants.defender_skills:
                        self.skills[skill] = random.randint(75, 95)
                    elif skill in tbg_constants.general_skills or skill in tbg_constants.intelligence_skills:
                        self.skills[skill] = random.randint(60, 90)
                    elif skill in tbg_constants.goalkeeper_skills:
                        self.skills[skill] = random.randint(10, 30)
                    else:
                        self.skills[skill] = random.randint(40, 70)

                elif self.sub_team == "MID":
                    if skill in tbg_constants.midfielder_skills:
                        self.skills[skill] = random.randint(75, 95)
                    elif skill in tbg_constants.general_skills or skill in tbg_constants.intelligence_skills:
                        self.skills[skill] = random.randint(65, 90)
                    elif skill in tbg_constants.goalkeeper_skills:
                        self.skills[skill] = random.randint(10, 30)
                    else:
                        self.skills[skill] = random.randint(45, 75)

                elif self.sub_team == "ATT":
                    if skill in tbg_constants.attacker_skills:
                        self.skills[skill] = random.randint(80, 99)
                    elif skill in tbg_constants.general_skills or skill in tbg_constants.intelligence_skills:
                        self.skills[skill] = random.randint(60, 90)
                    elif skill in tbg_constants.goalkeeper_skills:
                        self.skills[skill] = random.randint(5, 25)
                    else:
                        self.skills[skill] = random.randint(40, 65)

                else:
                    self.skills[skill] = random.randint(50, 75)

        # Set fitness level
        if self.fitness is None:
            self.fitness = random.randint(80,100)

        # Set discipline level
        if self.discipline is None:
            self.discipline = random.randint(80,100)

        # Set preferred foot
        if self.pref_foot is None:
            self.pref_foot = "R" if random.random() < 0.65 else "L"


# =======================================================================================================================
# Referee ===============================================================================================================
# =======================================================================================================================
@dataclass
class Referee:
    ref_id: int
    style: str
    name: str
    years_active: int          
    yellow_card_rate: float    # 0.0 (rarely) to 1.0 (regular)
    red_card_rate: float       # 0.0 (rarely) to 1.0 (regular)
    foul_detection: float      # higher the number the more liklihood of a foul being called
    penalty_tendency: float    # higher the number the more liklihood of a penalty being awarded
    leniency: float            # 0.00 (strict) to 1 (lenient)
    field_position: Tuple[int, int] = (0, 0)
    target: Tuple[int, int] = (0, 0)
    card_recipient: Optional[int] = None

    @classmethod
    def generate(cls, style: str, ref_id: int, name: str, years_active: int = None):
        """
        Generate a Referee instance based on a style profile.
        Styles: 'strict', 'balanced', 'lenient'
        """
        if years_active is None:
            years_active = random.randint(1, 25)

        if style == "s":
            return cls(
                ref_id=ref_id,
                style = "Strict",
                name=name,
                years_active=years_active,
                yellow_card_rate=random.uniform(0.6, 0.9),
                red_card_rate=random.uniform(0.1, 0.3),
                foul_detection=random.uniform(0.7, 1.0),
                penalty_tendency=random.uniform(0.7, 1.0),
                leniency=random.uniform(0.0, 0.3)
            )
        elif style == "l":
            return cls(
                ref_id=ref_id,
                style = "Lenient",
                name=name,
                years_active=years_active,
                yellow_card_rate=random.uniform(0.1, 0.4),
                red_card_rate=random.uniform(0.0, 0.1),
                foul_detection=random.uniform(0.0, 0.4),
                penalty_tendency=random.uniform(0.0, 0.3),
                leniency=random.uniform(0.7, 1.0)
            )
        elif style == "b":
            return cls(
                ref_id=ref_id,
                style = "Balanced",
                name=name,
                years_active=years_active,
                yellow_card_rate=random.uniform(0.4, 0.6),
                red_card_rate=random.uniform(0.05, 0.15),
                foul_detection=random.uniform(0.4, 0.7),
                penalty_tendency=random.uniform(0.4, 0.6),
                leniency=random.uniform(0.4, 0.6)
            )
        else:
            raise ValueError(f"Unknown referee style: {style}")

    def display_profile(self):
        """
        Displays the referee's profile.
        """
        print(f"Referee Name: {self.name}")
        print(f"Referee Style: {self.style}")
        print(f"ID: {self.ref_id}")
        print(f"Years Active: {self.years_active}")
        print(f"Yellow Card Rate: {self.yellow_card_rate:.2f}")
        print(f"Red Card Rate: {self.red_card_rate:.2f}")
        print(f"Foul Detection: {self.foul_detection:.2f}")
        print(f"Penalty Tendency: {self.penalty_tendency:.2f}")
        print(f"Leniency: {self.leniency:.2f}")

    def set_initial_position(self, pitch_size):
        """
        Sets the referee's initial position on kick off.
        Args:
            pitch_size (Tuple): Pitch length and width
        """
        length, width = pitch_size
        offset_x = 10 * random.choice([-1, 1])
        offset_y = 10 * random.choice([-1, 1])
        x = length // 2 + offset_x
        y = width // 2 + offset_y

        self.field_position = x, y

    def update_target(self, ball_position):
        """
        Updates the referee's target position based on the ball's position,
        while maintaining a minimum distance to avoid interfering with play.
        """
        min_distance = 5.0
        bx, by = ball_position
        rx, ry = self.field_position
    
        # Calculate vector from referee to ball
        dx = bx - rx
        dy = by - ry
        distance = math.hypot(dx, dy)
    
        if distance == 0:
            # Ball and referee are at the same spot — stay put
            self.target = (rx, ry)
            return
    
        # Normalize the vector and scale to maintain minimum distance
        scale = min_distance / distance
        target_x = bx - dx * scale
        target_y = by - dy * scale
    
        self.target = (target_x, target_y)

        

# =======================================================================================================================
# PlayerState ===========================================================================================================
# =======================================================================================================================
@dataclass
class PlayerState:
    """
    Represents the state of all football player, including performance metrics
    and field position based on actual pitch dimensions.
    NOTE FOR LATER: When updating this data I need to use the column indices method (0,1)
    """
    confidence: int = 100
    stamina: int = 100
    fouls: int = 0
    yellow_cards: int = 0
    red_card: int = 0
    field_position: Tuple[int, int] = (0, 0)
    field_area: Tuple[int, int, int, int] = (0, 0, 0, 0)
    target: Tuple[int, int] = (0, 0)
    active: bool = True
    action: str = None
    has_ball: bool = False
    pass_target: Tuple[int, int, int] = (0, 0, 0)

    @classmethod
    def print_team_states(cls, player_state):
        """
        Prints the entirety of the player_state matrix
        Called using matrices.player_state[0][0].print_team_states(matrices.player_state)
        """
        for team_index in range(2):
            print(f"\n=== Team {team_index} ===")
            for player_index in range(len(player_state)):
                player = player_state[player_index][team_index]
                print(f"Player {player_index}:")
                print(f"  Confidence: {player.confidence}")
                print(f"  Stamina: {player.stamina}")
                print(f"  Fouls: {player.fouls}")
                print(f"  Yellow Cards: {player.yellow_cards}")
                print(f"  Red Card: {player.red_card}")
                print(f"  Field Position: {player.field_position}")
                print(f"  Field Area: {player.field_area}")
                print(f"  Target: {player.target}")
                print(f"  Active: {player.active}")
                print(f"  Action: {player.action}")
                print("=" * 20)

    @classmethod
    def print_player(cls, player_state, player_index: int, team_index: int):
        """
        Prints the state of a specific player for a specific team.
        Called using matrices.player_state.print_player(matrices.player_state, player_index=#, team_index=#)
        """
        if team_index not in (0, 1):
            print(f"Invalid team index: {team_index}. Must be 0 or 1.")
            return
        if player_index < 0 or player_index >= len(player_state):
            print(f"Invalid player index: {player_index}. Must be between 0 and {len(player_state) - 1}.")
            return

        player = player_state[player_index][team_index]
        print(f"\n=== Player {player_index} | Team {team_index} ===")
        print(f"  Confidence: {player.confidence}")
        print(f"  Stamina: {player.stamina}")
        print(f"  Fouls: {player.fouls}")
        print(f"  Yellow Cards: {player.yellow_cards}")
        print(f"  Red Card: {player.red_card}")
        print(f"  Field Position: {player.field_position}")
        print(f"  Field Area: {player.field_area}")
        print(f"  Target: {player.target}")
        print(f"  Active: {player.active}")
        print(f"  Action: {player.action}")
        print("=" * 20)
    
    # Set a player's initial starting position at kick off
    def set_initial_position(
        self,
        index: int,
        team_id: int,
        direction: str,
        pitch_size: Tuple[int, int],
        formation: Tuple[int, int, int],
        ball: dict,
        kickoff_team_id: int,
        kickoff_pair: Optional[Tuple[int, int]] = None,
    ):
        """
        Set a player's initial starting position at kick off
        Args: 
            index: 0 to 10 (0 = GK)
            team_id: 0 or 1
            pitch_size: (length, width)
            formation: (num_def, num_mid, num_att)
            ball: the ball object (dict)
            kickoff_team_id: 0 or 1
            kickoff_pair: optional (idx1, idx2) of the two kickoff players for this team
        """
        length, width = pitch_size
        num_def, num_mid, num_att = formation

        def_y, mid_y, att_y = self.generate_y_positions(width, formation, direction)

        ltr = direction == "ltr"

        # have replaced team_id == 0 for ltr below
        x_positions = {
            "GK": 0.02 if ltr else 0.98,
            "DEF": 0.2 if ltr else 0.8,
            "MID": 0.35 if ltr else 0.65,
            "ATT": 0.45 if ltr else 0.55,
        }

        centre_x = length // 2
        centre_y = width // 2
        centre_circle_radius = max(2, int(round(width * 0.134)))
        # Now very small vertical offset — almost touching the ball
        vertical_sep = max(1, int(round(centre_circle_radius * 0.25)))

        role = self.get_role(index, formation)

        if team_id == kickoff_team_id and kickoff_pair is None:
            kickoff_pair = self.select_kickoff_pair(formation)
            kickoff_player = random.choice(kickoff_pair)
            ball.update_possessed_by(kickoff_team_id, kickoff_player)

        def is_in_circle(x: int, y: int) -> bool:
            """
            Checks if a player is inside the centre cirle. 
            Args:
                x (int): Player's position on x axis (pitch length)
                y (int): Player's position on y axis (pitch width)
            """
            dx = x - centre_x
            dy = y - centre_y
            return (dx * dx + dy * dy) < (centre_circle_radius * centre_circle_radius)

        def push_outside_circle(x: int, y: int) -> Tuple[int, int]:
            """
            Moves a player outside the centre circle if currently placed inside.
            Args:
                x (int): Player's position on x axis (pitch length)
                y (int): Player's position on y axis (pitch width)
            Returns:
                Tuple: Player's new position outside the centre circle.
            """
            if not is_in_circle(x, y):
                return x, y
            dy = y - centre_y
            sign = 1 if team_id == 0 else -1
            needed = (centre_circle_radius + 1) - abs(dy)
            new_y = centre_y + sign * (abs(dy) + max(1, needed))
            return x, int(new_y)

        if role == "GK":
            x = int(x_positions["GK"] * length)
            y = centre_y

        elif role == "DEF":
            x = int(x_positions["DEF"] * length)
            y = int(def_y[index - 1])

        elif role == "MID":
            x = int(x_positions["MID"] * length)
            y = int(mid_y[index - num_def - 1])

        elif role == "ATT":
            x = int(x_positions["ATT"] * length)
            y = int(att_y[index - num_def - num_mid - 1])

        if team_id == kickoff_team_id:
            if kickoff_pair and index in kickoff_pair:
                if index == kickoff_pair[0]:
                    x, y = centre_x, int(centre_y - vertical_sep)
                else:
                    x, y = centre_x, int(centre_y + vertical_sep)
            else:
                x, y = push_outside_circle(x, y)
        else:
            x, y = push_outside_circle(x, y)

        self.field_position = (x, y)

    @staticmethod
    def get_role(index: int, formation: Tuple[int, int, int]) -> str:
        """
        Obtains a player's defined area role (GK, DEF, MID or ATT)
        Args:
            index (int): Player index (0 to 10) (0 = GK)
            formation (Tuple): Kick off team's formation (0, 0, 0)
        Returns:
            str: Player's defined area role.
        """
        num_def, num_mid, num_att = formation
        if index == 0:
            return "GK"
        elif 1 <= index <= num_def:
            return "DEF"
        elif num_def + 1 <= index <= num_def + num_mid:
            return "MID"
        elif num_def + num_mid + 1 <= index <= 10:
            return "ATT"
        else:
            raise ValueError(f"Invalid player index: {index}")

    @staticmethod
    def generate_y_positions(width: int, formation: Tuple[int, int, int], direction):
        """
        Generates Y-axis positions for players based on pitch width, team formation, and team side.
    
        Args:
            width (int): Total width of the pitch.
            formation (Tuple[int, int, int]): Number of defenders, midfielders, and attackers (e.g., (4, 4, 2)).
            team_id (int): Identifier for the team (0 or 1). If 1, positions are reversed to mirror the formation.
    
        Returns:
            Tuple[np.ndarray, np.ndarray, np.ndarray]: Arrays of Y positions for defenders, midfielders, and attackers.
        """
        num_def, num_mid, num_att = formation
        def_y = np.linspace(width * 0.1, width * 0.9, num_def)
        mid_y = np.linspace(width * 0.1, width * 0.9, num_mid)
        att_y = np.linspace(width * 0.3, width * 0.7, num_att)
        
        if direction == "rtl":
            def_y = def_y[::-1]
            mid_y = mid_y[::-1]
            att_y = att_y[::-1]
    
        return def_y, mid_y, att_y

    @staticmethod
    def select_kickoff_pair(formation: Tuple[int, int, int]) -> Tuple[int, int]:
        """
        Selects the two players to be placed within the centre circle at kick off. 
        Args:
            formation (Tuple): Kick off team's formation (0, 0, 0)
        Returns:
            Tuple: Two selected players indexes.
        """
        num_def, num_mid, num_att = formation
        def_indices = list(range(1, 1 + num_def))
        mid_indices = list(range(1 + num_def, 1 + num_def + num_mid))
        att_indices = list(range(1 + num_def + num_mid, 11))
        chosen = []
        chosen.extend(att_indices[:2])
        if len(chosen) < 2:
            chosen.extend(mid_indices[: 2 - len(chosen)])
        if len(chosen) < 2:
            chosen.extend(def_indices[: 2 - len(chosen)])
        return chosen[0], chosen[1]

    # Sets a player's positional zone
    def set_field_area(self, position_label, pitch_direction, pitch_size):
        """
        Sets the field_area (x_min, x_max, y_min, y_max) based on position label, team side, and pitch size.
        
        Args:
            position_label (str): Player's tactical role (e.g., "LB", "CM", "ST").
            team_id (int): Team side (0 = left-to-right, 1 = right-to-left).
            pitch_size (Tuple[int, int]): (length, width) of the pitch.
        """
        # Set position zones
        position_zones = tbg_constants.POSITION_ZONES
        
        # Check label is valid
        if position_label not in position_zones:
            raise ValueError(f"Unknown position label: {position_label}")

        # Base position zone on current position_label
        specific_position_zone = position_zones[position_label]
        
        # Scale the zone
        scaled_zone = self.scale_zones(specific_position_zone, pitch_size)
        
        # Flip for away team
        if pitch_direction == "rtl":
            scaled_zone = self.flip_zone_for_rtl_team(scaled_zone, pitch_size)
        
        self.field_area = scaled_zone

    # Helper function to scale a player positional zone to a specific pitch size
    def scale_zones(self, position_zones, target_pitch_size):
        """
        Scales position zones from a reference pitch size to a target pitch size.
    
        Args:
            position_zones (dict): Dictionary of zones with format {position: (x_min, x_max, y_min, y_max)}
            target_pitch_size (tuple): Target pitch size as (length_x, width_y)
    
        Returns:
            Tuple: Scaled zones for the target pitch
        """
        reference_pitch_size=tbg_constants.PITCH_STYLES["standard"]
        ref_x, ref_y = reference_pitch_size
        target_x, target_y = target_pitch_size
    
        scaled_zones = {}
    
        x_min, x_max, y_min, y_max = position_zones
        
        # Convert to percentages
        x_min_pct = x_min / ref_x
        x_max_pct = x_max / ref_x
        y_min_pct = y_min / ref_y
        y_max_pct = y_max / ref_y

        # Scale to target pitch
        scaled_x_min = round(x_min_pct * target_x, 2)
        scaled_x_max = round(x_max_pct * target_x, 2)
        scaled_y_min = round(y_min_pct * target_y, 2)
        scaled_y_max = round(y_max_pct * target_y, 2)

        scaled_zones = scaled_x_min, scaled_x_max, scaled_y_min, scaled_y_max
    
        return scaled_zones

    # Helper function to flip the axis for the away team
    def flip_zone_for_rtl_team(self, zone, pitch_size):
        """
        Flips a positional zone for the team attacking right-to-left (rtl) by 
        mirroring across both axes.
        Args:
            zone (tuple): A zone defined as (x_min, x_max, y_min, y_max)
            pitch_size (tuple): Pitch dimensions as (length_x, width_y)
        Returns:
            tuple: Flipped zone for the away team
        """
        length_x, width_y = pitch_size
        x_min, x_max, y_min, y_max = zone
    
        flipped_x_min = round(length_x - x_max, 2)
        flipped_x_max = round(length_x - x_min, 2)
        flipped_y_min = round(width_y - y_max, 2)
        flipped_y_max = round(width_y - y_min, 2)
    
        return (flipped_x_min, flipped_x_max, flipped_y_min, flipped_y_max)

    def assign_initial_target(self, team_id, tip, tip_direction, ball_position, pitch_size):
        """
        Assigns a players initial target.
        Args:
            team_id (int): 0 or 1 / Home or away
            tip (int): Team in possession of the ball (0/1)
            ball_position (tuple): x, y position of the ball
            pitch_size (tuple): x, y dimensions of the pitch
        """
        if team_id == tip:
            self.target = self.get_goal_position(pitch_size, tip_direction)
        else:
            self.target = ball_position

    def get_goal_position(self, pitch_size, tip_direction):
        """
        Calculates the goal position based on pitch size and team id.
        Args:
            pitch_size (tuple): x, y dimensions of the pitch
            team_id (int): 0 or 1 / Home or away
        Returns: 
            Tuple: x, y position of the middle of the goal line
        """
        length, width = pitch_size

        if tip_direction == "ltr":
            return (length, width // 2)
        else:
            return (0, width // 2)

# =========================================================================================================================
# Get Player Action =======================================================================================================
# =========================================================================================================================

    def get_player_action(self, ball_in_air, ball_position, direction, free_ball, opponents, pitch_size, player, shot_mode, 
                          sub_team, teammates, team_data, team_index, tip):
        """
        Determines the player's next action based on possession and team role (attacking or defending).
        """
        has_ball = self.has_ball
        is_attacking = team_index == tip
        is_goalkeeper = sub_team == "GK"

        if ball_in_air:
            self.action = "Movement"
            self.target = self.get_player_target(True, ball_position, direction, False, is_attacking, opponents, pitch_size,
                                                 player, sub_team, teammates)
        elif has_ball:
            self.on_ball_decision(ball_position, direction, has_ball, is_goalkeeper, opponents, pitch_size, 
                                  player, sub_team, teammates, team_data)
        else:
            self.off_ball_decision(ball_position, direction, free_ball, is_attacking, is_goalkeeper, opponents, 
                                   pitch_size, player, shot_mode, sub_team, teammates, team_data)
            
        action = self.action
        role = int(is_attacking)
        priority = tbg_constants.ACTION_PRIORITIES.get(action, 3)
    
        return action, role, priority

    def on_ball_decision(self, ball_position, direction, has_ball, is_goalkeeper, opponents, pitch_size, player, sub_team, 
                         teammates, team_data):
        """
        Handles all on-ball decisions for both goalkeepers and outfield players.
        """   
        if is_goalkeeper and self.find_nearest_opponent(opponents, radius=10):
            self.action = "Clearance"
            self.target = None
            return
    
        if not is_goalkeeper and self.in_scoring_range(pitch_size, team_data):
            if self.should_shoot(ball_position, pitch_size, team_data):
                self.action = "Shot Attempt"
                self.target = None
                return

        self.decide_pass_or_move(ball_position, direction, opponents, pitch_size, player, sub_team, teammates)
    
    def decide_pass_or_move(self, ball_position, direction, opponents, pitch_size, player, sub_team, teammates):
        """
        Determines whether a player on the ball should attempt a pass or movement.
        """
        if self.should_pass(direction, teammates):
            self.action = "Pass Attempt"
            position, index = self.find_best_pass_option(direction, opponents, teammates)
            self.target = None
            self.pass_target = (*position, index)
        else:
            self.action = "Movement"
            self.target = self.get_player_target(False, ball_position, direction, True, True, opponents, pitch_size,
                                                 player, sub_team, teammates)
            
    def off_ball_decision(self, ball_position, direction, free_ball, is_attacking, is_goalkeeper, opponents, pitch_size, 
                          player, shot_mode, sub_team, teammates, team_data):
        """
        Handles all off-ball decisions for both goalkeepers and outfield players.
        """   
        if self.near_ball(ball_position):
            self.target = ball_position
            if free_ball:
                if is_goalkeeper and shot_mode:
                    self.action = "Save Attempt"
                else:
                    self.action = "Interception"
                return
            elif self.should_tackle(ball_position, pitch_size, team_data):
                self.action = "Tackle Attempt"
                return
    
        self.action = "Movement"
        self.target = self.get_player_target(False, ball_position, direction, False, is_attacking, opponents, pitch_size,
                                             player, sub_team, teammates)
           
# =========================================================================================================================
# Shooting helpers ========================================================================================================
# =========================================================================================================================

    def in_scoring_range(self, pitch_size, team_data) -> bool:
        """
        Checks if player is within their team's score_zone (absolute x-range).
        """
        x, y = self.field_position
        min_zone, max_zone = team_data.score_zone
        return min_zone <= x <= max_zone


    def should_shoot(ball_position, pitch_size, team_data):
        """
        Determines whether to shoot based on attacking team performance, style, position, and chaos.
        Returns True if shoot decision is made.
        """
        # Unpack team data
        att_wt = team_data.att_wt
        p_style = team_data.p_style
        p_style_level = team_data.p_style_level

        # Unpack other variables
        bx, by = ball_position
        p_length, p_width = pitch_size

        # Determine style bias
        style_bias = style_bias("att",p_style, p_style_level)
        divisor = attack_divisor(p_style, p_style_level)

        # Determine positional & chaos factors
        goal_x = p_length if direction == "ltr" else 0
        pos_factor = get_pos_factor(bx, goal_x, p_length)
        chaos_factor = random.uniform(-CHAOS_RANGE, CHAOS_RANGE)
    
        # Combine into raw chance
        raw_chance = (BASE_CHANCE * att_wt) * (1 + style_bias) + pos_factor + chaos_factor
    
        # Clamp between min and max
        shoot_chance = tbg_functions.sigmoid(raw_chance)
    
        return random.random() < shoot_chance

    def attack_divisor(style: str, level: int) -> float:
        """
        Determines how sensitive a team is to field position when choosing to shoot.
        More aggressive teams react more to advanced positions (smaller divisor).
        """
        base = 25
        if style == "attacking":
            return max(10, base - level)  # Min cap to avoid extreme responses
        elif style == "defensive":
            return base + level
        else:
            return base  # Balanced   

# =========================================================================================================================
# Passing helpers =========================================================================================================
# =========================================================================================================================
    
    def should_pass(self, direction, teammates):
        """
        Determines whether the player should consider passing the ball based on field position.
        A pass is recommended if at least one active teammate is positioned ahead of the player
        along the x-axis, relative to the team's pitch direction ("ltr" or "rtl").
        """
        x, y = self.field_position
        if direction == "ltr":
            return any(m.active and m.field_position[0] > x for m in teammates)
        else:
            return any(m.active and m.field_position[0] < x for m in teammates)

    def find_best_pass_option(self, direction, opponents, teammates, marking_radius=15):
        """
        Identifies the best teammate to pass to based on forward progress, lack of nearby opponents,
        and open space around the teammate.
    
        Args:
            teammates (list): List of teammate player objects.
            opponents (list): List of opponent player objects.
            marking_radius (float): Distance threshold to consider a teammate as 'marked'.
    
        Returns:
            tuple: (Field position, index) of the best pass target. Defaults to self.target and 0 if none found.
        """
        x, y = self.field_position
        best_target = self.target
        best_score = -1
        best_index = 0
    
        for i, mate in enumerate(teammates):
            if mate is self or not mate.active:
                continue
    
            # Skip if marked by an opponent
            nearest_opponent = mate.find_nearest_opponent(opponents, radius=marking_radius)
            if nearest_opponent:
                continue
    
            # Calculate forward progress
            if direction == "ltr":
                progress = mate.field_position[0] - x
            else:
                progress = x - mate.field_position[0]
    
            if progress <= 0:
                continue  # Only consider teammates ahead
    
            # Estimate open space around teammate
            space = min(
                mate.distance_to(mate.field_position),
                *(mate.distance_between(mate.field_position, p.field_position) for p in teammates + opponents)
            )
    
            # Combine progress and space into a score
            score = progress + space
    
            if score > best_score:
                best_score = score
                best_target = mate.field_position
                best_index = i
    
        return best_target, best_index


# =========================================================================================================================
# Tackle helpers ==========================================================================================================
# =========================================================================================================================

    def should_tackle(ball_position, pitch_size, team_data):
        """
        Determines whether a tackle occurs based on defending team form, style, field position, and chaos.
        Returns True if tackle happens
        """          
        # Unpack team data
        def_wt = team_data.def_wt
        p_style = team_data.p_style
        p_style_level = team_data.p_style_level
        direction = team_data.pitch_direction

        # Unpack other variables
        bx, by = ball_position
        p_length, p_width = pitch_size

        # Determine style bias
        style_bias = style_bias("def",p_style, p_style_level)
        divisor = tackle_divisor(p_style, p_style_level)

        # Determine positional & chaos factors
        goal_x = 0 if direction == "ltr" else p_length
        pos_factor = get_pos_factor(bx, goal_x, p_length)
        chaos_factor = random.uniform(-CHAOS_RANGE, CHAOS_RANGE)
        
        # Yellow card penalty
        card_penalty = 0.15 if self.yellow_cards == 1 else 0.0
        
        # Tackle probability
        raw_chance = (BASE_CHANCE * def_wt) * (1 + style_bias) + pos_factor + chaos_factor - card_penalty
    
        # Add dampens
        if player.cards == 1:
            raw_chance *= 0.85  # booked players are always more cautious
        if yard_line >= 90:
            raw_chance *= 0.7  # additional hesitation inside the box
    
        # Calculate sigmoid
        tackle_chance = tbg_functions.sigmoid(raw_chance)
    
        return random.random() < tackle_chance


    def tackle_divisor(style: str, level: int) -> float:
        """
        Determines how sensitive a defense is to field position when choosing to tackle.
        More defensive teams are more reactive deeper in their own half.
        """
        base = 25
        if style == "defensive":
            return max(10, base - level)  # Smaller divisor = more responsive near goal
        elif style == "attacking":
            return base + level  # Less urgency to tackle early
        else:
            return base  # Balanced


# =========================================================================================================================
# Movement helpers ========================================================================================================
# =========================================================================================================================

    def get_player_target(self, ball_in_air, ball_position, direction, has_ball, is_attacking, opponents, pitch_size, 
                          player, sub_team, teammates):
        """
        Returns a target position based on the player's role, game situation, and tactical style.
        #WIP
        """
        # Guarantee target is always valid
        if self.target is None:
            self.target = self.field_position
        
        min_x, max_x, min_y, max_y = self.field_area
        sx, sy = self.field_position
        tx, ty = self.target
        ball_x, ball_y = ball_position
        half_line = (min_x + max_x) / 2
        px, py = pitch_size

        if ball_in_air:
            tx, ty = ball_x, ball_y
        elif has_ball:
            tx, ty = tx, ty
        elif sub_team == "GK":
            """
            Calculates goalkeeper target position based on ball location and team direction.
            
            - Positions GK centrally on the goal line.
            - If the ball is in the defensive half, GK retreats towards the goal line
              to prepare for defensive actions or distribution.
            - If ball enters 18 yard box GK will advance towards ball.
            """
            positioning = 0.2 * (100 - player.skills.get("positioning"))
            intelligence = tbg_team.get_average_skill_group_single(player, "intelligence")
            goal_x = min_x if direction == "ltr" else max_x
            goal_y = (min_y + max_y) / 2
            retreat_line = (px / 2) - ((px * 0.1) + positioning) if direction == "ltr" else (px / 2) + ((px * 0.1) + positioning)
    
            if (direction == "ltr" and ball_x < max_x) or \
               (direction == "rtl" and ball_x > min_x):
                tx, ty = ball_x, ball_y
            elif (direction == "ltr" and ball_x < retreat_line) or \
               (direction == "rtl" and ball_x > retreat_line):
                tx, ty = goal_x, goal_y
            else: 
                tx, ty = tx, ty
    
        else:
            """
            Actions the same for outfield players.
            """
            if not is_attacking:
                if self.in_field_area(ball_position):
                    # Move towards ball if in own area
                    tx, ty = ball_x, ball_y
                else:
                    # Mark nearest opponent in zone
                    opponent = self.find_nearest_opponent(opponents)
                    if opponent:
                        tx, ty = opponent.field_position
                    else:
                        # Maintain with play
                        tx, ty = ball_x, ball_y
            else:
                if sub_team == "DEF":
                    tx = half_line + 15 if direction == "ltr" else half_line - 15
                    ty = (min_y + max_y) / 2
                else:
                    if self.in_proximity(ball_position) or self.in_field_area(ball_position):
                        tx, ty = self.find_open_space(opponents, teammates)
                    else:
                        tx, ty = ball_x, ball_y
                        
        return (tx, ty)

    
    def recover_to_zone_center(self, speed):
        """
        Moves player back to the centre of their assigned field area.
        """
        x, y = self.field_position
        min_x, max_x, min_y, max_y = self.field_area
        center_x = (min_x + max_x) / 2
        center_y = (min_y + max_y) / 2
    
        dx = center_x - x
        dy = center_y - y
        distance = (dx**2 + dy**2)**0.5
    
        if distance > 0.1:
            smoothing = 0.2
            scaled_speed = speed / 100
            step_x = smoothing * scaled_speed * dx / distance
            step_y = smoothing * scaled_speed * dy / distance
            self.field_position = (x + step_x, y + step_y)
            self.stamina -= 0.05
    
        # No ball state update required - delete
    
    def recover_onside(self, direction, opponents, pitch_length, speed):
        """
        Moves player back onside if currently offside.
        """
        x, y = self.field_position
    
        outfield_opponents = opponents[1:]
        outfield_x_positions = [player.field_position[0] for player in outfield_opponents]
    
        if not outfield_x_positions:
            return  # No reference point to move onside
    
        # Determine target x just onside
        if direction == "ltr":
            last_defender_x = min(outfield_x_positions)
            target_x = last_defender_x + 0.5
    
        elif direction == "rtl":
            last_defender_x = max(outfield_x_positions)
            target_x = last_defender_x - 0.5
    
        else:
            raise ValueError("Invalid direction. Use 'ltr' or 'rtl'.")
    
        # Move toward target x while preserving y
        dx = target_x - x
        distance = abs(dx)
    
        if distance > 0.1:
            smoothing = 0.2
            scaled_speed = speed / 100
            step_x = smoothing * scaled_speed * dx / distance
            self.field_position = (x + step_x, y)
            self.stamina -= 0.05
    
        # No ball state update required - delete
    
    
    def is_offside(self, direction, opponents, pitch_length, sx):
        """
        Determines if the attacker is offside based on the position of the last outfield opponent
        (excluding the goalkeeper) and the direction of play.
        """
        outfield_opponents = opponents[1:]  # Exclude goalkeeper
        outfield_x_positions = [player.field_position[0] for player in outfield_opponents]
    
        if not outfield_x_positions:
            return False  # No outfield opponents to compare against
    
        if direction == "ltr":
            last_defender_x = min(outfield_x_positions)
            return sx < last_defender_x
    
        elif direction == "rtl":
            last_defender_x = max(outfield_x_positions)
            return sx > last_defender_x
    
        else:
            raise ValueError("Invalid direction. Use 'ltr' or 'rtl'.")
    
        # No ball state update required - delete   
    
    def move_towards_point(self, target, speed, is_attacking, field_area):
        """
        Moves player toward a given target while applying constraints.
        """
        x, y = self.field_position
        tx, ty = target
        dx = tx - x
        dy = ty - y
        distance = (dx**2 + dy**2)**0.5
    
        if distance < 0.1:
            self.field_position = (tx, ty)
            return
    
        smoothing = 0.2
        scaled_speed = speed / 100
        step_x = smoothing * scaled_speed * dx / distance
        step_y = smoothing * scaled_speed * dy / distance
    
        new_x = x + step_x
        new_y = y + step_y
    
        min_x, max_x, min_y, max_y = field_area
    
        # Apply constraints
        if not self.has_ball:
            if not is_attacking:
                if not (min_x <= new_x <= max_x):
                    new_x = x
                if not (min_y <= new_y <= max_y):
                    new_y = y
            else:
                if not (min_x <= new_x <= max_x):
                    new_x = x
                if not (min_y <= new_y <= max_y):
                    new_y = y
    
        self.field_position = (new_x, new_y)
        self.stamina -= 0.05
    
        # Update ball state if in possession
        #if self.has_ball:
            
    def movement_outcome(self, direction, field_area, game_state, opponents, pitch_length, speed, sx, sy, target, teammates, team_id, tip):
        """
        Moves the player toward their situation-adjusted target position.
        Checks for movement outside of field_area and whether player is offside.
        """
        # Assign player values
        min_x, max_x, min_y, max_y = field_area
        is_attacking = team_id == tip
    
        # If outside field area and no ball, recover first
        if not self.has_ball and (sx < min_x or sx > max_x or sy < min_y or sy > max_y):
            self.recover_to_zone_center(speed)
            return
    
        # Check offside
        if self.is_offside(direction, opponents, pitch_length, sx):
            self.recover_onside(direction, opponents, pitch_length, speed)
            return
    
        # Move toward adjusted target
        self.move_towards_point(target, speed, is_attacking, (min_x, max_x, min_y, max_y))  
    
        # Log outcome
        game_state.turn_outcome = "Movement"
        
# =========================================================================================================================
# Generic helpers =========================================================================================================
# =========================================================================================================================

    def get_pos_factor(self, x, target_goal_x, pitch_length, divisor):
        """
        Calculates positional urgency based on distance to target goal.
        Higher values mean greater likelihood to act (e.g., tackle or shoot).
        
        Parameters:
        - x: current x-position of the player or ball
        - target_goal_x: x-position of the goal being defended or attacked
        - pitch_length: total length of the pitch
        - divisor: controls steepness of the curve
        """
        relative_x = abs(x - target_goal_x)
        half_way_line = pitch_length / 2
        return 1 - math.tanh((relative_x - half_way_line) / divisor)

    def style_bias(mode, style, level):
        """
        Calculates a bias value based on the tactical mode, stylistic preference, and intensity level.
        """
        if style == "balanced":
            return 0
        sign = 1 if (mode == "att" and style == "attacking") or (mode == "def" and style == "defensive") else -1
        return sign * STYLE_IMPACT * level

    def is_ball_ahead(self, ball_position):
        """
        Determines if the ball is ahead of the player on the x axis.
        """
        px, py = self.field_position
        bx, by = ball_position
        if self.pitch_direction == "ltr":
            return bx > px
        else:
            return bx < px

    def find_support_position(self, teammates, opponents):
        """
        TBC
        """
        return self.field_position

    def distance_to(self, pos):
        """
        """
        x, y = self.field_position
        px, py = pos
        return ((px - x) ** 2 + (py - y) ** 2) ** 0.5

    def distance_between(self, pos1, pos2):
        """
        Calculate distance between two positions.
        """
        dx = pos1[0] - pos2[0]
        dy = pos1[1] - pos2[1]
        return (dx**2 + dy**2) ** 0.5


    def in_field_area(self, position):
        """
        Checks if 'position' coordinates presented are within a player's field area.
        """
        min_x, max_x, min_y, max_y = self.field_area
        px, py = position
        return min_x <= px <= max_x and min_y <= py <= max_y

    def near_ball(self, position):
        """
        Checks if 'position' coordinates presented are next to a player's current position.
        """
        x, y, = self.field_position
        px, py = position
        return abs(x - px) <= 1 and abs(y - py) <= 1 and (x != px or y != py)

    def in_proximity(self, ball_position, threshold=10):
        """
        Checks if the ball is within a certain proximity threshold.
        """
        bx, by = ball_position
        px, py = self.field_position
        return abs(px - bx) <= threshold and abs(py - by) <= threshold


    def find_nearest_opponent(self, opponents, radius=15):
        """
        Finds the nearest opponent within a given radius.
        """
        center_x, center_y = self.field_position
    
        def is_within_circle(pos):
            dx = pos[0] - center_x
            dy = pos[1] - center_y
            return dx * dx + dy * dy <= radius * radius
    
        valid_opponents = [
            (i, o) for i, o in enumerate(opponents) if is_within_circle(o.field_position)
        ]
    
        if not valid_opponents:
            return None
    
        nearest_index, nearest_opponent = min(
            valid_opponents,
            key=lambda pair: self.distance_to(pair[1].field_position)
        )
    
        return nearest_opponent


    def find_nearest_teammate(self, teammates, direction, radius=15):
        """
        Finds nearby teammates who are behind or to the side of the player.
        """
        px, py = self.field_position
        support_players = []
    
        for mate in teammates:
            mx, my = mate.field_position
            dx = mx - px
            dy = my - py
            distance_sq = dx * dx + dy * dy
    
            if distance_sq > radius * radius:
                continue  # too far
    
            # Determine relative position
            if direction == "ltr":
                is_behind = mx < px
            else:
                is_behind = mx > px
    
            is_side = abs(dx) < 5 and abs(dy) > 3  # tweakable thresholds
    
            if is_behind or is_side:
                support_players.append(mate)
    
        return support_players


    def find_open_space(self, teammates, opponents):
        best_spot = self.field_position
        max_dist = -1
        for _ in range(10):  # sample random spots
            x_min, x_max, y_min, y_max = self.field_area
            
            spot = (random.uniform(x_min, x_max), random.uniform(y_min, y_max))

            dist = min(self.distance_to(spot), *(self.distance_between(spot, p.field_position) for p in teammates+opponents))
            if dist > max_dist:
                best_spot, max_dist = spot, dist
        return best_spot


    def get_teammates_and_opponents(self, player_state, team_id, tip):
        """
        Returns (teammates, opponents) lists for this player.
        player_state is the full 11x2 matrix.
        team_id is 0 or 1.
        tip is the team in possession.
        """
        if team_id == tip:
            teammates = [row[tip] for row in player_state]
            opponents = [row[1 - tip] for row in player_state]
        else:
            teammates = [row[1 - tip] for row in player_state]
            opponents = [row[tip] for row in player_state]
    
        return teammates, opponents

# =========================================================================================================================
# Process Player Action ===================================================================================================
# =========================================================================================================================

    def process_player_action(self, action, match_context, opponents, player_data, player_id, team_data, team_id, teammates):
        """
        TBC
        """
        # Unpack match_context
        (
            att_team, def_team, player_state, game_state, match_stats, 
            ball, referee, stadium, event_log
        )= match_context.unpack_context()

        # Unpack possession context
        tip, nip = game_state.unpack_possession_context()

        # Calculate player_weighting for efficiency
        fitness = player_data.fitness
        confidence = self.confidence
        stamina = self.stamina
        player_weighting = ((fitness + confidence + stamina) / 100) / 3

        # Movement speed
        sprint_speed = player_data.skills.get("sprint_speed", 50)
        speed = sprint_speed * player_weighting

        # Unpack stadium
        pitch_length, pitch_width = stadium.pitch_size
        
        # Get field position
        sx, sy = self.field_position
        field_area = self.field_area
        direction = team_data.pitch_direction
        
        # Process action
        match action:

            case "Clearance":
                opponent, opponent_index = self.find_nearest_opponent(opponents, radius=10)
                tbg_actions.clearance_outcome(att_team, ball, def_team, direction, nip, opponent, 
                                              opponent_index, pitch_length, pitch_width, sx, sy)

            case "Interception":
                ball.update_possessed_by(team_id, player_id)
                game_state.terminate_turn()

            case "Movement":
                target_data = self.target
                self.movement_outcome(direction, field_area, game_state, opponents, pitch_length, speed, sx, sy, 
                                      target_data, teammates, team_id, tip)

            case "Pass Attempt":
                target_data = self.pass_target
                tbg_actions.pass_outcome(att_team, direction, game_state, opponents, player_data, player_state, 
                                         player_weighting, sx, sy, target_data, tip)

            case "Save Attempt":
                game_state.process_shot_outcome()
                
            case "Shot Attempt":
                shot_type = "Regular"
                tbg_actions.shoot_outcome(att_team, def_team, direction, event_log, game_state, match_stats, pitch_length, 
                                          pitch_width, player_data, player_id, player_state, player_weighting, sx, sy, tip, 
                                          shot_type)                      

            case "Tackle Attempt":
                # add a check to see if intended target still has ball, skip if so
                tbg_action.tackle_outcome(att_team, ball, direction, match_stats, player_data, player_id, 
                                                    player_state, player_weighting, referee)

        # Terminate turn early if applicable
        if action != "Movement":
            game_state.terminate_turn()


        


   
# =========================================================================================================================
# Movement Code ===========================================================================================================
# =========================================================================================================================
    
# can probably delete this code below eventually
            
        
    
    
    def get_role_based_target(self, player, role, direction, is_attacking, ball_position, tactical_style, 
                              opponents, pitch_size):
        """
        Returns a target position based on the player's role, game situation, and tactical style.
        """
        min_x, max_x, min_y, max_y = self.field_area
        sx, sy = self.field_position
        tx, ty = self.target  # Default target
        ball_x, ball_y = ball_position
        half_line = (min_x + max_x) / 2
        px, py = pitch_size
        
    
        # Style modifiers
        """
        Defines tactical style modifiers that influence player positioning logic.
        
        - 'high_press': Aggressive pressing with advanced defensive line and forward momentum.
        - 'deep_block': Defensive setup with low line, minimal pressing, and cautious attacking.
        - 'balanced': Neutral stance with moderate pressing and positioning.
        
        These modifiers adjust how far players push up the pitch and how closely they react to ball movement.
        """
        if tactical_style == "high_press":
            press_factor = 0.8
            line_push = 0.75
            attack_push = 1.1
        elif tactical_style == "deep_block":
            press_factor = 0.3
            line_push = 0.4
            attack_push = 0.9
        else:  # balanced
            press_factor = 0.5
            line_push = 0.6
            attack_push = 1.0
    
        if role == "GK":
            """
            Calculates goalkeeper target position based on ball location and team direction.
            
            - Positions GK centrally on the goal line.
            - If the ball is in the defensive half, GK retreats towards the goal line
              to prepare for defensive actions or distribution.
            - If ball enters 18 yard box GK will advance towards ball.
            """
            positioning = 0.2 * (100 - player.skills.get("positioning"))
            intelligence = tbg_team.get_average_skill_group_single(player, "intelligence")
            goal_x = min_x if direction == "ltr" else max_x
            goal_y = (min_y + max_y) / 2
            retreat_line = (px / 2) - ((px * 0.1) + positioning) if direction == "ltr" else (px / 2) + ((px * 0.1) + positioning)

            if (direction == "ltr" and ball_x < max_x) or \
               (direction == "rtl" and ball_x > min_x):
                tx, ty = ball_x, ball_y
            elif (direction == "ltr" and ball_x < retreat_line) or \
               (direction == "rtl" and ball_x > retreat_line):
                tx, ty = goal_x, goal_y
            else: 
                tx, ty = tx, ty
    
        elif role == "DEF":
            """
            Calculates target position for defenders based on game phase and team direction.
            
            - In defensive phase: player moves towards ball if in their area, moves towards opposition if
              within player's circle or maintains distance to play
            - In attacking phase: positions defender just before the halfway line to maintain shape
              and prepare for transitions.
            """
            if not is_attacking:
                if self.in_field_area(ball_position):
                    # Move towards ball if in own area
                    tx, ty = ball_x, ball_y
                else:
                    # Mark nearest opponent in zone
                    opponent = self.find_nearest_opponent(opponents)
                    if opponent:
                        tx, ty = opponent.field_position
                    else:
                        # Maintain with play
                        tx, ty = ball_x, ball_y
            else:
                tx = half_line + 15 if direction == "ltr" else half_line - 15
                ty = (min_y + max_y) / 2
    
        elif role == "MID":
            """
            Calculates target position for midfielders based on game phase and team direction.
            
            - In defensive phase: moves toward ball using press_factor to simulate pressing and support.
            - In attacking phase: advances beyond ball using attack_push to support forward play,
              while blending vertically toward ball position for central coverage.
            """
            if not is_attacking:
                tx = tx + (ball_x - tx) * press_factor
                ty = ty + (ball_y - ty) * press_factor
            else:
                advance = 5.0 * attack_push
                tx = ball_x + advance if direction == "ltr" else ball_x - advance
                ty = ty + (ball_y - ty) * 0.5
    
        elif role == "ATT":
            """
            Calculates target position for attackers based on game phase and team direction.
            
            - In attacking phase: pushes attacker into the attacking third, scaled by attack_push
              to reflect tactical aggression.
            - In defensive phase: if ball is in own half, attacker drops toward ball to support
              pressing or transitional defense.
            """
            if is_attacking:
                attacking_third = min_x + (2 * (max_x - min_x) / 3) if direction == "ltr" \
                                  else max_x - (2 * (max_x - min_x) / 3)
                if direction == "ltr":
                    tx = max(tx, attacking_third * attack_push)
                else:
                    tx = min(tx, attacking_third * attack_push)
            else:
                if (direction == "ltr" and ball_x < half_line) or \
                   (direction == "rtl" and ball_x > half_line):
                    tx = tx + (ball_x - tx) * 0.5
                    ty = ty + (ball_y - ty) * 0.5
    
        return (tx, ty)
    
        
    



    def update_target(self, ball_position):
        """
        Updates a players target. Only applies to players in team not in possession.
        Args:
            ball_position (tuple): x, y position of the ball
        """
        self.target = ball_position
        

    def give_yellow(self):
        """
        Updates player state yellow cards attribute to show 1 yellow card.
        """
        self.yellow_cards = 1

    def second_yellow(self):
        """
        Updates player state yellow cards attribute to show 2 yellow cards,
        thus resulting in a red.
        """
        self.yellow_cards = 2
        self.red_card = 1

    def give_red(self):
        """
        Updates player state red card attribute to show 1 red card.
        """
        self.red_card = 1

    def add_foul(self):
        """
        Increments player state fouls attribute by 1.
        """
        self.fouls += 1

    # Potentially to be deleted **********************************************************
    def reduce_stamina(self, age: int):
        # Calculate age-based stamina drain
        age_factor = 1 + ((age - 25) / 50)
        age_factor = max(0.5, min(age_factor, 2.0))
    
        # Apply stamina reduction and round it
        self.stamina -= age_factor
        self.stamina = max(0, round(self.stamina))

    def boost_stamina(self, age: int):
        # Calculate age-based recovery modifier
        age_modifier = 1 - ((age - 25) / 25)
        age_modifier = max(0.5, min(age_modifier, 1.5))
    
        # Apply stamina boost and clamp to max 100
        boost_amount = max(0, round(5 * age_modifier))
        self.stamina += boost_amount
        self.stamina = min(100, self.stamina)

    




# =======================================================================================================================
# MatchStats ============================================================================================================
# =======================================================================================================================
# Defensive stats
@dataclass
class DefenseStats:
    tackles_attempted: list = field(default_factory=lambda: [0, 0])
    tackles_won: list = field(default_factory=lambda: [0, 0])
    tackles_lost: list = field(default_factory=lambda: [0, 0])
    interceptions: list = field(default_factory=lambda: [0, 0])
    clearances: list = field(default_factory=lambda: [0, 0])

# Passing & possession stats
@dataclass
class PassingStats:
    forward_passes: list = field(default_factory=lambda: [0, 0])
    backward_passes: list = field(default_factory=lambda: [0, 0])
    unsuccessful_passes: list = field(default_factory=lambda: [0, 0])
    key_passes: list = field(default_factory=lambda: [0, 0])
    possession: list = field(default_factory=lambda: [0, 0])

# Attacking & shooting stats
@dataclass
class AttackStats:
    shots: list = field(default_factory=lambda: [0, 0])
    shots_on_target: list = field(default_factory=lambda: [0, 0])
    shots_off_target: list = field(default_factory=lambda: [0, 0])
    goals: list = field(default_factory=lambda: [0, 0])
    penalties: list = field(default_factory=lambda: [0, 0])
    corner_kicks: list = field(default_factory=lambda: [0, 0])

# Discipline stats
@dataclass
class DisciplineStats:
    fouls_committed: list = field(default_factory=lambda: [0, 0])
    yellow_cards: list = field(default_factory=lambda: [0, 0])
    red_cards: list = field(default_factory=lambda: [0, 0])

# Goalkeeping stats
@dataclass
class GoalkeepingStats:
    saves: list = field(default_factory=lambda: [0, 0])
    punches: list = field(default_factory=lambda: [0, 0])
    claims: list = field(default_factory=lambda: [0, 0])
    kicks: list = field(default_factory=lambda: [0, 0])

# Main match stats container
@dataclass
class MatchStats:
    defense: DefenseStats = field(default_factory=DefenseStats)
    passing: PassingStats = field(default_factory=PassingStats)
    attack: AttackStats = field(default_factory=AttackStats)
    discipline: DisciplineStats = field(default_factory=DisciplineStats)
    goalkeeping: GoalkeepingStats = field(default_factory=GoalkeepingStats)

    def __iter__(self):
        """
        Iterate over all match statistics in nested sub-dataclasses.
        Yields each stat as a (dot_notation_key, value) pair, e.g.
        ("attack.shots_on_target", [0, 0])
        """
        for category_name, category in self.__dict__.items():
            for stat_name, stat_value in category.__dict__.items():
                yield f"{category_name}.{stat_name}", stat_value


    def increment_stat(self, stat_path: str, team_index: int):
        """
        Increment a stat for the given team index.
        stat_path should be in the form 'category.stat', e.g. 'attack.shots_on_target'.
        """
        # Split into category and stat name
        category_name, stat_name = stat_path.split(".")
        
        # Get the category dataclass (e.g. self.attack)
        category = getattr(self, category_name)
        
        # Get the specific stat list (e.g. category.shots_on_target)
        stat = getattr(category, stat_name)
        
        # Increment the stat for the given team
        stat[team_index] += 1

    
# =======================================================================================================================
# GameState =============================================================================================================
# =======================================================================================================================
@dataclass
class GameState:
    # --- Action-related ---
    current_action: Optional[str] = None
    stored_action: Optional[str] = None
    forced_action: Optional[str] = None
    pass_direction: Optional[str] = None
    set_piece_type: Optional[str] = None
    tip: Optional[int] = None
    card_result: Optional[str] = None
    att_player_id: Optional[int] = None
    def_player_id: Optional[int] = None
    switch_teams: Optional[bool] = None

    # --- Turn-related ---
    turn: Optional[int] = None
    turn_outcome: Optional[str] = None
    extend_turns: Optional[bool] = None
    end_turn: Optional[bool] = None
    shot_outcome: Optional[str] = None
    shot_mode: Optional[bool] = None
    
    # --- Minute/time-related ---
    minute: Optional[int] = None
    half: Optional[str] = None
    half_end_minute: Optional[int] = None 

    # --- Other state/context ---
    attendance: Optional[int] = None
    first_half_end: int = 45
    second_half_end: int = 90
    attendance_range: Tuple[int, int] = (70, 85)
    special_events: dict[int, str] = field(default_factory=dict)

    def __post_init__(self):
        first_half_added_mins = self.first_half_end - 1
        second_half_added_mins = self.second_half_end - 1
        attend_time = random.randint(*self.attendance_range)
        kick_off = 1
        
        self.special_events = {
            first_half_added_mins: "at",
            second_half_added_mins: "at",
            attend_time: "att",
            kick_off: "ko",
        }

    def update_players_and_cards(self, att_pos, def_pos, card_result):
        self.att_pos = att_pos
        self.def_pos = def_pos
        self.card_result = card_result
    
    def check_card(self):
        actions = {
            "Yellow Card": "card",
            "Red Card": "card",
            "Foul Only": "f"
        }
        self.turn_outcome = actions.get(self.card_result, "f")
    
    @property
    def nip(self):
        return 1 - self.tip

    def unpack_possession_context(self):
        return self.tip, self.nip

    def switch_possession(self):
        self.tip = 1 - self.tip
        self.switch_teams = True

    def terminate_turn(self):
        self.end_turn = True

    def new_turn(self, minute, turn):
        if turn == 1:
            self.minute = minute

        self.turn = turn
        self.end_turn = False

    def check_special_action(self):
        if self.minute in self.special_events:
            self.stored_action = self.forced_action
            self.forced_action = self.special_events[self.minute]

    def update_half_info(self, half):
        if half == "first":
            self.minute = 1
            self.half = half
            self.half_end_minute = first_half_end
        elif half == "second":
            self.minute = first_half_end + 1
            self.half = half
            self.half_end_minute = second_half_end

    def time_added_on(self, stoppages, max_added=5):                 
        ranges = [
            (0, 4, 1),
            (5, 10, 2),
            (11, 20, 3),
            (21, 30, 4),
        ]
        
        for low, high, added in ranges:
            if low <= stoppages <= high:
                self.half_end_minute += added
                break
        else:
            # If stoppages > 30, use max_added
            self.half_end_minute += max_added
    
        # Set turn outcome to allow processing
        self.turn_outcome = "Time"


    def get_attendance(self, all_teams_data, matrices, finals_stadium=False):
        if finals_stadium:
            base_attendance = tbg_constants.FINAL_STADIUM_CAPACITY
        else:
            base_attendance = matrices.stadium.capacity
    
        # Apply random variation
        min_attendance = int(base_attendance * (1 - tbg_constants.ATTENDANCE_VARIATION))
    
        # Update game_state
        self.attendance = random.randint(min_attendance, base_attendance)
    
        # Set turn outcome to allow processing
        self.turn_outcome = "Attendance"

    def process_shot_outcome(self):
        self.turn_outcome = self.shot_outcome
        self.shot_outcome = None

# =======================================================================================================================
# Stadium ===============================================================================================================
# =======================================================================================================================
@dataclass
class Stadium:
    team: str
    stadium: str
    capacity: int
    pitch_style: str
    pitch_size: Tuple[int, int] = field(init=False)
    pitch_length: int = 0
    pitch_width: int = 0
    pitch_condition: tbg_constants.PitchCondition = field(default=tbg_constants.PitchCondition.NORMAL)
    score_zone: int = 0
    penalty_box: Tuple[int, Tuple[int, int]] = field(init=False)

    def __post_init__(self):
        self.pitch_size = tbg_constants.PITCH_STYLES.get(
            self.pitch_style,
            tbg_constants.PITCH_STYLES["standard"]
        )

        # Update length and width based on pitch_size
        self.pitch_length, self.pitch_width = self.pitch_size

        # Randomize condition with 20% chance
        conditions = tbg_constants.PitchCondition
        if self.pitch_condition == conditions.NORMAL and random.random() < 0.2:
            self.pitch_condition = random.choice([
                c for c in conditions if c != conditions.NORMAL
            ])

        # Set score zones
        modifier = tbg_constants.SCORE_ZONE_MODIFIERS.get(self.pitch_style, 0.3)
        self.score_zone = int(self.pitch_length * modifier)

        # Calculate penalty box dimensions
        PENALTY_BOX_DEPTH_YARDS = 18
        PENALTY_BOX_WIDTH_YARDS = 44

        box_depth = int((PENALTY_BOX_DEPTH_YARDS / self.pitch_length) * self.pitch_length)
        box_width = int((PENALTY_BOX_WIDTH_YARDS / self.pitch_width) * self.pitch_width)

        box_y_min = max(0, (self.pitch_width // 2) - (box_width // 2))
        box_y_max = min(self.pitch_width - 1, (self.pitch_width // 2) + (box_width // 2))

        self.penalty_box = (box_depth, (box_y_min, box_y_max))



# =======================================================================================================================
# Ball ==================================================================================================================
# =======================================================================================================================
@dataclass
class Ball:
    field_position: Tuple[int, int] = (0, 0)
    possessed_by: Optional[Tuple[int, int]] = None
    last_possessed: Optional[Tuple[int, int]] = None
    ball_in_air: bool = False
    speed: int = None # units per turn, for example 5 units
    target: Tuple[int, int] = (0, 0)

    def centre_spot(self, pitch_size):
        length, width = pitch_size
        return (length // 2, width // 2)

    def move_to_centre_spot(self, pitch_size: Tuple[int, int]):
        self.field_position = self.centre_spot(pitch_size)

    def update_possessed_by(self, tip, player_index):
        self.last_possessed = self.possessed_by
        self.possessed_by = tip, player_index

    def clearance(self, target, field_position):
        self.last_possessed = self.possessed_by
        self.possessed_by = None
        self.field_position = field_position
        self.target = target
        self.ball_in_air = True

    def update_field_position(self, new_position, in_air):
        self.field_position = new_position
        self.ball_in_air = in_air

    def shot_on_goal(self, target, in_air):
        self.last_possessed = self.possessed_by
        self.possessed_by = None
        self.target = target
        self.ball_in_air = in_air

    def move_ball(self, in_air=False, new_position=None):
        if new_position is not None:
            self.field_position = new_position
            self.ball_in_air = in_air
            return
    
        x, y = self.field_position
        tx, ty = self.target
    
        dx = tx - x
        dy = ty - y
        distance = math.hypot(dx, dy)
    
        if distance <= self.speed:
            self.field_position = self.target
            self.ball_in_air = False
        else:
            ratio = self.speed / distance
            new_x = x + dx * ratio
            new_y = y + dy * ratio
            self.field_position = (round(new_x), round(new_y))
    
            if in_air:
                self.ball_in_air = True


        
# =======================================================================================================================
# TeamContext ==========================================================================================================
# =======================================================================================================================
@dataclass
class TeamContext:
    name: str
    data: dict
    players: list
    state: list # this needs to go
    formation: tuple

# =======================================================================================================================
# EventLog ==============================================================================================================
# =======================================================================================================================
@dataclass
class PlayerContext:
    player_index: Optional[int] = None
    team_index: Optional[int] = None
    team_name: Optional[str] = None
    player_name: Optional[str] = None


@dataclass
class MatchEvent:
    competition: str
    match_id: str
    minute: int
    turn: int
    action: Optional[str] = None
    secondary_action: Optional[str] = None
    x: Optional[int] = None
    y: Optional[int] = None

    # Grouped contexts
    defending: PlayerContext = field(default_factory=PlayerContext)
    attacking: PlayerContext = field(default_factory=PlayerContext)

    # Miscellaneous
    assister: Optional[str] = None
    attendance: Optional[int] = None
    added_time: Optional[int] = None
    card: Optional[str] = None
    commentary: str = field(init=False)

    def __post_init__(self):
        # Commentary is generated after initialization
        self.commentary = CommentaryBuilder(self).build()


@dataclass
class EventLog:
    competition: str
    match_id: str
    events: list[MatchEvent] = field(default_factory=list)

    def log_event(self, **kwargs):
        defending = PlayerContext(
            player_index=kwargs.pop("def_player_index", None),
            team_index=kwargs.pop("def_team_index", None),
            team_name=kwargs.pop("def_team_name", None),
            player_name=kwargs.pop("def_player_name", None),
        )

        attacking = PlayerContext(
            player_index=kwargs.pop("att_player_index", None),
            team_index=kwargs.pop("att_team_index", None),
            team_name=kwargs.pop("att_team_name", None),
            player_name=kwargs.pop("att_player_name", None),
        )

        event = MatchEvent(
            competition=self.competition,
            match_id=self.match_id,
            defending=defending,
            attacking=attacking,
            **kwargs
        )
        self.events.append(event)

# =======================================================================================================================
# MatchContext ==========================================================================================================
# =======================================================================================================================
@dataclass
class MatchContext:
    attacking_team: TeamContext
    defending_team: TeamContext
    player_state: PlayerState
    game_state: GameState
    match_stats: MatchStats
    ball: Ball
    referee: Referee
    stadium: Stadium
    event_log: EventLog


    def unpack_context(self):

        att_team = self.attacking_team
        def_team = self.defending_team
        player_state = self.player_state
        game_state = self.game_state
        match_stats = self.match_stats
        ball = self.ball
        referee = self.referee
        stadium = self.stadium
        event_log = self.event_log

        return (
            att_team, def_team, player_state, game_state, 
            match_stats, ball, referee, stadium, event_log
        )

# =======================================================================================================================
# AllMatrices ===========================================================================================================
# =======================================================================================================================
@dataclass
class Matrices:
    player_state: PlayerState
    game_state: GameState
    match_stats: MatchStats
    ball: Ball
    referee: Referee
    stadium: Stadium
    event_log: EventLog








