"""A compact, event-driven football match simulator using the project's player model."""

from __future__ import annotations

from dataclasses import dataclass
import random
from typing import Optional

import TBG_Functions as tbg_functions
import TBG_Team as tbg_team


PITCH_LENGTH = 110.0
PITCH_WIDTH = 72.0


@dataclass(frozen=True)
class MatchEvent:
    minute: int
    text: str
    kind: str = "play"


@dataclass(frozen=True)
class MatchTeam:
    name: str
    players: list
    formation: tuple
    color: tuple[int, int, int]


class MatchSimulator:
    """Simulate a watchable AI-vs-AI match in one-minute steps."""

    def __init__(
        self,
        minutes: int = 10,
        home_name: Optional[str] = None,
        away_name: Optional[str] = None,
        seed: Optional[int] = None,
        competition: str = "Friendly",
        match_id: int = 1,
    ):
        if not isinstance(minutes, int) or not 2 <= minutes <= 120:
            raise ValueError("minutes must be an integer between 2 and 120")
        home_name = home_name.strip() if home_name is not None else None
        away_name = away_name.strip() if away_name is not None else None
        if home_name == "" or away_name == "":
            raise ValueError("team names cannot be blank")
        if home_name and away_name and home_name.strip().casefold() == away_name.strip().casefold():
            raise ValueError("home_name and away_name must be different")

        self.minutes = minutes
        self.competition = competition
        self.match_id = match_id
        self.seed = seed if seed is not None else random.SystemRandom().randrange(2**32)
        self.rng = random.Random(self.seed)

        # Team generation currently relies on module-level random; preserve callers' RNG state.
        random_state = random.getstate()
        random.seed(self.seed)
        try:
            formations = tbg_functions.set_team_formations("Classic", "Classic")
            generated = tbg_team.generate_teams(home_name, away_name, formations)
        finally:
            random.setstate(random_state)

        self.teams = [
            MatchTeam(
                generated.team_a_name,
                generated.team_a_players[:11],
                generated.team_a_formation,
                (53, 119, 190),
            ),
            MatchTeam(
                generated.team_b_name,
                generated.team_b_players[:11],
                generated.team_b_formation,
                (210, 77, 77),
            ),
        ]
        self._reset_state()

    @property
    def complete(self) -> bool:
        return self.minute >= self.minutes

    @property
    def result(self) -> tuple[int, int]:
        return self.scores[0], self.scores[1]

    @property
    def possession_percentages(self) -> tuple[int, int]:
        total = sum(self.stats[team]["possession"] for team in range(2))
        if not total:
            return (50, 50)
        home = round(100 * self.stats[0]["possession"] / total)
        return home, 100 - home

    def _reset_state(self) -> None:
        self.minute = 0
        self.half_minutes = self.minutes // 2
        self.scores = [0, 0]
        self.stats = [
            {
                "possession": 0,
                "shots": 0,
                "shots_on_target": 0,
                "passes": 0,
                "tackles": 0,
                "fouls": 0,
                "corners": 0,
            }
            for _ in self.teams
        ]
        self.events: list[MatchEvent] = []
        self.directions = [1, -1]
        self.positions = [
            [self._initial_position(team_index, player_index) for player_index in range(11)]
            for team_index in range(2)
        ]
        self.ball_pos = (PITCH_LENGTH / 2, PITCH_WIDTH / 2)
        self.possession_team = self.rng.randrange(2)
        self.possession_player = self._find_player(
            self.possession_team, "MID", fallback=5
        )
        self._start_kickoff(self.possession_team)
        self._add_event("Kick-off!", "kickoff")

    def restart(self) -> None:
        """Restart with the same teams and a fresh random sequence."""
        self.seed = self.rng.getrandbits(32)
        self.rng = random.Random(self.seed)
        self._reset_state()

    def step(self) -> None:
        """Advance the match by one simulated minute."""
        if self.complete:
            return

        self.minute += 1
        if self.minute == self.half_minutes:
            self._add_event("Half-time.", "halftime")
        elif self.minute == self.half_minutes + 1:
            self.directions.reverse()
            self._start_kickoff(1 - self.possession_team)
            self._add_event("Second half begins.", "kickoff")

        self.stats[self.possession_team]["possession"] += 1
        self._move_players()
        self._play_possession()

        if self.minute == self.minutes:
            self._add_event("Full-time.", "fulltime")

    def _initial_position(self, team_index: int, player_index: int) -> tuple[float, float]:
        player = self.teams[team_index].players[player_index]
        direction = self.directions[team_index]
        line_x = {
            "GK": 6.0,
            "DEF": 25.0,
            "MID": 48.0,
            "ATT": 73.0,
        }.get(player.sub_team, 48.0)
        if direction < 0:
            line_x = PITCH_LENGTH - line_x

        same_line = [
            i for i, teammate in enumerate(self.teams[team_index].players)
            if teammate.sub_team == player.sub_team
        ]
        line_index = same_line.index(player_index)
        if player.sub_team == "GK":
            y = PITCH_WIDTH / 2
        else:
            y = 13.0 + 46.0 * (line_index + 1) / (len(same_line) + 1)
        return line_x, y

    def _find_player(self, team_index: int, position: str, fallback: int) -> int:
        return next(
            (
                i for i, player in enumerate(self.teams[team_index].players)
                if player.sub_team == position
            ),
            fallback,
        )

    def _start_kickoff(self, team_index: int) -> None:
        self.possession_team = team_index
        self.possession_player = self._find_player(team_index, "MID", fallback=5)
        self.ball_pos = (PITCH_LENGTH / 2, PITCH_WIDTH / 2)
        self.positions[team_index][self.possession_player] = self.ball_pos

    def _move_players(self) -> None:
        bx, by = self.ball_pos
        for team_index, team in enumerate(self.teams):
            direction = self.directions[team_index]
            has_possession = team_index == self.possession_team
            for player_index, player in enumerate(team.players):
                if has_possession and player_index == self.possession_player:
                    continue
                base_x, base_y = self._initial_position(team_index, player_index)
                shift = max(-9.0, min(9.0, (bx - PITCH_LENGTH / 2) * 0.13))
                if has_possession:
                    target_x = base_x + shift + direction * 4.0
                else:
                    target_x = base_x + shift
                target_x = max(2.0, min(PITCH_LENGTH - 2.0, target_x))
                target_y = max(5.0, min(PITCH_WIDTH - 5.0, base_y + (by - base_y) * 0.12))

                if not has_possession:
                    nearest = min(
                        range(len(team.players)),
                        key=lambda i: self._distance(self.positions[team_index][i], (bx, by)),
                    )
                    if nearest == player_index:
                        target_x = bx
                        target_y = by

                self.positions[team_index][player_index] = self._move_toward(
                    self.positions[team_index][player_index], (target_x, target_y), 3.2
                )

    def _play_possession(self) -> None:
        team_index = self.possession_team
        direction = self.directions[team_index]
        player_index = self.possession_player
        player = self.teams[team_index].players[player_index]
        x, y = self.positions[team_index][player_index]
        distance_to_goal = PITCH_LENGTH - x if direction > 0 else x

        if distance_to_goal <= 29.0 and self.rng.random() < 0.64:
            self._shoot(team_index, player_index, distance_to_goal)
            return

        if self.rng.random() < 0.53:
            self._pass(team_index, player_index, direction)
            return

        self._dribble(team_index, player_index, direction, player)

    def _pass(self, team_index: int, player_index: int, direction: int) -> None:
        teammates = [
            i for i in range(11)
            if i != player_index and self.teams[team_index].players[i].sub_team != "GK"
        ]
        x, y = self.positions[team_index][player_index]
        target_index = max(
            teammates,
            key=lambda i: (
                direction * (self.positions[team_index][i][0] - x)
                - abs(self.positions[team_index][i][1] - y) * 0.35
                + self.rng.random() * 2.0
            ),
        )
        target = self.positions[team_index][target_index]
        distance = self._distance((x, y), target)
        opponent_index = self._nearest_player(1 - team_index, target)
        interceptor = self.teams[1 - team_index].players[opponent_index]
        passer = self.teams[team_index].players[player_index]
        accuracy = self._clamp(
            0.71
            + (passer.skills.get("short_passing", 60) - 70) * 0.004
            - distance * 0.004
            - interceptor.skills.get("interceptions", 60) * 0.001,
            0.32,
            0.91,
        )
        self.stats[team_index]["passes"] += 1
        if self.rng.random() <= accuracy:
            self.possession_player = target_index
            self.ball_pos = target
            self.positions[team_index][target_index] = target
            self._add_event(
                f"{passer.name} finds {self.teams[team_index].players[target_index].name}.",
                "pass",
            )
        else:
            self._change_possession(1 - team_index, opponent_index, target)
            self._add_event(f"{interceptor.name} intercepts the pass.", "interception")

    def _dribble(
        self, team_index: int, player_index: int, direction: int, player
    ) -> None:
        x, y = self.positions[team_index][player_index]
        target = (
            max(2.0, min(PITCH_LENGTH - 2.0, x + direction * self.rng.uniform(5.0, 10.0))),
            max(4.0, min(PITCH_WIDTH - 4.0, y + self.rng.uniform(-7.0, 7.0))),
        )
        defender_index = self._nearest_player(1 - team_index, target)
        defender = self.teams[1 - team_index].players[defender_index]
        distance = self._distance(self.positions[1 - team_index][defender_index], target)

        if distance < 8.0 and self.rng.random() < 0.07:
            self.stats[1 - team_index]["fouls"] += 1
            distance_to_goal = PITCH_LENGTH - target[0] if direction > 0 else target[0]
            if distance_to_goal < 18.0:
                self._take_penalty(team_index, player_index)
            else:
                self.ball_pos = target
                self._add_event(f"Free kick to {self.teams[team_index].name}.", "foul")
            return

        challenge = defender.skills.get("tackling", 60)
        control = player.skills.get("dribbling", 60)
        keeps_ball = self.rng.random() < self._clamp(
            0.76 + (control - 70) * 0.003 - (challenge - 70) * 0.0025,
            0.35,
            0.9,
        )
        if keeps_ball:
            self.ball_pos = target
            self.positions[team_index][player_index] = target
            self._add_event(f"{player.name} drives forward with the ball.", "dribble")
        else:
            self.stats[1 - team_index]["tackles"] += 1
            self._change_possession(1 - team_index, defender_index, target)
            self._add_event(f"{defender.name} wins the tackle.", "tackle")

    def _shoot(self, team_index: int, player_index: int, distance_to_goal: float) -> None:
        shooter = self.teams[team_index].players[player_index]
        keeper_index = self._find_player(1 - team_index, "GK", fallback=0)
        keeper = self.teams[1 - team_index].players[keeper_index]
        self.stats[team_index]["shots"] += 1
        on_target = self.rng.random() < self._clamp(
            0.27
            + shooter.skills.get("finishing", 60) * 0.004
            + (30.0 - distance_to_goal) * 0.009,
            0.18,
            0.87,
        )
        if on_target:
            self.stats[team_index]["shots_on_target"] += 1
            goal_chance = self._clamp(
                0.10
                + shooter.skills.get("finishing", 60) * 0.0035
                + (24.0 - distance_to_goal) * 0.008
                - keeper.skills.get("reflexes", 60) * 0.0024,
                0.04,
                0.62,
            )
            if self.rng.random() < goal_chance:
                self.scores[team_index] += 1
                self._add_event(f"GOAL! {shooter.name} scores for {self.teams[team_index].name}!", "goal")
                self._start_kickoff(1 - team_index)
                return
            self._add_event(f"{keeper.name} saves {shooter.name}'s shot.", "save")
            if self.rng.random() < 0.18:
                self._corner(team_index)
            else:
                self._change_possession(1 - team_index, keeper_index, self.ball_pos)
            return

        self._add_event(f"{shooter.name}'s shot goes wide.", "miss")
        if self.rng.random() < 0.16:
            self._corner(team_index)
        else:
            self._change_possession(1 - team_index, keeper_index, self.ball_pos)

    def _take_penalty(self, team_index: int, player_index: int) -> None:
        shooter = self.teams[team_index].players[player_index]
        keeper_index = self._find_player(1 - team_index, "GK", fallback=0)
        keeper = self.teams[1 - team_index].players[keeper_index]
        goal_chance = self._clamp(
            0.78
            + (shooter.skills.get("finishing", 60) - 70) * 0.003
            - (keeper.skills.get("saving", 60) - 70) * 0.002,
            0.62,
            0.9,
        )
        self.stats[team_index]["shots"] += 1
        self.stats[team_index]["shots_on_target"] += 1
        if self.rng.random() < goal_chance:
            self.scores[team_index] += 1
            self._add_event(f"Penalty scored! {shooter.name} converts.", "goal")
            self._start_kickoff(1 - team_index)
        else:
            self._add_event(f"{keeper.name} saves the penalty.", "save")
            self._change_possession(1 - team_index, keeper_index, self.ball_pos)

    def _corner(self, team_index: int) -> None:
        self.stats[team_index]["corners"] += 1
        self.possession_team = team_index
        self.possession_player = self._find_player(team_index, "ATT", fallback=9)
        x = PITCH_LENGTH - 1.0 if self.directions[team_index] > 0 else 1.0
        y = 1.0 if self.rng.random() < 0.5 else PITCH_WIDTH - 1.0
        self.ball_pos = (x, y)
        self.positions[team_index][self.possession_player] = self.ball_pos
        self._add_event(f"Corner kick to {self.teams[team_index].name}.", "corner")

    def _change_possession(
        self, team_index: int, player_index: int, ball_position: tuple[float, float]
    ) -> None:
        self.possession_team = team_index
        self.possession_player = player_index
        self.ball_pos = (
            max(1.0, min(PITCH_LENGTH - 1.0, ball_position[0])),
            max(1.0, min(PITCH_WIDTH - 1.0, ball_position[1])),
        )
        self.positions[team_index][player_index] = self.ball_pos

    def _nearest_player(self, team_index: int, target: tuple[float, float]) -> int:
        return min(
            range(11),
            key=lambda i: self._distance(self.positions[team_index][i], target),
        )

    def _add_event(self, text: str, kind: str = "play") -> None:
        self.events.append(MatchEvent(self.minute, text, kind))
        if len(self.events) > 100:
            del self.events[:-100]

    @staticmethod
    def _distance(a: tuple[float, float], b: tuple[float, float]) -> float:
        return ((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5

    @staticmethod
    def _move_toward(
        current: tuple[float, float],
        target: tuple[float, float],
        distance: float,
    ) -> tuple[float, float]:
        dx, dy = target[0] - current[0], target[1] - current[1]
        length = (dx * dx + dy * dy) ** 0.5
        if length <= distance:
            return target
        return current[0] + dx * distance / length, current[1] + dy * distance / length

    @staticmethod
    def _clamp(value: float, lower: float, upper: float) -> float:
        return max(lower, min(upper, value))
