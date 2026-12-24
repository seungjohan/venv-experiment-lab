# venv-experiment-lab — working notes for agents

An invention lab: brainstorm ideas, model them in 3D, test them with physics, and log what happens. See [README.md](README.md). Build method: the five-log method from
`~/Cursor/constellate/CLAUDE.md`, set up by the `new-project` skill.

Platform: undecided. Idea source: none (no vault note; started from a Claude desktop chat, see `docs/research/`).

---

## The rule that gets forgotten

**Every time the owner asks for an improvement to a feature, the product or the
design, add it to [`project/backlog.md`](project/backlog.md) — immediately, before doing the work.**

Not when it is finished. Not if it seems small. Not only if it is deferred. The row
goes in when the request is made.

A request answered in conversation and then forgotten looks identical to a request
that was never made. The backlog is the only place that difference is visible.

1. Owner asks for something → add the row (`⬜ Open`) with their words.
2. Do the work.
3. Update the row (`✅`) with what actually shipped, or `🟡` naming the gap.
4. Never delete a row. A dropped request moves to **Struck** with the reason.

Questions get rows too, under *Answered, no code owed*.

## Inventions

This is a lab for many inventions, never a single-idea project. Keep shared tools
separate from any one invention.

- New idea → one row in [`ideas/sparks.md`](ideas/sparks.md), in the owner's words. Do not judge it.
- The owner wants to dig in → copy `ideas/_template.md` to `ideas/NNN-name.md` and add a row to [`ideas/README.md`](ideas/README.md).
- Parked, killed or finished idea → move its file to `ideas/archive/`, fix its links, and keep the reason in the list.
- Every test gets `experiments/NNN-name/E#-name/README.md` and a row in [`experiments/README.md`](experiments/README.md). Write the prediction **before** running it, and record failures too.
- New experiments are worlds: make them with `tools/world.py` (see the lab guide, section 9), one per experiment, and one test per question.
- "What I learned" and the reason for parking or killing an idea are the owner's to write.
- Follow [`docs/guide/lab-guide.md`](docs/guide/lab-guide.md). This Mac is Intel: check a tool supports it before suggesting it.
- Experiments are virtual only: no 3D printing or physical tests. The owner cares most about the physics engine and realistic 3D design. Modeling serves experimenting: a new model should be ready to test, not just to look at.
- Make every condition a free slider or typed number, never a few presets.
- Say plainly what a simulation does not prove.
- Ideas may be patentable: do not publish or push them anywhere public without asking.

## The five logs

| File | Answers | Written by |
| :--- | :--- | :--- |
| [`project/log.md`](project/log.md) + `project/log/` | What an agent did in a session | agent |
| [`project/prompt.md`](project/prompt.md) | What the owner asked, **verbatim** — never paraphrased | agent (transcribed) |
| [`project/thoughts.md`](project/thoughts.md) + `project/thoughts/` | Why the owner decided it | **owner** (agent may scaffold, never write the reasoning) |
| [`project/prd/PRD.md`](project/prd/PRD.md) | What the spec says now (§ Changelog is the serialisation point) | agent |
| [`project/backlog.md`](project/backlog.md) | What is still owed | agent |

`project/log/`, `project/prompt.md`, `project/thoughts/` and `project/backlog.md` hold the owner's words and any
personal data; keep them out of git if the repo ever goes public (see `.gitignore`).

## Session protocol

1. Add the request to `project/backlog.md` when it is asked.
2. Do the work.
3. Write `project/log/YYYY-MM-DD-vX-Y.md` (suffix `-2`, `-3` for more sessions per version).
4. Record the verbatim prompt in `project/prompt.md`.
5. Add the PRD changelog row and bump the version there and in `VERSION`. If another agent may be active,
   write `vNEXT` and fix it when the row lands.
6. If a judgment call could have gone the other way, scaffold a `project/thoughts/` entry;
   leave the reasoning `[ ]` for the owner.
7. Add one row to `project/log.md`, last, immediately before committing.

## Privacy rule

Personal data (contacts, transcripts, reflections, salary, anything the owner would
not publish) is the most sensitive material here. Never send it to a third-party
service without the owner's action, never commit real personal data, and never send
a message on the owner's behalf without approval.

## Where the idea lives

There is no Obsidian vault note yet. Until one exists, `project/prompt.md` holds the
idea in the owner's words and `docs/research/` holds the background.
