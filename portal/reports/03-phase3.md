# Phase 3: OpenEBench mapping and converter

Data commit `12259596b`. Nothing uploaded, sent or committed.

## Files

| Path | Content |
|---|---|
| `portal/openebench/mapping.md` | route, entities, ids, field mapping, exclusions, validation, 17 questions (Q1 to Q17) |
| `portal/openebench/visualisation-conflicts.md` | eight conflicts (V1 to V8) between OpenEBench's plots and the no-ranking rules |
| `portal/openebench/convert.py` | converter and validator |
| `portal/openebench/out/` | default output (known-issue values withheld) |
| `portal/openebench/out_with_known_issues/` | the same with `--include-known-issues` |
| `portal/reports/recon/openebench_raw/l2_*` | level-2 schema, submission form schema, naming conventions and two examples, fetched at commit `77c8ba52` (each with a `.txt` holding the URL) |

Output of the default run:

| File | Content |
|---|---|
| `consolidated_minimal.json` | 59 participant entries, 551 assessment entries (values and deviations), 7 challenge lists |
| `aggregation_proposal.json` | 7 aggregation entries (aggregation-data-series, one bar-plot per metric, no optimisation field); not for upload (V1, V2) |
| `bdm/benchmarking_event.json`, `bdm/challenges.json`, `bdm/metrics.json`, `bdm/reference_datasets.json` | draft BDM 1.0.7 records: 1 event, 7 challenges, 44 metrics (33 metrics and 11 deviations), 12 reference datasets |
| `submission_config_template.json` | config for the level-2 tool, 27 participants mapped to the five OEBT009 tool ids |
| `excluded.csv` | 78 rows: 10 not submitted, 68 known issue |
| `validation.md` | validation results |

With `--include-known-issues`: 73 participants, 657 assessments, 9 challenges, 16 reference datasets,
10 rows excluded (not submitted only).

## Mapping in brief

- One benchmarking event (new, proposed `PerMedCoE:CBM2026`); one challenge per test, with the extended
  Hertz test split into three challenges, one per drag (nine in all).
- Participant = one tool in one challenge; for reaction-diffusion, one run of one tool (19 per test).
- Assessment = one metric value; a second assessment `<metric>_dev` carries the deviation from the
  reference where the summary script defines one, so the distance to the reference can be plotted.
- References: a public_reference dataset links to the analytical or experimental file (or to the
  lines of `table1_summary.py` that solve the extended Hertz ODE); a metrics_reference dataset holds
  the reference value of each metric for each participant.
- Ids are community-set original ids following the level-2 naming conventions; only the community,
  tool and contact ids are existing OpenEBench ids.

## Validation

| Check | Result |
|---|---|
| BDM 1.0.7 schemas: event, 7 challenges, 44 metrics, 12 reference datasets | pass |
| Level-2 minimal schema: consolidated file as one array, 617 entries one by one, 7 aggregation entries | pass |
| Custom keywords checked by convert.py (unique ids, participant joins, unique assessments, available metrics, foreign keys between drafts, contacts, tool ids, labels) | pass |
| Every exported value equals results_long.csv; every row exported or listed as excluded | pass |
| No optimisation field in any output | pass |
| Level-2 submission form for the config template | fails as expected: empty benchmarking event id (pattern `OEBE...`) and empty contact e-mails (27 participants) |

The same checks pass for `out_with_known_issues/`. A negative test (string value, duplicate
participant, unknown participant, id starting with OEB, unknown contact, an optimisation field) was
reported by the checks. The official extended validator (`ext-json-validate`) was not installed or
run.

## Discrepancies and corrections

1. **Metric count.** `portal/build/metrics.yaml` defines 33 metrics, not 32 as I wrote in the Phase 1
   report and message. The files were right; the count I quoted was wrong.
2. **Datalink attrs.** BDM 1.0.x requires `attrs` on a linked dataset, but no allowed value describes a
   single plain file; the drafts use `archive`, as the existing OEBC009 datasets do (Q17).
3. **Participant links** point to commit `12259596b`, which is not on GitHub; `status: ok` means only
   that the file exists in that commit locally (Q9).
4. **Challenge descriptions** reuse the test definitions of the portal and so carry five
   "[TO CONFIRM ...]" notes; they should be settled before the drafts are sent.

## Decisions needed from you

The most consequential:

1. **Q11, known-issue values.** Default: withheld. Then the extended Hertz challenges at 0.01 and
   0.1 N s/m are empty, the 1 N s/m challenge has only Chaste, and Chaste is missing from the external
   impulse and built-in pushing challenges. Exporting them puts values on OpenEBench without their
   caveat (V6).
2. **Q1, event.** A new event, or reuse of OEBE0090000001 (ended 2025-10-14, empty)?
3. **Q4, reaction-diffusion participants.** Every run (19 per test) or the finest run per tool (5)?
4. **Q9, links.** Push the branch, or tie the links to a release tag or Zenodo version?
5. **Q13, visibility.** `public` or `community` until publication?

The others (Q2, Q5, Q8, Q14) and the questions for the OpenEBench team (Q3, Q6, Q7, Q10, Q12, Q15,
Q16, Q17) are in `mapping.md`, section 7. They and the conflicts V1 to V8 are the material for the
Phase 4 request.
