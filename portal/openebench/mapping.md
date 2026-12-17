# Mapping of the CBM benchmark results to OpenEBench

Data: `portal/data/results_long.csv` at repository commit `12259596b`. Target: OpenEBench community
OEBC009 (PerMedCoE), Benchmarking Data Model (BDM) 1.0.x, tag 1.0.7, and the "minimal dataset" input
of the level-2 migration tool `inab/OEB_level2_data_migration` (commit `77c8ba52`). Nothing has been
uploaded. Converter: `portal/openebench/convert.py`. The state of OEBC009 and the publication routes
are in `portal/reports/recon/openebench_state.md` (Phase 0).

## 1. Route

OpenEBench documents three routes (Phase 0, section 4.1). The converter targets route C, the level-2
migration tool, because it is the one maintained most recently and because our results are computed
outside the OpenEBench VRE. Route C needs two things:

1. **Prerequisite records registered by OpenEBench** (event, challenges, metrics, reference datasets,
   tools), each carrying the `_metadata` labels that the tool uses to match the minimal datasets
   (`level_2:challenge_id`, `level_2:metric_id`). The converter writes drafts of these records in BDM
   1.0.7 form (`out/bdm/`), for the OpenEBench team to create or adapt.
2. **The consolidated minimal file** (`out/consolidated_minimal.json`): participant and assessment
   entries, plus one list of participants per challenge, and a `config.json`
   (`out/submission_config_template.json`).

Aggregation entries are written to a separate file (`out/aggregation_proposal.json`) because of the
visualisation conflicts in `visualisation-conflicts.md`. They should not be uploaded until those
conflicts are resolved.

## 2. Entities

| Benchmark concept | OpenEBench entity | Id used in the files | Exists on OpenEBench? |
|---|---|---|---|
| PerMedCoE community | Community | `OEBC009` | yes |
| This benchmark (seven tests, 2026 data) | BenchmarkingEvent | `PerMedCoE:CBM2026` (proposed) | no; OEBE0090000000 and OEBE0090000001 hold the 2022 resource-usage test and an empty challenge (Q1) |
| Test (one challenge per test; the extended Hertz test split by drag) | Challenge | `PerMedCoE:CBM2026_<label>`, label in `_metadata.level_2:challenge_id` | no |
| Tool | Tool | BioDynaMo `OEBT0090000002`, Chaste `OEBT0090000001`, CompuTiX `OEBT0090000006`, PhysiCell `OEBT0090000000`, TiSim `OEBT0090000005` | yes (Q7 on OEBT0090000002) |
| Stored result of one tool (one run) in one test | participant Dataset | `<challenge orig id>_<participant>_P` | no |
| One metric value of one participant | assessment Dataset | `<challenge orig id>_<metric>_<participant>_A` | no |
| Deviation from the reference, where the script defines one | assessment Dataset with metric `<metric>_dev` | as above | no |
| Metric | Metrics | `PerMedCoE:<metric id>`, label in `_metadata.level_2:metric_id` | no; OEBM0090000004 to 8 are older, broader metrics (Q3) |
| Reference solution or data | public_reference Dataset (link to the file) | `<challenge orig id>_reference` | no |
| Reference value of each metric for each participant | metrics_reference Dataset (inline) | `<challenge orig id>_reference_values` | no |
| Comparison across tools | aggregation Dataset | `<challenge orig id>_agg_<metric>+<metric>...` | no; proposal only |
| Contact | Contact | `Thaleia.Ntiniakou` (the id on every OEBC009 record) | yes, not publicly readable (Q8) |

Challenge labels: `diffusion_decay`, `diffusion_uptake`, `external_impulse`,
`extended_hertz_drag_0p01`, `extended_hertz_drag_0p1`, `extended_hertz_drag_1`, `builtin_pushing`,
`cell_cycle`, `monolayer`.

Ids follow `NAMING-CONVENTIONS.md` of the level-2 tool: community prefix `PerMedCoE:` (the
community acronym), event original id `PerMedCoE:CBM2026`, separator `_`, aggregation separator `agg`,
metric separator `+`, participant datasets ending `_P`, assessments ending `_A`. Ids used on
submission must not start with "OEB" (BDM `OriginalIdOnSub`); OpenEBench assigns the official ids.

## 3. Participants

A participant is one tool in one challenge, or, for reaction-diffusion, one run of one tool:

| Challenge | Participant label | Example |
|---|---|---|
| diffusion_decay, diffusion_uptake | `<tool>_<run>` for every resolution | `BioDynaMo_N48_dx5um`, `CompuTiX_N63_dx3.81um_dt0.006s`, `PhysiCell_dx5um` (19 per test) |
| extended_hertz_drag_* | `<tool>` | `Chaste` |
| builtin_pushing | `<tool>`; the older TiSim run as `TiSim_older_run` | |
| cell_cycle | `<tool>`; CompuTiX as `CompuTiX_volume_per_parent_cell` and `CompuTiX_volume_per_child_cell` | |
| external_impulse, monolayer | `<tool>` | |

Every participant label maps to its tool through `tool_mapping` in the config. Several participants
map to the same tool for reaction-diffusion; whether the level-2 tool accepts that is question Q4.
Participants appear in the files in the order of `results_long.csv` (alphabetical by tool).

## 4. Field mapping

### 4.1 Participant entry (minimal format)

| Field | Value |
|---|---|
| `_id` | `PerMedCoE:CBM2026_<challenge>_<participant>_P` |
| `community_id` | `OEBC009` |
| `challenge_id` | challenge label |
| `type` | `participant` |
| `participant_id` | participant label (section 3) |
| `datalink.uri` | GitHub link to the tool's result file at the data commit (`source_file` of results_long.csv); where a result comes from two files (BioDynaMo impulse: positions and speeds), the link is to their folder, with `attrs: ["archive"]` |
| `datalink.status` | `ok` if the file exists in the commit (checked with `git cat-file`), otherwise `missing`. The links resolve on GitHub only once the commit is pushed (Q9) |
| `datalink.validation_date` | time of conversion |

### 4.2 Assessment entry (minimal format)

| Field | Value |
|---|---|
| `_id` | `PerMedCoE:CBM2026_<challenge>_<metric>_<participant>_A` |
| `community_id`, `challenge_id`, `participant_id`, `type` | as above, `type: assessment` |
| `metrics.metric_id` | metric id of `portal/build/metrics.yaml` (for example `average_conc_end`), or `<metric>_dev` for the deviation |
| `metrics.value` | `value` (or `deviation`) of results_long.csv, as a float of the stored text; no `stderr` (the script gives none) |

Not carried (no field in the minimal format): unit, reference value, condition, time step, grid
spacing, output interval, settings, source row, status and known issues. The unit goes into the draft
Metrics record (`representation_hints.unit`); the reference values go into the metrics_reference
dataset; the rest stays on the portal (Q5).

### 4.3 Draft BDM records

| Record | Main fields |
|---|---|
| BenchmarkingEvent | `_id` `PerMedCoE:CBM2026`, name, `community_id` OEBC009, `bench_contact_ids`, `is_automated` false, `dates` creation and modification (conversion time; start and stop to be agreed, Q2), `url` the repository |
| Challenge | `_id`, `name` (test name, plus drag), `acronym` (label), `description` (test definition from `test_definitions.yaml`), `benchmarking_event_id`, `is_automated` false, `dates`, `challenge_contact_ids`, `metrics_categories` (assessment: the metrics of the challenge, no `tool_id`, Q6), `_metadata.level_2:challenge_id` |
| Metrics | `_id` `PerMedCoE:<metric>`, `title`, `description` (definition), `formal_definition` (formula), `metrics_contact_ids`, `links` (the summary script at the commit), `representation_hints` `{unit, preferred_direction: "none"}`, `_metadata.level_2:metric_id`. `preferred_direction` is our own key (representation_hints is free-form); OpenEBench does not read it (Q10) |
| public_reference Dataset | link to the analytical CSV, the experimental file, or the lines of `table1_summary.py` that solve the extended Hertz ODE; no reference for builtin_pushing |
| metrics_reference Dataset | inline `reference_values`: participant, metric, reference value, unit, reference type and note, from results_long.csv (the reference can depend on the run, for example the analytical value at the last sample of that run) |

## 5. What is excluded, and why

`out/excluded.csv` lists every results_long.csv row that is not exported, with the reason:

| Reason | Rows (default) | Effect |
|---|---|---|
| `not submitted` (Chaste extended Hertz at drags 0.01 and 0.1) | 10 | no entry; the portal shows "not submitted" |
| `known issue` (open or to-confirm issue that affects the value) | 68 | not exported by default, because an assessment entry has no field for a caveat and the value would appear without it. With `--include-known-issues` they are exported (`out_with_known_issues/`) |

With the default, the extended Hertz challenges at 0.01 and 0.1 N s/m have no participant, the
1 N s/m challenge has only Chaste, and Chaste is missing from external_impulse and builtin_pushing.
This is the main decision for you (Q11).

## 6. Validation

`convert.py` validates every output and writes `out/validation.md`:

- BDM 1.0.7 schemas (draft-07) for the event, challenges, metrics and reference datasets: pass.
- Level-2 minimal schema (draft 2019-09) for the consolidated file, as a whole and entry by entry,
  and for each aggregation entry: pass.
- The custom keywords of these schemas (`primary_key`, `unique`, `index`, `join_keys`,
  `foreign_keys`) are not standard JSON Schema; python-jsonschema ignores them, so convert.py checks
  what they express itself (unique ids, assessments joined to participants and to the challenge list,
  unique (challenge, participant, metric), metrics in `available_metrics`, foreign keys between the
  drafts, known contacts and tool ids): pass.
- Every exported value equals results_long.csv, and every row is either exported or listed as
  excluded: pass.
- No `optimization` field anywhere: pass.
- Level-2 submission form for the config template: fails, as expected, on the fields only
  OpenEBench or you can fill (benchmarking event id, contact e-mails); listed in section 7.

The official validator named by the level-2 README (`ext-json-validate` from
python-extended-json-schema-validator) is not installed and was not run, so the custom keywords have
not been checked by OpenEBench's own tool (Q12). A negative test (a string value, a duplicate
participant, an unknown participant, an id starting with OEB, an unknown contact, an optimisation
field) was caught by the checks.

Rerun:

```bash
python portal/openebench/convert.py
python portal/openebench/convert.py --include-known-issues --out portal/openebench/out_with_known_issues
```

Requires PyYAML and jsonschema 4.18 or later (for `referencing`).

## 7. Fields that cannot be filled, as questions

**For you**

- **Q1.** A new benchmarking event (`PerMedCoE:CBM2026`, proposed name "Benchmark of off-lattice
  centre-based models (CBMs): unit tests and monolayer growth use case"), or reuse of
  OEBE0090000001 "PerMedCoE Community Benchmark 2022-07-14" (benchmark_stop 2025-10-14, no
  datasets)? And what to do with the 2022 resource-usage records under OEBE0090000000?
- **Q2.** Event and challenge dates (benchmark start and stop, public date). [DATE TO CONFIRM]
- **Q4.** Reaction-diffusion: one participant per run (19 per test, as now), or only the finest run
  of each tool (5 per test), with the other runs left to the portal?
- **Q5.** Is it acceptable that units, settings and conditions exist only in the Metrics records and
  on the portal, not next to each value?
- **Q8.** Contact e-mails for `data_contacts` (the level-2 form requires at least one per participant,
  registered in OpenEBench). I have not filled any.
- **Q9.** The participant links point to commit `12259596b`, which is not pushed. Push before any
  submission, or point the links to a release tag (for example a new Zenodo version)?
- **Q11.** Known-issue values: withhold them from OpenEBench until resolved (default), or export them
  (`--include-known-issues`)? Rule 7 (show known issues) and OpenEBench's lack of a caveat field pull
  in opposite directions.
- **Q13.** Data visibility: `public` (as now), or `community` until the manuscript is published?
- **Q14.** The older TiSim built-in pushing run (`TiSim_older_run`): export it, as now, or keep it on
  the portal only?

**For the OpenEBench team**

- **Q3.** Reuse the existing metrics OEBM0090000004 (CellVolume), 6 (VoxelConcentration),
  7 (CellDistance) and 8 (Velocity), or register the 44 metrics drafted here (33 metrics and 11
  deviations from a reference; the same set with or without the known-issue values)? Their ids once registered.
- **Q6.** Which Tool records the challenges' `metrics_categories` should name as the metrics tool:
  OEBT0090000003 "PerMedCoE MML benchmark metrics computator", or a record for
  `meta_test/table1_summary.py`? `workflow_oeb_id` in the config has the same question.
- **Q7.** Tool OEBT0090000002 is named BioDynaMo, but the 2022 datasets that use it say "Timothy".
  Is it the right record for BioDynaMo?
- **Q10.** Is there a field in BDM 1.0.x or in the level-2 metadata that states that a metric has no
  preferred direction, so that no viewer sorts by it?
- **Q12.** Will OpenEBench run `ext-json-validate` on these files, or should we?
- **Q15.** The benchmarking event id (`OEBE...`) to put in `config.json`, and the `level_2` labels
  on the challenge and metrics records once created.
- **Q16.** `data_storage_endpoint` (B2SHARE community or other) for the participant files, if
  OpenEBench needs a copy rather than the GitHub links.
- **Q17.** BDM 1.0.x requires `datalink.attrs` for a linked dataset, but none of its values
  (inline, compressed, archive, metalink, sums, curie) describes a single plain file. The drafts use
  `archive`, as the existing OEBC009 datasets do. Is that what OpenEBench expects?
