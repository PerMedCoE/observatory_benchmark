# Results portal of the off-lattice centre-based models (CBMs) benchmark

A static site that shows the benchmark results from the result files stored in this repository.
It opens from the file system (no server, no network request) and does not rank tools.

## Rebuild

From the repository root, with numpy, pandas, scipy, PyYAML and plotly installed
(`pip install -r meta_test/requirements.txt plotly==6.5.0`):

```bash
python portal/build/collect.py        # result files -> portal/data (tidy table, plot series, provenance)
python portal/build/check.py          # checks portal/data against an independent run of the summary script
python portal/build/build_site.py     # portal/data + portal/build/*.yaml -> portal/site
python portal/build/check_site.py     # links, values, alphabetical order, ranking vocabulary, wording
```

Open `portal/site/index.html` in a browser. Optional full-page screenshots (needs Chrome and the
Python package websocket-client): `python portal/build/screenshots.py`.

The workflow `.github/workflows/portal.yml` runs the four steps on every push and keeps the site as a
workflow artifact. It does not publish the site.

## Files

| Path | Content |
|---|---|
| `build/collect.py` | calls the functions of `meta_test/table1_summary.py`; writes `data/` |
| `build/check.py` | data checks (values, units, sources, settings citations, series) |
| `build/build_site.py` | writes `site/` |
| `build/check_site.py` | site checks |
| `build/screenshots.py` | headless-Chrome screenshots into `reports/screenshots/` |
| `build/metrics.yaml` | metric definitions |
| `build/settings.yaml` | settings declared by each tool, with file and line |
| `build/known_issues.yaml` | known issues |
| `build/test_definitions.yaml` | test definitions, parameters (with file and line), tool colours, plot layout |
| `build/site_assets/` | stylesheet and scripts of the site |
| `data/` | generated: `results_long.csv`, plot series, provenance, summary-script tables |
| `site/` | generated static site |
| `reports/` | phase reports, check outputs, screenshots |
