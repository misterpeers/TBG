# Module guide

> **Status: draft, 2026-12-07**, written by the agent from the code at commit
> `daa5191`. Terms follow the glossary in [SPEC.md](SPEC.md).

## Overview

```
TBG.py ──► TBG_Pygame.py ──► TBG_Simulator.py ──┬──► TBG_Team.py ──────┐
 (entry)     (watch mode)     (compact simulator)│     (generate_teams) │
                                                 └──► TBG_Functions.py  │
                                                       (set_team_formations)
                                                                        ▼
        detailed engine: TBG_Classes.py ◄─► TBG_Functions.py ◄─► TBG_Team.py
                         TBG_Actions.py ◄─► (all three)    TBG_Commentary.py
                         TBG_Constants.py (imported by all of them)
```

The app path is the top line. `TBG_Simulator.py` calls only two functions
from the detailed engine: `tbg_functions.set_team_formations` and
`tbg_team.generate_teams` (which builds `TBG_Classes.Player` objects). Even
so, importing it loads the whole engine, because `TBG_Classes`,
`TBG_Functions`, `TBG_Team` and `TBG_Actions` all import each other.

## Modules

| File | Role | Used by the app | Main contents |
|---|---|---|---|
| `TBG.py` | Entry point | Yes | `the_beautiful_game()` runs a match and returns the score; `__main__` calls `TBG_Pygame.main()`. |
| `TBG_Pygame.py` | Watch-mode UI | Yes | `PygameMatch` (window, event loop, speed and pause, drawing of the scoreboard, pitch, sidebar and controls); `main()` parses and checks the command line. Colours and window size are constants at the top. |
| `TBG_Simulator.py` | Compact simulator (headless) | Yes | `MatchSimulator` (`step`, `restart`, `result`, `possession_percentages`; private `_pass`, `_dribble`, `_shoot`, `_take_penalty`, `_corner`, movement); `MatchEvent`, `MatchTeam`; `PITCH_LENGTH` = 110, `PITCH_WIDTH` = 72. The probabilities are inline numbers, not named constants. |
| `TBG_Team.py` | Team generation and helpers | Partly | `generate_teams`, `generate_team`, formation-to-role builders, skill averages, `build_teams_data`, print helpers, `export_team_wide_format` (writes a CSV). `generate_player` is broken: it passes `position=`, which `Player` does not accept. |
| `TBG_Classes.py` | Detailed-engine data and behaviour | `Player` only | `Player` (skill generation by sub-team), `Referee`, `PlayerState` (zones, on-ball and off-ball decisions, offside, movement), stats dataclasses, `GameState`, `Stadium`, `Ball`, `MatchEvent`, `EventLog`, `MatchContext`, `Matrices`. |
| `TBG_Actions.py` | Detailed-engine action outcomes | No | Shots (`shoot_outcome`, `calculate_shot_target`, walls, goalkeeper reaction), tackles and fouls/cards, passes, goal kicks, clearances, corners, set pieces, throw-ins. |
| `TBG_Functions.py` | Detailed-engine match flow | `set_team_formations` only | Coin toss, matrices and match context set-up, kick-off, player targets, ball checks, `player_actions`, `process_outcome`, `handle_ball_update`, `sigmoid`. |
| `TBG_Commentary.py` | Detailed-engine commentary | No | `CommentaryBuilder` with templates per event type. |
| `TBG_Constants.py` | Shared constants | Yes (skills, formations) | Skill groups, `formations_dict`, `POSITION_ZONES`, pitch styles, tactical styles, tackle types, action priorities, older yard-based probabilities. |

## Tests

| File | Tests | Covers |
|---|---|---|
| `test_simulator.py` | 6 | `MatchSimulator`: runs to full time, halves and side switch, same seed gives the same match, restart, invalid inputs, preserved team names. |
| `UnitTest.py` | 3 | `TBG_Actions.calculate_shot_target`: zone bounds, free-kick wall exclusion, long-range shot. |

Run both with `python -m unittest test_simulator UnitTest -v`.
`python -m unittest discover` would miss `UnitTest.py`, because its name
does not match `test*.py`.

## Code health (pyflakes, 2026-12-07)

- About 40 undefined names in `TBG_Actions.py` and `TBG_Classes.py` (for
  example `pitch_length`, `TACKLE_TYPES`, `style_bias`, `CHAOS_RANGE`,
  `self` used outside a class). The affected functions would fail if
  called. None of them is on the app path.
- Docstring coverage (documented / total classes and functions): Simulator
  3/26, Pygame 0/18, Team 1/17, Classes 59/108, Functions 17/33, Actions
  29/32, Commentary 0/5.
