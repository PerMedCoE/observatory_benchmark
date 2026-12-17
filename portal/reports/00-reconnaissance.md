# Phase 0: reconnaissance report

Prepared on 27 November 2026, read only. No result file was modified.

## 1. Provenance

| Item | Value |
|---|---|
| Repository | `PerMedCoE/observatory_benchmark` (local checkout, not a fresh clone) |
| Commit used | `b372d0190abc40ec0d740d0558f6fed1032d81db` (`main` = `origin/main` after `git fetch`, 27 November 2026) |
| Working branch | `portal-openebench`, created from that commit; nothing committed or pushed |
| Earlier commits named in the brief | `45468f2`, `83e512b`, `6aa51a3` are all ancestors of `b372d0190` |
| Uncommitted changes already in the checkout (not mine, left untouched) | deletions of `priority_plan.md`, `stat.txt`, `ResultAnalysis/__pycache__/figure_style.cpython-310.pyc`, `figures/mechanics_pushing_builtin/{png/distance_over_time.png, source_data/distance_over_time.csv}` |
| Zenodo | `10.5281/zenodo.15911390` is the concept DOI (all versions). Versions: v1.0.0 = `10.5281/zenodo.15911391` (15 July 2025), 1.0.1 = `10.5281/zenodo.15977374` (16 July 2025). Both point to GitHub tag `v1.0.0` (DataCite metadata; the Zenodo API itself returned 403 to this network). |
| Git tags | `v1.0.0` (395be09f4, 14 July 2025), `v1.0.1` and `v1.1.0` (both fa181ed88, 16 July 2025). `v1.1.0` has no Zenodo version. |

## 2. Table 1 summary script

* Found at `meta_test/table1_summary.py` (800 lines), not in `ResultAnalysis/` as its own usage line says (`table1_summary.py:15`).
* Run with the repository's `.venv` (numpy 2.2.6, pandas 2.3.3, scipy 1.15.3): `python meta_test/table1_summary.py --repo . --out portal/reports/table1_run`. Exit 0, no warnings.
* All nine CSVs and `table1_summary.md` are in `portal/reports/table1_run/`. These are the numerical source of truth for the next phases.
* `meta_test/compare_table1.py` against the frozen baseline `meta_test/baseline_30df0bc1d`: **0 values moved, 0 rows added or removed** in all nine tables (`portal/reports/table1_run/comparison_vs_baseline_30df0bc1d.md`).
* Note for the portal: the "Built-in contact" line of the generated `table1_summary.md` lists tools sorted by final distance (`table1_summary.py:765`). The portal will not reuse that ordering.

## 3. Repository inventory (summary)

Full per-test, per-tool tables with formats, units, settings and file:line evidence: [`recon/inventory_tools.md`](recon/inventory_tools.md).

| Test | Reference | Files read per tool (all five present unless stated) |
|---|---|---|
| 1. Reaction-diffusion, decay | analytical, `ResultAnalysis/analytical_solutions/diffusion/Decay/analytical_values.csv` | 4 resolutions per tool (TiSim 3); CompuTiX dt = 0.006 s runs only (dt = 0.0006 s runs present, not read) |
| 2. Reaction-diffusion, 12 point sinks | analytical, `.../diffusion/Cellsatcenter/analytical_values.csv` | as above |
| 3. Mechanics, external impulse | analytical, `.../mechanics/analytical_values.csv` | all five |
| 4. Two-cell relaxation, common extended Hertz | ODE in `table1_summary.py:368-382` (no file) | drag 0.01, 0.1, 1 N s/m for four tools; Chaste drag 1 only |
| 5. Pushing, built-in contact | cross-tool only | all five, plus an older TiSim run (`Tisim/mechanics_pushing/mechanical pushing.csv`) reported separately |
| 6. Cell cycle and volume growth | experimental, `.../experimental_data/Cell cycle volume dynamics.txt` | all five |
| 7. Monolayer growth use case | experimental, Brú et al. 1998, `.../experimental_data/2D monolayer data from Bru et al 1998.txt` | all five |

Note: `analytical_solutions/` and `experimental_data/` are no longer at the top level, as the root README says; both live under `ResultAnalysis/analytical_solutions/` since commit `83e512b`.

Folders the current analysis does not read (details in the inventory): `LegacyFiles/` (`olderplotscripts/`, `olderTests/`, `v1plots/`), `Chaste/CellRelaxation/`, `Tisim/results/`, `Tisim/results0926_new.xlsx`, `SuppMat/*` (single point-sink tests per tool plus plots), `PhysiCell/analysis/Discarded/`, the CompuTiX dt = 0.0006 s diffusion runs, `ResultAnalysis/figures/` and `ResultAnalysis/plots/` (outputs).

## 4. Known issues from the brief: status at `b372d0190`

Evidence (notebook cell indices from 0, commits): [`recon/known_issues_check.md`](recon/known_issues_check.md).

| Issue | Status | Evidence |
|---|---|---|
| Figure 3E reference (R = 1 um, no factor 2) | **Fixed** for the manuscript export; **a new error** in a supplementary plot | `mechanics_pushing_extended_hertz.ipynb` cell 8 now has `R1 = R2 = 5e-6` and `-2 * F / gamma_drag` (commits 3cbee7c21, 5f1020f29). Cell 9 still passes `args=(drag/2,)`, so `SuppMat/.../mechanics_pushing_extended_hertz_drag_1.png` uses an effective factor 4. I verified this line myself. |
| CompuTiX missing from Figure 2C | **Pattern fixed**, consequence **partly present** | `diffusion_uptake_tools_comparison.ipynb` cell 7 glob corrected in dbb91bd60. Cell 10 matches times by exact equality, so only 77 of 100 CompuTiX samples enter the comparison. Panel letters are not in the repository, so "2C" cannot be confirmed from files. |
| Figure 4B CompuTiX plots the reference | **Fixed** (6aa51a389) | `fixed_cell_cycle_comparison.ipynb` cells 4 and 8 read `results/cell_volume.yaml`. The note in `table1_summary.py:552,575` is now outdated, and the file it names, `CompuTiX/fixed_cell_cycle/data/cell_cycle.csv`, no longer exists. |
| Figure 5 BioDynaMo grid extent | **Fixed** (d2093f516, 3cbee7c21) | `monolayer_comparison.ipynb` cell 10 reads `tumor_diameter`. Experimental series still hard-coded in cell 6 (values match the Brú et al. file). |
| Absolute personal paths | **None in code**; **present in saved outputs of all seven notebooks** | mostly `/home/tntiniak/...`; `monolayer_comparison.ipynb` cells 2, 4, 12 show `/home/oth/...` and cell 12 exported figures outside the repository. |
| Units of `Chaste/MechanicsWithFriction/*.dat` | um and s per the source; **internally contradictory** | `TestCellMovementWithFriction.hpp:67` says um and seconds; line 91 says "units/hour". Files have no header, folder has no README. `table1_summary.py:83` cites confirmation by James Osborne. |
| Length unit of the Chaste built-in contact test | **Cannot tell** | only `results.viznodelocations` exists; no source, README or header. Other Chaste tests use 10 um per unit and hours. Remains an assumption (question 8.12). |

## 5. OpenEBench state of OEBC009

Full report with URLs and verbatim records: [`recon/openebench_state.md`](recon/openebench_state.md); raw responses (about 95 files, each with the exact query) in [`recon/openebench_raw/`](recon/openebench_raw/).

* **API access:** GraphQL POST at `https://openebench.bsc.es/api/scientific/graphql` (introspection allowed); anonymous REST reads only under `/api/scientific/public/` and `/staged/`. The REST path `/api/scientific/Community/OEBC009` returns 404.
* **Community:** PerMedCoE, status "incubating", contact ids `Laura.Portell`, `Salvador.Capella-Gutierrez`, `Arnau.Montagud`. The project summary is the old README (verbatim copy, without e-mail, in the report).
* **OEBE0090000000** "PerMedCoE Preliminary Benchmark", 8 July 2022; `benchmark_stop` is three hours before `benchmark_start`. One challenge `OEBX0090000000` (acronym "test"), 42 datasets (3 input, 9 participant, 27 assessment, 3 aggregation as bar plots) of CPU time, memory and power only, three runs each for PhysiCell, Chaste and "Timothy". Bench contact `Thaleia.Ntiniakou`.
* **OEBE0090000001** "PerMedCoE Community Benchmark 2022-07-14", 8 July 2022 to 14 October 2025. One challenge `OEBX0090000001` (MMT), four assessment metrics and one aggregation metric, **no datasets**.
* **Metrics** `OEBM0090000000` to `OEBM0090000009` exist (resource metrics); **no TestActions** anywhere in OEBC009.
* **Current results: none uploaded.** Nothing corresponds to the seven current tests.
* **Data inconsistencies:** the "Timothy" datasets point to tool `OEBT0090000002`, which is now named BioDynaMo; aggregation data use an older `tool_id` key; most dataset links point to `multiscale_benchmark/`, which exists only in git history.
* **Tools on OpenEBench:** PhysiCell `OEBT0090000000`, Chaste `OEBT0090000001`, BioDynaMo `OEBT0090000002`, TiSim `OEBT0090000005`, CompuTiX `OEBT0090000006` (plus metrics computator `OEBT0090000003` and aggregator `OEBT0090000004`). None has `registry_tool_id` set. bio.tools ids: `biodynamo`, `chaste`, `computix`, `PhysiCell`, `cellsys` (listed under the name TiSim).
* **Test instance:** `dev-openebench.bsc.es` redirects to `test-oeb1.openebench.bsc.es`, which has OEBC009 with a different summary and no events.
* **Data model:** production uses Benchmarking Data Model 1.0.x (tag 1.0.7, commit `a4716dccc5`); `$id` form `https://www.elixir-europe.org/excelerate/WP2/json-schemas/1.0/<Entity>`. A 2.0.x model exists but no production record uses it.
* **Upload route:** documentation (last changed April 2025) describes VRE publication or a sandbox REST POST then `execute/migrate`. The maintained tooling is `inab/OEB_level2_data_migration` (commit `77c8ba525`, July 2026): it turns minimal datasets into full records with a token, builds TestActions and promotes sandbox to staged. It needs `level_2:challenge_id` and `level_2:metric_id` labels on challenges and metrics. Which route BSC expects is **not confirmed**.
* **Visualisation:** minimal formats support `2D-plot`, `bar-plot`, and a data-series format (2D, box, bar, line, radar). Current widgets (`oeb-widgets-graphs` 1.2.0) offer quartile, diagonal and K-means classification; "No Classification" is the default view but no data field can disable the options. Only line plots have a reference line, and it is a fixed diagonal, not one set from the data. **A reference value or curve as we need it is not supported by the data format as far as I can confirm.**

## 6. Gaps and discrepancies

Each item has a file reference; numbers marked with a file are quoted, not estimated.

### 6.1 Values that differ between notebooks and the summary script

1. Uptake, CompuTiX N = 63, mean relative error of the average: notebook 0.047184 % (`diffusion_uptake_tools_comparison.ipynb` cells 10/12) vs 0.051602612520957616 % (`diffusion_uptake_finest.csv`). Centre: 3.840559 vs 3.863825167291633. Cause: exact-time matching keeps 77 of 100 samples.
2. Built-in contact, BioDynaMo final time: notebook "9.9 min" (cell 7) vs "step 99 (10 min at dt = 0.1 min)" in `mechanics_builtin_pushing.csv`. Label only.
3. All other comparable headline numbers agree.

### 6.2 Metric definitions that differ (to flag in `metrics.yaml`)

* Time matching: decay notebook nearest sample within 0.0005 min; uptake notebook exact equality; impulse notebook interpolation; script nearest sample with no tolerance.
* Best run: notebooks choose by lowest error; script fixes the finest run. Same runs at this commit.
* Extended Hertz error: notebook against the equilibrium overlap; script against the ODE value at each tool's last time.
* Chaste in the impulse error: excluded by the notebook, included by the script.
* Cell cycle: notebook averages over all cells; script uses the mother cell.
* Monolayer: notebook extrapolates the experimental curve as a constant to 27 days; script stops at 26.92 days.

### 6.3 Inputs, units and metadata (from the inventory)

1. **BioDynaMo diffusion time unit**: the tool README says minutes (`Biodynamo/diffusion_decay_test/README_new_diffusion.txt:6`), and the data are in minutes. "Seconds" is stated in `ResultAnalysis/README.md:56`, the uptake notebook markdown and `table1_summary.py:38-40`. The values are right; the documentation is wrong.
2. **PhysiCell extended Hertz CSVs combine two runs**: outputs 0 to 1000 come from commit 3a26f3bdf (adhesion_density 1e5, max_time 100 min), outputs 1001 to 3000 from a97e4bbfe (10e5, 300 min). The CSVs read by Table 1 span both.
3. **Adhesion energy density in test 4 differs between tools**: CompuTiX code 8.56e-15/2 J/m2 (`CompuTiX/overlap_relaxation/src/main.cpp:370`, verified); BioDynaMo 8.28e-15; Chaste and PhysiCell 8.56e-15; TiSim not declared. The reference ODE uses 8.56e-15. CompuTiX stored runs end at about 5950 s, not 3 h.
4. **Chaste**: Hertz and linear-spring sources swapped between `HertzCellRelaxation/` and `CellRelaxation/`; the decay source sets `hasCells = true` (`Chaste/DiffusionNoCells/code_scripts/test/TestDiffusionSimple3d.hpp:74`, verified), so as stored it runs the 12-sink case; the Hertz result (18000 s, every 300 s, one drag) does not match the source (10800 s, every 30 s, three drags); the monolayer source (one cell, to 552 h) does not match the stored run (336 to 648 h, from 9124 cells); no source for `mechanics_pushing`; no version declared anywhere.
5. **Settings not recorded**: BioDynaMo sources hard-code one resolution and one drag; CompuTiX run options not recorded (code defaults dt 0.6 s, N 9); CompuTiX impulse documentation says dt 1e-4 s, code uses 0.1 s.
6. **Missing files**: PhysiCell uptake settings for dx 20 and 40 refer to `cells_20.csv` and `cells_40.csv` (absent); `table1_summary.py` names `CompuTiX/fixed_cell_cycle/data/cell_cycle.csv` and `Tisim/results/cell cycle fix.csv` (both absent; handled as optional).
7. **TiSim**: no input files or version; README time step 0.1 min but decay sampled every 0.048 min; centre column interpolated by `Tisim/xlsx_to_csv.py:41-43`.
8. **Monolayer, Chaste**: run marked "undocumented" by the script (`table1_summary.py:619`).
9. **Tool versions or commits**: not declared for any tool in the repository. The portal column `tool_version_or_commit` will read "not declared" unless the tool teams provide them.
10. **Empty or template READMEs**: eight empty (including `Biodynamo/README.md`); `ResultAnalysis/README.md:122` says no BioDynaMo monolayer file exists, but `Biodynamo/monolayer/results/monolayer_growth.json` is read. The root `README.md` describes old folder names (`diffusion_single/`, `mechanics_friction/`, `monolayer/`) and a top-level `experimental_data/`.

### 6.4 Material for the portal

* **No Supplementary Table S1** of modelling choices exists in the repository. The Tools page needs it from you or from the manuscript.
* **No schematic images** of the test definitions exist in `SuppMat/` (only results plots and gifs). Two CompuTiX setup images referenced by its source are not in the repository.
* The manuscript Methods are not in the repository, so metric definitions in `metrics.yaml` can only come from the script and notebooks unless you provide the Methods text.

## 7. Questions for you before Phase 1

1. Confirm `b372d0190` (current `main`) as the authoritative commit, and `portal/` at the repository root (with the site built into `portal/site/` and later published via GitHub Pages) instead of `docs/portal/`.
2. Can you provide Supplementary Table S1 and the Methods text (metric definitions), or should I build the Tools and Methods pages from the script and READMEs only, marked [TO CONFIRM]?
3. Test 4: which value of the reference should the portal show, given that the PhysiCell CSVs combine two adhesion settings and the tools use three adhesion energy densities? I propose to show the script's values as they are and list both issues as known issues.
4. Should the new supplementary-plot error (factor 4 in `mechanics_pushing_extended_hertz.ipynb` cell 9) and the BioDynaMo "seconds" documentation error be added to the known-issues list shown on the portal? I propose yes.
5. The raw OpenEBench contact records saved in `recon/openebench_raw/` contain names and ids only (no e-mail). Keep them in the repository, or move them out before any commit?
