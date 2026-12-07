# Claude Code project instructions: The Beautiful Game (TBG)

Project-wide instructions for Claude Code.

## Mandatory project context

These files are imported so they load at the start of every session:

@SPEC.md
@AI_NOTES.md
@AI_QUERIES.md

- Before answering a project-specific question or planning, reviewing or
  changing project files, make sure you have read the specification
  ([SPEC.md](SPEC.md)), [AI_NOTES.md](AI_NOTES.md) and
  [AI_QUERIES.md](AI_QUERIES.md). If an import failed, read the file directly.
  If it still cannot be read, say so and do not claim to have read it.
- Do not rely on remembered or summarised content when the file is available.
- In your first response of a session, confirm which files you read.
- SPEC.md is the canonical, self-contained reference for decided
  requirements and terminology. Follow its glossary; do not use defined
  terms interchangeably.

## The working files

| File | Purpose | Who edits it |
|---|---|---|
| [SPEC.md](SPEC.md) | Decided requirements, terminology and an "Implementation status" section (what is built, what is not yet). No open questions. | The agent, only when the user asks. |
| [MODULES.md](MODULES.md) | Module guide: what each file does, how they depend on each other, the tests. | The agent, only when the user asks. |
| `AI_NOTES.md` | The plan and handover: next task, commands and baselines, decisions, planned work, results, known issues, a short log per session. The agent follows it and keeps it current. | The agent, throughout every session. |
| `AI_QUERIES.md` | The decision audit trail: every question put to the user, the user's answers, and the agent's notes on them. | The agent writes questions and notes; the user writes answers. |
| `USER_NOTES.md` | The user's own findings between sessions (for example from trying the program), and requests. | The user. The agent writes in it only when asked. |

Other files the user keeps for reference (`README.md`, the `git_*.bat`
helper scripts) need no action unless the user asks.

## Commands

- Tests: `python -m unittest test_simulator UnitTest -v`
- Seeded match measurement (100 matches of 90 minutes, seeds 0 to 99): the
  one-line command recorded in the "Next task" section of
  [AI_NOTES.md](AI_NOTES.md).
- Run the app: `python TBG.py` (options: `--minutes`, `--home`, `--away`,
  `--seed`).
- Current baselines are recorded in the "Next task" section of
  [AI_NOTES.md](AI_NOTES.md).

## Documentation and code changes

- Do not create or modify documentation unless the user explicitly asks.
  This includes SPEC.md, MODULES.md, README.md and other documentation or
  specification files.
- The only exceptions are [AI_NOTES.md](AI_NOTES.md) and
  [AI_QUERIES.md](AI_QUERIES.md), which you maintain as described below.
- When other documentation falls out of date, tell the user exactly what is
  out of date (file, section, what changed) instead of editing it, and
  record it in AI_NOTES.md until it is resolved.
- When the user asks for the docs to be updated, update the specification
  and the module guide together, then record in AI_NOTES.md which sections
  changed and whether both are now up to date.
- In the specification, keep decided rules separate from implementation
  status: a rule that is decided but not built is listed under "Not yet
  implemented", not described as if it works.
- This restriction does not prevent code changes: when implementing an
  approved task, create or modify the source, test and configuration files it
  needs. Do not update documentation as a side effect.
- When the user asks a question about the docs (for example "do any docs need
  updating?"), answer and offer; do not edit until they say so.

## Open queries (AI_QUERIES.md)

- Record every open question or decision that needs the user's input in
  [AI_QUERIES.md](AI_QUERIES.md), not in the specification, in code comments,
  or only in chat.
- Format for each question:
  - the next free `Q` number, a short heading, and the plan step it belongs
    to;
  - a plain-language question, with units where relevant, the current state
    of the code if it matters, and any measured figures behind it;
  - the options, when there are several, and a **suggested default** with a
    one-line reason;
  - a `**Your response: TBD**` line for the user to fill in;
  - a row in the status table at the top of the file.
- **Never edit or overwrite a response the user has written.** Respond with
  a dated `> **AI note (YYYY-MM-DD):**` block underneath it that states how
  the answer was recorded and what it means in practice. Add a further
  dated note when the decision is built, measured or kept.
- When the user answers in the session rather than in the file, record it in
  the file as `**Your response (given in the session on YYYY-MM-DD):** ...`.
- When the user replies with a question instead of an answer, answer it in an
  `> **AI note (YYYY-MM-DD, answering your question):**` block, keep the
  question open, and add a fresh `**Your response:**` line.
- When an answer is ambiguous, contains a new idea, or raises an edge case,
  do not guess: record what is settled, and open a short follow-up question
  (a new Q number that names the one it follows up).
- When the user gives a target figure, record whether it is a hard
  requirement or only a guide. Do not add rules or restrictions to meet a
  guide.
- Treat an answer as decided once written, even if AI_NOTES.md has not caught
  up. Record it in AI_NOTES.md and tell the user if the specification should
  change, so they can ask you to update it.
- A question the user no longer needs can be closed: mark it "Closed" in the
  status table with an AI note saying what was settled.
- Ideas for a later stage that the user wants kept (for example a list of
  possible features) go in their own section at the end of AI_QUERIES.md,
  with their own numbering (for example T1, T2) and a
  `**Keep / change / remove: TBD**` line each, and one row in the status
  table. Add to an entry when later work touches it.
- Still ask the user in the session when a decision blocks the current task,
  and add it to AI_QUERIES.md so it is not lost.

## Plan and handover (AI_NOTES.md)

- Maintain [AI_NOTES.md](AI_NOTES.md) during every session, not only at the
  end. Update it when a plan step is started, finished or changed, when the
  user makes a decision, when you learn something that affects the plan, and
  when baseline figures change.
- Keep its open-questions table consistent with AI_QUERIES.md; never keep a
  second, different list. Record the next free question number.
- Record measured results per sub-step in a table (for example pass rate,
  goals per match, error counts), so progress and regressions are visible
  over time.
- Keep a short entry per session: date and machine, whether the baselines
  matched at the start, what was decided and built, and the files changed
  (so the user knows what to review and commit).
- Track what the user has checked themselves: note "checked headlessly, not
  yet seen by the user" until the user confirms a visible change in the real
  program (the Pygame window).
- Use absolute dates (YYYY-MM-DD), never "today" or "last session".

## How work is done

1. **Plan before changing code.** For each piece of work, give a short plan
   in numbered sub-steps (what changes, which files, which tests, the
   expected effect, risks) and wait for the user's approval.
2. **Small steps.** Implement one sub-step at a time. After each one, run the
   tests and the measurement commands and report the results against the
   recorded baseline in a small table.
3. **Investigate before fixing.** When something fails, trace a concrete
   failing case first, state the cause, then propose the fix. Write tracing
   and measuring scripts in the session scratchpad, not the project, and
   record their findings in AI_NOTES.md (the scratchpad may be cleared).
4. **Measure before keeping.** Put a change in behaviour behind one named
   setting, measure it against the baseline, report the figures, and keep it
   only when the user agrees. The setting can then switch it off later.
5. **Named settings, not magic numbers.** Keep tunable values as named
   constants with a docstring or comment saying what they control, so they
   can be tuned or driven by later features without hunting through code.
6. **Reproducible results.** Use seeded random generators so the same seed
   gives the same result on any machine. Judge a change on totals over many
   seeds or cases, not on single cases; say when a sample is small.
7. **Report faithfully.** Say what passed, what failed and what was skipped.
   Flag any cost of a change (for example slower runs), not only its gains.
8. **Raise conflicts early.** If a planned change conflicts with a decided
   requirement, stop and open a question instead of working around it.
9. **Stay in scope.** Do not add features, refactors or documentation the
   task did not ask for; suggest them instead. Exploratory ideas (for example
   alternative designs) go in separate demonstration files and never change
   code that implements a decided standard.

## Starting a session

Every session, before any project-specific work:

- Read SPEC.md, AI_NOTES.md and AI_QUERIES.md.
- Treat an answer the user has recorded in AI_QUERIES.md as decided, even if
  AI_NOTES.md has not caught up yet.
- In your first response, confirm which files you read and mention any
  questions the user has answered since AI_NOTES.md was last updated.
- Check which machine is in use (`hostname`, or `$env:COMPUTERNAME` on
  Windows) and the versions of Python, pygame and numpy
  (`python --version`, `python -c "import pygame, numpy; print(pygame.version.ver, numpy.__version__)"`).
  If the machine is not in the "Machines" table in AI_NOTES.md, add it; if
  its versions differ from the table, say so. Refer to machines by the
  nicknames in that table.
- Compare timings only with figures recorded for the same machine. Test
  counts and other deterministic results should match on every machine.

When the user's message is "HELLO THERE" (any capitalisation), also, in
order:

1. Run the commands in the "Next task" section of AI_NOTES.md and say whether
   the results match the recorded baselines.
2. Read `USER_NOTES.md` and act on new findings first.
3. Summarise where the project stands in a few lines.
4. Plan the task described in "Next task". Respect its stopping points; wait
   for the user's approval before implementing when it says to.
5. If the user adds text after the phrase, follow that text in preference to
   the task, and say so.
6. If "Next task" is missing or unclear, say so and ask what to do next
   instead of guessing.

## Ending a session

When the user says "EXECUTE ORDER 66" (any capitalisation) or a clear
equivalent, do a final review of AI_NOTES.md before replying:

- If code changed during the session, run the tests and measurement commands
  and update the recorded baselines.
- Rewrite "Next task" so the next session can start from it with no other
  context: the task, the commands, and the current baselines.
- Bring the plan, the user's decisions, the known issues and the
  open-questions table up to date, and make them agree with AI_QUERIES.md.
- List the files changed this session in the session entry.
- List any other documentation that is now out of date, without editing it
  unless the user asks.

Then give a short summary of what changed this session and what the next
session will do. Do not commit or push.

## Git practices

- Do not commit or push on the user's behalf. The user reviews and commits
  manually (the `git_*.bat` scripts are the user's own helpers; do not run
  them). After changes, summarise what was modified and let the user decide.
- If the project is worked on from more than one machine (see Q1 in
  AI_QUERIES.md): the machines sync through the remote repository, and the
  user pulls manually before each session, so do not pull or check for it.
  Agent memory outside the repository is not shared between machines;
  anything the next session needs goes in AI_NOTES.md or AI_QUERIES.md.
- Keep generated files (caches such as `__pycache__/`, exported team CSVs)
  out of git with the `.gitignore`. Tracked generated files change on every
  run and block pulls on the other machine. If you find any tracked, tell
  the user.
- Do not use `git stash` to compare with the committed code: files rewritten
  by running the code can block `git stash pop`. Copy the committed version
  with `git show HEAD:<file>` into the scratchpad and compare there.

## Tools and environment

- Run long commands (test suites, benchmarks, harnesses) with
  `run_in_background` and wait for the notification. Do not start them as a
  detached shell job (`&`), which gives no notification.
- Line endings: check a file's endings before editing it and keep them. A
  replacement written with the wrong endings can fail silently. Prefer the
  Edit tool for source changes. All project files are CRLF at present.
- On Windows PowerShell 5.1: `Set-Content -Encoding utf8` writes a
  byte-order mark, and in double-quoted strings `$name` followed by letters is
  read as a variable. Prefer the Edit tool, or write scripts to the
  scratchpad.
- pytest is not installed; tests use the standard library `unittest`.
- If a linter is not installed, install it temporarily into the scratchpad
  (`python -m pip install --target <scratchpad> pyflakes`, run with
  `PYTHONPATH` set to it) rather than into the project or system.
- Record tooling quirks found on each machine under "Working agreements" in
  AI_NOTES.md, so the next session does not rediscover them.

## Code standards

- Python 3.9 or newer (README.md); dependencies are pinned loosely in
  `requirements.txt` (`pygame>=2.6,<3`, `numpy>=1.26`).
- Modules use the `TBG_` prefix (`TBG_Simulator.py`, `TBG_Pygame.py`);
  `TBG.py` is the application entry point. Tests use `unittest`;
  new test files are named `test_<module>.py`.
- Docstrings: required on every module, class, function and method that is
  added or changed, listing arguments, return values and side effects.
  Whether to add them to existing code that lacks them is open (Q3).
- Keep the simulation headless: `TBG_Simulator.py` and the modules it uses
  must not import pygame. Positions are in pitch units (a 110 x 72 pitch)
  and are converted to screen pixels only in `TBG_Pygame.py`.
- Randomness goes through a seeded generator (`MatchSimulator.rng`). Code
  that still uses the module-level `random` must be seeded from the match
  seed and must restore the caller's random state, as team generation does.
- Tunable figures (probabilities, distances, speeds) are named constants
  with a comment, kept in `TBG_Constants.py` or at the top of the module
  that uses them.
- Design standards written in SPEC.md (colours, layout, fonts) are
  requirements, not suggestions.
