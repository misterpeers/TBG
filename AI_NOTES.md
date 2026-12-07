# AI notes: handover and plan

This file hands the project over to a new agent or session. Read it together
with [SPEC.md](SPEC.md) (requirements, terminology and implementation
status), [MODULES.md](MODULES.md) (module guide) and
[AI_QUERIES.md](AI_QUERIES.md) (decisions asked and answered). Nothing is
committed by the agent; the user reviews and commits manually.

## Next task

The agent works from this section when the user opens a session with
"HELLO THERE". The start and end of session procedures are in `CLAUDE.md`.
This section holds only the task and the baselines, and is rewritten at the
end of each session.

**Commands and baselines** (confirmed on 2026-12-07, at commit `daa5191`
with no code changes; times on Laptop, one run at a time):

| Command | Expected |
|---|---|
| `python -m unittest test_simulator UnitTest -v` | 9 tests passing (about 1 s) |
| Seeded measurement (below) | `goals=110 shots=647 on_target=465 goals/match=1.10` (about 4 s) |

Seeded measurement (run from the project folder in the Bash tool):

```
python -c "
from TBG_Simulator import MatchSimulator as M
g=s=t=0
for seed in range(100):
    m=M(minutes=90,seed=seed)
    while not m.complete: m.step()
    g+=sum(m.scores); s+=sum(x['shots'] for x in m.stats); t+=sum(x['shots_on_target'] for x in m.stats)
print(f'100 x 90-min matches (seeds 0-99): goals={g} shots={s} on_target={t} goals/match={g/100:.2f}')
"
```

Deterministic figures (test counts, seeded results) should match on any
machine. Run times and other timings depend on the machine; compare timings
only with figures recorded for the same machine (see "Machines" under
"Working agreements"). Run long commands with `run_in_background`.

**Task:** the plan under "Planned work, in order" (proposed 2026-12-07 in
answer to Q5). If the user has approved it, start with step 1.1
(`measure_matches.py`), then 1.2 and 1.3, one step at a time, reporting
tests and measurement against the baseline after each. Stop after stage 1
and ask before starting the behaviour changes in stage 2. If the plan is
not yet approved, present it and wait.

State at the end of 2026-12-07:

- The project was set up on the Claude Code working standards: CLAUDE.md
  filled in, SPEC.md and MODULES.md drafted, AI_NOTES.md and AI_QUERIES.md
  started, `.gitignore` added. No code changed.
- The user answered Q1 to Q6. A project review found four logic problems
  in the compact simulator ("Known issues"), and a three-stage plan was
  proposed. The session ended without approval of the plan or an answer
  to Q7, so open the next session by asking for both.
- **Not yet seen by the user:** nothing visible has changed.
- The review trace script was written to the 2026-12-07 session
  scratchpad, which may be cleared. Its findings are recorded under
  "Where things stand". If needed, the checks are simple to rewrite against
  `MatchSimulator` (events, positions and `ball_pos` after each `step()`).

At the start of the session:

1. Run the commands above and say whether the results match.
2. Read `USER_NOTES.md` and act on new findings first.
3. Check AI_QUERIES.md for answers given since 2026-12-07, record them with
   AI notes, then plan the task they set and wait for approval.
4. Docs status: per Q2 (B), SPEC.md sections 3 and 5 are decided and
   section 4 is tunable; MODULES.md is accepted. SPEC.md still shows its
   "draft" banner, and CLAUDE.md still words the multi-machine rule as
   conditional (Q1). Both were offered to the user, not edited. README.md
   is partly out of date (see "Known issues").

If the user gives a different instruction, follow it.

## Working agreements

- Do not commit or push. Summarise changes and let the user commit.
- Edit only this file and `AI_QUERIES.md` unless the user asks for other
  documentation to be updated; report what is out of date instead.
- Docstrings are required on all new and changed code objects (existing
  code: Q3).
- Line endings: every project file (`.py`, `.md`, `.bat`, `.txt`,
  `.gitignore`) is CRLF; keep each file's endings when editing.
- Machines: find the current machine with `hostname` (or
  `$env:COMPUTERNAME` on Windows). Record each machine here when it is first
  used; the user refers to machines by nickname:

  | Nickname | Machine | Python | pygame | numpy | Checked | Notes |
  |---|---|---|---|---|---|---|
  | **Laptop** | `DESKTOP-PM18PGL` | 3.13.7 | 2.6.1 (SDL 2.28.4) | 2.2.5 | 2026-12-07 | All baselines so far. Windows 10 Home; Python installed per user at `%LOCALAPPDATA%\Programs\Python\Python313`. |
  | **Desktop** | not yet seen | | | | | Second machine, used sometimes (Q1). Fill in on its first session. |

- Tooling notes (Laptop): pytest is not installed, so use `unittest`.
  pyflakes is not installed; install it into the scratchpad with
  `python -m pip install --target <scratchpad>/lint pyflakes` and run with
  `PYTHONPATH` set to that folder. Importing pygame prints a "Hello from the
  pygame community" banner to stdout.
- Session phrases: start "HELLO THERE", end "EXECUTE ORDER 66".
- Two machines (Laptop, Desktop) sync through the remote repository; the
  user pulls manually before each session (Q1).
- SPEC.md sections 3 and 5 are decided; section 4 (match rules and
  probabilities) may be tuned with measurement (Q2).

## Where things stand

The runnable product is the Pygame watch mode (`TBG.py` → `TBG_Pygame.py` →
`TBG_Simulator.py`). It plays a seeded, minute-by-minute match between two
generated 4-4-2 teams and is covered by 6 tests. The older detailed engine
(`TBG_Classes.py`, `TBG_Actions.py`, `TBG_Functions.py`,
`TBG_Commentary.py`) is imported but only its team and player generation
is used; pyflakes finds about 40 undefined names in it (Q4).

Baseline history:

| Change | Tests | Goals (100 x 90 min) | Shots | On target | Notes |
|---|---|---|---|---|---|
| Starting point, commit `daa5191` (2026-12-07) | 9 pass | 110 (1.10 / match) | 647 | 465 | Laptop; tests about 1 s, measurement about 4 s |

Review measurements, 2026-12-07 (scratchpad trace
`trace_review.py`, 100 matches of 90 minutes, seeds 0 to 99, code at
`daa5191`):

| Check | Figure | Expected for a sound rule |
|---|---|---|
| Shots on the minute after a corner | 65 shots, 19 goals (29% conversion, against 17% overall); 19 of all 110 goals | Corners convert less often than open play |
| Keeper's distance from own goal line on taking the ball after a save or miss | mean 21.9, max 109.0 pitch units (436 cases) | About 6 (goal area) |
| Gap between ball and carrier after a free kick | mean 8.2, max 11.8 pitch units (173 cases) | 0 |
| Second-half team-minutes with the keeper still in the wrong half | 2363 of 9000 (26%) | 0 |
| 10-minute match (seed 1), keeper x at full time | 21 and 83 (still in the wrong halves) | Own half |

Things learned:

- The match is decided by about 6.5 shots per 90 minutes, so goal totals
  over 100 seeds are noisy (110 goals). Judge simulator changes on several
  totals (shots, on target, goals) and say when a difference is within
  noise.
- `MatchSimulator` seeds the module-level `random` for team generation and
  then restores it; any new use of `random` in generation code must follow
  that pattern, or seeded results change.

Session log (newest last):

- **Session on 2026-12-07 (Laptop):** first session; no earlier baselines.
  Set up the project on the working standards at the user's request. User
  decisions in the session: spec file is SPEC.md (drafted by the agent),
  module guide MODULES.md, machine nickname Laptop, phrases HELLO THERE /
  EXECUTE ORDER 66. Opened Q1 to Q6. Docs created at the user's request:
  SPEC.md, MODULES.md (both drafts). **Files changed:** `CLAUDE.md`,
  `AI_NOTES.md`, `AI_QUERIES.md`, `USER_NOTES.md` (placeholders filled in),
  `SPEC.md` (new), `MODULES.md` (new), `.gitignore` (new, from
  `GITIGNORE_TEMPLATE`, which was removed). The deletion of
  `claude_project_template/` was already in the working tree before the
  session.
- **Session on 2026-12-07, continued (Laptop):** the user answered Q1 to
  Q6 in AI_QUERIES.md (Q1 Desktop, Q2 B, Q3 B, Q4 A, Q5 "review and
  propose a plan", Q6 A); AI notes added. Reviewed the project with a
  seeded trace (figures above), recorded the four simulator problems under
  "Known issues", proposed the three-stage plan, and opened Q7 (target
  goals per match). No code changed. **Files changed:** `AI_QUERIES.md`,
  `AI_NOTES.md`.
  Session ended with "EXECUTE ORDER 66"; no code changed, so the baselines
  stand as recorded. Docs out of date at the end: the SPEC.md "draft"
  banner (Q2), the conditional multi-machine wording in CLAUDE.md (Q1), and
  README.md (Tests section and the legacy-file paragraph). **All files
  changed in the 2026-12-07 session:** `CLAUDE.md`, `AI_NOTES.md`,
  `AI_QUERIES.md`, `USER_NOTES.md`, `SPEC.md` (new), `MODULES.md` (new),
  `.gitignore` (new); `GITIGNORE_TEMPLATE` removed.

## User decisions already made

- 2026-12-07 (setup, in the session): spec file SPEC.md, drafted by the
  agent; module guide MODULES.md; this machine's nickname is Laptop; start
  phrase HELLO THERE, end phrase EXECUTE ORDER 66. Recorded at the top of
  AI_QUERIES.md.
- Q1 (2026-12-07): a second machine, **Desktop**, is used sometimes.
- Q2 (2026-12-07): SPEC.md sections 3 and 5 decided; section 4 is current
  behaviour that may be tuned; MODULES.md accepted.
- Q3 (2026-12-07): a one-off docstring pass on the app-path modules
  (`TBG.py`, `TBG_Pygame.py`, `TBG_Simulator.py`, `TBG_Team.py`).
- Q4 (2026-12-07): grow the compact simulator by porting pieces of the
  detailed engine one at a time.
- Q5 (2026-12-07): the agent reviews the project and proposes a plan.
- Q6 (2026-12-07): a measurement script, `measure_matches.py`.

## Planned work, in order

Proposed 2026-12-07 in answer to Q5; **waiting for the user's approval.**
After each step: run the tests and `measure_matches.py`, and report against
the baseline.

### 1. Groundwork, with no change in behaviour (proposed)

Every step must leave 9 tests passing and the seeded figures unchanged.

- **1.1 Measurement script (Q6).** New `measure_matches.py` with options
  `--seeds` (default 100), `--first-seed` (0) and `--minutes` (90). It
  prints totals and per-match figures for goals, shots, shots on target,
  passes, tackles, fouls, corners and penalties, the possession split, and
  goals from a shot just after a corner. Its first run must reproduce
  110 / 647 / 465. Then it replaces the one-liner in "Next task".
- **1.2 Docstrings (Q3).** Add them to every module, class, function and
  method in `TBG.py`, `TBG_Pygame.py`, `TBG_Simulator.py` and
  `TBG_Team.py`. Docstrings only.
- **1.3 Named settings.** Move the inline figures in `TBG_Simulator.py`
  (shot range 29, shot chance 0.64, pass chance 0.53, accuracy formulas
  and limits, movement 3.2, foul chance 0.07, penalty distance 18, corner
  chances 0.18 / 0.16, line positions) into commented named constants at
  the top of the module. Values unchanged. They stay in `TBG_Simulator.py`
  rather than `TBG_Constants.py`, which holds the detailed engine's
  yard-based values.

### 2. Fix the simulator logic problems (proposed; changes behaviour)

Each fix sits behind one named setting, gets a new test, and is measured
over seeds 0 to 99. It is kept only with the user's approval. Seeded
figures will change by design. Each fix is visible in watch mode, so it is
"not yet seen by the user" until the user confirms it.

- **2.1 Kick-off shape.** At the second-half kick-off and after a goal,
  all players return to their home positions for the new direction.
  Setting: `RESET_POSITIONS_AT_KICKOFF`. Test: after half-time each keeper
  is in their own half.
- **2.2 Keeper restart.** After a save or a miss, the keeper takes the
  ball in their own goal area, not where the shot was taken. Setting:
  `KEEPER_RESTART_DISTANCE` (pitch units from the goal line). Also trace
  the 109-unit case.
- **2.3 Free-kick taker.** The fouled player stands at the ball for the
  free kick. Test: after a foul, the carrier's position equals the ball's.
- **2.4 True shooting distance.** Shot range and chances use the
  distance to the goal centre (x and y), so a corner-flag position is not
  point-blank. A penalty is given only inside the penalty-box width.
  Setting: `USE_TRUE_SHOT_DISTANCE`. Expected to lower goals per match
  (see Q7).
- **2.5 Tuning toward Q7**, if Q7 sets a target.

### 3. Port from the detailed engine (Q4; proposed, details later)

One piece at a time, each measured and tested. Candidates, to be proposed
in order when stage 2 is done: yellow and red cards (players already have
a discipline rating), the ball going out of play (throw-ins and goal
kicks), and a formation choice. A formation choice changes SPEC.md section
3, which is decided, so it needs the user's approval.

### Later ideas (not scheduled)

- Bundle a font in `assets/` with its licence instead of relying on the
  system's Segoe UI, so the display looks the same on any machine
  (2026-12-07, agent suggestion; not raised with the user yet).

## Open questions for the user

`AI_QUERIES.md` is the single list of questions and the place where the user
records answers. Do not keep a second list here; this table mirrors its open
items only.

| ID | Topic | Needed for |
|---|---|---|
| Q7 | Target goals per match | Plan stage 2 (step 2.5) |

Next free question number: Q8.

## Known issues and notes

- **Tracked generated files (2026-12-07):** `__pycache__/*.pyc` (8 files)
  is committed and shows as modified after every run. The new `.gitignore`
  stops new ones being added, but files that are already tracked stay
  tracked until the user runs `git rm -r --cached __pycache__` and commits.
  The agent has not run it.
- **README.md out of date (2026-12-07):** the "Tests" section runs only
  `test_simulator`, not `UnitTest.py`; the last paragraph names
  `TBG_Old.py`, a Matplotlib plotter and UAT scripts, none of which exist.
  Not edited; waiting for the user.
- **Detailed engine undefined names (2026-12-07):** pyflakes reports about
  40 undefined names in `TBG_Actions.py` and `TBG_Classes.py` (details in
  MODULES.md). None is on the app path. See Q4.
- **`TBG_Team.generate_player` is broken (2026-12-07):** it passes
  `position=` to `Player`, which has no such field. Nothing calls it.
- **Simulator logic problems (2026-12-07, review):** figures are under
  "Where things stand"; fixes are plan stage 2.
  1. A shot's distance is measured along the pitch only (x), so an
     attacker at the corner flag shoots as if from point-blank range.
     Shots just after corners convert at 29%.
  2. After a save or a miss, the keeper is moved to where the shot was
     taken (on average 21.9 units out). One case of 109 units is not yet
     traced.
  3. After a foul, the ball moves to the free-kick spot but its carrier
     does not (on average 8.2 units apart).
  4. At half-time, directions swap but players are not reset; they walk
     back at 3.2 units per minute. In 26% of second-half team-minutes the
     keeper is in the wrong half, and in a 10-minute match the keepers
     never get back.
  5. Not measured: a penalty is given within 18 units of the goal line at
     any width, not only inside the penalty box.
- **Odd match lengths (2026-12-07):** with an odd length the second half is
  one minute longer (`half_minutes = minutes // 2`), but README.md says
  "split evenly". Minor.
- **Unused arguments (2026-12-07):** `competition` and `match_id` are passed
  to `MatchSimulator` but have no effect.
