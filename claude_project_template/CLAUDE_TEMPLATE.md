# Claude Code project instructions: {{PROJECT NAME}}

Project-wide instructions for Claude Code. Copy this file into the project
root **renamed to `CLAUDE.md`**, together with `AI_NOTES.md` and
`AI_QUERIES.md`, and copy `GITIGNORE_TEMPLATE` into the project root
renamed to `.gitignore`. Then replace every `{{...}}` placeholder and delete
this paragraph. Delete any section that does not apply.

## Mandatory project context

These files are imported so they load at the start of every session:

@{{SPEC_FILE, for example SPEC.md or RULES.md}}
@AI_NOTES.md
@AI_QUERIES.md

- Before answering a project-specific question or planning, reviewing or
  changing project files, make sure you have read the specification
  ({{SPEC_FILE}}), [AI_NOTES.md](AI_NOTES.md) and
  [AI_QUERIES.md](AI_QUERIES.md). If an import failed, read the file directly.
  If it still cannot be read, say so and do not claim to have read it.
- Do not rely on remembered or summarised content when the file is available.
- In your first response of a session, confirm which files you read.
- {{SPEC_FILE}} is the canonical reference for decided requirements and
  terminology. Follow its glossary; do not use defined terms
  interchangeably.

## The three working files

| File | Purpose | Who edits it |
|---|---|---|
| {{SPEC_FILE}} | Decided requirements, terminology and implementation status. No open questions. | The agent, only when the user asks. |
| `AI_NOTES.md` | The plan and handover: next task, commands and baselines, decisions, planned work, results, known issues. The agent follows it and keeps it current. | The agent, throughout every session. |
| `AI_QUERIES.md` | The decision audit trail: every question put to the user, the user's answers, and the agent's notes on them. | The agent writes questions and notes; the user writes answers. |

## Commands

- Tests: `{{TEST COMMAND}}`
- {{Other measurement commands, for example a benchmark or harness}}: `{{COMMAND}}`
- Current baselines are recorded in the "Next task" section of
  [AI_NOTES.md](AI_NOTES.md).

## Documentation and code changes

- Do not create or modify documentation unless the user explicitly asks.
  This includes {{SPEC_FILE}}, README files and other documentation or
  specification files.
- The only exceptions are [AI_NOTES.md](AI_NOTES.md) and
  [AI_QUERIES.md](AI_QUERIES.md), which you maintain as described below.
- When other documentation falls out of date, tell the user exactly what is
  out of date (file, section, what changed) instead of editing it, and record
  it in the "Known issues" section of AI_NOTES.md until it is resolved.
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
  - the next free `Q` number and a short heading;
  - a plain-language question, with units where relevant and the current
    state of the code if it matters;
  - the options, when there are several, and a **suggested default** with a
    one-line reason;
  - a `**Your response: TBD**` line for the user to fill in;
  - a row in the status table at the top of the file.
- **Never edit or overwrite a response the user has written.** Respond with
  an `> **AI note:**` block underneath it that states how the answer was
  recorded and what it means in practice.
- When an answer is ambiguous, contains a new idea, or raises an edge case,
  do not guess: record what is settled, and open a short follow-up question
  (a new Q number that names the one it follows up).
- Treat an answer as decided once written, even if AI_NOTES.md has not caught
  up. Record it in AI_NOTES.md and tell the user if the specification should
  change, so they can ask you to update it.
- Ideas for a later stage that the user wants kept (for example a list of
  possible features) go in their own section at the end of AI_QUERIES.md,
  with their own numbering (for example T1, T2) and a
  `**Keep / change / remove: TBD**` line each, and one row in the status
  table.
- Still ask the user in the session when a decision blocks the current task,
  and add it to AI_QUERIES.md so it is not lost.

## Plan and handover (AI_NOTES.md)

- Maintain [AI_NOTES.md](AI_NOTES.md) during every session, not only at the
  end. Update it when a plan step is started, finished or changed, when the
  user makes a decision, when you learn something that affects the plan, and
  when baseline figures change.
- Keep its open-questions table consistent with AI_QUERIES.md; never keep a
  second, different list.
- Record measured results per sub-step in a table (for example pass rate,
  speed, error counts), so progress and regressions are visible over time.

## How work is done

1. **Plan before changing code.** For each piece of work, give a short plan
   in numbered sub-steps (what changes, which files, which tests, the
   expected effect, risks) and wait for the user's approval.
2. **Small steps.** Implement one sub-step at a time. After each one, run the
   tests and the measurement commands and report the results against the
   recorded baseline in a small table.
3. **Investigate before fixing.** When something fails, trace a concrete
   failing case first, state the cause, then propose the fix.
4. **Report faithfully.** Say what passed, what failed and what was skipped.
   Flag any cost of a change (for example slower runs), not only its gains.
5. **Raise conflicts early.** If a planned change conflicts with a decided
   requirement, stop and open a question instead of working around it.
6. **Stay in scope.** Do not add features, refactors or documentation the
   task did not ask for; suggest them instead.

## Starting a session

Every session, before any project-specific work:

- Read {{SPEC_FILE}}, AI_NOTES.md and AI_QUERIES.md.
- In your first response, confirm which files you read and mention any
  questions the user has answered since AI_NOTES.md was last updated.
- Check which machine is in use (`hostname`) and the versions of
  {{TOOLS TO CHECK, for example the language runtime and main libraries}}.
  If the machine is not in the "Machines" table in AI_NOTES.md, add it; if
  its versions differ from the table, say so.
- Compare timings only with figures recorded for the same machine. Test
  counts and other deterministic results should match on every machine.

When the user's message is "{{START PHRASE, for example HELLO THERE}}" (any
capitalisation), also, in order:

1. Run the commands in the "Next task" section of AI_NOTES.md and say whether
   the results match the recorded baselines.
2. Summarise where the project stands in a few lines.
3. Plan the task described in "Next task". Respect its stopping points; wait
   for the user's approval before implementing when it says to.
4. If the user adds text after the phrase, follow that text in preference to
   the task, and say so.
5. If "Next task" is missing or unclear, say so and ask what to do next
   instead of guessing.

## Ending a session

When the user says "{{END PHRASE, for example SESSION END}}" or a clear
equivalent, do a final review of AI_NOTES.md before replying:

- If code changed during the session, run the tests and measurement commands
  and update the recorded baselines.
- Rewrite "Next task" so the next session can start from it with no other
  context: the task, the commands, and the current baselines.
- Bring the plan, the user's decisions, the known issues and the
  open-questions table up to date, and make them agree with AI_QUERIES.md.
- List any other documentation that is now out of date, without editing it
  unless the user asks.

Then give a short summary of what changed this session and what the next
session will do. Do not commit or push.

## Git practices

- Do not commit or push on the user's behalf. The user reviews and commits
  manually. After changes, summarise what was modified and let the user
  decide.
- {{If the project is worked on from more than one machine:}} the machines
  sync through the remote repository, and the user pulls manually before
  each session, so do not pull or check for it. Agent memory outside the
  repository is not shared between machines; anything the next session
  needs goes in AI_NOTES.md or AI_QUERIES.md.
- Keep generated files (build output, caches such as `__pycache__/`) out of
  git with a `.gitignore`. Tracked generated files change on every run and
  block pulls on the other machine. If you find any tracked, tell the user.

## Code standards

{{Replace with the project's own standards. Examples:}}

- {{Language, version and main libraries.}}
- {{Naming and module layout conventions.}}
- {{Docstring or comment requirements.}}
- {{Architecture rules, for example keep core logic independent of the UI.}}
