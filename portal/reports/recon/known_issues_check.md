# Known issues check (read-only audit)

Repository: observatory_benchmark, branch portal-openebench, commit b372d0190.
Method: notebook JSON read directly (sources and saved outputs); no notebook was executed. Cell indices are 0-based positions in the `cells` array of each .ipynb. Script reference: meta_test/table1_summary.py; script outputs: portal/reports/table1_run/*.csv.

## Summary table

| # | Issue | Status | Evidence |
|---|---|---|---|
| 1 | Fig 3E reference uses R = 1 um and no factor 2 | FIXED (manuscript figure); residual bug in a supplementary plot | mechanics_pushing_extended_hertz.ipynb cell 8, cell 9, cell 13 |
| 2 | CompuTiX missing from Fig 2 (point-sink panel) through a file-name pattern | FIXED (pattern); CompuTiX still thinned by exact-time matching | diffusion_uptake_tools_comparison.ipynb cell 7, cell 10 |
| 3 | Fig 4B CompuTiX plots data/cell_cycle.csv | FIXED | fixed_cell_cycle_comparison.ipynb cell 4, cell 8 |
| 4a | Fig 5 BioDynaMo uses env_dims | FIXED | monolayer_comparison.ipynb cell 10 |
| 4b | BioDynaMo series hard-coded | FIXED (read from JSON) | monolayer_comparison.ipynb cell 4, cell 10 |
| 4c | Experimental series hard-coded | STILL PRESENT (values identical to the data file) | monolayer_comparison.ipynb cell 6 |
| 5 | Absolute personal paths | Code: none. Saved outputs: present in all seven notebooks | see section 5 |
| 6 | Chaste units | Impulse: um and s stated in the test source. Built-in contact: CANNOT TELL from the repository (no source, README or header) | see section 6 |

## 1. Figure 3E extended Hertz reference

Status: FIXED for the manuscript figure (cell 13); a supplementary figure (cell 9) now applies the factor 2 twice.

- Cell 8 (current code):
  - `return [-2 * F / gamma_drag]`
  - `R1 = 5e-6  # Radius of cell 1 (m): 10 um diameter, as in the benchmark and the Methods`
  - `R2 = 5e-6  # Radius of cell 2 (m)`
  - `assert np.isclose(R_tilde, 2.5e-6) and np.isclose(E_tilde, 267.857, rtol=1e-4)`
  - Saved output: `Reference half-time at drag = 1: 734 s (0.204 h)`
- Cell 13 (manuscript export `mechanics_extended_hertz/overlap_drag_1`): `solve_ivp(ode_system, ..., args=(drag,), ...)`, so the factor is 2. Consistent with table1_summary.py (R~ = 2.5 um, factor 2).
- Cell 9 (supplementary `SuppMat/SuppMatPlots/mechanics_pushing_extended_hertz/mechanics_pushing_extended_hertz_drag_1.png`): `args=(drag/2,),` combined with `-2 * F / gamma_drag` in cell 8. The effective rate factor is 4, not 2. STILL PRESENT as a new issue.
- Git evidence:
  - 3cbee7c21 (2026-11-19, Thalia Diniaco, "updating some scripts"): `-R1 = 1e-6` / `+R1 = 5e-6` (and R2) in one cell, and `-args=(drag,)` / `+args=(drag/2,)` in cell 9.
  - 5f1020f29 (2026-11-20, othmya, "Update figure styling and regenerate plots"): `-    return [-F / gamma_drag]` / `+    return [-2 * F / gamma_drag]`, and `-R1 = 1e-6` / `+R1 = 5e-6 ... as in the benchmark and the Methods` in cell 8. Cell 9's `drag/2` was not reverted, hence the double factor.
- Cell 3 also defines `E_tilde = 268.0` and `R_tilde` from `R_i = R_j = 5 um`, used for `delta_eq_um`; cell 8 overwrites `E_tilde`, `R_tilde`, `gamma` with equivalent values.

## 2. CompuTiX in Figure 2 (diffusion)

The repository does not label panels; compare_table1.py maps both diffusion CSVs to "Figure 2" without panel letters, so which panel is "2C" CANNOT be confirmed from the repository. The only diffusion notebook whose CompuTiX pattern ever excluded CompuTiX is the uptake (point-sink, CellsAtCenter) notebook, so the issue refers to the uptake panel.

- Pattern at fault (history): diffusion_uptake_tools_comparison.ipynb cell 7, introduced in a97e4bbfe (2026-09-29): `for yaml_path in sorted(COMPUTIX_DIR.glob('dt-s-006_N-*.yaml')):`. The files are named `dt-s-0-006_N-*.yaml`, so nothing matched.
- Fixed in dbb91bd60 (2026-10-19, Thalia Diniaco, "figures paper ready"): `+    for yaml_path in sorted(COMPUTIX_DIR.glob('dt-s-0-006_N-*.yaml')):`.
- Current cell 7: `for yaml_path in sorted(COMPUTIX_DIR.glob('dt-s-0-006_N-*.yaml')):` (decay notebook cell 7 has had the correct pattern since a97e4bbfe).
- Cell 28 asserts all tools are present: `assert set(uptake_selected_all['tool']) == set(tool_colors)`. Source data `ResultAnalysis/figures/diffusion_uptake/source_data/uptake_concentration_error_0_5min.csv` contains 141 CompuTiX rows; the 0_7min file 177; decay 0_5min file 150.
- Residual issue (STILL PRESENT): cell 10 matches on exact float equality, `comparison = all_runs.merge(analytical_reference, on='time_min', how='inner', ...)`. Cell 23 output: CompuTiX `matched_points` 77 for every run, while the N-63 YAML holds 100 samples (t/60 in min, 0 to 9.9001). So 23 CompuTiX samples are silently dropped from the error metrics and from the plotted points (cell 28 plots `comparison`, not `all_runs`). Within 5 min, 47 of 50 native samples are plotted (141 / 3 panels); within 7 min, 59 of 70 (177 / 3). The decay notebook uses nearest matching within 0.0005 min (cell 10, `pd.merge_asof(..., direction='nearest', tolerance=TIME_MATCH_TOLERANCE_MIN)`) and keeps all 100.

## 3. Figure 4B CompuTiX series

Status: FIXED.

- fixed_cell_cycle_comparison.ipynb cell 4: `COMPUTIX_YAML = ROOT / 'CompuTiX' / 'fixed_cell_cycle' / 'results' / 'cell_volume.yaml'`
- Cell 8: `'volume_value': pd.to_numeric(computix_source['volume_per_parent_cell']['values']),`
- Fixed in 6aa51a389 (2026-09-30, Thalia Diniaco, "corrected paths and removed unused tests to new directry"): `-COMPUTIX_CSV = ROOT / 'CompuTiX' / 'fixed_cell_cycle' / 'data' / 'cell_cycle.csv'` replaced by the YAML. The same commit deleted CompuTiX/fixed_cell_cycle/data/cell_cycle.csv.
- Stale text in the script: table1_summary.py line 552 note `"volume_per_parent_cell (the simulation; the notebook plots data/cell_cycle.csv, which is the reference)"` and line 575 `"identical to CompuTiX/fixed_cell_cycle/data/cell_cycle.csv"`; both appear in portal/reports/table1_run/cell_cycle.csv. The notebook no longer does this and that file no longer exists.
- Note: CompuTiX ends at 37.9 h (cell 12 output), the figure is clipped at 36.5 h (cell 14 `ax.set_xlim(0, 36.5)`).

## 4. Figure 5 monolayer

- BioDynaMo quantity: FIXED. Cell 10: `if pair['first'] == 'tumor_diameter'`. Changed in 3cbee7c21 (2026-11-19): `-    if pair['first'] == 'env_dims'` / `+    if pair['first'] == 'tumor_diameter'`.
- BioDynaMo source: FIXED. Cell 4: `BIODYNAMO_JSON = ROOT / 'Biodynamo' / 'monolayer' / 'results' / 'monolayer_growth.json'`; cell 10 reads it with `json.load`. The hard-coded `df_biod = pd.DataFrame(data=zip(biodynamo_dt, biodynamo_diam), ...)` was removed in d2093f516 (2026-11-03, "refining folders"), which first read `env_dims` from the JSON.
- Experimental series: STILL hard-coded. Cell 6: `expe_dt_hours = [336, 386, 408, 481, 506, 646]`, `expe_diam = [1140, 1400, 1590, 2040, 2250, 3040]`. These values are identical to `ResultAnalysis/analytical_solutions/experimental_data/2D monolayer data from Bru et al 1998.txt` (Total time 336 ... 646 h; Diameter 1140 ... 3040 um), which table1_summary.py reads (line 585).
- The saved outputs were produced on another machine (cell 4 output `Repository root: /home/oth/BSC/benchmark/observatory_benchmark`); the notebook was last changed in d6d419b81 (2026-11-20, othmya), after the tumor_diameter switch. Whether the saved figure itself was regenerated after 3cbee7c21 CANNOT be told from the notebook (cell 10's printed head shows no BioDynaMo row).

## 5. Absolute personal paths

Scanned every cell source, every output (all mime types, JSON-serialised) and notebook metadata for `/home/`, `/Users/`, `C:\`, `C:/`, `Dropbox`, `OneDrive`.

- Code (sources and metadata): none in any of the seven notebooks. All notebooks resolve ROOT by searching upwards for `ResultAnalysis/figure_style.py`.
- Saved outputs only (printed paths, not code):
  - diffusion_decay_tools_comparison: cells 16, 21, 23, 29, 30 (`/home/tntiniak/Work/observatory_benchmark/...`)
  - diffusion_uptake_tools_comparison: cells 13, 15, 19, 20, 25, 27, 28, 29 (`/home/tntiniak/...`)
  - fixed_cell_cycle_comparison: cells 4, 14 (`/home/tntiniak/...`)
  - mechanics_external_impulse_comparison: cells 14, 16 (`/home/tntiniak/...`)
  - mechanics_pushing_builtin_comparison: cell 9 (`/home/tntiniak/...`)
  - mechanics_pushing_extended_hertz: cell 13 (`/home/tntiniak/...`)
  - monolayer_comparison: cell 2 (warning from `/home/oth/.local/lib/python3.10/site-packages/matplotlib/...`), cell 4 (`/home/oth/BSC/benchmark/observatory_benchmark`), cell 12 (`/home/oth/BSC/benchmark/figures/monolayer/...`, i.e. exported outside the repository).
- No Dropbox, OneDrive, /Users/ or Windows paths anywhere.

## 6. Chaste units

MechanicsWithFriction (external impulse, Figure 3C,D):
- No README in Chaste/MechanicsWithFriction. The .dat files are only in results/ (node_locations.dat, cell_velocities.dat, 61 lines each) and have no header (first line `0	0 0`).
- Source Chaste/MechanicsWithFriction/code_scripts/test/TestCellMovementWithFriction.hpp:
  - line 67: `* No cell interactions so can set 1 unit of length = 1 um and time to be seconds`
  - lines 91 to 92: `// Expressed in units of simulation units/hour` and `// Assuming 1 unit = 1um` (the "units/hour" comment contradicts line 67 and the code, which uses seconds)
  - lines 97, 98, 125, 126: start 3 s, end 6 s, `SetEndTime(12); // 12 seconds`, `SetDt(0.1); // 0.1 seconds`
- InstantaneousVelocityForce.hpp states no units.
- table1_summary.py docstring: "Chaste impulse: lengths in um and time in s (confirmed by James Osborne)". The notebook (mechanics_external_impulse_comparison cell 7) uses positions as um and time as s and differentiates positions for velocity: `chaste_vx = np.r_[0.0, np.diff(chaste_x) / np.diff(chaste_time)]`.
- Commit messages: deb37572c "adding Chaste MechanicsFriction", 54ebf2377 (jmosborne) "Adding all Chaste code": no unit statement.

Built-in contact (Chaste/mechanics_pushing/results/results.viznodelocations, Figure 3F):
- CANNOT TELL from the repository. The folder holds only the results file (501 lines, first `0	0 0 0 3 0 0`, last time 0.0833333, x positions 1.00105 and 1.99895). No README, header, .cpp or .hpp. The only script ever committed, Chaste/mechanics_pushing/mechanics_pushing.py (added 3efc3043b, deleted 54ebf2377, re-added results only in 45468f2ea), is a plotting script that states no units.
- Commit messages e0cc67571 ("Updating mechanics pushing with Chaste data") and 45468f2ea ("adding mechanics builtin comparison") state no units.
- Other Chaste tests in the repository use the 10 um per unit, hours convention: HertzCellRelaxation/code_scripts/test/TestCellsRelaxationHertz.hpp line 88 `// Length is dimensionless and based on typical cell diameter i.e. approx 10 um` and line 72 `(in hours)`; FixedCellCycle test line 77 (same sentence); MonolayerUseCase/code_scripts/src/GeneralisedLinearSpringForceWithMinDistanceItem.hpp line 62 `* Time is in hours.` This supports, but does not prove, the draft assumption.
- The assumption is explicit and flagged as open in mechanics_pushing_builtin_comparison.ipynb cell 5: `* CELL_DIAMETER_UM  # 10 um per length unit (question 8.12)` and `* 60.0       # hours -> min (assumed; to be confirmed by the Chaste team, question 8.12)`; the CSV row says "10 um per length unit, time in h (assumed; question 8.12)".

## 7. Notebook headline numbers versus portal/reports/table1_run/*.csv

### Disagreements

| Quantity | Notebook value (cell) | CSV value (file, row) | Cause |
|---|---|---|---|
| Uptake CompuTiX N=63 mean relative error, average | 0.047184 % (diffusion_uptake cell 10 and 12) | 0.051602612520957616 (diffusion_uptake_finest.csv, CompuTiX, average_mean_rel_error_pct) | notebook uses 77 exact-time matches; script uses all 100 samples |
| Uptake CompuTiX N=63 mean relative error, centre | 3.840559 % (cell 10 and 12) | 3.863825167291633 (same row, centre_mean_rel_error_pct) | same |
| Built-in contact BioDynaMo final time | 9.9 min (builtin cell 5 and 7, t_final_min) | "step 99 (10 min at dt = 0.1 min)" (mechanics_builtin_pushing.csv, BioDynaMo, t_final) | label only: step 99 x 0.1 min = 9.9 min |

### Checked and in agreement (to the printed precision)

- Decay (diffusion_decay cell 18 vs diffusion_decay_finest.csv): mean and max relative error of the average, and mean relative error of the centre, for all five tools (e.g. PhysiCell 0.984049 / 1.084400 / 1.247223; CompuTiX 2.845969 / 3.057939 / 2.801123; TiSim 4.418433 / 4.755954 / 5.028935).
- Uptake (cell 10): all tools other than CompuTiX for mean average, mean centre and max average; CompuTiX max average 0.067623 vs 0.06762284069345889 agrees.
- Extended Hertz (cell 10 and 12, final overlap) vs mechanics_common_extended_hertz.csv overlap_end_um for all 13 drag and tool rows; reference half-time 734 s (cell 8, printed with no decimals) vs ode_t_half_overlap_s 733.5206452636039.
- Built-in contact (cell 7) vs mechanics_builtin_pushing.csv: start, minimum, time of minimum, final distance and residual overlap for all five tools.
- Cell cycle (cell 12) vs cell_cycle.csv: samples, first and last time, maximum volume percentage for all five tools and the reference.
- Monolayer (cell 10 printed head) vs monolayer.csv d_at_day14_um for CompuTiX, PhysiCell, Chaste, TiSim.
- Impulse: no comparable number. The notebook prints only the mean absolute velocity error in um/s over the common window (cell 8); the CSV gives plateau and displacement relative errors.

### Metric definition differences

- Time matching: decay notebook, nearest analytical sample within 0.0005 min (cell 10); uptake notebook, exact float equality (cell 10); script, nearest analytical sample with no tolerance (`nearest_rows`). Impulse notebook interpolates tool series onto reference times (cell 7 and 8).
- Relative error sign: notebooks use |.|; the script's *_rel_error_pct at t_end is signed, its mean is of |.|.
- Best run: decay notebook selects by lowest mean absolute error of the average (cell 18); uptake notebook selects by mean relative error (cell 12) and, for figures, by mean absolute error (cell 17, used in cell 28); the script fixes the finest run per tool. All three give the same runs at this commit (cell 29 of decay asserts them).
- Extended Hertz final error: notebook is 100 x |overlap_end - delta_eq| / delta_0 with delta_eq = 2.419246e-07 um (cell 11 and 12); the script compares with the ODE overlap at each tool's t_end (ode_overlap_at_t_end_um) and reports interpolated half-times.
- Impulse: notebook excludes Chaste from the velocity error dictionaries (cell 7, `velocity_series`), the script includes Chaste.
- Cell cycle: notebook averages all cells at each time and normalises by the first-time mean (cell 10); the script uses the mother or first cell (cell_cycle.csv notes). Maxima coincide.
- Monolayer: notebook deviation panel uses `interp1d(..., fill_value=(first, last))` and plots up to 27 d (cell 12), i.e. constant extrapolation beyond 26.92 d; the script restricts to 14.0 to 26.92 d.
