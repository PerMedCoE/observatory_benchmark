# Phase 1 report: the tidy results table

Commit `12259596b` (branch `portal-openebench`). This commit was made by you during the session and only deletes `ResultAnalysis/__pycache__/figure_style.cpython-310.pyc`, so every data file is identical to `b372d0190`. Its message, "Figure 2: relative error panels", does not describe that change.

## Files

| File | Content |
|---|---|
| `portal/build/collect.py` | imports `meta_test/table1_summary.py`, calls its analysis functions, writes the table, the series and `provenance.json` |
| `portal/build/metrics.yaml` | 32 metric definitions (words, formula, unit, reference, deviation, differences from the notebooks) |
| `portal/build/settings.yaml` | declared settings per test and tool (time step, grid spacing, contact law, adhesion, centre or diameter definition, version), each with file:line |
| `portal/build/known_issues.yaml` | 16 issues (KI-01 to KI-16) with state, what they affect and evidence |
| `portal/build/check.py` | self-test (below) |
| `portal/data/results_long.csv`, `.json` | 454 rows, 29 columns |
| `portal/data/series/` | 81 CSV series (5.7 MB) with units in the column names, plus `index.json` |
| `portal/data/table1/` | the summary script outputs of this run |
| `portal/reports/01-check.md` | output of `check.py` |

Rebuild: `python portal/build/collect.py && python portal/build/check.py --report portal/reports/01-check.md` (about 25 s plus 25 s).

## Design choices

* **Values:** only the summary script produces values. `collect.py` copies them at full precision. Where the script gives a reference but no deviation, `collect.py` computes `value - reference_value`, and the `deviation_definition` column says so. That is the only arithmetic it adds.
* **Columns beyond those you asked for:**
  * `selection`: "finest" for the run of each tool that the script fixes; "figure 4B" for the cell-cycle series in the figure.
  * `reference_note`, `deviation_unit`, `output_interval`.
  * `model_settings`: contact law, adhesion, centre or diameter definition.
  * `source_table` and `source_row`: which script table, column and row each value comes from.
  * `known_issue_ids`, `note`.
* **Statuses:**
  * `known issue` only where an open or to-confirm issue affects the value itself. These are KI-07 Chaste impulse units, KI-08 Chaste built-in contact units, KI-09 PhysiCell combined Hertz runs, and KI-10 adhesion energy differences.
  * Issues that affect only figures, documentation or provenance are linked in `known_issue_ids` but leave the status `ok`.
  * `not submitted`: Chaste at drag 0.01 and 0.1 N s/m (10 rows).
  * There are no `not applicable` rows at this commit.
* **Variants:**
  * reaction-diffusion: grid spacing, with every resolution kept
  * extended Hertz: drag
  * built-in contact: the older TiSim run ("older run, force never removed")
  * cell cycle: CompuTiX parent and child volume, and the TiSim file used in Figure 4B
* **Row order:** the stored order is test, metric, then tool alphabetically (for reaction-diffusion, tool then coarse-to-fine grid). The table is never sorted by value.
* **Tool versions:**
  * BioDynaMo `v1.05.158-c4704305` (from the run metadata)
  * CompuTiX Docker image `release:r26.03` (from the READMEs)
  * PhysiCell `1.14.2` (from `final.xml`)
  * Chaste and TiSim "not declared"
* **Plot series:**
  * Tool series use the script's own readers for diffusion and Hertz. For the other tests they reproduce the script's reader lines, and `check.py` confirms the end points against the script values.
  * Reference series: analytical CSVs; reference ODE solver steps per drag; Brú et al. points; the experimental volume trajectory.
  * Built-in contact has no reference series.

## First rows per test

Metric shown: the first metric of each test. For reaction-diffusion, only the finest run of each tool is shown here.

**Reaction-diffusion, constant decay without cells** (metric `average_conc_end`; 133 rows in total)

| Variant | Tool | Value | Unit | Reference | Deviation | Status | Issues |
|---|---|---|---|---|---|---|---|
| N = 48, dx = 5 um | BioDynaMo | 7.12957 | uM | 6.85804 | 3.95925 % | ok | KI-06;KI-14 |
| N = 48, dx = 5 um | Chaste | 7.05365 | uM | 6.85804 | 2.85223 % | ok | KI-06;KI-12 |
| N = 63, dx = 3.81 um, dt = 0.006 s | CompuTiX | 6.64833 | uM | 6.85804 | -3.05794 % | ok | KI-06 |
| dx = 5 um | PhysiCell | 6.78367 | uM | 6.85804 | -1.0844 % | ok | KI-06 |
| N = 40, dx = 6 um | TiSim | 7.18421 | uM | 6.85804 | 4.75595 % | ok | KI-06 |

**Reaction-diffusion, uptake by 12 point sinks** (metric `average_conc_end`; 133 rows in total)

| Variant | Tool | Value | Unit | Reference | Deviation | Status | Issues |
|---|---|---|---|---|---|---|---|
| N = 48, dx = 5 um | BioDynaMo | 9.79338 | uM | 9.78375 | 0.0984511 % | ok | KI-06 |
| N = 48, dx = 5 um | Chaste | 9.79858 | uM | 9.78375 | 0.151603 % | ok | KI-06 |
| N = 63, dx = 3.81 um, dt = 0.006 s | CompuTiX | 9.77713 | uM | 9.78375 | -0.0676228 % | ok | KI-03;KI-06 |
| dx = 5 um | PhysiCell | 9.7788 | uM | 9.78375 | -0.0505786 % | ok | KI-06;KI-16 |
| N = 40, dx = 6 um | TiSim | 9.7966 | uM | 9.78375 | 0.131363 % | ok | KI-06 |

**Mechanics, external impulse with friction** (metric `plateau_velocity`; 20 rows in total)

| Variant | Tool | Value | Unit | Reference | Deviation | Status | Issues |
|---|---|---|---|---|---|---|---|
| (none) | BioDynaMo | 0.000166667 | um/s | 0.000166667 | 0.0002 % | ok | KI-06 |
| (none) | Chaste | 0.000166667 | um/s | 0.000166667 | 3.99908e-11 % | known issue | KI-06;KI-07 |
| (none) | CompuTiX | 0.000166667 | um/s | 0.000166667 | 0.0002 % | ok | KI-06 |
| (none) | PhysiCell | 0.000166667 | um/s | 0.000166667 | 5.99943e-11 % | ok | KI-06 |
| (none) | TiSim | 0.00017 | um/s | 0.000166667 | 2 % | ok | KI-06 |

**Mechanics, relaxation of two overlapping cells under a common extended Hertz law** (metric `overlap_end`; 75 rows in total)

| Variant | Tool | Value | Unit | Reference | Deviation | Status | Issues |
|---|---|---|---|---|---|---|---|
| drag = 0.01 N s/m | BioDynaMo | 1e-05 | um | 2.71613e-06 | 7.28387e-06 um | known issue | KI-01;KI-02;KI-06;KI-10 |
| drag = 0.01 N s/m | Chaste | n/a | um |  |  | not submitted | KI-01;KI-02;KI-06;KI-11 |
| drag = 0.01 N s/m | CompuTiX | 4e-06 | um | 8.70896e-06 | -4.70896e-06 um | known issue | KI-01;KI-02;KI-06;KI-10 |
| drag = 0.01 N s/m | PhysiCell | 3.16169e-05 | um | 1.02617e-06 | 3.05907e-05 um | known issue | KI-01;KI-02;KI-06;KI-09 |
| drag = 0.01 N s/m | TiSim | 0.00052 | um | 1.02617e-06 | 0.000518974 um | known issue | KI-01;KI-02;KI-06;KI-10 |
| drag = 0.1 N s/m | BioDynaMo | 0.00026 | um | 0.00026026 | -2.60318e-07 um | known issue | KI-01;KI-02;KI-06;KI-10 |
| drag = 0.1 N s/m | Chaste | n/a | um |  |  | not submitted | KI-01;KI-02;KI-06;KI-11 |
| drag = 0.1 N s/m | CompuTiX | 0.000744 | um | 0.000838084 | -9.40843e-05 um | known issue | KI-01;KI-02;KI-06;KI-10 |
| drag = 0.1 N s/m | PhysiCell | 9.4948e-05 | um | 9.49195e-05 | 2.85347e-08 um | known issue | KI-01;KI-02;KI-06;KI-09 |
| drag = 0.1 N s/m | TiSim | 0.00109 | um | 9.49195e-05 | 0.000995081 um | known issue | KI-01;KI-02;KI-06;KI-10 |
| drag = 1 N s/m | BioDynaMo | 0.02002 | um | 0.0198447 | 0.000175278 um | known issue | KI-01;KI-02;KI-06;KI-10 |
| drag = 1 N s/m | Chaste | 0.007924 | um | 0.00802277 | -9.8769e-05 um | ok | KI-01;KI-02;KI-06;KI-11 |
| drag = 1 N s/m | CompuTiX | 0.050963 | um | 0.0527435 | -0.00178047 um | known issue | KI-01;KI-02;KI-06;KI-10 |
| drag = 1 N s/m | PhysiCell | 0.00802037 | um | 0.00802277 | -2.39648e-06 um | known issue | KI-01;KI-02;KI-06;KI-09 |
| drag = 1 N s/m | TiSim | 0.05525 | um | 0.00802277 | 0.0472272 um | known issue | KI-01;KI-02;KI-06;KI-10 |

**Mechanics, pushing with each tool's built-in contact model** (metric `start_distance`; 24 rows in total)

| Variant | Tool | Value | Unit | Reference | Deviation | Status | Issues |
|---|---|---|---|---|---|---|---|
| (none) | BioDynaMo | 28 | um |  |  | ok | KI-06;KI-15 |
| (none) | Chaste | 30 | um |  |  | known issue | KI-06;KI-08 |
| (none) | CompuTiX | 30 | um |  |  | ok | KI-06 |
| (none) | PhysiCell | 30 | um |  |  | ok | KI-06 |
| (none) | TiSim | 30 | um |  |  | ok | KI-06 |
| older run, force never removed | TiSim | 30 | um |  |  | ok | KI-06 |

**Cell cycle and volume growth** (metric `v0`; 24 rows in total)

| Variant | Tool | Value | Unit | Reference | Deviation | Status | Issues |
|---|---|---|---|---|---|---|---|
| (none) | BioDynaMo | 523.599 | um3 |  |  | ok | KI-06 |
| (none) | Chaste | 0.523599 | dimensionless (as written by Chaste) |  |  | ok | KI-06 |
| volume_per_child_cell | CompuTiX | 523.599 | um3 |  |  | ok | KI-04;KI-06 |
| volume_per_parent_cell | CompuTiX | 523.599 | um3 |  |  | ok | KI-04;KI-06 |
| (none) | PhysiCell | 523.6 | um3 |  |  | ok | KI-06 |
| file used in Figure 4B | TiSim | 1 | relative volume (dimensionless) |  |  | ok | KI-06 |

**Monolayer growth use case** (metric `d_day14`; 45 rows in total)

| Variant | Tool | Value | Unit | Reference | Deviation | Status | Issues |
|---|---|---|---|---|---|---|---|
| (none) | BioDynaMo | 1120 | um | 1140 |  | ok | KI-05;KI-06 |
| (none) | Chaste | 1115.4 | um | 1140 |  | ok | KI-06;KI-13 |
| (none) | CompuTiX | 1170.1 | um | 1140 |  | ok | KI-06 |
| (none) | PhysiCell | 1200.61 | um | 1140 |  | ok | KI-06 |
| (none) | TiSim | 1089.39 | um | 1140 |  | ok | KI-06 |

## Metric definitions

The full text is in `portal/build/metrics.yaml`. Metric ids per test:

| Test | Metrics |
|---|---|
| Reaction-diffusion (both) | `average_conc_end`, `centre_conc_end` (signed relative error at the last sample), `average_mean_rel_error`, `average_max_rel_error`, `centre_mean_rel_error`, `t_steady_average`, `t_steady_centre` (1 % criterion) |
| External impulse | `plateau_velocity`, `displacement` (signed relative error), `active_from`, `active_to` |
| Common extended Hertz | `overlap_end` (against the ODE at the same t_end), `t_half_overlap`, `t_overlap_0p1`, `mean_abs_dev_ode` (t <= 3 h), `distance_end` |
| Built-in contact | `start_distance`, `min_distance`, `final_distance`, `residual_overlap` (cross-tool, no reference) |
| Cell cycle | `v0`, `vmax_pct`, `t_vmax`, `division_count` (reference: experimental trajectory, 0 to 24 h) |
| Monolayer | `d_day14`, `d_last`, `dev_mean_abs`, `dev_max_abs`, `dev_max_abs_pct`, `dev_min`, `dev_max`, `cells_first`, `cells_last` |

Flagged differences between the notebooks and the script (in `notebook_difference` fields):
* time matching in the uptake notebook (exact equality, 77 of 100 CompuTiX samples) and in the decay notebook (nearest sample within 0.0005 min)
* the impulse velocity error (interpolated, Chaste excluded)
* the Hertz final error (against the equilibrium overlap)
* the cell-cycle normalisation (all cells against one cell)
* the monolayer extrapolation to 27 days

The Methods text is not in the repository, so every definition is marked [TO CONFIRM against the Methods].

## Check results

| Check | Passed | Failed |
|---|---|---|
| Values equal the summary script output | 645 | 0 |
| Printed values of table1_summary.md appear at their printed precision | 119 | 0 |
| Every row has a unit, a valid status and a source | 454 | 0 |
| No tool missing silently | 125 | 0 |
| Deviations 'value - reference_value' recomputed | 133 | 0 |
| Settings: cited file and line contain the declared text | 80 | 0 |
| Known-issue ids exist | 16 | 0 |
| Series agree with the script values | 129 | 0 |
| Provenance | 3 | 0 |

Result: PASS

To confirm that the checks can fail, I corrupted a copy of the data in three ways. I changed one monolayer value to its rounded form, removed the Chaste monolayer rows, and blanked one unit. `check.py` reported all three, with 5 failures in total.

## Points for you

1. Values that look like rounding noise come from the script and are kept as they are, for example BioDynaMo plateau 0.00016666699999999995 um/s from the nm-to-um conversion. The portal will display them at a stated precision.
2. The extended Hertz Chaste rows at 1 N s/m have status `ok` with KI-11 (provenance) attached. Reading that file as the 1 N s/m run is still an assumption. Should those rows become `known issue`?
3. Built-in contact times are kept as the script writes them, in the `condition` column ("step 10", "1.06 min", "72 s"). The series give a common time axis in minutes. For BioDynaMo that axis is step x 0.1 min, from the declared time step (KI-15).
