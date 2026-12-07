# Questions and decisions

This file collects decisions that the specification does not settle yet.
Answer questions in any order, one at a time or several at once. Refer to
each item by its ID.

## How to respond

Replace `TBD` on a question's **Your response** line with your decision. You
can choose an option, give a different rule, ask a question back, or leave
`TBD` for now. Include units or conditions where they matter. The agent never
edits your response; it adds a dated **AI note** underneath to say how the
answer was recorded, and opens a follow-up question if something still needs
deciding. Answers you give in a session are copied here as
`**Your response (given in the session on YYYY-MM-DD):**`.

## Status

"Answered" means your decision is recorded. "Open" means the work cannot
settle it without you. "Closed" means it is no longer needed. The last column
says what is waiting on it.

| ID | Topic | Status | Waiting on it |
|---|---|---|---|
| Q1 | More than one machine? | Answered (Desktop) | — |
| Q2 | Confirm the draft SPEC.md and MODULES.md | Answered (B) | SPEC.md update, when you ask for it |
| Q3 | Docstrings on existing code | Answered (B) | Plan step 1.2 |
| Q4 | Future of the detailed engine | Answered (A) | Plan stage 3 |
| Q5 | First piece of work | Answered (review and plan) | Approval of the plan in AI_NOTES.md |
| Q6 | Form of the measurement command | Answered (A) | Plan step 1.1 |
| Q7 | Target goals per match | **Open** | Plan stage 2 (tuning after the fixes) |

Most useful to answer first: Q7.

Answered during setup (2026-12-07), recorded here for the audit trail:
the spec is SPEC.md (an agent draft), there is a module guide (MODULES.md),
this machine is called **Laptop**, the start phrase is **HELLO THERE** and
the end phrase is **EXECUTE ORDER 66**.

## Questions

### Q1 — More than one machine? (project setup)

You named this machine (`DESKTOP-PM18PGL`) **Laptop**. Do you also work on
TBG from another machine? If so, CLAUDE.md keeps the rule that machines sync
through the remote repository, you pull manually, and anything the next
session needs goes in AI_NOTES.md. If not, that bullet can be removed.

- **A.** Yes. Give the other machine's nickname, and it is added to the
  Machines table the first time it is used.
- **B.** No, Laptop only.

Suggested default: A. The bullet costs nothing if it turns out unused.

**Your response: Yes another machine is sometimes used, it should be referred to as 'Desktop'.**

> **AI note (2026-12-07):** Recorded as option A. The second machine is
> **Desktop**. Its hostname and versions are not known yet; they go in the
> Machines table in AI_NOTES.md the first time a session runs there. The
> rule in CLAUDE.md about syncing machines stays. Its wording still says "if
> the project is worked on from more than one machine (see Q1)"; it could
> now be stated unconditionally (offered to you, not edited).

### Q2 — Confirm the draft SPEC.md and MODULES.md (project setup)

SPEC.md and MODULES.md were written on 2026-12-07 from README.md and the
code. SPEC.md sections 3 to 5 describe what the program does now: match
length 2 to 120 minutes, 4-4-2 only, shot chance 64% within 29 pitch units,
the window layout and colours, and so on. Should these become decided
requirements (so changing them needs your approval), or are some of them
only the current state, open to change?

- **A.** Accept as decided. Corrections can follow as notes here.
- **B.** Accept sections 3 and 5 (running the program, display) as decided;
  treat section 4 (match rules and probabilities) as current behaviour that
  may be tuned freely.
- **C.** I will review and mark up what is wrong.

Suggested default: B. The probabilities look like first-pass tuning, not
decided rules; locking them would make every tuning step a spec change.

**Your response: B**

> **AI note (2026-12-07):** Recorded. SPEC.md sections 3 (running the
> program) and 5 (display and controls) are decided requirements: changing
> them needs your approval. Section 4 (match rules and probabilities)
> describes current behaviour that may be tuned, each change measured and
> reported as CLAUDE.md requires. MODULES.md is accepted as the module
> guide. SPEC.md still carries its "draft" banner; it should be changed to
> say this. Offered to you; not edited until you ask.

### Q3 — Docstrings on existing code (code standards)

CLAUDE.md requires docstrings on every module, class, function and method
that is added or changed. Coverage today is low on the app path:
`TBG_Simulator.py` 3 of 26, `TBG_Pygame.py` 0 of 18, `TBG_Team.py` 1 of 17.

- **A.** Only new or changed code; existing code gets docstrings when it is
  touched.
- **B.** A one-off pass adding docstrings to the app-path modules
  (`TBG.py`, `TBG_Pygame.py`, `TBG_Simulator.py`, `TBG_Team.py`), with no
  change in behaviour.
- **C.** Option B for every module.

Suggested default: A now, and B as a small task when convenient. Docstrings
alone do not change behaviour, so B is low-risk.

**Your response: B.**

> **AI note (2026-12-07):** Recorded. One pass adds docstrings to `TBG.py`,
> `TBG_Pygame.py`, `TBG_Simulator.py` and `TBG_Team.py`, with no change in
> behaviour: tests and the seeded measurement must stay identical. New and
> changed code always gets docstrings. The other modules get them when they
> are touched. This is step 1.2 of the plan in AI_NOTES.md.

### Q4 — Future of the detailed engine (direction)

The app runs only the compact simulator. The detailed engine
(`TBG_Classes.py`, `TBG_Actions.py`, `TBG_Functions.py`,
`TBG_Commentary.py`; about 4,500 lines) has richer models (zones, tackle
types, cards, walls, throw-ins, referees, attendance), but pyflakes finds
about 40 undefined names in it, so much of it cannot run. It is still
imported because team generation lives next to it.

- **A.** Grow the compact simulator, porting pieces of the detailed engine
  one at a time (for example cards, then throw-ins), each measured and
  tested.
- **B.** Repair the detailed engine and make it the engine the app runs.
- **C.** Keep the detailed engine as reference only: move team and player
  generation out so the app no longer imports it, and leave the rest
  untouched.
- **D.** Leave everything as it is for now.

Suggested default: A, possibly with C first. It keeps a working, tested
app at every step.

**Your response: A**

> **AI note (2026-12-07):** Recorded. The compact simulator stays the
> engine the app runs; pieces of the detailed engine are ported into it
> one at a time, each measured and tested. Option C (moving team
> generation out of the detailed engine) was not chosen and is not
> planned. The detailed engine's undefined names are left alone unless a
> port touches that code. Which pieces to port first will be proposed when
> stage 3 of the plan starts.

### Q5 — First piece of work (next task)

No task was set when the project was set up. Candidates:

- **A.** Turn the inline probabilities and distances in `TBG_Simulator.py`
  into named constants (no change in behaviour; the seeded measurement must
  stay identical). This is the groundwork the standards ask for before any
  tuning.
- **B.** Let the user choose each team's formation (the eight in
  `TBG_Constants.formations_dict`) from the command line.
- **C.** Start on Q4 (whichever option you choose).
- **D.** Something from your own list (add it to USER_NOTES.md or answer
  here).

Suggested default: A. It is small and safe, and it makes later work
measurable.

**Your response: Conduct your own review of the project and propose a plan.**

> **AI note (2026-12-07):** Review done. Seeded traces over 100 matches of
> 90 minutes found four logic problems in the compact simulator: shots
> from the corner flag count as point-blank; the keeper takes the ball
> where the shot was taken; after a free kick the ball is away from its
> carrier; and teams keep their first-half positions after half-time. The
> figures and the proposed plan (groundwork, then fixes, then porting from
> the detailed engine) are in AI_NOTES.md under "Planned work". The plan
> waits for your approval in the session.

### Q6 — Form of the measurement command (baselines)

The baseline measurement is a one-line `python -c` command, recorded in
AI_NOTES.md, that plays 100 seeded 90-minute matches and prints goals,
shots and shots on target (110 / 647 / 465 on 2026-12-07, about 4 s).
One-liners are awkward to quote in PowerShell and easy to change by
accident.

- **A.** Add a small script to the project, for example
  `measure_matches.py`, that prints these totals and more (passes, fouls,
  corners, possession, goals per match).
- **B.** Keep the one-liner in AI_NOTES.md.

Suggested default: A. A stable, versioned command makes baselines
comparable across sessions and machines.

**Your response: A**

> **AI note (2026-12-07):** Recorded. A script, `measure_matches.py`, will
> replace the one-liner (plan step 1.1). Its first run must reproduce the
> recorded figures (110 goals, 647 shots, 465 on target over seeds 0 to
> 99).

### Q7 — Target goals per match (plan stage 2)

The simulator now averages **1.10 goals per 90-minute match** (110 over
seeds 0 to 99), with 6.5 shots per match for both teams together. Real
top-flight football averages about 2.5 to 3 goals and about 25 shots per
match. Fixing the corner-flag shots (plan step 2.4) removes some easy
goals: 19 of the 110 came from a shot on the minute after a corner. So the
average is expected to fall below 1.0 unless it is tuned.

Should the simulator aim for a particular goals-per-match figure? If so,
is it a hard requirement (a test fails outside a range) or only a guide
for tuning?

- **A.** Guide: about 2.5 goals per 90 minutes, tuned after the fixes, no
  test.
- **B.** Hard requirement: a range, for example 2.0 to 3.2 goals per match
  over seeds 0 to 99, checked by a test.
- **C.** No target. Keep the current numbers apart from the fixes.

Suggested default: A. A realistic score line matters for watch mode, but
a hard range would make every rule change a balancing exercise.

**Your response: TBD**

## Later ideas (log)

None recorded yet.
