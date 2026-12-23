"""Likelihood properties, the gradient block and failures on ``profiling-summary@3``."""

import copy
import json
import re

import pytest
from conftest import SHA_A, fixture_doc
from test_freeze import LENS
from test_ingest import _decisions
from test_script_timings import DATA, NOW, _snapshot

from pulse import (
    ORGAN_ROOT,
    board,
    catalogue,
    freeze,
    gradients,
    ingest,
    properties,
    setup_browser,
    summary,
)

V3 = ("profiling-summary", 3)


def _example(heading):
    """The JSON example REFERENCE.md gives under a bold heading."""
    text = (ORGAN_ROOT / "REFERENCE.md").read_text()
    start = next(m.start() for m in re.finditer(rf"^\*\*{heading}\*\* \(", text, re.M))
    return json.loads(re.search(r"```json\n(.*?)```", text[start:], re.S).group(1))


@pytest.fixture
def v3():
    return fixture_doc("setup_summary_v3.json")


@pytest.fixture
def live():
    return fixture_doc("v3_live_gradient.json")


def _add(doc, record):
    doc["records"].append(record)
    counts = catalogue.lifecycle_counts(doc)
    doc["coverage"]["observed"].update(
        records=len(doc["records"]), current=counts["current"], superseded=counts["superseded"]
    )
    return record


def _property_record(doc, **changes):
    record = copy.deepcopy(doc["records"][3])
    for key in ("resources", "projected_node_throughput", "estimated_12_core"):
        record.pop(key, None)
    block = _example("Likelihood properties")
    record.update(
        id="properties",
        measurement="properties",
        metric="probes_recorded",
        unit="dimensionless",
        values={"probes_recorded": len(block["probes"])},
        day_zero=None,
        properties=block,
    )
    record.update(changes)
    return record


def _failure():
    return _example("Failures")


def _set(target, path, value):
    for key in path[:-1]:
        target = target[key]
    if value is KeyError:
        del target[path[-1]]
    else:
        target[path[-1]] = value


def _refused(doc, needle):
    outcome, errors = summary.classify(doc, V3)
    assert outcome == "invalid"
    assert any(needle in e for e in errors), errors


# ---------------------------------------------------------------- unchanged ---


def test_committed_captures_and_frozen_snapshots_still_validate():
    capture = json.loads((ORGAN_ROOT / "snapshots/lens.json").read_text())["summary"]
    assert summary.classify(capture, V3) == ("ok", [])
    assert any("gradient" in r for r in capture["records"])
    ok, problems = freeze.verify(ORGAN_ROOT, ORGAN_ROOT)
    assert problems == [] and len(ok) >= 2


def test_every_live_gradient_block_shape_validates(live):
    assert summary.classify(live, V3) == ("ok", [])
    assert sum("gradient" in r for r in live["records"]) == 10
    # The block has never been required.
    live["records"][1].pop("gradient")
    assert summary.classify(live, V3) == ("ok", [])


def test_frozen_gradient_blocks_validate():
    snap = json.loads((ORGAN_ROOT / "snapshots/day_zero_gradient/lens.json").read_text())
    check = catalogue._Check()
    for record in snap["records"]:
        catalogue._gradient(check, record["gradient"], record["id"])
    assert snap["records"] and check.errors == []


# ----------------------------------------------------------------- identity ---


def test_one_evidence_row_per_likelihood_and_instrument(v3):
    runtime = v3["records"][3]
    prop = _property_record(v3, host_class="local_laptop", setup_id="other")
    assert catalogue.row_key(runtime) == catalogue.row_key(prop)
    assert catalogue.row_key(v3["records"][0]) == catalogue.row_key(runtime)
    # Same compute setup, different likelihood or instrument: a different row.
    for change in (
        {"instrument": "ao"},
        {"likelihood": {"dataset_type": "imaging", "variant": "mge"}},
    ):
        assert catalogue.row_key({**runtime, **change}) != catalogue.row_key(runtime)
    assert catalogue.row_key(_failure()) == catalogue.row_key(
        {**_failure(), "measurement": "runtime"}
    )
    assert catalogue.row_key({"likelihood": None})


# --------------------------------------------------------------- properties ---


def test_a_property_record_validates_and_two_current_ones_do_not(v3):
    _add(v3, _property_record(v3))
    assert summary.classify(v3, V3) == ("ok", [])
    _add(v3, _property_record(v3, id="again"))
    _refused(v3, "second current record 'again'")


@pytest.mark.parametrize("host", ["local_laptop", "local_gpu"])
def test_only_property_records_may_be_current_on_a_small_machine(v3, host):
    _add(v3, _property_record(v3, host_class=host))
    assert summary.classify(v3, V3) == ("ok", [])
    for measurement in ("runtime", "breakdown", "gradient", "compile"):
        doc = fixture_doc("setup_summary_v3.json")
        row = copy.deepcopy(doc["records"][3])
        row.pop("projected_node_throughput", None)
        row.update(id="small", host_class=host, measurement=measurement)
        _add(doc, row)
        _refused(doc, "is never current")


@pytest.mark.parametrize(
    "path,value,needle",
    [
        (("properties",), KeyError, "properties: must be an object"),
        (("properties",), [], "properties: must be an object"),
        (("properties", "probes"), {}, "non-empty object of named probes"),
        (("properties", "probes"), KeyError, "non-empty object of named probes"),
        (("properties", "points"), KeyError, "points: must be a list"),
        (("properties", "points", 0, "description"), "", "description"),
        (("properties", "points", 0, "values"), {"x": "1"}, "finite parameter values"),
        (("properties", "parameterisation"), KeyError, "parameterisation: must be an object"),
        (("properties", "parameterisation", "n_parameters"), None, "without an unknowns reason"),
        (("properties", "score"), 0.9, "unknown field(s) ['score']"),
        (("properties", "probes", "repeatability", "score"), 1, "unknown field(s) ['score']"),
        (("overall_score",), 0.9, "no overall score"),
        (("day_zero",), "2026.10.16.2", "never joins a frozen baseline"),
        (("values", "probes_recorded"), 2, "only value is the number of probes"),
        (("values", "quality"), 1.0, "only value is the number of probes"),
        (("unit",), "s", ".unit"),
        (("properties", "probes", "repeatability"), None, "must be a probe object"),
        (("properties", "probes", "repeatability", "status"), "good", ".status"),
        (("properties", "probes", "repeatability", "status"), "failed", ".reason"),
        (("properties", "probes", "repeatability", "status"), "inconclusive", ".reason"),
        (("properties", "probes", "hessian", "reason"), KeyError, ".reason"),
        (("properties", "probes", "hessian", "status"), "unsupported", None),
        (("properties", "probes", "hessian", "value"), 0.0, "carries no measurement"),
        (("properties", "probes", "repeatability", "expectation"), KeyError, "expectation"),
        (("properties", "probes", "repeatability", "expectation"), "failed", ".expectation"),
        (("properties", "probes", "repeatability", "point"), KeyError, "missing point"),
        (("properties", "probes", "repeatability", "point"), "truth", "unknown reference"),
        (("properties", "probes", "repeatability", "metric"), KeyError, ".metric"),
        (("properties", "probes", "repeatability", "unit"), KeyError, ".unit"),
        (("properties", "probes", "repeatability", "value"), None, "without an unknowns reason"),
        (("properties", "probes", "repeatability", "value"), float("nan"), "value"),
        (("properties", "probes", "repeatability", "value"), -1.0, None),
        (("properties", "probes", "repeatability", "uncertainty"), -1.0, "uncertainty"),
        (("properties", "probes", "repeatability", "tolerance"), -1.0, "tolerance"),
        (("properties", "probes", "repeatability", "threshold_id"), "", "threshold_id"),
        (("properties", "probes", "repeatability", "evidence"), KeyError, "evidence"),
        (("properties", "probes", "finite_over_prior", "counts"), KeyError, "needs a value"),
        (("properties", "probes", "finite_over_prior", "counts", "rejected"), KeyError, "rejected"),
        (("properties", "probes", "finite_over_prior", "counts", "failures"), -1, "failures"),
        (("properties", "probes", "finite_over_prior", "counts", "failures"), 250, "exceed"),
        (("properties", "probes", "finite_over_prior", "counts", "jumps"), 1.5, "jumps"),
        (("properties", "probes", "finite_over_prior", "counts", "jumps"), 4, None),
    ],
)
def test_property_blocks_are_checked(v3, path, value, needle):
    record = _add(v3, _property_record(v3))
    _set(record, path, value)
    if needle is None:
        assert summary.classify(v3, V3) == ("ok", [])
    else:
        _refused(v3, needle)


@pytest.mark.parametrize("name", ["overall_score", "score", "Overall", "qualityScore"])
def test_no_probe_metric_or_count_is_named_as_a_score(v3, name):
    record = _add(v3, _property_record(v3))
    clean = record["properties"]
    for path, value in (
        (("probes", name), clean["probes"]["repeatability"]),
        (("probes", "repeatability", "metric"), name),
        (("probes", "finite_over_prior", "counts", name), 1),
    ):
        record["properties"] = copy.deepcopy(clean)
        _set(record["properties"], path, value)
        record["values"] = {"probes_recorded": len(record["properties"]["probes"])}
        _refused(v3, "no overall score")


def test_unknown_probe_numbers_carry_a_reason_and_points_are_unique(v3):
    record = _add(v3, _property_record(v3))
    probe = record["properties"]["probes"]["repeatability"]
    probe.update(status="inconclusive", reason="overflow", value=None, unknowns={"value": "inf"})
    assert summary.classify(v3, V3) == ("ok", [])
    probe["status"] = "failed"
    _refused(v3, "needs a value")
    probe["status"] = "inconclusive"
    record["properties"]["points"] *= 2
    _refused(v3, "duplicate id 'prior_median'")


def test_property_and_gradient_blocks_stay_on_their_own_records(v3, live):
    v3["records"][0]["properties"] = _example("Likelihood properties")
    _refused(v3, "only properties records set it")
    live["records"][0]["gradient"] = live["records"][1]["gradient"]
    _refused(live, "only gradient records set it")


# ----------------------------------------------------------------- gradient ---


@pytest.mark.parametrize(
    "changes,needle",
    [
        ({"grad_over_forward": -1.0}, "grad_over_forward"),
        ({"grad_over_forward": "2x"}, "grad_over_forward"),
        ({"grad_over_forward_vmap": 0}, "grad_over_forward_vmap"),
        ({"fd_max_rel_error": -1e-9}, "fd_max_rel_error"),
        ({"fd_max_rel_error": float("inf")}, "fd_max_rel_error"),
        ({"fd_tolerance": None}, "fd_tolerance"),
        ({"n_parameters": 0}, "n_parameters"),
        ({"n_parameters": True}, "n_parameters"),
        ({"finite": 1}, "finite: must be a boolean"),
        ({"finite": False}, "cannot pass"),
        ({"fd_status": "ok"}, "fd_status"),
        ({"fd_status": "fail"}, "is a hazard"),
        ({"fd_h_h2_status": None}, "fd_h_h2_status"),
        ({"fd_rule": "h"}, "fd_rule"),
        ({"fd_sweep_classes": ["agree", "smooth"]}, "fd_sweep_classes[1]"),
        ({"fd_sweep_classes": ["agree", "zero", "agree"]}, "every direction in class agree"),
        ({"fd_sweep_classes": []}, "every direction in class agree"),
        ({"fd_sweep_classes": None}, "step_sweep lists its classes"),
        ({"hazard": True}, "exactly when hazard_reasons"),
        ({"hazard_reasons": ["slow"]}, "exactly when hazard_reasons"),
        ({"hazard_reasons": "slow"}, "list of non-empty strings"),
        ({"fd_rule": "h_h2_richardson"}, "only the step_sweep rule"),
        (
            {"fd_rule": "h_h2_richardson", "fd_sweep_classes": None, "fd_h_h2_status": "fail"},
            "must equal fd_h_h2_status",
        ),
        # Valid: a version-1 witness, a costly pass, and nulls the producer writes.
        ({"fd_rule": "h_h2_richardson", "fd_sweep_classes": None}, None),
        ({"hazard": True, "hazard_reasons": ["11.6x the forward call"]}, None),
        ({"grad_over_forward_vmap": None, "fd_max_rel_error": None, "n_parameters": None}, None),
    ],
)
def test_gradient_blocks_are_checked(live, changes, needle):
    record = next(
        r for r in live["records"] if r.get("gradient", {}).get("fd_h_h2_status") == "pass"
    )
    clean = {"fd_status": "pass", "hazard": False, "hazard_reasons": []}
    record["gradient"].update({**clean, **changes})
    if needle is None:
        assert summary.classify(live, V3) == ("ok", [])
    else:
        _refused(live, needle)


@pytest.mark.parametrize("key", ["finite", "fd_status", "fd_sweep_classes", "n_parameters"])
def test_a_gradient_block_missing_a_field_is_refused(live, key):
    live["records"][1]["gradient"].pop(key)
    _refused(live, key)


@pytest.mark.parametrize(
    "changes,needle",
    [
        ({}, None),
        ({"status": "passed"}, "agrees in every direction"),
        ({"reason": None}, ".reason"),
        ({"smallest_spacing": 0}, "smallest_spacing"),
        ({"noise_floor": -1.0}, "noise_floor"),
        ({"noise_floor": None}, "without an unknowns reason"),
        ({"noise_floor": None, "unknowns": {"noise_floor": "no repeat"}}, None),
        ({"directions": []}, "must not be empty"),
        ({"directions": [{"forward_slope": 1.0, "backward_slope": 1.0}]}, "missing agree"),
        ({"directions": [{"forward_slope": "a", "backward_slope": 1, "agree": True}]}, "forward"),
        ({"status": "unsupported"}, "carries no measurement"),
        ({"score": 1}, "unknown field(s) ['score']"),
    ],
)
def test_gradient_continuity_is_optional_and_checked(live, changes, needle):
    block = {**_example("Gradient block"), **changes}
    live["records"][1]["gradient"]["continuity"] = block
    if needle is None:
        assert summary.classify(live, V3) == ("ok", [])
    else:
        _refused(live, needle)


def test_continuity_may_say_not_measured(live):
    block = {"status": "not_measured", "reason": "witness version 2"}
    live["records"][1]["gradient"]["continuity"] = block
    assert summary.classify(live, V3) == ("ok", [])


FIRST, SECOND = range(2)


def _two_points(doc, *changes, **block):
    """The live gradient record with REFERENCE.md's two points, changed by ``(point, changes)``."""
    points = _example("Gradient points")
    for i, change in changes:
        points[i] = {k: v for k, v in {**points[i], **change}.items() if v is not ...}
    gradient = doc["records"][1]["gradient"]
    gradient.update(
        fd_status="fail",
        fd_sweep_classes=points[FIRST].get("sweep_classes") or [],
        finite=points[FIRST].get("finite"),
        hazard=True,
        hazard_reasons=["fails"],
        points=points,
    )
    gradient.pop("continuity", None)
    gradient.update(block)
    return gradient


AGREE = {"status": "pass", "sweep_classes": ["agree"] * 3, "causes": [None] * 3}
NAN = {"status": "fail", "finite": False, "sweep_classes": None, "causes": None}
UNCHECKED = {"status": "not_assessed", "finite": None, "sweep_classes": None, "causes": None}
WHY = {"reason": "No finite value"}


@pytest.mark.parametrize(
    "changes,block,needle",
    [
        ([], {}, None),
        ([(FIRST, AGREE)], {"fd_status": "pass"}, None),
        ([(FIRST, {**NAN, **WHY})], {"fd_h_h2_status": "fail"}, None),
        ([(FIRST, AGREE), (SECOND, {**NAN, **WHY})], {}, None),
        ([(FIRST, AGREE), (SECOND, {**UNCHECKED, **WHY})], {"fd_status": "not_assessed"}, None),
        ([(SECOND, {"continuity": {"status": "not_measured", "reason": "x"}})], {}, None),
        ([], {"fd_status": "not_assessed"}, "must be 'fail'"),
        ([(FIRST, AGREE)], {}, "must be 'pass'"),
        ([(FIRST, AGREE), (SECOND, {**NAN, **WHY})], {"fd_status": "pass"}, "must be 'fail'"),
        ([(FIRST, AGREE), (SECOND, {**UNCHECKED, **WHY})], {"fd_status": "pass"}, "not_assessed"),
        ([(SECOND, UNCHECKED)], {}, ".reason"),
        ([(SECOND, NAN)], {}, ".reason"),
        ([(SECOND, {**UNCHECKED, "finite": False, **WHY})], {}, "non-finite gradient fails"),
        ([(SECOND, {"finite": False})], {}, "is pass exactly when"),
        ([(SECOND, {"status": "fail", "finite": None, **WHY})], {}, "a fail needs"),
        ([(SECOND, {"status": "fail", **WHY})], {}, "a fail needs"),
        ([(SECOND, {**NAN, "finite": None, **WHY})], {}, "a fail needs"),
        ([(SECOND, {**NAN, "finite": True, **WHY})], {}, "a fail needs"),
        ([(FIRST, {"finite": None})], {"finite": None}, "a checked direction needs a gradient"),
        ([(SECOND, {"status": "not_assessed", **WHY})], {}, "no checked directions"),
        # Single precision: the gradient is finite and no direction was checked.
        (
            [(FIRST, {**UNCHECKED, "finite": True, **WHY}), (SECOND, {**UNCHECKED, **WHY})],
            {"fd_status": "not_assessed"},
            None,
        ),
        ([(SECOND, {"finite": None})], {}, "is pass exactly when"),
        ([(FIRST, {"status": "pass"})], {}, "is pass exactly when"),
        ([(FIRST, {"status": "not_assessed", **WHY})], {}, "no checked directions"),
        ([(FIRST, {"causes": [None] * 3})], {}, "one entry per direction"),
        ([(FIRST, {"causes": ["wrong_gradient"]})], {}, "one entry per direction"),
        ([(SECOND, {"causes": ["rough_function", None, None]})], {}, "one entry per direction"),
        ([(FIRST, {"causes": ["bug"] * 3})], {}, "causes[0]"),
        ([(SECOND, {"sweep_classes": [], "causes": []})], {}, "must be a non-empty list"),
        ([(SECOND, {"finite": ...})], {}, "missing finite"),
        ([(SECOND, {"description": ""})], {}, ".description"),
        ([(SECOND, {"id": "prior_medians"})], {}, "duplicate id"),
        ([(SECOND, {"score": 1})], {}, "unknown field(s) ['score']"),
        ([], {"points": []}, "non-empty list of points"),
        ([], {"points": "two"}, "points"),
        ([], {"fd_sweep_classes": ["agree"] * 3}, "describe the first of the points"),
        ([(FIRST, {**NAN, **WHY})], {"finite": True}, "describe the first of the points"),
        ([], {"continuity": {"status": "not_measured", "reason": "x"}}, "describe the first"),
        (
            [],
            {"fd_rule": "h_h2_richardson", "fd_sweep_classes": None, "fd_h_h2_status": "fail"},
            "only the step_sweep rule sets it",
        ),
    ],
)
def test_gradient_points_are_optional_and_checked(live, changes, block, needle):
    _two_points(live, *changes, **block)
    if needle is None:
        assert summary.classify(live, V3) == ("ok", [])
    else:
        _refused(live, needle)


# ----------------------------------------------------------------- failures ---


def test_a_failure_validates_and_covers_nothing(v3):
    before = catalogue.lifecycle_counts(v3), setup_browser.not_measured(v3)
    failure = _failure()
    cell = {k: failure[k] for k in catalogue.KEY_FIELDS} | {"class": "optimal"}
    v3["failures"] = [failure]
    assert summary.classify(v3, V3) == ("ok", [])
    assert (catalogue.lifecycle_counts(v3), setup_browser.not_measured(v3)) == before
    v3["planned_cells"].append(cell)
    v3["coverage"]["expected"]["cells"] += 1
    assert summary.classify(v3, V3) == ("ok", [])
    assert cell in setup_browser.not_measured(v3)


def test_duplicate_failures_are_refused(v3):
    v3["failures"] = [_failure(), {**_failure(), "reason": "timeout"}]
    _refused(v3, "duplicate failure")
    v3["failures"][1]["model_variant"] = "light_fixed"
    assert summary.classify(v3, V3) == ("ok", [])


def test_a_failure_may_sit_beside_a_superseded_record_but_not_a_current_one(v3):
    current = v3["records"][3]
    key = {k: current[k] for k in catalogue.CURRENT_KEY_FIELDS}
    v3["failures"] = [{**_failure(), **key}]
    _refused(v3, "is current on this key")
    v3["records"].remove(current)
    current.update(status="superseded", superseded_by=v3["records"][0]["id"], day_zero=None)
    _add(v3, current)
    assert summary.classify(v3, V3) == ("ok", [])


@pytest.mark.parametrize(
    "path,value,needle",
    [
        (("reason",), "oom", ".reason"),
        (("detail",), "", ".detail"),
        (("evidence",), KeyError, "evidence"),
        (("regime",), KeyError, ".regime"),
        (("instrument",), KeyError, ".instrument"),
        (("likelihood", "dataset_type"), "x", "dataset_type"),
        (("measurement",), "memory", ".measurement"),
        (("unknowns",), KeyError, "measured_at is null without"),
        (("release_pin",), KeyError, "missing release_pin"),
        (("measured_at",), "2026-11-02", "invalid measured_at"),
        (("run",), "cold", "only script_stages"),
        (("values",), {"s": 1.0}, "unknown field(s) ['values']"),
        (("status",), "current", "unknown field(s) ['status']"),
    ],
)
def test_malformed_failures_are_refused(v3, path, value, needle):
    v3["failures"] = [_failure()]
    _set(v3["failures"][0], path, value)
    _refused(v3, needle)


@pytest.mark.parametrize("bad", [None, {}, "x", [None]])
def test_failures_must_be_a_list_of_objects(v3, bad):
    v3["failures"] = bad
    _refused(v3, "failures")


# ------------------------------------------------------- freeze and the board ---


def _with_new_evidence(doc):
    """The same capture plus a property record, a planned property cell and a failure."""
    doc = copy.deepcopy(doc)
    record = _add(doc, _property_record(doc))
    cell = {k: record[k] for k in catalogue.KEY_FIELDS}
    doc["planned_cells"].append({**cell, "instrument": "euclid", "class": "optimal"})
    doc["coverage"]["expected"]["cells"] += 1
    doc["failures"] = [_failure()]
    assert summary.classify(doc, V3) == ("ok", [])
    return doc


def test_new_evidence_never_enters_a_frozen_baseline(v3, tmp_path):
    _decisions(tmp_path, ["fixture-designation"])

    def build(doc, measurement=None):
        snap = freeze.build(LENS, doc, b"", SHA_A, "day_zero", NOW, tmp_path, measurement)
        return {k: v for k, v in snap.items() if k != "source"}

    new = _with_new_evidence(v3)
    assert ingest.classify(new, V3, tmp_path) == ("ok", [])
    assert len(new["planned_cells"]) == len(v3["planned_cells"]) + 1
    assert build(new) == build(v3)
    with pytest.raises(freeze.FreezeError, match="exactly one day_zero tag"):
        build(new, "properties")


def _without_properties(page):
    """A rendered board less its property columns, their note and the Likelihood Properties section.

    Everything else, the at-a-glance speeds and gradient answers included, stays.
    """
    page = page.replace(properties.GLANCE_NOTE, "").replace(properties.GLANCE_EMPTY, "")
    if page.startswith("<!doctype"):
        assert properties.glance_head() in page
        page = page.replace(properties.glance_head(), "")
        page = re.sub(r'<td class="property">.*?</td>', "", page)
        start, end = '<h2 id="likelihood-properties">', '<h2 id="gradients">'
    else:
        lines = page.split("\n")
        first = lines.index(f"## {gradients.GLANCE_TITLE}")
        last = lines.index("## Profiling Timings")
        for i in range(first, last):
            if lines[i].startswith("|"):
                cells = re.split(r"(?<!\\)\|", lines[i])
                lines[i] = "|".join(cells[:5] + cells[8:])
        page = "\n".join(lines)
        start, end = f"## {properties.TITLE}", f"## {gradients.TITLE}"
    return page[: page.index(start)] + page[page.index(end) :]


def test_the_board_renders_unchanged_runtime_content(v3):
    old, new = _snapshot(v3), _snapshot(_with_new_evidence(v3))
    assert setup_browser.render(new) == setup_browser.render(old)
    assert setup_browser.markdown(new) == setup_browser.markdown(old)
    assert setup_browser.detail_pages(new, "?", "p") == setup_browser.detail_pages(old, "?", "p")
    # The gradient sections show the failed run. Without it, only the property columns
    # and Likelihood Properties, which show the property record, differ.
    assert "Failed: out of memory" in board.render_html([new], NOW, campaign_data=DATA)
    del new.doc["failures"]
    for render in (board.render_html, board.render_markdown):
        a, b = (render([s], NOW, campaign_data=DATA) for s in (old, new))
        assert a != b and _without_properties(a) == _without_properties(b)


def test_an_unqualified_property_record_moves_no_timing_total_or_state(v3):
    for record in v3["records"]:
        record["provenance"].update(qualified=True, has_provenance=True)
    v3["valid_until"] = "2099-01-01T00:00:00Z"
    new = _with_new_evidence(v3)
    new["records"][-1]["host_class"] = "local_laptop"
    new["records"][-1]["provenance"]["qualified"] = False
    new["records"][-1]["validation"]["status"] = "unreviewed"
    assert summary.classify(new, V3) == ("ok", [])
    a, b = _snapshot(v3), _snapshot(new)
    state = board.render_state([a], NOW, NOW)
    assert state["status"] == "green"
    assert board.render_state([b], NOW, NOW) == state
    assert board.qualification(b) == board.qualification(a)
    assert board.qualification(b).startswith("6/6 records")
    for total in (board.lifecycle, board.coverage, lambda s: board.counts([s])):
        assert total(b) == total(a)
    del new["failures"]  # shown by the gradient sections; the property record has its own
    for render in (board.render_html, board.render_markdown):
        with_it, without = (render([s], NOW, campaign_data=DATA) for s in (b, a))
        assert _without_properties(with_it) == _without_properties(without)
    # The validator and the receipt still count every record in the capture.
    assert ingest.lifecycle_counts(new)["current"] == ingest.lifecycle_counts(v3)["current"] + 1
    assert catalogue.timing_doc(v3) is v3


@pytest.mark.parametrize("value", [None, [], {}, True, 0, "", [[]], float("nan")])
def test_malformed_new_fields_return_errors_not_exceptions(v3, live, value):
    record = _property_record(v3)
    gradient = copy.deepcopy(live["records"][1])
    first = _two_points(live)["points"][0]
    gradient["gradient"] = copy.deepcopy(live["records"][1]["gradient"])
    first["continuity"] = gradient["gradient"]["continuity"] = _example("Gradient block")
    gradient["gradient"]["points"][0] = first
    doc = _with_new_evidence(v3)
    doc["records"][-1] = record

    def paths(obj, prefix=()):
        items = obj.items() if isinstance(obj, dict) else enumerate(obj)
        for key, child in items:
            yield (*prefix, key)
            if isinstance(child, dict | list):
                yield from paths(child, (*prefix, key))

    for root, block in (
        (("records", -1, "properties"), record["properties"]),
        (("records", 0, "gradient"), gradient["gradient"]),
        (("failures", 0), doc["failures"][0]),
    ):
        for path in paths(block):
            changed = copy.deepcopy(doc)
            changed["records"][0] = copy.deepcopy(gradient)
            _set(changed, (*root, *path), value)
            assert summary.classify(changed)[0] in ("ok", "invalid")
