---
name: results-compare
description: Compare results measured on a real ICE Lab machine with the simulation and with the manual (theory and typical results). Use when Amr or an engineer has lab readings (a table, a photo of a sheet, a CSV or a VDAS export) and wants them checked, compared with the simulation, or explained.
---

# Compare lab results with the simulation and the manual

Inputs: the machine id (`lab/machines.json`), the experiment, and the measured readings.

## 1. Get the measured data
- Accept a table in the chat, a CSV / Excel / VDAS export, or a photo of a results sheet. Copy it exactly into `lab/results/<date>/<id>-<experiment>.csv` with a header row and units. Never "fix" a measured value.
- Write down the conditions: water or room temperature, specimen dimensions and material, settings, who measured, and the instrument used. Ask Amr for any that the experiment needs and are missing.

## 2. Three columns for every point
For each reading, compute:
1. **Measured** (the lab).
2. **Simulation**: run the simulation at the same settings with `node lab/tools/simrun.js <lab_def_id> '<steps>'` (see the `sim-check` skill). If the machine has no lab manual mode, write "لا توجد محاكاة" and skip this column.
3. **Manual**: the manual's equation worked with the measured inputs, and the manual's typical result if it gives one (with page).

## 3. Compare
- Difference in % between each pair: measured vs manual, simulation vs manual, measured vs simulation.
- Fit the same lines or curves the manual asks for (for example a gradient that gives E, C_d or k) and compare the fitted constants.
- Use the manual's own expected accuracy when it gives one (for example "within 1%"). Otherwise flag differences above 5% and explain the likely cause: instrument resolution, settling time, temperature, friction, a wrong setting, or a simulation assumption (`assume` in the device file).
- Make one chart per comparison (measured, simulation and manual on the same axes) and save it next to the CSV as PNG.

## 4. Report
Write `lab/reports/<date>/<id>-results.md`:
- Summary in Arabic (3-5 lines): do the lab results agree with the manual and the simulation?
- The comparison table and charts.
- Conclusions split into three: **problem in the measurement** (repeat the test, with what to change), **problem in the simulation** (file:line and the suggested fix, to be done with `sim-check`), **problem in the manual** (page, to add to the device's `issues`).
Update the machine's row in `lab/status.md` (last compared date and result).
