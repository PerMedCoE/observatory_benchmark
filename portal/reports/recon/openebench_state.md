# OpenEBench state for OEBC009 (PerMedCoE) and the current publication route

Reconnaissance date: 2026-11-27. Read-only: no account, no login, no form, no upload. Every raw response is in `openebench_raw/` next to this file; each raw file has a sibling `.txt` holding the exact URL or GraphQL query that produced it (for `gql_*.json` the sibling is `gql_*.txt`; for everything else it is `<file>.txt`).

Abbreviations: SciAPI = `https://openebench.bsc.es/api/scientific`; GQL = `POST SciAPI/graphql`; BDM = Benchmarking Data Model (`inab/benchmarking-data-model`); L2 = `inab/OEB_level2_data_migration`.

## 1. API surface actually observed

| Endpoint | Result | Raw file |
|---|---|---|
| `SciAPI/Community/OEBC009` (as given in the brief) | 404. The collection paths need a database prefix. | (not kept, empty body) |
| `SciAPI/` | HTML help page. States: "two endpoints: one for the production './staged' and another one for the sandbox './sandbox'". Lists GET/POST/PUT/PATCH/DELETE on `/{collection}` and `/{collection}/{id}`, POST with `?community_id=`. | `rest_api_index.html` |
| `SciAPI/public/{collection}[/{id}]` | 200, JSON or `text/uri-list` depending on `Accept`. This is the read endpoint that works anonymously. | `rest_public_*` |
| `SciAPI/staged/Community/OEBC009` | 200, byte-identical size to `public` (13325 bytes). | `rest_staged_Community_OEBC009.json` |
| `SciAPI/sandbox/`, `SciAPI/sandbox/Community` | 200, `[]` anonymously (sandbox is per user; no content visible without auth). | `rest_sandbox_*.json` |
| GQL `https://openebench.bsc.es/api/scientific/graphql` | Works with POST JSON. Introspection enabled. Query fields: `getCommunities, getBenchmarkingEvents, getChallenges, getDatasets, getTestActions, getMetrics, getTools, getContacts, getReferences` plus nested `benchmarkingEvents, challenges, datasets, test_actions, orig_id`. | `gql_introspection_*.json` |
| `SciAPI/public/Dataset` with `Accept: text/x-uri` | `https://raw.githubusercontent.com/inab/benchmarking-data-model/1.0.7/json-schemas/1.0.x/dataset.json` (the server pins BDM tag 1.0.7). The `application/schema+json` body equals that file (parsed JSON equal). | `rest_public_Dataset_schema_uri.txt`, `rest_public_Dataset_schema.json` |
| `https://openebench.bsc.es/sciapi/` | Returns the Nuxt front-end HTML, not an API. | (not kept) |
| `https://dev-openebench.bsc.es/` | 301 to `https://test-oeb1.openebench.bsc.es/`. That host has the same REST/GQL layout. | `test-oeb1_*` |

## 2. OEBC009 inventory (production, `public`)

### 2.1 Community record

Source: `SciAPI/public/Community/OEBC009` (`rest_public_Community_OEBC009.json`), confirmed by GQL `getCommunities` (`gql_community_OEBC009.json`).

- `_id`: OEBC009
- `name`: HPC/Exascale Centre of Excellence for Personalised Medicine in Europe
- `acronym`: PerMedCoE
- `status`: incubating
- `keywords`: ["Personalised Medicine", "Health"]
- `links`: MainSite `https://permedcoe.eu/observatory-2/`; `other` with comment `@logo` (inline base64 PNG data URI)
- `community_contact_ids`: Laura.Portell, Salvador.Capella-Gutierrez, Arnau.Montagud
- `references`, `reference_tools`: null
- `_schema`: `https://www.elixir-europe.org/excelerate/WP2/json-schemas/1.0/Community`
- `_metadata`: `{"project_spaces": true, "project:summary": "data:text/plain;base64,..."}`

`description` (verbatim):

> The EU-funded PerMedCoE project will provide an efficient and sustainable entry point to the new European High-Performance Computing (HPC) and exascale computing systems, in order to translate omics analyses into actionable models. The PerMedCoE community aims to organise a set of community-driven benchmarks of tools aimed at cell-level simulations: signalling pathways, metabolism and population of cells. These benchmarks will allow to vertebrate the community of the tools users and developers, simplify benchmarking of new tools by tool developers, provide good scenarios and metrics for tool comparison, and, as a result, offer the end-users a comprehensive view of the state of the field and a useful reference for choosing best tools for specific use cases.

`_metadata["project:summary"]` decoded (base64 Markdown; this is the text shown on the project page `https://openebench.bsc.es/projects/OEBC009`, which is a client-rendered Nuxt page so the page itself could not be read without JavaScript). Verbatim, except the contact e-mail address in the "Contact" paragraph is replaced by `[e-mail removed]`:

```markdown
# Open Benchmarking for Cell-Based Multiscale Models

A community-driven benchmark initiative for evaluating and comparing Center-based agent-Based Models (CBM) in biomedical applications.

### Overview

This repository contains the benchmark framework and results for comparing various cell-based multiscale models, specifically focusing on off-lattice center-based agent-based models (CBM). The initiative aims to establish standardized benchmarks for evaluating different CBM tools, similar to successful benchmarking efforts like CASP or the MICCAI's medical segmentation one.

### Participating Tools

The benchmark includes the following CBM tools:

*   [BioDynaMo](https://biodynamo.org/) 
*   [Chaste](https://www.cs.ox.ac.uk/chaste/) 
*   CompuTiX
*   [PhysiCell](http://physicell.org/)
*   TiSim

### Benchmark Tests

The repository includes several unit tests designed to evaluate different aspects of CBM implementations:

#### 1\. Diffusion Tests

*   Single-cell diffusion scenarios (\`diffusion\_single/\`)
*   Multiple-cell diffusion interactions (work in progress)

#### 2\. Mechanics Tests

*   Friction-based mechanics (\`mechanics\_friction/\`)
*   Pushing mechanics (\`mechanics\_pushing/\`)

#### 3\. Cell Cycle Tests

*   Fixed cell cycle simulations (\`fixed\_cell\_cycle/\`)
*   Stochastic cell cycle simulations (work in progress)

#### 4\. Growth Scenarios

*   Monolayer growth simulations (\`monolayer/\`)
*   Complex multi-cellular organization (work in progress)

### Repository Structure

(directory tree: Biodynamo/, Chaste/, CompuTiX/, PhysiCell/, Tisim/, experimental_data/, ResultAnalysis/)

Each tool's directory contains:

*   Source code for benchmark implementations (when available)
*   Results from benchmark runs
*   Tool-specific configuration files
*   Analysis and visualization scripts

### Experimental Data

The \`experimental\_data/\` directory contains reference datasets used for validation:  
\- 2D monolayer growth data from Bru et al. 1998  
\- Cell cycle volume dynamics measurements

### Result Analysis

The \`ResultAnalysis/\` directory provides:

*   Scripts for analyzing benchmark results
*   Comparative analysis across different tools
*   Ground truth data for validation
*   Visualization and plotting tools

### Getting Started

Each tool's directory contains specific instructions for running the benchmarks. Please refer to the individual README files in each directory for detailed setup and execution instructions.

### Contributing

This is a community-driven initiative, and contributions are welcome. Please contact the repository maintainers or create an issue to discuss potential contributions.

### Publications

This work is associated with the following publication:

*   Ntiniakou et al., "Open Benchmarking for Cell-Based Multiscale Models: Lessons from a Community Initiative", 2025, DOI:TBD

### License

Please refer to the LICENSE file of each tool for terms of use and distribution.

### Acknowledgments

This work is part of a collaborative effort to strengthen the computational biology simulation community and advance the development of Virtual Human Twins (VHT) in biomedical research.

### Contact

For questions or feedback about this benchmark initiative, please open an issue in this repository or send a mail to \[Arnau Montagud\](mailto:[e-mail removed]).

---

Initiative created and maintained as part of the \[PerMedCoE project\](https://permedcoe.eu/).
```

(The directory tree is summarised in one line above; the original is a box-drawing code block. Markdown escapes such as `\_` are present in the stored text as shown.)

Note: the test instance `test-oeb1.openebench.bsc.es` holds a different, much longer `project:summary` (56914 characters, titled "First technology observatory release and preliminary benchmarks", covering PhysiCell, MaBoSS, COBREXA, CellNOpt, CARNIVAL). Source: `test-oeb1_Community_OEBC009.json`. Production and test therefore diverge.

### 2.2 Benchmarking events

Source: GQL `getBenchmarkingEvents(community_id:"OEBC009")` (`gql_benchmarkingEvents_OEBC009.json`); REST `public/BenchmarkingEvent/{id}`; uri-list of all events contains exactly these two OEBE009 ids (`rest_public_BenchmarkingEvent_urilist.txt`).

| _id | name | orig_id | creation | modification | benchmark_start | benchmark_stop | contacts |
|---|---|---|---|---|---|---|---|
| OEBE0090000000 | PerMedCoE Preliminary Benchmark | PerMedCoE:2022-07-08 | 2022-07-08T00:00Z | 2022-07-08T14:00Z | 2022-07-08T05:00Z | 2022-07-08T02:00Z | Thaleia.Ntiniakou |
| OEBE0090000001 | PerMedCoE Community Benchmark 2022-07-14 | PerMedCoE:2022-07-14 | 2022-07-08T00:00Z | 2022-07-08T14:00Z | 2022-07-08T05:00Z | 2025-10-14T02:00Z | Thaleia.Ntiniakou |

Both: `is_automated` null, `url` null, `references` null, `public` date null, `_metadata` null. Observation: on OEBE0090000000 `benchmark_stop` is three hours before `benchmark_start`. The brief's expected ids and names are confirmed.

### 2.3 Challenges

Source: `gql_challenges_OEBE009000000{0,1}.json`, `rest_public_Challenge_OEBX009000000{0,1}.json`. The uri-list of all challenges contains exactly OEBX0090000000 and OEBX0090000001.

| _id | event | name | acronym | orig_id | url | dates (start / stop) |
|---|---|---|---|---|---|---|
| OEBX0090000000 | OEBE0090000000 | PerMedCoE Preliminary Benchmark | test | PerMedCoE:PerMedCoE:2022-07-08 | https://github.com/thalioo/openebenchjsons | 2022-07-08T05:00Z / 2022-07-08T02:00Z |
| OEBX0090000001 | OEBE0090000001 | PerMedCoE Community Benchmark of Multiscale Modelling tools | MMT | PerMedCoE:2022-07-14_MMT | https://github.com/thalioo/openebenchjsons | 2022-07-08T05:00Z / 2025-10-14T02:00Z |

Both: `is_automated` true, `description` null, `challenge_contact_ids` [Thaleia.Ntiniakou], `_metadata` null (so no `level_2:challenge_id` label, see section 4).

`metrics_categories`:

- OEBX0090000000: assessment = {OEBM0090000001 CPU, OEBM0090000002 Mem, OEBM0090000003 Power}, each paired with tool_id OEBT0090000000 (PhysiCell, not a metrics tool); aggregation = the same three pairs.
- OEBX0090000001: assessment = {OEBM0090000006 VoxelConcentration, OEBM0090000008 Velocity, OEBM0090000007 CellDistance, OEBM0090000004 CellVolume}, each with tool_id OEBT0090000003 (metrics computator); aggregation = {OEBM0090000005 results_aggregation} with tool_id OEBT0090000004 (metrics aggregator).

### 2.4 Metrics

Source: `gql_metrics_OEBM00900000NN.json` (by id; `getMetrics(community_id:"OEBC009")` returns `[]`, because Metrics records carry no community link). uri-list of all Metrics contains exactly these nine OEBM009 ids (`rest_public_Metrics_urilist.txt`); OEBM0090000009 does not exist.

| _id | orig_id | title | used in |
|---|---|---|---|
| OEBM0090000000 | PerMedCoE:CellCountScore | Cell Count | no challenge |
| OEBM0090000001 | PerMedCoE:CPU | CPU consumption | OEBX...0 |
| OEBM0090000002 | PerMedCoE:Mem | Percentage of memory usage | OEBX...0 |
| OEBM0090000003 | PerMedCoE:Power | Power Usage | OEBX...0 |
| OEBM0090000004 | PerMedCoE:CellVolume | Cell Volume | OEBX...1 |
| OEBM0090000005 | PerMedCoE:results_aggregation | PerMedCoE benchmark aggregation | OEBX...1 (aggregation) |
| OEBM0090000006 | PerMedCoE:VoxelConcentration | Concentration of central voxel | OEBX...1 |
| OEBM0090000007 | PerMedCoE:CellDistance | Cell Distance | OEBX...1 |
| OEBM0090000008 | PerMedCoE:Velocity | Cell Velocity | OEBX...1 |

All have `metrics_contact_ids` [Thaleia.Ntiniakou]; `representation_hints`, `execution_type`, `data_schemas`, `links`, `references`, `_metadata` all null.

### 2.5 Datasets

Source: `gql_datasets_challenge_OEBX0090000000.json` (42 records), `gql_datasets_challenge_OEBX0090000001.json` (0 records), `gql_datasets_community_OEBC009.json` (39 records; the 3 input datasets have `community_ids: null` and so do not appear under a community filter). The REST uri-list of all datasets contains 42 OEBD009 ids (`rest_public_Dataset_urilist.txt`), matching.

| challenge | input | metrics_reference | participant | assessment | aggregation | total |
|---|---|---|---|---|---|---|
| OEBX0090000000 (Preliminary) | 3 | 0 | 9 | 27 | 3 | 42 |
| OEBX0090000001 (Community 2022-07-14, MMT) | 0 | 0 | 0 | 0 | 0 | 0 |

All 42 are `visibility: public`, `version: "1"`, created 2022-07-08, contact Thaleia.Ntiniakou, `_metadata` null.

- Input (3): OEBD0090000000 "Physicell Configuration XML", OEBD0090000009 "Chast Configuration file", OEBD0090000001 "Timothy Configuration file". Datalinks point to `https://github.com/PerMedCoE/observatory_benchmark/blob/main/multiscale_benchmark/...`.
- Participant (9): 3 runs each of "Cells produced by Physicell" (tool OEBT0090000000), "Cells produced by Chaste" (OEBT0090000001), "Cells produced by Timothy" (OEBT0090000002). Datalinks are GitHub blob URLs (`multiscale_benchmark/...csv`) or the repository `https://github.com/thalioo/openebenchjsons`. Example OEBD0090000002: `depends_on: {tool_id: OEBT0090000000, rel_dataset_ids: [{dataset_id: OEBD0090000000}]}`, `datalink.uri: .../multiscale_benchmark/Physicell/data_21616975.csv`, `attrs: ["archive"]`, `status: ok`.
- Assessment (27): CPU, Mem and Power for each of the 9 runs, inline. Example OEBD009000000L "CPU Metric for Tool0-Physicell with Run 1": `depends_on: {tool_id: OEBT0090000000, metrics_id: OEBM0090000001, rel_dataset_ids: [OEBD0090000000, OEBD0090000002]}`, `datalink.inline_data: "{\"value\":98.55794118}"`.
- Aggregation (3): OEBD0090000013 CPU, OEBD0090000014 MEM, OEBD0090000015 Power. Example inline_data of OEBD0090000013 (stored as a JSON string):
  `{"challenge_participants":[{"metric_value":3.876176471,"tool_id":"Chaste Run1"}, ... ,{"metric_value":76.00684211,"tool_id":"Timothy Run3"}],"visualization":{"type":"bar-plot","metric":"The CPU usage is the percentage of time ..."}}`

Datalink reachability (`datalink_uri_status.txt`): of 10 distinct URIs, the `PerMedCoE/observatory_benchmark/.../multiscale_benchmark/...` ones returned 404 or 503 (503 is probably GitHub rate limiting, so not conclusive); only `https://github.com/thalioo/openebenchjsons` returned 200. In the local clone of PerMedCoE/observatory_benchmark, `multiscale_benchmark/` exists only in git history (commits d908b58d0, d459ec140), not in the current tree, so these links are effectively stale.

Data-quality observations (all from the raw files above):
- The "Timothy" participant and assessment datasets reference tool OEBT0090000002, whose Tool record is now named **BioDynaMo** (orig_id PerMedCoE:tool2). The aggregation labels still say "Timothy Run1..3". Either the tool record was repurposed or the datasets are mislabelled; cannot tell which from the API.
- Aggregation inline data uses key `tool_id` with free-text labels ("PhysiCell Run1"), whereas the current L2 minimal schema requires `participant_id` (section 4.2). It is an older shape.
- OEBD009000000G is named "CPU Metric for Tool1-Chaste with Run 3" but its orig_id ends `:MEM`; OEBD0090000012 is named "... Run 13". Assessment names for tool2 say "Tool1-Timothy" in some records.
- Metric values are resource usage figures (CPU percent, memory percent, Watts) from a preliminary technical test; none of the current scientific metrics (OEBM...4, 6, 7, 8) has any assessment dataset.

### 2.6 Test actions

GQL `getTestActions` filtered by challenge OEBX0090000000, OEBX0090000001 and by each tool OEBT0090000000..6 all return `[]` (`gql_testactions_*.json`). The REST uri-list of all 199,863 TestAction ids (`rest_public_TestAction_urilist.txt`) contains no `OEBA009*` id (prefix counts: OEBA001, 002, 003, 004, 005, 007, 008, 010, 011, 012, 013, 015, 016 only). **OEBC009 has zero TestActions.** This means the 42 datasets are not linked by TestEvent/MetricsEvent/AggregationEvent provenance records. Whether the portal can draw the OEBX0090000000 bar plots without TestActions was not verified (the project page is JavaScript-rendered).

### 2.7 Tools

Source: GQL `getTools(community_id:"OEBC009")` (`gql_tools_community_OEBC009.json`); REST uri-list contains exactly these seven OEBT009 ids.

| _id | name | orig_id | status | is_automated | registry_tool_id | reference | access link | `_metadata` |
|---|---|---|---|---|---|---|---|---|
| OEBT0090000000 | PhysiCell | PerMedCoE:tool0 | online | true | null | doi:10.1371/journal.pcbi.1005991 | https://github.com/MathCancer/PhysiCell | level_2:tool_label=Physicell |
| OEBT0090000001 | Chaste | PerMedCoE:tool1 | online | true | null | doi:10.1016/j.cpc.2009.07.019 | https://chaste.cs.ox.ac.uk/trac/wiki/GettingStarted | level_2:tool_label=Chaste |
| OEBT0090000002 | BioDynaMo | PerMedCoE:tool2 | online | true | null | doi:10.1093/bioinformatics/btab649 | https://www.biodynamo.org/ | level_2:tool_label=BioDynamo |
| OEBT0090000005 | TiSim | PerMedCoE:TiSim | online | true | null | doi:10.1073/pnas.0909374107 | https://multicellular_modelling.gitlabpages.inria.fr/group_webpage/tisim/ | level_2:tool_label=TiSim |
| OEBT0090000006 | CompuTiX | PerMedCoE:CompuTiX | online | true | null | doi:10.24407/KXP:1902121317 | https://hal.science/hal-04852174 | level_2:tool_label=CompuTiX |
| OEBT0090000003 | PerMedCoE MML benchmark metrics computator | PerMedCoE:MML_metrics_computator | unknown | false | null | none | about:blank | null |
| OEBT0090000004 | PerMedCoE MML benchmark metrics aggregator | PerMedCoE:MML_metrics_aggregator | unknown | false | null | none | about:blank | null |

All five simulators exist as OpenEBench scientific Tool entries. None has `registry_tool_id` set (no bio.tools cross-link). CompuTiX has an empty description. All `tool_contact_ids` = [Thaleia.Ntiniakou].

bio.tools (`https://bio.tools/api/tool/?q=NAME&format=json`, files `biotools_q_*.json`):

| Tool | bio.tools id | homepage in bio.tools |
|---|---|---|
| BioDynaMo | `biodynamo` | http://www.biodynamo.org |
| Chaste | `chaste` | http://www.cs.ox.ac.uk/chaste/ |
| CompuTiX | `computix` | https://gitlab.inria.fr/computix/computix |
| PhysiCell | `PhysiCell` (case as stored) | http://physicell.mathcancer.org |
| TiSim | `cellsys` (name "TiSim") | https://www.hoehme.com/software/tisim |

The OpenEBench technical-monitoring search (`https://openebench.bsc.es/monitor/rest/search?text=NAME`, files `monitor_search_*.json`) also lists entries for all five (`/monitor/tool/biodynamo`, `/chaste`, `/computix`, `/physicell`, `/cellsys`), imported from bio.tools. These are a different registry from the scientific Tool collection and are not linked to OEBT009 records.

### 2.8 Contacts

Ids referenced: Laura.Portell, Salvador.Capella-Gutierrez, Arnau.Montagud (community contacts) and Thaleia.Ntiniakou (all event, challenge, dataset, metric and tool contacts). All four ids appear in the anonymous `public/Contact` uri-list (`rest_public_Contact_urilist.txt`), but `public/Contact/{id}` returns 404 and GQL `getContacts` returns `[]` for every filter (including no filter), so Contact records (and hence `givenName`/`surname`/`contact_type`) are not publicly readable. The names in this report are only inferred from the id strings; not confirmed from records. No e-mail addresses were collected.

### 2.9 Do any current results exist?

No current results. The only result data on OpenEBench for OEBC009 are the 2022-07-08 preliminary resource-usage test (CPU, memory, power for PhysiCell, Chaste and "Timothy"/BioDynaMo, three runs each) under OEBX0090000000. The community benchmark challenge OEBX0090000001 (MMT, open until 2025-10-14) has no datasets of any type (not even input or metrics_reference), and there are no TestActions anywhere in OEBC009. Nothing corresponds to the current repository's unit tests (diffusion, mechanics, cell cycle, monolayer), and TiSim and CompuTiX have no datasets at all.

## 3. Benchmarking Data Model (schemas a converter must target)

Repository: `https://github.com/inab/benchmarking-data-model` (`gh_bdm_repo.json`, `gh_bdm_branches.json`, `gh_bdm_tags.json`). Default branch `master` at commit `42cc58f6a4fe1fd1cfb05b65e9c813f3040ff801` (same commit as branch `1.0.x`). Tags include 1.0.1 to 1.0.7 and 2.0.0 (also 2.0.0a0); branches include `2.0.x` (592731a4) and `1.1.x-future`.

**Version in production: 1.0.x, pinned to tag `1.0.7` (commit `a4716dccc525a550e18a744fbf04f789e5697985`).** Evidence: the server's own `text/x-uri` answer (section 1) and every stored record's `_schema` (`https://www.elixir-europe.org/excelerate/WP2/json-schemas/1.0/...`). The `1.0.x` directory on master is identical to tag 1.0.7 (`diff -r` empty). A 2.0.x model exists (ids `https://w3id.org/openebench/scientific-schemas/2.0/...`, `datalinks` plural, new `participant_assessments` dataset type, Challenge requires `participation_model` and `metrics_categories`, Contact uses `initial_community_id`), but no production record uses it. A converter should target 1.0.x today.

Schema files (raw copies `gh_bdm_1.0.7_*.json`, from `https://raw.githubusercontent.com/inab/benchmarking-data-model/1.0.7/json-schemas/1.0.x/<file>`):

| File | `$id` (the value a record's `_schema` must equal) | required |
|---|---|---|
| community.json | `https://www.elixir-europe.org/excelerate/WP2/json-schemas/1.0/Community` | _id, _schema, name, acronym, status, community_contact_ids |
| benchmarkingEvent.json | `.../1.0/BenchmarkingEvent` | _id, _schema, name, dates, community_id, bench_contact_ids |
| challenge.json | `.../1.0/Challenge` | _id, _schema, name, benchmarking_event_id, is_automated, dates, challenge_contact_ids |
| metrics.json | `.../1.0/Metrics` | _id, _schema, title, metrics_contact_ids |
| dataset.json | `.../1.0/Dataset` | _id, _schema, challenge_ids, visibility, name, version, type, dates, datalink, dataset_contact_ids |
| testAction.json | `.../1.0/TestAction` | _id, _schema, involved_datasets, challenge_id, test_contact_ids, dates |
| tool.json | `.../1.0/Tool` | _id, _schema, name, community_ids, is_automated, tool_contact_ids, status, tool_access |
| contact.json | `.../1.0/Contact` | _id, _schema, contact_type, email, community_id |
| reference.json | `.../1.0/Reference` | _id, _schema, title, bibliographic_ids |
| _shared.json, idsolv.json, schema.json | `.../1.0/_shared`, `.../1.0/idSolv`, `.../1.0/` | (helpers) |

Key enums (1.0.x): Dataset.type = public_reference, metrics_reference, input, participant, assessment, aggregation, other; Dataset.visibility = public, community, challenge, participant; `depends_on.rel_dataset_ids[].role` = dependency, superseded, report; Challenge `metrics_categories[].category` = aggregation, assessment; TestAction.action_type = SetupEvent, MetricsEvent, StatisticsEvent, AggregationEvent, TestEvent; TestAction `involved_datasets[].role` = incoming, outgoing, settings, unknown; TestAction.status = scheduled, sent, incomplete, complete, failed; Tool.status = unknown, online, offline, unmaintained; Community.status = abandoned, active, archived, incubating, unknown; Contact.contact_type = person, helpdesk, other.

Schema versus API mismatches noticed:
- Contact schema requires `community_id` (singular); the GraphQL `Contact` type exposes `community_ids` (plural). Not resolvable without a readable Contact record.
- The `metrics_categories[].metrics[].orig_id` field appears in GQL output but not in the stored REST record for OEBX0090000001; it seems to be computed by the GQL layer.

## 4. How a community publishes results today

### 4.1 Routes

Three routes are documented; they disagree in detail.

**(A) Level 1, through the VRE.** Docs page "Publish your data to OpenEBench" (`https://openebench.readthedocs.io/en/latest/how_to/participate/publish_oeb.html`, raw `rtd_how_to_participate_publish_oeb.html`; source `inab/oeb_general_docs` commit `3a56e83292779bb5cd717a05545e9f61bad8c8a5`, last commit 2025-04-09): a participant runs the community's benchmarking workflow in the VRE (`https://openebench.bsc.es/vre`), then uses "Publish/OEB/New Request"; the benchmarking-event manager approves. Preconditions stated there: the event must be active with a workflow in the VRE, the tool must be registered, the user needs at least the "contributor" role. Workflow structure (validation, metrics, consolidation; Nextflow + Docker; template `inab/TCGA_benchmarking_workflow`) is in `technical_references/4_benchmarking_workflows.html`. Setting up an event requires e-mailing the OpenEBench support team with a form and the workflow (`how_to/4_manage_events.html`: "currently there is no specific user interface to do it automatically and should be done by a member of the OpenBench support team").

**(B) REST, documented variant.** Same docs page, "Using the REST API": convert to BDM, validate, merge into one JSON array, `POST` to `SciAPI/sandbox/?community_id=...` with HTTP basic auth, then `POST SciAPI/execute/migrate?dryrun=false`. This text describes user/password basic auth.

**(C) Level 2 data migration (current tooling).** `inab/OEB_level2_data_migration` (default branch `master`, commit `77c8ba525ada78834704752cc88b7bfb3ace96cb`, 2026-07-31; README title "OEB_workflows_data_migration (BETA version)"). README describes it as an "Application used by community managers to migrate results of a benchmarking workflow (for instance, from [VRE]) to OpenEBench". Flow: minimal datasets (`results_example.json` shape) plus a `config.json` (`submission_form_schema.json`: `consolidated_oeb_data`, `data_visibility`, `benchmarking_event_id`, `community_id`, `tool_mapping[]` with `participant_id`/`tool_id`/`data_version`/`data_contacts`, `data_storage_endpoint` (B2SHARE), `workflow_oeb_id`) plus an `auth_config.json` (token from `authURI`/`clientId`/`user`/`pass`, or `-tk` token) -> `push_data_to_oeb.py` uplifts to full BDM, builds the TestActions, and submits to the sandbox -> `oeb-sandbox.py ... stage` promotes sandbox to staged. Prerequisites in the README: event, challenges, metrics and input/reference datasets already registered with OEB ids; challenge and metric ids mapped through `_metadata` keys (`level_2:challenge_id`, `level_2:metric_id`; tools via `level_2:participant_id`/`level_2:tool_label`, see `NAMING-CONVENTIONS.md`); the tool registered; and "the 'consolidated results' file should come from a pipeline that follows the OpenEBench Benchmarking Workflows Standards".

**Assessment of the current recommended route (inference, flagged as such):** For a community that already produces its own results outside the VRE, route C is the one actively maintained (last commit 2026-07-31, versus docs last changed 2025-04-09 and still showing the older basic-auth `execute/migrate` flow). It requires credentials for the submission API, which in practice means the OpenEBench team or a community manager account with a token. No public page says that third parties can self-serve; the event-management docs say registration is done by the OpenEBench team. I could not confirm whether `execute/migrate` is still live (not probed, as it is a write endpoint).

Implications for OEBC009 under route C: challenges and metrics have `_metadata: null`, so they lack the `level_2:challenge_id` and `level_2:metric_id` labels that L2 needs to map minimal datasets onto them; tools already carry `level_2:tool_label`. Challenge OEBX0090000001 has no input or metrics_reference datasets registered, which the README lists as prerequisites.

### 4.2 Minimal dataset shapes

Schema: `https://github.com/inab/OEB_level2_data_migration/blob/77c8ba525ada78834704752cc88b7bfb3ace96cb/oeb_level2/schemas/minimal_bdm_oeb_level2.yaml` (`$id: https://github.com/inab/benchmarking/minimal-json-schemas`). Validate with `ext-json-validate --iter-arrays --guess-schema` (README). The consolidated file is an array mixing four kinds of entry: participant, assessment, aggregation, and a challenge-participants list `{"id": <challenge label>, "participants": [...]}`.

Examples copied from `https://github.com/inab/OEB_level2_data_migration/blob/77c8ba525ada78834704752cc88b7bfb3ace96cb/minimal_dataset_examples/results_example.json` (QfO community; challenge list in the participant example shortened to two):

Participant (required: `_id, community_id, challenge_id (string or array), type, datalink{status, validation_date}, participant_id`):
```json
{"_id": "QfO:participant-17_P", "challenge_id": ["GO", "EC"], "community_id": "QfO",
 "datalink": {"attrs": ["archive"], "status": "ok", "validation_date": "2022-11-08T10:00:42+01:00"},
 "participant_id": "participant-17", "type": "participant"}
```

Assessment (required: `_id, community_id, challenge_id (string), type, participant_id`; `metrics` is `{metric_id, value[, stderr]}` or `{metric_id, values:[{v[,e]}] | [number]}`):
```json
{"_id": "QfO:EC_NR_ORTHOLOGS_participant-17_A", "challenge_id": "EC", "community_id": "QfO",
 "metrics": {"metric_id": "NR_ORTHOLOGS", "stderr": 0, "value": 252414},
 "participant_id": "participant-17", "type": "assessment"}
```

Aggregation, 2D-plot (from the same file, participants cut to one; required in inline_data: `challenge_participants[]{participant_id, metric_x, metric_y[, stderr_x, stderr_y]}` and `visualization{type:"2D-plot", x_axis, y_axis[, optimization]}`; entry needs `_id, challenge_ids[], community_id, type: "aggregation"`, optional `aggregation_metric_id`):
```json
{"_id": "QfO:SwissTrees_agg", "challenge_ids": ["SwissTrees"], "type": "aggregation",
 "datalink": {"inline_data": {
   "challenge_participants": [{"participant_id": "participant-6", "metric_x": 0.47656418, "metric_y": 0.93470499,
                               "stderr_x": 0.034336953, "stderr_y": 0.038162211}],
   "visualization": {"type": "2D-plot", "x_axis": "...", "y_axis": "...", "optimization": "top-right"}}}}
```
(the `x_axis`/`y_axis`/`community_id` values of this entry are not reproduced; see source).

Aggregation, bar-plot (per schema): `challenge_participants[]{participant_id, metric_value}`, `visualization{type:"bar-plot", metric[, optimization]}`.

Aggregation, data-series (newer, per schema and `https://github.com/inab/OEB_level2_data_migration/blob/77c8ba525ada78834704752cc88b7bfb3ace96cb/aggregation_examples/barplot-multiple-example.json`): `{"series_type": "aggregation-data-series", "challenge_participants": [{"label": "Tool_A", "metric_id": "TE", "values": [{"v": -3, "e": 0}]}, ...], "visualization": {"available_metrics": [...], "representations": [{"type": ..., "metrics_series": [{"metric_id", "optimization", "axis", "title"}], "axes_clues": [...]}]}, "labels": [...]}`.

### 4.3 Aggregation visualisation types

From the L2 minimal schema (same URL as 4.2):
- `2D-plot`: `optimization` one of top-left, top-right, bottom-left, bottom-right (default top-right).
- `bar-plot`: `optimization` one of left, right, minimize, maximize (default maximize).
- `aggregation-data-series` `representations[].type`: 2D-plot, box-plot, bar-plot, line-plot, radar-plot; per-series `optimization` minimize or maximize; `axes_clues[].scale` linear or log2; a legacy `box-plot` form with `optimization` and `axes_scale`.

Rendering components:
- Docs (`https://openebench.readthedocs.io/en/latest/technical_references/5_web_components.html`) still list only "three available visualization modes": 2D ScatterPlot, BarPlot, Benchmarking Event Summary Table.
- `inab/oeb-widgets-graphs` (npm `@inb/oeb-widgets-graphs` 1.2.0; commit `d3e52f9a9433fffd5988b0a69b7e9c217fae373f`, 2026-11-16) supports `bar-plot`, `2D-plot`, `box-plot`, `radar-plot`, `line-plot` (README `https://github.com/inab/oeb-widgets-graphs/blob/main/README.md`). Classification:
  - 2D-plot: "square quartiles, diagonal quartiles based on distance from the optimal corner, and K-means clustering", plus a Pareto frontier. In `src/scatter-plot.js` the view menu includes `noClassification: 'No Classification'`, and the initial state is that view (`viewDefault = true`). K-means needs at least four participants.
  - bar-plot: starts in raw order; "Sort & Classify Data" sorts and classifies into quartiles; `visualization.optimization: "minimize"` reverses the ranking.
  - box-plot: no quartile classification; sorting by median.
  - radar-plot: standard or normalised mode (per-metric `scale`, `unit`, `min`, `max`).
  - line-plot: diagonal "random-classifier" reference line shown by default, switched off with `inline_data.visualization.show_random_classifier: false`; also reads `inline_data.thresholds`.
- Can classification be switched off? Yes, but only as a viewer choice: 2D-plot defaults to "No Classification" and bar-plot defaults to unsorted, unclassified. No data field selects or forbids a classification.
- Can a reference line be shown? Only in line-plot (random-classifier diagonal). No data-driven reference line (for example an analytical or experimental reference value) is defined for bar-plot or 2D-plot in either the L2 schema or the widget code; the bar-plot draws only quartile separator lines.
- Which widget package the live portal uses is unconfirmed. `inab/openEBench-nuxt` (master, Nuxt 2; the live site's HTML carries Nuxt 2 markers) depends on `@inb/oeb-widgets ^1.1.0`, `@inb/oeb-classification-table ^1.4.0` and `@inb/oeb_visualizations ^0.1.3` (`gh_openEBench-nuxt_master_package.json`). `inab/openEBench-nuxt-v3` depends on `@inb/oeb-widgets-graphs ^1.0.9` (`gh_openEBench-nuxt-v3_main_package.json`). The feature list above is for oeb-widgets-graphs. The production portal may use the older `@inb/oeb-widgets` until the Nuxt 3 front-end ships.

## 5. Disagreements and things not confirmed

1. **REST paths:** the brief's `SciAPI/Community/OEBC009` form returns 404; the working form is `SciAPI/public/...` (or `staged/...`). `SciAPI/sciapi/` is not an API.
2. **Upload route:** the docs (2025-04) describe VRE publication and a basic-auth `sandbox` + `execute/migrate` REST flow. The L2 README (2026-07) describes a token-based `push_data_to_oeb.py` / `oeb-uploader.py` / `oeb-sandbox.py stage` flow. Which one OpenEBench currently expects for a community like OEBC009 is not stated anywhere I could read. Write endpoints were deliberately not probed.
3. **Visualisation docs versus code:** the docs list 3 modes; the schema and widgets support 5 plot types plus data series.
4. **Live portal widget version:** unconfirmed (section 4.3).
5. **Contacts:** names for Laura.Portell, Salvador.Capella-Gutierrez, Arnau.Montagud, Thaleia.Ntiniakou are inferred from ids only. Contact records are not publicly readable via REST (404) or GQL (empty).
6. **Tool OEBT0090000002 identity:** named BioDynaMo but every dataset using it is labelled "Timothy". Unresolved.
7. **Rendering of OEBX0090000000 results** on `https://openebench.bsc.es/projects/OEBC009` without TestActions: not verified (JS-rendered page, no browser used).
8. **Datalink reachability:** `PerMedCoE/observatory_benchmark/.../multiscale_benchmark/...` URLs gave 404 or 503; the 503s may be rate limiting. The directory is absent from the current repository tree.
9. **Test instance divergence:** `test-oeb1.openebench.bsc.es` (target of `dev-openebench.bsc.es`) has OEBC009 with a different project summary and no events, datasets or tools. Its role (staging versus stale copy) is not documented.
10. **`execute/migrate`** and the sandbox contents could not be checked without credentials.
11. Links for `how_to/participate/register_tool.html` referenced in the docs were not checked.
