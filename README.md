# venv-experiment-lab

> An invention lab: brainstorm ideas, model them in 3D, test them with physics, and log what happens

**Status:** first case tested on the computer · **Version:** see [VERSION](VERSION) · **Started:** 2026-12-23

---

## Why this lab exists

I love turning math into "new products or enhancing our life via products that I invent".
This is one place to catch those ideas, model them, test them in a virtual environment,
and remember what happened. It works like curiosity-lab, but for physical inventions.

It is for many ideas. The splash-free urinal is only the first.

## Where things are

| Folder | What is in it |
| :-- | :-- |
| [`ideas/`](ideas/README.md) | The idea list, quick [sparks](ideas/sparks.md), and the archive |
| [`experiments/`](experiments/README.md) | Every test, grouped by idea: notes, scripts, models, results |
| [`docs/guide/`](docs/guide/lab-guide.md) | The [lab guide](docs/guide/lab-guide.md) and [how expert labs do it](docs/guide/expert-labs.md) |
| [`docs/research/`](docs/research/2026-12-23-starting-research.md) | Background reading |
| [`tools/`](tools/) | Shared scripts, starting with a check that everything works |
| `project/` | Backlog, session log, prompts, decisions, version history |

## How we experiment

Based on how [expert labs](docs/guide/expert-labs.md) work.

1. **Spark.** Write the idea in one line. No judging.
2. **Problem.** "[Who] needs [what] because [why]."
3. **Research.** Find the best existing answer.
4. **Hardest question first.** What could kill this idea? Test that before anything else.
5. **Predict.** Do the math and write down the expected result.
6. **Simple test.** Use the simplest version, such as a flat plate instead of a full urinal.
7. **Virtual test.** Model several shapes and compare them on the computer.
8. **Real test.** Build the best one and an ordinary one, then measure both.
9. **Decide.** Improve it, make it, or archive it, and write down why.

### Rules for a fair test

- Change one thing at a time.
- Always compare with an ordinary design.
- Test several conditions, and repeat real tests at least three times.
- Record failures and wrong predictions too.
- Say what the test does not prove.

## The tools

All free and open source.

| Tool | Job | License |
| :-- | :-- | :-- |
| build123d + OCP Viewer | Shapes from math, shown in the browser | Apache 2.0 |
| MuJoCo 3.10.0 | Physics for solid, moving things | Apache 2.0 |
| FreeCAD 26.3 (optional, not installed) | 3D design by clicking | LGPL |
| Blender 4.5 LTS | Pictures and animation | GPL |

Water simulation is not set up. The current tools for it do not run on this Intel Mac;
see the [lab guide](docs/guide/lab-guide.md).

### Start

```sh
uv sync                    # install the Python tools
uv run tools/check.py      # check them against known answers
```

The first run can take a minute or two.

### Worlds: one for each experiment, a fresh copy for each test

Like a new world in Minecraft. Each has its own rules, CAD shape and results, and cannot change another.

```sh
uv run tools/world.py new 002-my-idea/E1-tip-over        # a world (add --engine water for water)
uv run tools/world.py open 002/E1                        # go inside and look
uv run tools/world.py test 002/E1 T1-ice friction=0      # a test: only what differs
uv run tools/world.py test 002/E1 T2-size size=4:8:3     # a range, CAD dimensions included
uv run tools/world.py run 002/E1                         # results go into each test's folder
```

See the [lab guide](docs/guide/lab-guide.md#9-worlds). E1 to E5 of invention 001 came before this and are not worlds.

## Now

| Idea | Next step |
| :-- | :-- |
| [001 Splash-free urinal](ideas/001-splash-free-urinal.md) | [E2](experiments/001-splash-free-urinal/E2-splash-escape/README.md) found the oval and the spiral far better than an ordinary urinal. Next: explore it in the live lab, [E3](experiments/001-splash-free-urinal/E3-water-simulation/README.md) |
| Poseidon's kiss | Still a spark |

## Open questions

| # | Question | Status |
| :-- | :-- | :-- |
| Q1 | Name. Candidates: Locus (suggested), Foci, Eureka Tub, Protoverse, Whatif Lab, Splashless | open |
| Q2 | Where water simulation will run | open |
| Q3 | Do new invention ideas start here or in curiosity-lab's Spark List? | open |

## Risks

- A simulation can look convincing and still be wrong. Confirm with a real test.
- Making an idea public can affect a later patent. Decide about a patent first.

## How this project is run

The rules are in [CLAUDE.md](CLAUDE.md). Requests go to the backlog first, and the
version history is in the [PRD](project/prd/PRD.md).
