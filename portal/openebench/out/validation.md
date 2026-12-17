# Validation of the OpenEBench conversion (data commit 12259596b)

Schemas: Benchmarking Data Model tag 1.0.7 and inab/OEB_level2_data_migration commit 77c8ba52 (saved copies in portal/reports/recon/openebench_raw/). Validator: python-jsonschema 4.23.0 (standard keywords and formats only; the custom keywords primary_key, unique, index, join_keys and foreign_keys are checked by convert.py itself, in the rows marked 'keys' below).

| check | items | errors | result |
|---|---|---|---|
| BDM 1.0.7 BenchmarkingEvent | 1 | 0 | pass |
| BDM 1.0.7 Challenge | 7 | 0 | pass |
| BDM 1.0.7 Metrics | 44 | 0 | pass |
| BDM 1.0.7 Dataset (reference datasets) | 12 | 0 | pass |
| Level-2 minimal schema, consolidated file (as one array) | 1 | 0 | pass |
| Level-2 minimal schema, each consolidated entry | 617 | 0 | pass |
| Level-2 minimal schema, each aggregation entry | 7 | 0 | pass |
| Level-2 submission form, config template | 1 | 28 | fails as expected (fields to be filled, see mapping.md) |
| Minimal-format keys (unique ids, participant joins, unique assessments) | 617 | 0 | pass |
| Draft records: foreign keys (event, challenges, metrics, contacts, tools, labels) | 63 | 0 | pass |
| Values identical to results_long.csv; every row exported or excluded | 454 | 0 | pass |
| No optimisation direction in the output | 1 | 0 | pass |

## Level-2 submission form, config template

- ?: '' does not match '^OEBE[0-9]{3}[A-Z0-9]{7}$' at ['benchmarking_event_id']
- ?: [] should be non-empty at ['tool_mapping', 0, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 1, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 2, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 3, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 4, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 5, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 6, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 7, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 8, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 9, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 10, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 11, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 12, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 13, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 14, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 15, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 16, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 17, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 18, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 19, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 20, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 21, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 22, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 23, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 24, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 25, 'data_contacts']
- ?: [] should be non-empty at ['tool_mapping', 26, 'data_contacts']
