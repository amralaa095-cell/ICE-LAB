---
name: sim-check
description: Test an ICE Lab machine simulation against its manual like an R&D engineer - run it with the manual's configuration, compare with the manual's equations and typical results, and report or fix differences. Use when asked to test, verify, check, calibrate or update the simulation of a machine.
---

# Test a simulation against its manual

Inputs: the machine id (from `lab/machines.json`) and optionally which experiment.

## 1. Prepare
- Read the machine's entry in `lab/machines.json` and its quick start guide.
- Open the manual (`manuals/<id>.pdf`, text `manuals/text/<id>.txt`; manuals folder: `$LAB_MANUALS`, `lab/manuals/`, or `/mnt/project-files/manuals/`). Find, with page numbers: the equipment constants, the procedure, the results table, the equations, and any typical or example results.
- Open the simulation. If `sim.lab_def_id` is set, read the `LAB.def({id:...})` block in `sim.file` (constants, assume, issues, controls, readings, experiments, warnings). If only `sim.bench_id` is set, the device exists only as a free bench in `bench.html` (`DEV({id:...})`); report that it has no lab manual mode yet.

## 2. Static check (configuration against manual)
Make a table with one row per item: item, manual value (page), simulation value (file:line), match?
Check at least: every constant and dimension, every control range, each procedure step and its `check`, each results table column and unit, each calculated column against the manual's equation, each chart's axes, and each safety warning in the manual that applies to the simulated controls.

## 3. Dynamic check (run it like the real machine)
Run the simulation with the manual's own configuration using the headless runner:

```
node lab/tools/simrun.js <lab_def_id> '<steps JSON>'
```

(Steps: `set` controls by label, `press` buttons, `run` seconds, `read`, `record`, `exp`. See the header of `lab/tools/simrun.js`. It prints readings, warnings, engine messages and results rows.)
- Follow the manual's procedure step by step: same valve positions, loads, flows, temperatures, speeds, waiting times.
- Take the same number of readings the manual asks for.
- Compare with the manual's typical results or with the manual's equations worked by hand. State the difference in % for each point.
- Also try the mistakes the manual warns about (for example running the pump with the valve closed) and check that the simulation warns or refuses.

## 4. Report
Write `lab/reports/<date>/<id>-sim-check.md` (date in YYYY-MM-DD, the lab's local date):
- Summary in Arabic for Amr (3-5 lines): passed / differences found.
- The static check table.
- The dynamic run: the exact runner command, the readings, the comparison table.
- Each problem: what, manual page, simulation file:line, suggested fix.
Update this machine's row in `lab/status.md`.

## 5. Fix (only when the task asks for it)
- Edit only the device's own file. Values the manual does not give go in `assume`; mistakes in the manual go in `issues`.
- Run `python3 manual-sim/build.py` (it rebuilds `bench.html`), then repeat step 3 and show before/after.
- Do not change other devices or the engine without asking Amr.
