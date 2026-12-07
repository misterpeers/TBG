# AI notes: handover and plan

This file hands the project over to a new agent or session. Read it together
with {{SPEC_FILE}} (requirements and terminology) and
[AI_QUERIES.md](AI_QUERIES.md) (decisions asked and answered). Nothing is
committed by the agent; the user reviews and commits manually.

## Next task

The agent works from this section when the user opens a session with
"{{START PHRASE}}". The start and end of session procedures are in
`CLAUDE.md`. This section holds only the task and the baselines, and is
rewritten at the end of each session.

**Commands and baselines** (current on {{DATE}}):

| Command | Expected |
|---|---|
| `{{TEST COMMAND}}` | {{N}} tests passing |
| `{{MEASUREMENT COMMAND}}` | {{key figures}} |

Deterministic figures (test counts, seeded results) should match on any
machine. Run times and other timings depend on the machine and were
measured on `{{MACHINE NAME}}` (see "Machines" under "Working agreements");
compare timings only with figures recorded for the same machine.

**Task:** {{The next piece of work, its stopping points (for example "give a
short plan and wait for approval"), and any choices to offer the user.}}

## Working agreements

- Do not commit or push. Summarise changes and let the user commit.
- Edit only this file and `AI_QUERIES.md` unless the user asks for other
  documentation to be updated; report what is out of date instead.
- Machines: find the current machine with `hostname`. Record each machine
  here when it is first used:

  | Machine | {{Runtime}} | {{Main library}} | Checked | Notes |
  |---|---|---|---|---|
  | `{{MACHINE NAME}}` | {{version}} | {{version}} | {{DATE}} | {{for example "All baselines so far"}} |

- {{Project-specific agreements as they are made.}}

## Where things stand

{{What is built, what is in progress, and anything learned that the next
session should know.}}

Baseline history:

| Change | {{Metric 1}} | {{Metric 2}} | Notes |
|---|---|---|---|
| {{Starting point}} | | | |

## User decisions already made

{{One line per decision, citing its Q number in AI_QUERIES.md.}}

## Planned work, in order

### 1. {{First stage}}

{{Goal, sub-steps, status of each, and a results table per sub-step.}}

## Open questions for the user

`AI_QUERIES.md` is the single list of questions and the place where the user
records answers. Do not keep a second list here; this table mirrors its open
items only.

| ID | Topic | Needed for |
|---|---|---|
| | | |

Next free question number: Q1.

## Known issues and notes

- {{Bugs, limitations, out-of-date documentation, environment notes.}}
