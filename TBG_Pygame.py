"""Pygame watch-mode interface for the football simulator."""

from __future__ import annotations

import argparse
import sys
from typing import Optional, Sequence

try:
    import pygame
except ImportError as exc:
    raise SystemExit("Pygame is required. Install project dependencies with: pip install -r requirements.txt") from exc

from TBG_Simulator import MatchSimulator, PITCH_LENGTH, PITCH_WIDTH


WINDOW_SIZE = (1280, 820)
BACKGROUND = (21, 28, 38)
PANEL = (31, 41, 54)
TEXT = (235, 239, 244)
MUTED = (160, 174, 192)
PITCH_GREEN = (45, 122, 76)
PITCH_STRIPE = (48, 132, 81)
WHITE = (244, 246, 239)
GOLD = (249, 207, 72)


class PygameMatch:
    def __init__(
        self,
        minutes: int = 10,
        home_name: Optional[str] = None,
        away_name: Optional[str] = None,
        seed: Optional[int] = None,
        competition: str = "Friendly",
        match_id: int = 1,
    ):
        pygame.init()
        pygame.display.set_caption("The Beautiful Game — Football Simulator")
        self.screen = pygame.display.set_mode(WINDOW_SIZE)
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont("segoeui", 18)
        self.small_font = pygame.font.SysFont("segoeui", 14)
        self.score_font = pygame.font.SysFont("segoeui", 34, bold=True)
        self.simulator = MatchSimulator(
            minutes=minutes,
            home_name=home_name,
            away_name=away_name,
            seed=seed,
            competition=competition,
            match_id=match_id,
        )
        self.paused = False
        self.speed_options = (1, 2, 4, 8)
        self.speed_index = 0
        self.accumulator = 0.0
        self.running = True
        self.buttons: dict[str, pygame.Rect] = {}

    def run(self) -> None:
        try:
            while self.running:
                delta_time = self.clock.tick(60) / 1000.0
                self._handle_events()
                self._advance_simulation(delta_time)
                self._draw()
                pygame.display.flip()
        finally:
            pygame.quit()

    def _handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                self._handle_key(event.key)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for name, rect in self.buttons.items():
                    if rect.collidepoint(event.pos):
                        self._activate_button(name)

    def _handle_key(self, key: int) -> None:
        if key == pygame.K_ESCAPE:
            self.running = False
        elif key == pygame.K_SPACE:
            self.paused = not self.paused
        elif key == pygame.K_r:
            self._restart()
        elif key in (pygame.K_RIGHTBRACKET, pygame.K_EQUALS, pygame.K_PLUS):
            self.speed_index = min(self.speed_index + 1, len(self.speed_options) - 1)
        elif key in (pygame.K_LEFTBRACKET, pygame.K_MINUS):
            self.speed_index = max(self.speed_index - 1, 0)
        elif pygame.K_1 <= key <= pygame.K_4:
            self.speed_index = key - pygame.K_1

    def _activate_button(self, name: str) -> None:
        if name == "pause":
            self.paused = not self.paused
        elif name == "speed":
            self.speed_index = (self.speed_index + 1) % len(self.speed_options)
        elif name == "restart":
            self._restart()
        elif name == "exit":
            self.running = False

    def _restart(self) -> None:
        self.simulator.restart()
        self.accumulator = 0.0
        self.paused = False

    def _advance_simulation(self, delta_time: float) -> None:
        if self.paused or self.simulator.complete:
            return
        interval = 0.65 / self.speed_options[self.speed_index]
        self.accumulator += delta_time
        while self.accumulator >= interval and not self.simulator.complete:
            self.simulator.step()
            self.accumulator -= interval

    def _draw(self) -> None:
        self.screen.fill(BACKGROUND)
        self._draw_scoreboard()
        self._draw_pitch()
        self._draw_sidebar()
        self._draw_controls()

    def _draw_scoreboard(self) -> None:
        pygame.draw.rect(self.screen, PANEL, (24, 18, 1232, 76), border_radius=12)
        left_team, right_team = self.simulator.teams
        self._text(left_team.name, (48, 31), self.font, left_team.color)
        self._text(right_team.name, (1232, 31), self.font, right_team.color, align="right")
        self._text(
            f"{self.simulator.scores[0]}  -  {self.simulator.scores[1]}",
            (640, 24),
            self.score_font,
            TEXT,
            align="center",
        )
        clock_text = f"{self.simulator.minute}'" if self.simulator.minute else "00'"
        if self.simulator.complete:
            clock_text = "FT"
        elif self.simulator.minute == self.simulator.half_minutes:
            clock_text = f"HT  {self.simulator.minute}'"
        self._text(clock_text, (640, 63), self.small_font, MUTED, align="center")

    def _draw_pitch(self) -> None:
        pitch = pygame.Rect(32, 112, 880, 576)
        pygame.draw.rect(self.screen, PITCH_GREEN, pitch, border_radius=8)
        stripe_width = pitch.width // 10
        for stripe in range(10):
            if stripe % 2:
                pygame.draw.rect(
                    self.screen,
                    PITCH_STRIPE,
                    (pitch.x + stripe * stripe_width, pitch.y, stripe_width, pitch.height),
                )

        def point(x: float, y: float) -> tuple[int, int]:
            return (
                round(pitch.x + x / PITCH_LENGTH * pitch.width),
                round(pitch.y + y / PITCH_WIDTH * pitch.height),
            )

        pygame.draw.rect(self.screen, WHITE, pitch, 2, border_radius=8)
        center = point(PITCH_LENGTH / 2, PITCH_WIDTH / 2)
        pygame.draw.line(self.screen, WHITE, point(PITCH_LENGTH / 2, 0), point(PITCH_LENGTH / 2, PITCH_WIDTH), 2)
        pygame.draw.circle(self.screen, WHITE, center, round(pitch.height * 9.15 / PITCH_WIDTH), 2)
        pygame.draw.circle(self.screen, WHITE, center, 4)

        box_depth = round(pitch.width * 18 / PITCH_WIDTH)
        box_height = round(pitch.height * 44 / PITCH_WIDTH)
        six_depth = round(pitch.width * 6 / PITCH_WIDTH)
        six_height = round(pitch.height * 20.4 / PITCH_WIDTH)
        box_y = pitch.y + (pitch.height - box_height) // 2
        six_y = pitch.y + (pitch.height - six_height) // 2
        pygame.draw.rect(self.screen, WHITE, (pitch.x, box_y, box_depth, box_height), 2)
        pygame.draw.rect(self.screen, WHITE, (pitch.right - box_depth, box_y, box_depth, box_height), 2)
        pygame.draw.rect(self.screen, WHITE, (pitch.x, six_y, six_depth, six_height), 2)
        pygame.draw.rect(self.screen, WHITE, (pitch.right - six_depth, six_y, six_depth, six_height), 2)

        goal_height = round(pitch.height * 8 / PITCH_WIDTH)
        goal_y = pitch.centery - goal_height // 2
        pygame.draw.rect(self.screen, WHITE, (pitch.x - 8, goal_y, 8, goal_height), 2)
        pygame.draw.rect(self.screen, WHITE, (pitch.right, goal_y, 8, goal_height), 2)

        for team_index, team in enumerate(self.simulator.teams):
            for player_index, player_position in enumerate(self.simulator.positions[team_index]):
                player_point = point(*player_position)
                pygame.draw.circle(self.screen, (16, 20, 26), player_point, 13)
                pygame.draw.circle(self.screen, team.color, player_point, 11)
                jersey = self.small_font.render(str(player_index + 1), True, WHITE)
                self.screen.blit(jersey, jersey.get_rect(center=player_point))

        ball = point(*self.simulator.ball_pos)
        pygame.draw.circle(self.screen, (25, 28, 32), ball, 8)
        pygame.draw.circle(self.screen, GOLD, ball, 6)

    def _draw_sidebar(self) -> None:
        panel = pygame.Rect(930, 112, 318, 576)
        pygame.draw.rect(self.screen, PANEL, panel, border_radius=10)
        self._text("MATCH STATS", (950, 128), self.font, TEXT)
        possession = self.simulator.possession_percentages
        stat_rows = (
            ("Possession", f"{possession[0]}%  /  {possession[1]}%"),
            ("Shots", self._stat_pair("shots")),
            ("On target", self._stat_pair("shots_on_target")),
            ("Passes", self._stat_pair("passes")),
            ("Tackles", self._stat_pair("tackles")),
            ("Fouls", self._stat_pair("fouls")),
            ("Corners", self._stat_pair("corners")),
        )
        for row, (label, value) in enumerate(stat_rows):
            y = 164 + row * 28
            self._text(label, (950, y), self.small_font, MUTED)
            self._text(value, (1228, y), self.small_font, TEXT, align="right")

        pygame.draw.line(self.screen, (67, 80, 96), (948, 370), (1230, 370), 1)
        self._text("COMMENTARY", (950, 386), self.font, TEXT)
        recent_events = self.simulator.events[-10:]
        y = 422
        for match_event in reversed(recent_events):
            color = GOLD if match_event.kind == "goal" else TEXT
            lines = self._wrap_text(
                f"{match_event.minute:>2}'  {match_event.text}",
                self.small_font,
                278,
            )
            for line in lines:
                if y > 665:
                    return
                self._text(line, (950, y), self.small_font, color)
                y += 19
            y += 4

    def _draw_controls(self) -> None:
        y = 724
        controls = (
            ("pause", "Resume" if self.paused else "Pause"),
            ("speed", f"Speed {self.speed_options[self.speed_index]}x"),
            ("restart", "Restart"),
            ("exit", "Exit"),
        )
        self.buttons = {}
        x = 32
        for name, label in controls:
            rect = pygame.Rect(x, y, 142, 42)
            self.buttons[name] = rect
            pygame.draw.rect(self.screen, (48, 62, 79), rect, border_radius=8)
            pygame.draw.rect(self.screen, (77, 94, 114), rect, 1, border_radius=8)
            surface = self.font.render(label, True, TEXT)
            self.screen.blit(surface, surface.get_rect(center=rect.center))
            x += 154

        status = "FULL TIME" if self.simulator.complete else ("PAUSED" if self.paused else "LIVE")
        self._text(status, (785, y + 10), self.font, GOLD if self.paused or self.simulator.complete else MUTED)
        self._text(
            "Space: pause   [ / ]: speed   R: restart   Esc: exit",
            (1248, y + 12),
            self.small_font,
            MUTED,
            align="right",
        )

    def _stat_pair(self, key: str) -> str:
        return f"{self.simulator.stats[0][key]}  /  {self.simulator.stats[1][key]}"

    def _wrap_text(self, text: str, font: pygame.font.Font, max_width: int) -> list[str]:
        words = text.split()
        lines: list[str] = []
        current = ""
        for word in words:
            candidate = f"{current} {word}".strip()
            if current and font.size(candidate)[0] > max_width:
                lines.append(current)
                current = word
            else:
                current = candidate
        if current:
            lines.append(current)
        return lines

    def _text(
        self,
        value: str,
        position: tuple[int, int],
        font: pygame.font.Font,
        color: tuple[int, int, int],
        align: str = "left",
    ) -> None:
        surface = font.render(value, True, color)
        rect = surface.get_rect()
        if align == "center":
            rect.midtop = position
        elif align == "right":
            rect.topright = position
        else:
            rect.topleft = position
        self.screen.blit(surface, rect)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Run the Pygame football simulator.")
    parser.add_argument("--minutes", type=int, default=10, help="match duration (2-120; use 90 for a full match)")
    parser.add_argument("--home", help="home team name")
    parser.add_argument("--away", help="away team name")
    parser.add_argument("--seed", type=int, help="random seed for reproducible simulation")
    args = parser.parse_args(argv)
    if not 2 <= args.minutes <= 120:
        parser.error("--minutes must be between 2 and 120")
    if args.home is not None and not args.home.strip():
        parser.error("--home cannot be blank")
    if args.away is not None and not args.away.strip():
        parser.error("--away cannot be blank")
    if args.home and args.away and args.home.strip().casefold() == args.away.strip().casefold():
        parser.error("--home and --away must have different names")

    PygameMatch(args.minutes, args.home, args.away, args.seed).run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
