# The Beautiful Game (TBG): specification

> **Status: draft, 2026-12-07.** Written by the agent from `README.md` and
> the code as it stood at commit `daa5191`. Until the user confirms it (Q2
> in [AI_QUERIES.md](AI_QUERIES.md)), the rules below describe current
> behaviour and should not be read as confirmed decisions.

## 1. Purpose

TBG is a football (soccer) match simulator. The supported application is a
Pygame **watch mode**: two generated AI **teams** play a **match** that the
user watches, with a live score, clock, statistics and commentary. The user
does not control players.

## 2. Glossary

Use these terms consistently in code, docs and discussion.

| Term | Meaning |
|---|---|
| **Match** | One game between the **home team** and the **away team**, from kick-off to full time. |
| **Home team / away team** | Team index 0 / team index 1. The home team is drawn on the left and in blue; the away team in red. |
| **Match length** | The number of **simulated minutes** in a match, 2 to 120. Default 10. |
| **Simulated minute** | One call of `MatchSimulator.step()`: the smallest unit of match time. One **possession action** happens per simulated minute. |
| **Half** | The match is split into two halves of `match length // 2` minutes. **Half-time** is announced at that minute; the second half starts on the next one. |
| **Seed** | The integer that fixes all randomness in a match. The same seed and settings give the same match on any machine. |
| **Squad** | A team's 17 generated players: 11 **starting** players and 6 **bench** players. Only starting players take part. |
| **Sub-team** | A player's line: `GK`, `DEF`, `MID` or `ATT`. |
| **Role** | A player's position label within the formation, for example `RB`, `CBR`, `CMC`, `ST` (see `POSITION_ZONES` in `TBG_Constants.py`). |
| **Formation** | Numbers of defenders, midfielders and attackers, for example 4-4-2. |
| **System** | A player's home world, drawn from the **system pool**; also the source of random team names. |
| **Skill** | One of 24 ratings (1 to 99) in six skill groups: goalkeeper, defender, midfielder, attacker, intelligence, general. |
| **Possession action** | What the player with the ball does in a simulated minute: **shot**, **pass** or **dribble**. |
| **Match event** | A line of commentary with its minute and **event kind** (section 4.6). |
| **Compact simulator** | `TBG_Simulator.MatchSimulator`: the minute-by-minute engine the app runs. |
| **Detailed engine** | The older, finer-grained engine in `TBG_Classes.py`, `TBG_Actions.py`, `TBG_Functions.py` and `TBG_Commentary.py`. The app does not run it (section 6). |
| **Pitch units** | Simulator coordinates: x along the pitch from 0 to 110, y across it from 0 to 72. |

## 3. Running the program

- Requires Python 3.9 or newer, `pygame>=2.6,<3` and `numpy>=1.26`.
- `python TBG.py [--minutes N] [--home NAME] [--away NAME] [--seed N]`.
- Validation (an error message, and the program does not start):
  - the match length must be an integer from 2 to 120;
  - a team name given must not be blank (only whitespace);
  - the home and away names must differ (compared ignoring case and
    surrounding whitespace).
- Team names have surrounding whitespace removed. A team with no name given
  gets a random name from the system pool (Mandalore, Bespin, Yavin 4,
  Alderaan, Coruscant, Naboo, Hoth, Scarif) that differs from the other
  team's name.
- With no seed given, a random 32-bit seed is drawn from the operating
  system.

## 4. Match rules (compact simulator)

### 4.1 Teams and players

- Both teams use the **Classic** 4-4-2 formation. Starting roles: GK;
  RB, CBR, CBL, LB; RM, CMR, CML, LM; STR, STL. Bench: GK, CB, CB, CM, CM,
  ST.
- Players are named `<team> Player <n>`, with n from 0 to 16.
- Each player gets age 18 to 35, fitness 80 to 100, discipline 80 to 100,
  a preferred foot (right 65%, left 35%), a height by sub-team, and skills
  drawn by sub-team: high in the player's own skill group, 60 to 90 in the
  general and intelligence groups, and low in the others (`Player` in
  `TBG_Classes.py`).
- Team generation uses the match seed and does not disturb the caller's
  random state.

### 4.2 Time and halves

- Each simulated minute: half-time and the second-half kick-off are
  handled, the team in possession gains one possession point, players move,
  then one possession action is played.
- At the second-half kick-off, teams swap directions and the team that did
  not have possession kicks off.
- The match ends after the last simulated minute with a full-time event.

### 4.3 Positions and movement

- The pitch is 110 x 72 pitch units. Every player and the ball stay inside
  it.
- Players have a home position on their line (GK 6, DEF 25, MID 48, ATT 73
  pitch units from their own goal line), spread evenly across the pitch.
- Each minute, off-ball players move up to 3.2 pitch units toward a target:
  their home position shifted with the ball (at most 9 units along the
  pitch, 12% of the gap across it). The team in possession pushes 4 units
  further forward. On the defending team, the player nearest the ball moves
  toward the ball.

### 4.4 Possession actions

- **Shot:** taken with 64% probability when the player is within 29 pitch
  units of the goal they attack. The chances of being on target and of
  scoring depend on finishing, distance and the keeper's reflexes. A goal
  restarts play with a kick-off to the other team. After a save or a miss,
  a corner follows (18% after a save, 16% after a miss); otherwise the
  keeper takes possession.
- **Pass:** otherwise, 53% probability. The receiver is the most forward,
  central outfield teammate, with a random element. Accuracy depends on
  short passing, distance and the nearest opponent's interceptions,
  limited to 32 to 91%. A failed pass is an interception.
- **Dribble:** otherwise. The player carries the ball 5 to 10 units
  forward. With the nearest defender within 8 units, there is a 7% chance
  of a foul: inside 18 units of goal it is a penalty, otherwise a free kick
  (the ball is placed and the same team keeps it). Without a foul, the
  player keeps the ball with a probability set by dribbling against the
  defender's tackling (35 to 90%); otherwise the defender wins a tackle.
- **Penalty:** scored with a probability of 62 to 90%, set by finishing
  against the keeper's saving rating.
- **Corner:** the attacking team keeps the ball at a corner flag, with an
  attacker on the ball.

### 4.5 Statistics

Per team: possession (minutes in possession, shown as a percentage), shots,
shots on target, passes, tackles, fouls, corners. Shots on target never
exceed shots, and the score equals the number of goal events.

### 4.6 Match events

Event kinds: `kickoff`, `halftime`, `fulltime`, `pass`, `interception`,
`dribble`, `tackle`, `foul`, `goal`, `save`, `miss`, `corner`. The simulator
keeps the last 100 events.

### 4.7 Restart

Restart keeps both teams and draws a new seed from the match's own random
generator, so a restart sequence is reproducible from the original seed.

## 5. Watch-mode display and controls

- Window 1280 x 820 pixels, at 60 frames per second, titled "The Beautiful
  Game — Football Simulator".
- Layout: a scoreboard (team names in team colours, score, clock showing
  minutes, `HT` or `FT`); a striped pitch with markings, numbered player
  discs and a gold ball; a sidebar with match statistics and the latest 10
  events (goals in gold, newest first); a row of buttons (Pause/Resume,
  Speed, Restart, Exit) with a status label (LIVE, PAUSED, FULL TIME) and a
  key hint.
- Colours: background (21, 28, 38), panels (31, 41, 54), text
  (235, 239, 244), muted text (160, 174, 192), pitch (45, 122, 76) with
  stripes (48, 132, 81), lines (244, 246, 239), highlight gold
  (249, 207, 72), home (53, 119, 190), away (210, 77, 77).
- Font: Segoe UI from the system (18, 14 and bold 34 point).
- Speed: 1x, 2x, 4x or 8x. At 1x, one simulated minute takes 0.65 seconds.
- Keys: Space pauses or resumes; `[` / `-` slow down; `]` / `=` / `+`
  speed up; 1 to 4 choose a speed; R restarts; Esc exits. Closing the
  window also exits.

## 6. Implementation status

**Built and in use:** sections 3 to 5, in `TBG.py`, `TBG_Pygame.py` and
`TBG_Simulator.py`, with team generation from `TBG_Team.py` and
`TBG_Classes.Player`. Covered by `test_simulator.py` (6 tests).

**Present but not used by the app:** the detailed engine (player zones and
decisions, tackle types and cards, shot zones and walls, goal kicks, throw
ins, set-piece setup, referees, stadium and attendance, detailed match
statistics, commentary templates). pyflakes reports undefined names in
`TBG_Actions.py` and `TBG_Classes.py`, so much of it cannot run as it
stands. Only `calculate_shot_target` is tested (`UnitTest.py`, 3 tests).
Its future is open (Q4).

**Not used:** the `competition` and `match_id` arguments are passed through
but have no effect in the compact simulator. `TBG_Constants.formations_dict`
lists eight formations, but the app always uses Classic.

**Not yet implemented:** no further requirements have been decided yet.
