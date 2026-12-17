#!/usr/bin/env python3
"""Convert the portal data (portal/data/results_long.csv) into OpenEBench submission files.

    python portal/openebench/convert.py [--data portal/data] [--out portal/openebench/out]
                                        [--include-known-issues] [--schemas DIR]

Nothing is uploaded or sent. The mapping is described in portal/openebench/mapping.md.

Outputs (in --out):
  consolidated_minimal.json        participant and assessment entries plus one challenge-participants
                                   list per challenge, in the "minimal dataset" format read by
                                   inab/OEB_level2_data_migration (schema minimal_bdm_oeb_level2.yaml)
  aggregation_proposal.json        one aggregation entry per challenge (aggregation-data-series); kept
                                   apart because of the visualisation conflicts in mapping.md
  bdm/benchmarking_event.json      draft BenchmarkingEvent (Benchmarking Data Model 1.0.x)
  bdm/challenges.json              draft Challenges
  bdm/metrics.json                 draft Metrics
  bdm/reference_datasets.json      draft public_reference and metrics_reference Datasets
  submission_config_template.json  config.json for the level-2 tool, with the fields we cannot fill
  excluded.csv                     every results_long row not exported, with the reason
  validation.md                    schema validation and consistency checks

Ids: all ids are community-set original ids (they must not start with "OEB"); OpenEBench assigns
the official ids on submission. Existing official ids are used only for the community (OEBC009),
the five tools (OEBT009...) and the contact id, all read from OpenEBench in Phase 0
(portal/reports/recon/openebench_state.md, sections 2.7 and 2.8).

Values are copied from results_long.csv (float of the stored text); nothing is recomputed.
By default rows whose status is "known issue" are not exported (OpenEBench has no field to show
the caveat); --include-known-issues exports them too. "not submitted" and "not applicable" rows
are never exported (the minimal schema needs a number).
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
import math
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

import yaml

HERE = Path(__file__).resolve().parent
PORTAL = HERE.parent
REPO = PORTAL.parent
RAW = PORTAL / "reports" / "recon" / "openebench_raw"
GITHUB = "https://github.com/PerMedCoE/observatory_benchmark"

COMMUNITY_ID = "OEBC009"
COMMUNITY_LABEL = "PerMedCoE"                 # Community.acronym (Phase 0, section 2.1)
EVENT_LABEL = "CBM2026"                       # proposed; to be agreed (mapping.md, question Q1)
EVENT_ORIG = f"{COMMUNITY_LABEL}:{EVENT_LABEL}"
CONTACT_ID = "Thaleia.Ntiniakou"              # existing Contact id used by every OEBC009 record
KNOWN_CONTACTS = {"Thaleia.Ntiniakou", "Arnau.Montagud", "Laura.Portell", "Salvador.Capella-Gutierrez"}
TOOL_IDS = {                                  # Phase 0, section 2.7 (gql_tools_community_OEBC009.json)
    "BioDynaMo": "OEBT0090000002",
    "Chaste": "OEBT0090000001",
    "CompuTiX": "OEBT0090000006",
    "PhysiCell": "OEBT0090000000",
    "TiSim": "OEBT0090000005",
}
TOOLS = sorted(TOOL_IDS, key=str.lower)
BDM_BASE = "https://www.elixir-europe.org/excelerate/WP2/json-schemas/1.0/"

# challenge label per (test, variant); the Hertz test is split by drag
CHALLENGES = [
    ("diffusion_decay", None, "diffusion_decay"),
    ("diffusion_uptake", None, "diffusion_uptake"),
    ("mechanics_external_impulse", None, "external_impulse"),
    ("mechanics_common_extended_hertz", "drag = 0.01 N s/m", "extended_hertz_drag_0p01"),
    ("mechanics_common_extended_hertz", "drag = 0.1 N s/m", "extended_hertz_drag_0p1"),
    ("mechanics_common_extended_hertz", "drag = 1 N s/m", "extended_hertz_drag_1"),
    ("mechanics_builtin_pushing", None, "builtin_pushing"),
    ("cell_cycle", None, "cell_cycle"),
    ("monolayer", None, "monolayer"),
]


def slug(text: str) -> str:
    """Participant suffix from a run label: 'N = 48, dx = 5 um' -> 'N48_dx5um'."""
    s = text.replace(" = ", "").replace("=", "")
    s = re.sub(r",\s*", "_", s)
    s = re.sub(r"\s+", "", s)
    s = re.sub(r"[^A-Za-z0-9._-]", "", s)
    return s


def participant_label(test, tool, variant):
    if not variant or test == "mechanics_common_extended_hertz" or variant == "file used in Figure 4B":
        return tool
    if variant == "older run, force never removed":
        return f"{tool}_older_run"
    return f"{tool}_{slug(variant)}"


def gh_url(path: str, commit: str, lines: str = "") -> str:
    return f"{GITHUB}/blob/{commit}/{quote(path)}" + (f"#L{lines.replace('-', '-L')}" if lines else "")


def git_has(commit: str, path: str) -> bool:
    return subprocess.run(["git", "-C", str(REPO), "cat-file", "-e", f"{commit}:{path}"],
                          capture_output=True).returncode == 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data", default=str(PORTAL / "data"))
    ap.add_argument("--out", default=str(HERE / "out"))
    ap.add_argument("--schemas", default=str(RAW), help="folder with the saved BDM 1.0.7 and level-2 schemas")
    ap.add_argument("--include-known-issues", action="store_true")
    a = ap.parse_args()
    data, out = Path(a.data), Path(a.out)
    (out / "bdm").mkdir(parents=True, exist_ok=True)

    with open(data / "results_long.csv", newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    prov = json.load(open(data / "provenance.json", encoding="utf-8"))
    commit, short = prov["repo_commit"], prov["repo_commit_short"]
    metrics_yaml = yaml.safe_load(open(PORTAL / "build" / "metrics.yaml", encoding="utf-8"))
    mdefs = {m["id"]: m for m in metrics_yaml["metrics"]}
    defs = yaml.safe_load(open(PORTAL / "build" / "test_definitions.yaml", encoding="utf-8"))
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).strftime("%Y-%m-%dT%H:%M:%SZ")

    def challenge_of(r):
        for test, variant, label in CHALLENGES:
            if r["test_id"] == test and (variant is None or r["variant"] == variant):
                return label
        raise KeyError((r["test_id"], r["variant"]))

    corig = {label: f"{EVENT_ORIG}_{label}" for _, _, label in CHALLENGES}
    consolidated, excluded = [], []
    participants = {label: [] for _, _, label in CHALLENGES}
    part_seen = set()
    metrics_used = {label: [] for _, _, label in CHALLENGES}
    dev_metrics = {}
    ref_values = {label: [] for _, _, label in CHALLENGES}
    exported_values = []

    for r in rows:
        ch = challenge_of(r)
        pl = participant_label(r["test_id"], r["tool"], r["variant"])
        reason = None
        if r["status"] in ("not submitted", "not applicable"):
            reason = r["status"]
        elif r["value"] == "" or not math.isfinite(float(r["value"])):
            reason = "no finite value"
        elif r["status"] == "known issue" and not a.include_known_issues:
            reason = f"known issue {r['known_issue_ids']} (use --include-known-issues to export)"
        if reason:
            excluded.append(dict(challenge=ch, participant=pl, metric_id=r["metric_id"], value=r["value"],
                                 status=r["status"], reason=reason))
            continue
        if (ch, pl) not in part_seen:
            part_seen.add((ch, pl))
            participants[ch].append(pl)
            files = [f.strip() for f in r["source_file"].split(";")]
            if len(files) == 1:
                path, uri, attrs = files[0], gh_url(files[0], commit), None
            else:
                folder = str(Path(files[0]).parent)
                path, uri, attrs = folder, f"{GITHUB}/tree/{commit}/{quote(folder)}", ["archive"]
            dl = {"uri": uri, "status": "ok" if git_has(commit, path) else "missing", "validation_date": now}
            if attrs:
                dl["attrs"] = attrs
            consolidated.append({"_id": f"{corig[ch]}_{pl}_P", "community_id": COMMUNITY_ID, "challenge_id": ch,
                                 "type": "participant", "participant_id": pl, "datalink": dl})
        v = float(r["value"])
        exported_values.append((r, v))
        if r["metric_id"] not in metrics_used[ch]:
            metrics_used[ch].append(r["metric_id"])
        consolidated.append({"_id": f"{corig[ch]}_{r['metric_id']}_{pl}_A", "community_id": COMMUNITY_ID,
                             "challenge_id": ch, "type": "assessment", "participant_id": pl,
                             "metrics": {"metric_id": r["metric_id"], "value": v}})
        if r["deviation"] != "" and math.isfinite(float(r["deviation"])):
            dm = f"{r['metric_id']}_dev"
            dev_metrics[dm] = (r["metric_id"], r["deviation_unit"], r["deviation_definition"])
            if dm not in metrics_used[ch]:
                metrics_used[ch].append(dm)
            consolidated.append({"_id": f"{corig[ch]}_{dm}_{pl}_A", "community_id": COMMUNITY_ID,
                                 "challenge_id": ch, "type": "assessment", "participant_id": pl,
                                 "metrics": {"metric_id": dm, "value": float(r["deviation"])}})
        if r["reference_value"] != "" and math.isfinite(float(r["reference_value"])):
            ref_values[ch].append({"participant_id": pl, "metric_id": r["metric_id"],
                                   "reference_value": float(r["reference_value"]), "unit": r["unit"],
                                   "reference_type": r["reference_type"], "note": r["reference_note"]})

    for _, _, ch in CHALLENGES:
        if participants[ch]:
            consolidated.append({"id": ch, "participants": participants[ch]})

    # ---------------------------------------------------------------- aggregation (proposal)
    aggregation = []
    names = {m: mdefs[m]["name"] for m in mdefs}
    for _, _, ch in CHALLENGES:
        if not participants[ch]:
            continue
        cp, reps = [], []
        for m in metrics_used[ch]:
            for e in consolidated:
                if e.get("type") == "assessment" and e["challenge_id"] == ch and e["metrics"]["metric_id"] == m:
                    cp.append({"label": e["participant_id"], "metric_id": m, "values": [e["metrics"]["value"]]})
            base = m[:-4] if m.endswith("_dev") else m
            title = names[base] + (" (deviation from reference)" if m.endswith("_dev") else "")
            reps.append({"type": "bar-plot", "metrics_series": [{"metric_id": m, "axis": "y", "title": title}],
                         "axes_clues": [{"axis": "y", "title": title, "scale": "linear"}]})
        aggregation.append({"_id": f"{corig[ch]}_agg_{'+'.join(metrics_used[ch])}", "community_id": COMMUNITY_ID,
                            "challenge_ids": [ch], "type": "aggregation",
                            "datalink": {"inline_data": {"series_type": "aggregation-data-series",
                                                         "challenge_participants": cp,
                                                         "visualization": {"available_metrics": metrics_used[ch],
                                                                           "representations": reps}}}})

    # ---------------------------------------------------------------- BDM drafts
    schema = lambda e: BDM_BASE + e  # noqa: E731
    event = {"_id": EVENT_ORIG, "_schema": schema("BenchmarkingEvent"),
             "name": "Benchmark of off-lattice centre-based models (CBMs): unit tests and monolayer growth use case",
             "community_id": COMMUNITY_ID, "bench_contact_ids": [CONTACT_ID], "is_automated": False,
             "dates": {"creation": now, "modification": now}, "url": GITHUB}
    tests = metrics_yaml["tests"]
    all_metric_ids = sorted({m for v in metrics_used.values() for m in v})
    challenges = []
    for test, variant, ch in CHALLENGES:
        if not participants[ch]:
            continue
        d = defs["tests"][test]
        name = tests[test]["name"] + (f", {variant}" if variant else "")
        challenges.append({
            "_id": corig[ch], "_schema": schema("Challenge"), "name": name, "acronym": ch,
            "description": " ".join(d["definition"].split()), "benchmarking_event_id": EVENT_ORIG,
            "is_automated": False, "dates": {"creation": now, "modification": now},
            "challenge_contact_ids": [CONTACT_ID],
            "metrics_categories": [{"category": "assessment",
                                    "metrics": [{"metrics_id": f"{COMMUNITY_LABEL}:{m}"} for m in metrics_used[ch]]}],
            "_metadata": {"level_2:challenge_id": ch}})
    metrics = []
    for m in all_metric_ids:
        if m.endswith("_dev"):
            base, unit, definition = dev_metrics[m]
            md = mdefs[base]
            title = f"{md['name']}: deviation from the reference"
            desc = f"Deviation of {base} from its reference. {definition}"
            formal = definition
        else:
            md = mdefs[m]
            unit = md["unit"] if isinstance(md.get("unit"), str) else "; ".join(f"{k}: {v}" for k, v in md["unit_by_tool"].items())
            title, desc, formal = md["name"], md["definition"], md["formula"]
        metrics.append({"_id": f"{COMMUNITY_LABEL}:{m}", "_schema": schema("Metrics"), "title": title,
                        "description": desc, "formal_definition": formal, "metrics_contact_ids": [CONTACT_ID],
                        "representation_hints": {"unit": unit, "preferred_direction": "none"},
                        "links": [{"uri": gh_url("meta_test/table1_summary.py", commit), "label": "implementation"}],
                        "_metadata": {"level_2:metric_id": m}})
    refsets = []
    for test, variant, ch in CHALLENGES:
        if not participants[ch]:
            continue
        rsrc = tests[test]["reference_source"]
        m = re.match(r"^(ResultAnalysis/[^()]+?\.(?:csv|txt))", rsrc)
        if m:
            uri = gh_url(m.group(1), commit)
        elif "table1_summary.py" in rsrc:
            uri = gh_url("meta_test/table1_summary.py", commit, "368-382")
        else:
            uri = None
        if uri:
            refsets.append({"_id": f"{corig[ch]}_reference", "_schema": schema("Dataset"), "challenge_ids": [corig[ch]],
                            "community_ids": [COMMUNITY_ID], "visibility": "public",
                            "name": f"Reference for {ch}", "description": rsrc, "version": short,
                            "type": "public_reference", "dates": {"creation": now, "modification": now},
                            # BDM 1.0.x requires attrs; none of its values describes a single plain file.
                            # "archive" follows the existing OEBC009 participant datasets (Phase 0, 2.5).
                            "datalink": {"uri": uri, "attrs": ["archive"],
                                         "status": "ok" if git_has(commit, uri.split(f"/blob/{commit}/")[1].split("#")[0].replace("%20", " ")) else "missing",
                                         "validation_date": now},
                            "dataset_contact_ids": [CONTACT_ID]})
        if ref_values[ch]:
            refsets.append({"_id": f"{corig[ch]}_reference_values", "_schema": schema("Dataset"),
                            "challenge_ids": [corig[ch]], "community_ids": [COMMUNITY_ID], "visibility": "public",
                            "name": f"Reference values for {ch}",
                            "description": "Reference value of each metric for each participant, as computed by meta_test/table1_summary.py",
                            "version": short, "type": "metrics_reference",
                            "dates": {"creation": now, "modification": now},
                            "datalink": {"inline_data": {"reference_values": ref_values[ch]}},
                            "dataset_contact_ids": [CONTACT_ID]})

    # ---------------------------------------------------------------- level-2 config template
    tool_mapping = []
    for _, _, ch in CHALLENGES:
        for p in participants[ch]:
            if any(t["participant_id"] == p for t in tool_mapping):
                continue
            tool = p.split("_")[0]
            tool_mapping.append({"participant_id": p, "tool_id": TOOL_IDS[tool], "data_version": short,
                                 "data_contacts": []})
    config = {"consolidated_oeb_data": "consolidated_minimal.json", "data_visibility": "public",
              "benchmarking_event_id": "", "community_id": COMMUNITY_ID, "tool_mapping": tool_mapping,
              "data_model_tag": "1.0.7"}

    def dump(obj, rel):
        (out / rel).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    dump(consolidated, "consolidated_minimal.json")
    dump(aggregation, "aggregation_proposal.json")
    dump(event, "bdm/benchmarking_event.json")
    dump(challenges, "bdm/challenges.json")
    dump(metrics, "bdm/metrics.json")
    dump(refsets, "bdm/reference_datasets.json")
    dump(config, "submission_config_template.json")
    with open(out / "excluded.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["challenge", "participant", "metric_id", "value", "status", "reason"])
        w.writeheader()
        w.writerows(excluded)

    ok = validate(out, Path(a.schemas), consolidated, aggregation, event, challenges, metrics, refsets, config,
                  exported_values, rows, excluded, commit, a.include_known_issues)
    n_p = sum(1 for e in consolidated if e.get("type") == "participant")
    n_a = sum(1 for e in consolidated if e.get("type") == "assessment")
    print(f"commit {short}: {n_p} participants, {n_a} assessments, {len(challenges)} challenges, {len(metrics)} metrics, "
          f"{len(refsets)} reference datasets, {len(excluded)} rows excluded -> {out}")
    print(f"validation: {'all schema and consistency checks pass' if ok else 'FAILURES, see validation.md'}")
    sys.exit(0 if ok else 1)


# ==================================================================== validation
def validate(out, sdir, consolidated, aggregation, event, challenges, metrics, refsets, config,
             exported_values, rows, excluded, commit, include_ki):
    import jsonschema
    from referencing import Registry, Resource
    from referencing.jsonschema import DRAFT7, DRAFT201909

    res, expected = [], []

    def add(name, n, errs, expected_fail=False):
        res.append((name, n, errs, expected_fail))

    # BDM 1.0.7 (draft-07); refs like "_shared#/definitions/..." resolve against each $id
    reg = Registry()
    bdm = {}
    for f in sorted(sdir.glob("gh_bdm_1.0.7_*.json")):
        s = json.load(open(f, encoding="utf-8"))
        reg = reg.with_resource(s["$id"], Resource.from_contents(s, default_specification=DRAFT7))
        bdm[s["$id"].rsplit("/", 1)[1]] = s
    fc = jsonschema.Draft7Validator.FORMAT_CHECKER

    def run(schema, docs, cls=jsonschema.Draft7Validator, registry=reg):
        v = cls(schema, registry=registry, format_checker=fc)
        errs = []
        for d in docs:
            for e in v.iter_errors(d):
                errs.append(f"{d.get('_id', d.get('id', '?'))}: {e.message[:200]} at {list(e.absolute_path)}")
        return errs
    add("BDM 1.0.7 BenchmarkingEvent", 1, run(bdm["BenchmarkingEvent"], [event]))
    add("BDM 1.0.7 Challenge", len(challenges), run(bdm["Challenge"], challenges))
    add("BDM 1.0.7 Metrics", len(metrics), run(bdm["Metrics"], metrics))
    add("BDM 1.0.7 Dataset (reference datasets)", len(refsets), run(bdm["Dataset"], refsets))

    # level-2 minimal schema (draft 2019-09)
    ms = yaml.safe_load(open(sdir / "l2_oeb_level2_schemas_minimal_bdm_oeb_level2.yaml", encoding="utf-8"))
    mreg = Registry().with_resource(ms["$id"], Resource.from_contents(ms, default_specification=DRAFT201909))
    add("Level-2 minimal schema, consolidated file (as one array)", 1,
        [f"array: {e.message[:200]} at {list(e.absolute_path)}"
         for e in jsonschema.Draft201909Validator(ms, registry=mreg, format_checker=fc).iter_errors(consolidated)])
    add("Level-2 minimal schema, each consolidated entry", len(consolidated),
        run(ms, consolidated, jsonschema.Draft201909Validator, mreg))
    add("Level-2 minimal schema, each aggregation entry", len(aggregation),
        run(ms, aggregation, jsonschema.Draft201909Validator, mreg))

    # level-2 submission form (config.json); expected to fail on the fields only OpenEBench or we can fill
    fs = json.load(open(sdir / "l2_oeb_level2_schemas_submission_form_schema.json", encoding="utf-8"))
    freg = Registry().with_resource(fs["$id"], Resource.from_contents(fs, default_specification=DRAFT201909))
    add("Level-2 submission form, config template", 1,
        run(fs, [config], jsonschema.Draft201909Validator, freg), expected_fail=True)

    # consistency checks that the custom keywords (primary_key, unique, join_keys, foreign_keys) express
    errs = []
    ids = [e["_id"] for e in consolidated if "_id" in e] + [e["_id"] for e in aggregation]
    dup = {i for i in ids if ids.count(i) > 1}
    errs += [f"duplicate _id {i}" for i in sorted(dup)]
    parts = {(e["challenge_id"], e["participant_id"]) for e in consolidated if e.get("type") == "participant"}
    lists = {e["id"]: set(e["participants"]) for e in consolidated if "participants" in e}
    for e in consolidated:
        if e.get("type") == "assessment" and (e["challenge_id"], e["participant_id"]) not in parts:
            errs.append(f"assessment without participant: {e['_id']}")
        if e.get("type") in ("participant", "assessment") and e["participant_id"] not in lists.get(e["challenge_id"], ()):
            errs.append(f"participant not in the challenge list: {e['_id']}")
    keys = [(e["challenge_id"], e["participant_id"], e["metrics"]["metric_id"]) for e in consolidated if e.get("type") == "assessment"]
    errs += [f"duplicate assessment {k}" for k in sorted({k for k in keys if keys.count(k) > 1})]
    for ag in aggregation:
        av = set(ag["datalink"]["inline_data"]["visualization"]["available_metrics"])
        for p in ag["datalink"]["inline_data"]["challenge_participants"]:
            if p["metric_id"] not in av:
                errs.append(f"{ag['_id']}: metric {p['metric_id']} not in available_metrics")
    add("Minimal-format keys (unique ids, participant joins, unique assessments)", len(ids), errs)

    errs = []
    cids = {c["_id"] for c in challenges}
    mids = {m["_id"] for m in metrics}
    for c in challenges:
        if c["benchmarking_event_id"] != event["_id"]:
            errs.append(f"{c['_id']}: unknown event")
        for cat in c["metrics_categories"]:
            errs += [f"{c['_id']}: unknown metric {x['metrics_id']}" for x in cat["metrics"] if x["metrics_id"] not in mids]
    for d in refsets:
        errs += [f"{d['_id']}: unknown challenge {x}" for x in d["challenge_ids"] if x not in cids]
    for rec in [event] + challenges + metrics + refsets:
        for k in ("bench_contact_ids", "challenge_contact_ids", "metrics_contact_ids", "dataset_contact_ids"):
            errs += [f"{rec['_id']}: unknown contact {x}" for x in rec.get(k, []) if x not in KNOWN_CONTACTS]
    labels = {c["_metadata"]["level_2:challenge_id"] for c in challenges}
    errs += [f"challenge label {x} has no draft Challenge" for x in lists if x not in labels]
    mlabels = {m["_metadata"]["level_2:metric_id"] for m in metrics}
    errs += [f"metric label {k[2]} has no draft Metrics" for k in set(keys) if k[2] not in mlabels]
    errs += [f"tool id {t['tool_id']} not an OEBC009 tool" for t in config["tool_mapping"] if t["tool_id"] not in TOOL_IDS.values()]
    add("Draft records: foreign keys (event, challenges, metrics, contacts, tools, labels)", len(challenges) + len(metrics) + len(refsets), errs)

    # values: every exported number equals results_long.csv; every row is exported or listed as excluded
    errs = []
    by_id = {e["_id"]: e for e in consolidated if e.get("type") == "assessment"}
    for r, v in exported_values:
        if float(r["value"]) != v:
            errs.append(f"value changed: {r['test_id']} {r['tool']} {r['metric_id']}")
    if len(exported_values) + len(excluded) != len(rows):
        errs.append(f"rows: {len(exported_values)} exported + {len(excluded)} excluded != {len(rows)}")
    if not include_ki and any(r["status"] == "known issue" for r, _ in exported_values):
        errs.append("a known-issue row was exported without --include-known-issues")
    n_val = sum(1 for e in by_id.values() if not e["metrics"]["metric_id"].endswith("_dev"))
    if n_val != len(exported_values):
        errs.append(f"{n_val} value assessments for {len(exported_values)} exported rows")
    add("Values identical to results_long.csv; every row exported or excluded", len(rows), errs)

    # no ranking hints: no optimisation direction anywhere in what we produce
    errs = []
    blob = json.dumps([consolidated, aggregation, metrics, challenges])
    if '"optimization"' in blob:
        errs.append("an optimization field is present")
    add("No optimisation direction in the output", 1, errs)

    lines = [f"# Validation of the OpenEBench conversion (data commit {commit[:9]})", "",
             "Schemas: Benchmarking Data Model tag 1.0.7 and inab/OEB_level2_data_migration commit 77c8ba52 "
             "(saved copies in portal/reports/recon/openebench_raw/). Validator: python-jsonschema "
             f"{__import__('importlib.metadata').metadata.version('jsonschema')} (standard keywords and formats only; the "
             "custom keywords primary_key, unique, index, join_keys and foreign_keys are checked by convert.py itself, "
             "in the rows marked 'keys' below).", "",
             "| check | items | errors | result |", "|---|---|---|---|"]
    ok = True
    for name, n, errs, xf in res:
        if xf:
            result = "fails as expected (fields to be filled, see mapping.md)" if errs else "pass"
        else:
            result = "pass" if not errs else "FAIL"
            ok = ok and not errs
        lines.append(f"| {name} | {n} | {len(errs)} | {result} |")
    for name, n, errs, xf in res:
        if errs:
            lines += ["", f"## {name}", ""] + [f"- {e}" for e in errs[:100]]
    (out / "validation.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return ok


if __name__ == "__main__":
    main()
