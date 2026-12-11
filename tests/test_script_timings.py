"""``script_stages``: workspace script time, stage by stage, kept apart from likelihood cost."""

import copy
import re

import pytest
from conftest import SHA_A, fixture_doc

from pulse import board, catalogue, script_timings, summary

V3 = ("profiling-summary", 3)
NOW = "2026-10-02T00:00:00Z"
DATA = {"campaigns": [], "tasks": []}


@pytest.fixture
def doc():
    return fixture_doc("v3_script_stages.json")


def _script_records(doc):
    return [r for r in doc["records"] if r["measurement"] == "script_stages"]


def _snapshot(doc):
    from pulse.ingest import Snapshot
    from pulse.registry import Instance

    instance = Instance(
        "lens",
        "autolens_profiling",
        "dashboard/catalogue.json",
        "profiling-summary@3",
        "https://example.invalid",
        github="PyAutoLabs/autolens_profiling",
    )
    return Snapshot(instance, "ok", "remote", doc, SHA_A, NOW, refreshed_at=NOW)


def test_a_script_stages_record_validates(doc):
    assert summary.classify(doc, V3) == ("ok", [])
    assert "script_stages" in catalogue.MEASUREMENT_UNITS
    assert catalogue.lifecycle_counts(doc)["current"] == 7


def test_a_catalogue_without_script_stages_is_unchanged():
    old = fixture_doc("setup_summary_v3.json")
    assert summary.classify(old, V3) == ("ok", [])
    assert not [r for r in old["records"] if r.get("measurement") == "script_stages"]
    assert script_timings.rows(old) == []
    snapshot = _snapshot(old)
    assert script_timings.html_section(snapshot) == ""
    assert script_timings.TITLE not in board.render_html([snapshot], NOW, campaign_data=DATA)
    assert script_timings.TITLE.lower() not in board.render_markdown(
        [snapshot], NOW, campaign_data=DATA
    )


def test_run_kind_is_part_of_the_one_current_key(doc):
    cold = copy.deepcopy(_script_records(doc)[0])
    cold.update(id="cold", run="cold")
    doc["records"].append(cold)
    doc["coverage"]["observed"].update(records=11, current=8)
    assert summary.classify(doc, V3) == ("ok", [])
    clash = copy.deepcopy(cold)
    clash["id"] = "clash"
    doc["records"].append(clash)
    doc["coverage"]["observed"].update(records=12, current=9)
    assert any("second current record 'clash'" in e for e in summary.validate(doc))


@pytest.mark.parametrize(
    "path,value,needle",
    [
        (("run",), "warm", ".run"),
        (("metric",), "imports", "must be 'wall_s'"),
        (("unit",), "MiB", ".unit"),
        (("values", "wall_s"), -1.0, "values.wall_s"),
        (("values", "stages"), {}, "non-empty object"),
        (("values", "stages", "imports"), float("nan"), "finite, non-negative"),
        (("values", "stages", "imports"), -0.5, "finite, non-negative"),
        (("values", "extra"), 1.0, "exactly {wall_s, stages}"),
        (("script",), None, "script: must be an object"),
        (("script", "path"), "/home/user/scripts/cluster/simulator.py", "unsafe path"),
        (("script", "complete"), "yes", "must be a boolean"),
        (("script", "stage_status", "imports"), "partial", "stage_status.imports"),
        (("script", "stage_status", "figures"), "stopped_at_cap", "exactly the stages"),
        (("script", "untimed_gap_s"), -1, "untimed_gap_s"),
    ],
)
def test_bad_script_stages_records_are_refused(doc, path, value, needle):
    target = _script_records(doc)[0]
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    outcome, errors = summary.classify(doc, V3)
    assert outcome == "invalid"
    assert any(needle in e for e in errors), errors


def test_a_stopped_run_cannot_claim_to_be_complete(doc):
    stopped = next(r for r in _script_records(doc) if r["script"]["complete"] is False)
    stopped["script"]["complete"] = True
    assert any("no stopped or unreached stage" in e for e in summary.validate(doc))
    finished = _script_records(doc)[0]
    finished["script"]["complete"] = False
    assert any("names its stopped or unreached stage" in e for e in summary.validate(doc))


def test_run_and_script_blocks_belong_to_script_stages_only(doc):
    runtime = doc["records"][0]
    runtime["run"] = "cold"
    assert any("only script_stages records set it" in e for e in summary.validate(doc))
    runtime.pop("run")
    runtime["script"] = {"path": "x.py"}
    assert any("only script_stages records set it" in e for e in summary.validate(doc))


def test_laptop_script_rows_are_never_current(doc):
    laptop = next(r for r in _script_records(doc) if r["host_class"] == "local_laptop")
    laptop.update(status="current", superseded_by=None, run="cold", instrument="other")
    assert any("'local_laptop' is never current" in e for e in summary.validate(doc))


def test_board_renders_script_timings_apart_from_the_likelihood_table(doc):
    snapshot = _snapshot(doc)
    page = board.render_html([snapshot], NOW, campaign_data=DATA)
    section = re.search(r'<section class="script-timings".*?</section>', page, re.S)[0]
    lifecycle = re.search(
        r'<section class="setup-browser lifecycle-browser".*?</section>', page, re.S
    )[0]
    # The likelihood table shows runtime records only; script rows live in their own section.
    for record in _script_records(doc):
        assert record["id"] not in lifecycle
        assert f'data-record="{record["id"]}"' in section
    assert page.index('data-setup-browser="lens"') < page.index('data-script-timings="lens"')
    assert "<h3>Script timings</h3>" in section
    assert "not a likelihood cost" in section
    assert "likelihood cost" not in section.replace("not a likelihood cost", "")
    # Verbatim, rounded for display; a run the cap stopped is a lower bound with its stage named.
    assert "<b title='51.2 s'>51.2</b>" in section
    assert "&gt; 1855.2" in section
    assert "fit: stopped at the cap; result_figures: not reached" in section
    assert 'data-status="current"' in section and 'data-status="superseded"' in section
    md = board.render_markdown([snapshot], NOW, campaign_data=DATA)
    assert "autolens — script timings</summary>" in md
    assert (
        "| `scripts/cluster/simulator.py` | simple | cached | hpc_ral_cpu | current | **51.2** |"
        in md
    )
    assert md.index("current runtime setups") < md.index("script timings</summary>")
