# Visualisation conflicts between the benchmark and OpenEBench

The benchmark's rules for showing results: no ranking, no best tool, no quartile or cluster
classification, no default sort by score; tools in alphabetical order with fixed colours; every value
next to its reference; known issues shown. This note lists where OpenEBench's aggregation formats and
widgets conflict with those rules, as far as can be told without access to the live portal's widget
version (Phase 0, section 4.3). Sources: the level-2 minimal schema
(`minimal_bdm_oeb_level2.yaml`, `inab/OEB_level2_data_migration` commit `77c8ba52`) and the README and
code of `inab/oeb-widgets-graphs` (commit `d3e52f9a`), as read in Phase 0.

| # | OpenEBench feature | Conflict with the benchmark rules | What the converter does | What we would ask for |
|---|---|---|---|---|
| V1 | `optimization` on bar-plot (left, right, minimize, maximize; default **maximize**), on 2D-plot (corner; default **top-right**) and on data series (minimize, maximize; default **maximize**) | Every aggregation has a preferred direction, even when the field is left out (the schema default applies). None of our metrics is a score: a concentration, a time or a distance is not better when larger or smaller, and a signed deviation is best near zero, which no option expresses | Writes no `optimization` field anywhere and checks that none is present. The schema default still applies | A neutral value (for example `none`) that disables direction and the sort and classify controls |
| V2 | Bar-plot "Sort & Classify Data" (sorts and splits into quartiles); 2D-plot square or diagonal quartiles, K-means clustering and Pareto frontier | Quartile and cluster classification are exactly what the rules exclude. They are viewer choices (the default views are unsorted and unclassified), and no data field can switch them off | Nothing it can do in the data | A per-challenge or per-metric switch that removes these controls |
| V3 | No data-driven reference line or point on bar-plot or 2D-plot (only line-plot has a fixed random-classifier diagonal) | The reference (analytical, ODE or experimental) cannot be drawn next to the tool values, so the plot shows tools against each other rather than against the reference | Puts the reference values in a metrics_reference dataset and adds deviation metrics (`<metric>_dev`) so that the distance to the reference is itself plotted | A reference value per metric (or per participant and metric) drawn as a line or marker |
| V4 | Data series carry values only (`values: [v, e]`), with no x coordinate | The time courses (concentration, position, overlap, volume, diameter against time), which are the main figures of the manuscript and of the portal, cannot be represented | Not exported; the participant datalink points to the stored result file, and the portal keeps the plots | x values in data series, or a line-plot type with (x, y) pairs |
| V5 | No unit field in assessments or aggregations | Values are shown without units | Units are in the draft Metrics records (`representation_hints.unit`) and in the axis titles of the aggregation proposal | Units read from the Metrics record and shown on axes |
| V6 | No status or caveat field per value | A value affected by a known issue would appear without its caveat | Known-issue values are withheld by default (`--include-known-issues` to export them) | A note or flag per assessment, shown with the value |
| V7 | Participant order and colours are chosen by the widget | The rules fix alphabetical order and one colour per tool (manuscript palette, Okabe-Ito) | Participants are written in alphabetical order; colours cannot be set | Respect the order given in the data, and accept a colour per participant |
| V8 | Many participants per challenge for reaction-diffusion (19 runs) in one bar-plot | Not a rules conflict, but runs of different resolution are shown as if they were separate competitors | One participant per run (question Q4 in mapping.md) | Grouping of participants by tool |

Summary: the data can be made to carry no direction (V1, partly), but the widgets still offer sorting
and classification (V2), cannot show the reference (V3) or the time courses (V4), and have no place
for units or caveats (V5, V6). Until OpenEBench can switch off sorting and classification for a
challenge, `out/aggregation_proposal.json` should not be uploaded, and the community page on
OpenEBench could link to the results portal for the figures. These points become asks in the request
to the OpenEBench team (Phase 4).

Not verified: which widget package the production portal uses (`@inb/oeb-widgets` on the Nuxt 2 site,
or `@inb/oeb-widgets-graphs` on the Nuxt 3 one), and whether its behaviour matches the code read in
Phase 0. Whether `aggregation-data-series` with `bar-plot` representations is rendered by the
production portal at all is also unconfirmed.
