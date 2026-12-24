# Lab guide

See also [how expert labs do it](expert-labs.md).

How to set up and run the invention lab. Researched and tested 2026-12-23.

## 1. The lab at a glance

| Bench | What happens there | Tool | Where it lives |
| :-- | :-- | :-- | :-- |
| Notebook | Capture ideas, predictions, results | Markdown + git | `ideas/`, `project/` |
| Math | Work out what should happen | Python | the experiment's folder |
| Design | Make the shape | build123d, FreeCAD | the experiment's folder |
| Physics | Test solid, moving things | MuJoCo | the experiment's folder |
| Fluid | Test water | Linux machine, later | the experiment's folder |
| Real world | Print it, wet it, measure it | 3D print, water, kitchen scale | photos and numbers in the experiment |

## 2. What works on this Mac

This Mac has an **Intel** chip (i9, 32 GB). Several tools from the starting research
now support only Apple Silicon Macs.

| Tool | On this Mac | How we know |
| :-- | :-- | :-- |
| build123d 0.15 | ✅ Works | Built an elliptical wall; its volume matched the exact answer |
| MuJoCo 3.10.0 | ✅ Works, but pin this version | A falling ball matched theory within 0.2%. The newer 4.2 did not install |
| FreeCAD 26.3 | 🟡 Intel download exists | Official Intel download checked; not installed, never run here |
| Blender 4.5 LTS | 🟡 Last version with an Intel build, supported until July 2027 | Version 4.5.18 installed; made a test shape |
| Genesis World | ❌ Not the current version | Its engine ships Mac packages for Apple Silicon only |
| SPlisHSPlasH | ❌ No ready-made package | Mac packages are Apple Silicon only; building from source is untested |

**Start with:** Python 3.12, build123d and MuJoCo. Add FreeCAD if you prefer clicking to
code, and Blender 4.5 when you want nice pictures.

**For water:** use a Linux computer, for example one rented by the hour. Both fluid tools
publish Linux versions. Leave this until an experiment truly needs it.

## 3. The process

Invention follows the engineering design process: define the problem, research, set
requirements, brainstorm, prototype, test, repeat [1]. In this lab:

| Step | Do this | Done when |
| :-- | :-- | :-- |
| 1. Spark | One line in `ideas/sparks.md` | It is written down |
| 2. Problem | "[Who] needs [what] because [why]" [1] | One sentence fits |
| 3. Research | Find what exists and what is known | You can name the best existing answer |
| 4. Requirements | Choose the number that means success | There is a pass or fail line |
| 5. Math | Solve the simplest version by hand | You have a prediction |
| 6. Model | Build several shapes, not one | Each can be changed by a few dimensions |
| 7. Experiment | Write the prediction, then run | The result is recorded, even a failure |
| 8. Real test | Print and measure | Simulation and reality are compared |
| 9. Decide | Improve, make, park or kill | The reason is written down |

Going back a step is normal. Stop at the cheapest step that can kill the idea: math
costs minutes, simulation costs hours, printing costs days.

## 4. Running one experiment

1. Copy `experiments/_template.md`.
2. Ask one question that has a measurable answer.
3. Write your prediction **before** running.
4. Change one thing at a time. Keep everything else fixed and written down.
5. Include a baseline, such as the plain flat wall.
6. Save the script, tool versions and settings, so it can be run again.
7. Write what it does **not** prove.

## 5. When to trust a simulation

NASA separates two questions [2]:

- **Verification: is the math solved correctly?** Compare with a case that has an exact answer.
- **Validation: does it match reality?** Compare with a real experiment.

Checks to do every time:

1. Run a case you can solve by hand first.
2. Double the detail (finer mesh, more particles, smaller time step). If the answer moves a lot, do not trust it yet.
3. Compare at least one shape with a real test.
4. Trust "A is better than B" before you trust exact numbers.

## 6. Keeping the notebook

- Date every entry and keep them in order [3].
- Record equipment, conditions, settings and calculations [3].
- End with a conclusion [3].
- Never delete a failure. Add a dated correction instead.
- Commit to git after each experiment, so there is a dated history.

## 7. Before sharing an idea

General information, not legal advice.

- In the US, an inventor has one year after first making an invention public to file a patent.
  Using that year can cost patent rights in other countries [4].
- So decide about a patent **before** posting, publishing or making the repo public.

## 8. First session

1. Run `uv sync`, then `uv run tools/check.py`. Every line should say PASS.
2. Write your prediction in `experiments/001-splash-free-urinal/E1-impact-angle/README.md`.
3. Run E1. It needs only math and shapes, so this Mac can do all of it.
4. Write what you learned, then pick the next step.

## 9. Worlds

A world is one experiment's own place. `uv run tools/world.py --help` lists the commands.

| File | What it holds |
| :-- | :-- |
| `world.toml` | The engine (`solid` or `water`), the settings, and the CAD dimensions as `[start, lowest, highest]` |
| `model.py` | The shape, drawn with CAD (build123d, in millimetres) |
| `tests/T1-name/test.toml` | The question, the prediction, and only what differs from the world |
| `tests/T1-name/results.csv` | One row per run: every setting, every result, and a code that changes when the world or engine changes |

- Every test runs in its own process from a fresh copy, so an earlier test cannot affect it.
- In a water world the CAD dimensions are sliders on the page. In a solid world, type them: `open 002/E1 size=8`.
- A CAD file from another program: `import_step("file.step")` inside `model.py` (from build123d).
- Solid contact fills in hollows, so build a bowl or a hook from several simple solids. The lab warns you.
- Friction between two things is the higher of the two values.
- `uv run tools/check_worlds.py` compares solid worlds with hand calculations and checks that worlds stay separate.
  Add `water` to check a CAD shape in water.

## Sources

1. Science Buddies, [Engineering Design Process](https://www.sciencebuddies.org/science-fair-projects/engineering-design-process/engineering-design-process-steps) and [its eight steps](https://www.sciencebuddies.org/blog/teach-engineering-design-process)
2. NASA Glenn, [CFD Verification and Validation](https://www.grc.nasa.gov/www/wind/valid/tutorial/overview.html)
3. Wiggin and Dana, [Laboratory Record Keeping](https://www.wiggin.com/publication/laboratory-record-keeping/). Its record-keeping advice still helps, but its "first to invent" patent law is out of date.
4. USPTO, [International IP protection](https://www.uspto.gov/patents/basics/international-protection/filing-patents-abroad)
5. Tools: [build123d](https://github.com/build123d/build123d), [Blender on macOS](https://docs.blender.org/manual/en/latest/getting_started/installing/macos.html), [FreeCAD releases](https://github.com/FreeCAD/FreeCAD/releases), [Genesis World](https://github.com/Genesis-Embodied-AI/genesis-world), [SPlisHSPlasH](https://github.com/InteractiveComputerGraphics/SPlisHSPlasH)

The step table, the experiment checklist and trust checks 2 to 4 are this lab's own working rules, not quotes from these sources.
