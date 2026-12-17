# Phase 2: static results portal

Data commit `12259596b` (branch `portal-openebench`, not pushed). Nothing committed.

## What was built

| Path | Content |
|---|---|
| `portal/site/` | the site, 13 pages, about 14 MB (plotly.js 4.8 MB, plot data about 8 MB, downloads) |
| `portal/build/build_site.py` | builds the site from `portal/data/` and the YAML files |
| `portal/build/test_definitions.yaml` | new: definitions, parameters with file:line, tool colours and markers, plot layout, "why the tools differ" texts |
| `portal/build/site_assets/` | `style.css`, `theme.js`, `portal.js` |
| `portal/build/check_site.py` | site checks (links, GitHub paths, local-only loading, values, order, ranking vocabulary, wording, parameter citations) |
| `portal/build/screenshots.py` | full-page screenshots through the Chrome DevTools protocol |
| `.github/workflows/portal.yml` | collect, check, build, check site; uploads the site as an artifact; no Pages |
| `portal/README.md` | rebuild commands |
| `portal/reports/02-site-check.md` | site check output |
| `portal/reports/screenshots/` | 39 screenshots: 13 pages x (desktop light, desktop dark, phone) |

Pages: Overview (provenance banner, no-ranking statement, seven test cards with per-tool status),
Tests (list), one page per test, Tools, Metrics and methods, Add a tool or a test, Downloads.

Each test page has: definition, parameters (each with the file and line that declares it), reference,
interactive plots, the convergence view for the two reaction-diffusion tests, the results table, "why
the tools differ", the settings table (with file and line), the metric definitions and the known issues
(fixed ones included).

## Plotting library

Plotly (plotly.js 3.3.0, MIT licence), copied into `site/assets/vendor/` from the Python plotly
package (6.5.0, already installed in `~/.local`; pinned in the workflow). Plotly was chosen over
Vega-Lite because it gives SVG and PNG export, log axes, zoom and hover in a single local file with no
compilation step, and its figures are plain JSON that a Python script can write; Vega-Lite needs three
libraries (vega, vega-lite, vega-embed) that are not available locally and would have to be downloaded.
Quarto would add a separate toolchain (not installed) without adding anything the pages need. No file
was downloaded.

## Design decisions

- Tool colours and markers are those of the manuscript figures (`ResultAnalysis/figure_style.py:51-63`,
  Okabe-Ito). Each tool also has its own line style, so colour is never the only cue.
- References are black (analytical: dashed line; experimental: open circles, as in `figure_style.py`).
  In the dark theme the reference is light grey `#e0e0e0`, because black is invisible on a dark
  background. This departs from "black or dark grey"; tell me if you prefer otherwise.
- None of the seven notebooks uses a log scale, so all plots are linear by default, with log x and log y
  boxes. The convergence view is not a manuscript figure; it is log-log by default.
- Reaction-diffusion plots show the finest run of each tool (the script's fixed choice, not chosen by
  error) and offer all resolutions, coarser runs drawn fainter.
- Results tables: rows in the stored order (alphabetical by tool; for reaction-diffusion from coarse to
  fine grid). Values to 6 significant figures; the exact stored value is in the cell's `data-value` and
  in the CSV. Cells affected by an open or to-confirm issue are shaded and carry the issue number; other
  issues are listed once per row.
- Exported SVG and PNG always use a white background and dark text, whatever the page theme.
- The theme follows the system ("auto"), with a button for light or dark; the choice is kept in the
  browser only.
- Links to repository files point to GitHub at the data commit, with line anchors.

## Verification

1. **Clean clone.** `git clone` of commit `12259596b` into a scratch folder, `portal/build/` copied in,
   then collect, check, build and check site (39 s). `results_long.csv`, all 81 series and the summary
   script tables are byte-identical to the working copy; `provenance.json` differs only in the build
   time. check.py: all checks pass (645, 119, 454, 125, 133, 80, 16, 129, 3).
2. **check_site.py** (`02-site-check.md`), all pass:

   | check | passed |
   |---|---|
   | internal links and anchors | 575 |
   | GitHub links: path exists at the commit | 125 |
   | scripts and stylesheets loaded from the site itself | 47 |
   | every value in the results tables equals results_long.csv, and every row is shown | 454 |
   | alphabetical order (tables, chips, plot series) | 36 |
   | ranking vocabulary, sortable tables, sort calls in scripts | 15 |
   | no em-dash or en-dash, no American spellings | 13 |
   | test parameters found at their cited line | 27 |

   Negative test on a corrupted copy (one changed value, "best" in a sentence, a broken anchor, two rows
   swapped, an em-dash, "centered"): every fault was reported.
3. **No ranking.** No page sorts tools by a value: rows, chips, legends and series are in alphabetical
   order (checked), there is no sortable table and the site scripts contain no sort call. Plotly
   legends cannot be clicked (visibility is changed with the tool boxes), and hover shows the nearest
   point only. The words "rank" and "ranking" appear only inside the explicit no-ranking statements.
4. **Screenshots** (`portal/reports/screenshots/`): every page at 1280 px light and dark and at 390 px
   (phone emulation). No page is wider than the viewport. Headless Chrome cannot make a window narrower
   than 500 px, so the phone views use device emulation through the DevTools protocol.

## Points for you

1. **GitHub links will not resolve yet.** They point to commit `12259596b`, which is only on your local
   branch. check_site.py confirms each path exists in that commit locally. They work once the branch
   is pushed (I have not pushed).
2. **Should `portal/site/` be committed?** It is 14 MB and fully generated. I suggest not committing it
   (the workflow rebuilds it) and adding `portal/site/` to a `.gitignore`. Nothing is changed yet.
3. **New discrepancy:** the decay analytical script has a default end time of 3 min
   (`ResultAnalysis/analytical_solutions/diffusion/Decay/plot_analytical.py:20`) and the uptake one
   7 min (`.../Cellsatcenter/plot_analytical.py:20`), while the stored analytical values run to 10 min
   (`:23`, `--sample-tend`). The end time of the test is marked [TO CONFIRM] on both pages.
4. Test parameters come from the analytical scripts and `table1_summary.py`; each page says they are
   to be checked against Supplementary Table S1. Boundary conditions, the representation of the point
   sinks, the built-in contact protocol, cell-cycle durations and monolayer initial conditions are
   marked [TO CONFIRM].
5. The Tools page gives version, folder, home page (from the README), participation and issues, but no
   description of each tool's modelling approach; that is marked as to be written with the developers.
6. "Add a tool or a test" marks seven steps "to be agreed" (contact route, common output format,
   colour of a sixth tool, reviewers, baseline versioning, approval of tests, minimum number of tools).
7. The Phase 1 points are still open: the status of the Chaste Hertz rows at 1 N s/m (shown "ok"), and
   the display precision (now 6 significant figures).
