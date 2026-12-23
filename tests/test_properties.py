"""The Likelihood Properties section and its at-a-glance columns: words, rows, layout and size."""

import copy
import json
import re
from html import escape

import property_records as made
import pytest
from conftest import fixture_doc
from test_gradients import DATA, NOTES, NOW, failure, snap

from pulse import ORGAN_ROOT, board, evidence, gradients, properties, summary
from pulse.evidence import rows

WEAK = ("weak", "isothermal", "simple")
STABLE, SMOOTH, MOCK = properties.COLUMNS


@pytest.fixture
def doc():
    return fixture_doc("v3_gradient_board.json")


def row(doc, *key):
    return next(r for r in rows(doc) if (*r.likelihood, r.instrument) == key)


def weak(doc, device="gpu", probes=None, **changes):
    """A property record added to the weak-lensing row."""
    new = made.record(row(doc, *WEAK).speed(device), probes, **changes)
    made.add(doc, new)
    return new


def pass_local_shape(*records):
    """The real check never passes; some tests need a record with nothing to report on it."""
    for r in records:
        found = r["properties"]["probes"]
        if found.get("local_shape", {}).get("status") == "inconclusive":
            found["local_shape"] = made.probe("local_shape")


def cell(doc, column, key=WEAK):
    return properties.glance(row(doc, *key), column)


def section(doc):
    return properties.section_html([snap(doc)])


def markdown(doc):
    return "\n".join(properties.section_markdown([snap(doc)]))


def table(html):
    return re.search(r'<table class="evidence-table property-table">.*?</table>', html, re.S)[0]


def plain(html):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html))


# ---- nothing measured yet ----


def test_the_live_page_says_nothing_is_measured_and_shows_no_example(doc):
    page = board.render_html([snap(doc)], NOW, campaign_data=DATA)
    md = board.render_markdown([snap(doc)], NOW, campaign_data=DATA)
    html = section(doc)
    for text in (html, markdown(doc)):
        assert "Nothing has been measured yet. None of the 40 rows" in text
        assert "nothing to compare with last time" in text and "still unknown" in text
        assert "example" not in text.lower() and "made-up" not in text.lower()
    assert "property-table" not in html and properties.badge([snap(doc)]) is None
    assert properties.GLANCE_EMPTY in page and properties.GLANCE_EMPTY in md
    glance = re.search(r'glance-table">.*?</table>', page, re.S)[0]
    assert (
        glance.count('<td class="property"><span class="muted">Not measured</span></td>') == 3 * 40
    )


# ---- words ----


@pytest.mark.parametrize("column", properties.COLUMNS, ids=lambda c: c.title)
def test_every_status_reads_differently_in_words(doc, column):
    seen = {}
    for status in properties.STATUSES:
        fresh = copy.deepcopy(doc)
        weak(fresh, probes={name: made.probe(name, status) for name in column.checks})
        seen[status] = cell(fresh, column)[0]
    assert len(set(seen.values())) == 5
    assert seen["inconclusive"] == "Unclear" and seen["unsupported"] == "Cannot be checked"
    assert (seen["passed"], seen["failed"]) == (column.passed, column.failed)


def test_the_detail_table_and_its_key_use_the_same_five_words(doc):
    statuses = list(properties.STATUSES)
    weak(doc, probes={n: made.probe(n, s) for n, s in zip(properties.CHECKS, statuses)})
    html = section(doc)
    line = re.search(r"Weak lensing, isothermal</span></th></tr>(.*?)</tr>", table(html), re.S)[1]
    for status, (word, tone, meaning) in properties.STATUSES.items():
        shown = properties._result_html(word, tone)
        assert shown in line, status
        assert f"<li>{shown}: {meaning}</li>" in html
        assert word in markdown(doc)
    looks = {properties._result_html("x", tone) for _, tone, _ in properties.STATUSES.values()}
    assert len(looks) == 5


def test_a_column_shows_its_most_serious_check_and_names_it(doc):
    probes = {name: made.probe(name) for name in STABLE.checks}
    weak(doc, probes=probes)
    assert cell(doc, STABLE) == ("Stable", "ok", [("JAX GPU", "muted")])
    probes = doc["records"][-1]["properties"]["probes"]
    order = ["unsupported", "not_measured", "inconclusive", "failed"]
    words = ["Cannot be checked", "Not measured", "Unclear", "Not stable"]
    for status, word in zip(order, words):
        probes["repeatability"] = made.probe("repeatability", status, expectation=None)
        assert cell(doc, STABLE)[::2] == (
            word,
            [("same answer twice", "muted"), ("2 of 3 checks pass", "muted"), ("JAX GPU", "muted")],
        )
        # A less serious result in another check changes nothing but the count.
        probes["prior_finite"] = made.probe("prior_finite", "unsupported")
        if status != "unsupported":
            assert cell(doc, STABLE)[0] == word
            assert ("1 of 3 checks pass", "muted") in cell(doc, STABLE)[2]
        probes["prior_finite"] = made.probe("prior_finite")


def test_a_check_the_record_leaves_out_is_never_a_pass(doc):
    weak(doc, probes={"repeatability": made.probe("repeatability")})
    word, tone, lines = cell(doc, STABLE)
    assert (word, tone) == ("Not measured", "muted")
    assert [text for text, _ in lines] == [
        "returns a value",
        "parameter limits",
        "1 of 3 checks pass",
        "JAX GPU",
    ]
    assert cell(doc, SMOOTH)[0] == "Not measured"


@pytest.mark.parametrize("status", ["failed", "passed"])
@pytest.mark.parametrize("label", ["expected", "unexpected", None])
def test_the_expectation_never_changes_the_result(doc, status, label):
    weak(doc, probes={"smoothness": made.probe("smoothness", status, expectation=label)})
    word, _, lines = cell(doc, SMOOTH)
    assert word == {"failed": "Not smooth", "passed": "Smooth"}[status]
    shown = label if status == "failed" or label == "unexpected" else None
    assert [t for t, _ in lines] == [t for t in (shown, "JAX GPU") if t]
    detail = plain(table(section(doc)))
    result = {"failed": "Fails", "passed": "Passes"}[status]
    assert (f"{result} {label} " in detail) is bool(label)


def test_the_producers_verdict_is_shown_even_when_its_number_disagrees(doc):
    changes = {"value": 5.0, "tolerance": 1.0e-8}
    weak(doc, probes={"smoothness": made.probe("smoothness", **changes)})
    assert cell(doc, SMOOTH)[0] == "Smooth"


def test_faults_and_declined_models_are_different_things(doc):
    counts = {"evaluations": 256, "failures": 3, "rejected": 10, "slow_calls": 2}
    weak(doc, probes={"prior_finite": made.probe("prior_finite", "failed", counts=counts)})
    for text in (table(section(doc)), markdown(doc)):
        assert "3 faults, 10 declined, of 256" in text and "slow calls: 2" in text
    assert "A declined model is not a fault." in section(doc)
    assert "A declined model is not a fault." in markdown(doc)


def _smoothness(status, **directions):
    counts = {"evaluations": 246, "failures": 0, "rejected": 0}
    counts |= {f"directions_{k}": v for k, v in directions.items()}
    return {"smoothness": made.probe("smoothness", status, counts=counts, expectation=None)}


@pytest.mark.parametrize(
    "found,failed,unclear,share",
    [
        (
            {"smooth": 1, "jump": 1, "rough": 1, "flat": 0},
            "Jumps",
            "jumps seen",
            "1 of 3 directions",
        ),
        ({"smooth": 1, "jump": 0, "rough": 1, "flat": 1}, "Rough", "rough", "1 of 3 directions"),
        ({"smooth": 0, "jump": 0, "rough": 0, "flat": 3}, "Flat", "flat", "3 of 3 directions"),
        # Without all four counts there is no total to give.
        ({"jump": 2}, "Jumps", "jumps seen", "2 directions"),
        ({"smooth": 2, "jump": 0, "rough": 1, "flat": None}, "Rough", "rough", "1 direction"),
    ],
)
def test_smooth_says_what_the_check_found(doc, found, failed, unclear, share):
    weak(doc, probes=_smoothness("failed", **found))
    block = doc["records"][-1]["properties"]
    assert cell(doc, SMOOTH) == (
        failed,
        "bad",
        [(f"fails in {share}", "muted"), ("JAX GPU", "muted")],
    )
    block["probes"] = _smoothness("inconclusive", **found)
    assert cell(doc, SMOOTH) == (
        "Unclear",
        "warn",
        [(f"{unclear} in {share}", "muted"), ("JAX GPU", "muted")],
    )
    # A pass stays a pass, whatever the counts say.
    block["probes"] = _smoothness("passed", **found)
    assert cell(doc, SMOOTH) == ("Smooth", "ok", [("JAX GPU", "muted")])


@pytest.mark.parametrize(
    "found",
    [
        {},
        {"smooth": 3, "jump": 0, "rough": 0, "flat": 0},
        *({"jump": odd, "rough": odd} for odd in (None, True, -1, 1.5, float("nan"), "2", [1], {})),
    ],
)
def test_absent_or_odd_direction_counts_name_no_finding(doc, found):
    weak(doc, probes=_smoothness("failed", **found))
    assert cell(doc, SMOOTH) == ("Not smooth", "bad", [("JAX GPU", "muted")])
    doc["records"][-1]["properties"]["probes"] = _smoothness("inconclusive", **found)
    assert cell(doc, SMOOTH) == ("Unclear", "warn", [("JAX GPU", "muted")])
    assert section(doc) and markdown(doc)
    doc["records"][-1]["properties"]["probes"]["smoothness"]["counts"] = "odd"
    assert cell(doc, SMOOTH)[0] == "Unclear" and section(doc)


def test_direction_counts_are_shown_in_words(doc):
    found = {"smooth": 1, "jump": 2, "rough": 0, "flat": 0}
    weak(doc, probes=_smoothness("failed", **found))
    for text in (table(section(doc)), markdown(doc)):
        assert "directions: 1 smooth, 2 with jumps, 0 rough, 0 flat" in text
        assert "directions jump" not in text and "directions_jump" not in text
    assert properties._e(properties.FINDING_KEY) in section(doc)
    assert properties.FINDING_KEY in markdown(doc)
    assert "“Rough”: a kink, a narrow spike or scatter." in properties.FINDING_KEY


def test_the_worst_finding_wins_between_set_ups(doc):
    weak(doc, "gpu", _smoothness("failed", smooth=0, jump=0, rough=3, flat=0))
    weak(doc, "cpu", _smoothness("failed", smooth=2, jump=1, rough=0, flat=0))
    assert cell(doc, SMOOTH) == (
        "Jumps",
        "bad",
        [("fails in 1 of 3 directions", "muted"), ("JAX CPU", "muted")],
    )


def test_a_changed_finding_is_a_change(doc):
    new = weak(doc, probes=_smoothness("failed", jump=1))
    old = made.earlier(new)
    old["properties"]["probes"] = _smoothness("failed", rough=1)
    made.add(doc, old)
    [change] = properties.changes(doc)[1]
    assert change.text.endswith("smooth: Fails (rough), now Fails (jumps).")


def test_the_validator_accepts_direction_counts_and_never_needs_them():
    doc = json.loads((ORGAN_ROOT / "snapshots/lens.json").read_text())["summary"]
    made.populate(doc)
    found = [
        r["properties"]["probes"]["smoothness"].get("counts") or {}
        for r in doc["records"]
        if r["measurement"] == "properties"
    ]
    assert any("directions_jump" in c for c in found)
    assert any(c and "directions_jump" not in c for c in found)
    assert summary.classify(doc, ("profiling-summary", 3)) == ("ok", [])


def test_numbers_that_are_not_known_say_why(doc):
    probe = made.probe(
        "smoothness", "inconclusive", value=None, tolerance=None,
        unknowns={"value": "overflowed", "tolerance": "not agreed"},
        counts={"evaluations": 5, "failures": None, "rejected": 0, "unknowns": {"failures": "lost"}},
    )  # fmt: skip
    weak(doc, probes={"smoothness": probe})
    for text in (table(section(doc)), markdown(doc)):
        assert "jump fraction: not known (overflowed)" in text
        assert "limit not known (not agreed), smooth_v1" in text
        assert "not known (lost) faults, 0 declined, of 5" in text


@pytest.mark.parametrize("name", ["prior_edges_v2", "a|b", "<b>x</b>"])
def test_an_unknown_check_is_shown_by_its_own_name(doc, name):
    probes = {name: made.probe(name, "failed", reason="A new reason")}
    weak(doc, probes=probes)
    html, md = section(doc), markdown(doc)
    assert f"<code>{properties._e(name)}</code><br>" in table(html) and "A new reason" in html
    assert "Other<br>checks" in html and properties._md(name) in md and "A new reason" in md
    assert "<b>x</b>" not in md and "<b>x</b>" not in html
    assert f"“{properties._e(name)}” fails (expected) on JAX GPU, for" in html
    # It fills no at-a-glance column, and the column for it appears only when it is needed.
    assert {cell(doc, c)[0] for c in properties.COLUMNS} == {"Not measured"}
    del probes[name]
    probes["smoothness"] = made.probe("smoothness")
    assert "Other<br>checks" not in section(doc)


def test_an_unknown_status_is_shown_as_it_is(doc):
    weak(doc, probes={"smoothness": made.probe("smoothness") | {"status": "odd"}})
    assert cell(doc, SMOOTH)[:2] == ("odd", "warn")
    assert '<b class="warn">odd</b>' in section(doc)


# ---- set-ups ----


def test_the_set_up_and_backend_are_always_named(doc):
    probes = {"smoothness": made.probe("smoothness")}
    weak(doc, "cpu", probes, setup={"backend": "numba", "device": "cpu"}, **{"class": "secondary"})
    assert cell(doc, SMOOTH)[2] == [("numba CPU, secondary", "warn")]
    assert "secondary" in table(section(doc)) and "secondary" in markdown(doc)
    # A worse result on another set-up is the one shown, with that set-up's name.
    weak(doc, "gpu", {"smoothness": made.probe("smoothness", "failed")})
    assert cell(doc, SMOOTH) == (
        "Not smooth",
        "bad",
        [("expected", "muted"), ("JAX GPU", "muted")],
    )
    assert "1 of 2 records uses the optimal set-up" in section(doc)


def test_only_the_default_likelihood_answers(doc):
    weak(doc, regime="source_pixels_1500")
    assert cell(doc, SMOOTH) == (
        "Not measured",
        "muted",
        [("another source size only", "muted")],
    )
    html = table(section(doc))
    assert "source size: source_pixels_1500" in html and "another source size only" in html
    assert properties.badge([snap(doc)]) == "0 of 40 measured"


def test_a_run_that_stopped_says_so(doc):
    doc["failures"] = [
        failure(
            measurement="properties",
            likelihood={"dataset_type": "weak", "variant": "isothermal"},
            instrument="simple",
        )
    ]
    assert cell(doc, SMOOTH) == (
        "Not measured",
        "muted",
        [("Failed: out of memory on JAX CPU", "warn")],
    )
    for text in (section(doc), markdown(doc)):
        assert "Nothing has been measured yet." in text
        assert "Failed: out of memory" in text and "Killed at 512 GB" in text


# ---- rows and evidence ----


def test_rows_line_up_across_the_three_tables(doc):
    made.populate(doc)
    view = [snap(doc)]
    pages = (
        gradients.glance_html(view, NOTES),
        section(doc),
        gradients.section_html(view, NOTES),
    )
    # A speed and a gradient cost may differ, but the likelihood and instrument order may not.
    found = []
    for page in pages:
        body = re.sub(r"<thead>.*?</thead>", "", page, flags=re.S)
        heads = r'scope="rowgroup"><span>([^<]*)|<th scope="row(?:group)?"[^>]*>([^<]+)</th>'
        found.append([a or b for a, b in re.findall(heads, body)])
    assert found[0] == found[1] == found[2]
    assert len(found[0]) == 40 + 23


def test_a_property_only_likelihood_leaves_gradients_alone(doc):
    view = [snap(doc)]

    def gradient_side():
        return (
            gradients.badge(view),
            gradients.facts(doc, NOTES, "lens"),
            gradients.section_html(view, NOTES),
            gradients.section_markdown(view, NOTES),
        )

    before = gradient_side()
    base = row(doc, *WEAK).speed("gpu")
    likelihood = {"dataset_type": "weak", "variant": "new"}
    made.add(doc, made.record(base, likelihood=likelihood, id="new"))
    stopped = {"dataset_type": "weak", "variant": "stopped"}
    doc["failures"] = [failure(measurement="properties", likelihood=stopped)]
    assert gradient_side() == before and before[0] == "39 of 40 measured"
    for page in (gradients.glance_html(view, NOTES), section(doc)):
        assert "Weak, New" in page and "Weak, Stopped" in page
    assert properties.badge(view) == "1 of 42 measured"
    # Alone in a capture, it still leaves the gradients section with nothing to count.
    doc["records"] = [r for r in doc["records"] if r["measurement"] == "properties"]
    assert gradients.badge(view) is None
    assert "No gradient has been measured yet." in gradients.section_html(view, NOTES)


def test_every_record_links_to_its_evidence(doc):
    made.populate(doc)
    other = made.probe("smoothness", path="results/elsewhere.json")
    doc["records"][-2]["properties"]["probes"]["smoothness"] = other
    html, md = table(section(doc)), markdown(doc)
    for r in doc["records"]:
        if r["measurement"] == "properties" and r["status"] == "current":
            assert f'/{r["evidence"]["path"]}">evidence</a>' in html
            assert f"/{r['evidence']['path']})" in md
    assert html.count(">evidence</a>") == 41 and "/results/elsewhere.json" in html


# ---- summary ----


def test_the_summary_counts_and_the_latest_findings(doc):
    made.populate(doc)
    pass_local_shape(*(r for r in doc["records"] if r["measurement"] == "properties"))
    f = properties.facts(doc)
    assert (len(f.rows), len(f.records), f.checked) == (40, 40, 40)
    assert dict(f.columns)["Smooth?"] == {
        "Smooth": 10, "Jumps": 3, "Rough": 3, "Flat": 2, "Not smooth": 2, "Unclear": 10,
        "Not measured": 10,
    }  # fmt: skip
    assert properties.badge([snap(doc)]) == "40 of 40 measured"
    first, *_, last = properties.findings(f)
    assert first.startswith(
        "Measured on 2026-12-20: “Returns a value” fails (unexpected) on JAX GPU, for "
    )
    assert "and 6 more. 3 of 256 models" in first and last == "9 more findings in the table."
    # Only the newest day is a latest finding.
    weak(doc, probes={"smoothness": made.probe("smoothness")}, measured_at="2026-12-21T00:00:00Z")
    assert properties.findings(properties.facts(doc)) == [
        "Measured on 2026-12-21: every check that ran passes."
    ]


def test_what_is_unknown_names_the_rows_without_a_record(doc):
    weak(doc, probes={"smoothness": made.probe("smoothness", "unsupported")})
    text = properties.unknown_text(properties.facts(doc))
    assert text.startswith("No result for the default likelihood: Imaging, Delaunay pixels; ")
    assert "not measured 5, cannot be checked 1." in text and properties.CAVEAT in text


def test_there_is_no_overall_score(doc):
    made.populate(doc)
    page = plain(section(doc)).lower() + markdown(doc).lower()
    assert "score" not in page and "overall" not in page


def test_a_repeated_check_is_compared_with_the_run_it_replaced(doc):
    new = weak(doc)
    pass_local_shape(new)
    assert properties.NO_COMPARISON in section(doc) and properties.NO_COMPARISON in markdown(doc)
    older = made.earlier(new, smoothness="failed")
    older.update(id="older", measured_at="2026-10-01T00:00:00Z")
    old = made.earlier(new, smoothness="inconclusive")
    old["properties"]["probes"]["repeatability"].update(tolerance=1e-6)
    del old["properties"]["probes"]["local_shape"]
    made.add(doc, old, older)
    compared, found = properties.changes(doc)
    where = "Weak lensing, isothermal, Simulated, JAX GPU"
    assert compared == 1 and [c.text for c in found] == [
        f"{where}, same answer twice: still Passes. The limit changed.",
        f"{where}, smooth: Unclear, now Passes.",
        f"{where}, local shape: Not in the record, now Passes.",
    ]
    html = section(doc)
    assert "3 differences, listed below the table." in html
    assert "results/earlier/properties.json" in html and found[1].text in markdown(doc)
    # Another set-up is never the last time.
    for r in (old, older):
        r["host_class"] = "local_laptop"
    assert properties.changes(doc) == (0, [])


# ---- the page ----


def test_the_board_places_links_and_badges_the_section(doc):
    made.populate(doc)
    page = board.render_html([snap(doc)], NOW, campaign_data=DATA)
    order = ['id="profiling-timings"', 'id="likelihood-properties"', 'id="gradients"']
    assert [page.index(t) for t in order] == sorted(page.index(t) for t in order)
    nav = re.search(r'<nav class="board-nav".*?</nav>', page, re.S)[0]
    assert 'href="#likelihood-properties"' in nav
    assert '<span class="section-badge">40 of 40 measured</span>' in page
    md = board.render_markdown([snap(doc)], NOW, campaign_data=DATA)
    heads = ["## Profiling Timings", "## Likelihood Properties", "## Gradients"]
    assert [md.index(h) for h in heads] == sorted(md.index(h) for h in heads)


def test_property_records_leave_the_gradients_section_as_it_was(doc):
    before = gradients.section_html([snap(doc)], NOTES)
    before_md = gradients.section_markdown([snap(doc)], NOTES)
    made.populate(doc)
    assert gradients.section_html([snap(doc)], NOTES) == before
    assert gradients.section_markdown([snap(doc)], NOTES) == before_md


def test_older_contracts_have_no_section():
    old = fixture_doc("setup_summary_v2.json")
    page = board.render_html([snap(old, 2)], NOW, campaign_data=DATA)
    md = board.render_markdown([snap(old, 2)], NOW, campaign_data=DATA)
    assert "likelihood-properties" not in page and properties.TITLE not in md
    assert properties.changes(old) == (0, [])


def test_the_page_grows_by_under_500_kb_with_every_row_filled():
    """The committed capture, every row filled, and every reason as long as a full sentence."""
    doc = json.loads((ORGAN_ROOT / "snapshots/lens.json").read_text())["summary"]
    # Real property records, once there are some, are not part of the starting size.
    doc["records"] = [r for r in doc["records"] if r["measurement"] != "properties"]
    before = [
        render([snap(doc)], NOW, campaign_data=DATA)
        for render in (board.render_html, board.render_markdown)
    ]
    made.populate(doc)
    assert summary.classify(doc, ("profiling-summary", 3)) == ("ok", [])
    current = [
        r for r in doc["records"] if r["measurement"] == "properties" and r["status"] == "current"
    ]
    assert len(current) == len(rows(doc)) >= 40
    for r in current:
        for p in r["properties"]["probes"].values():
            p["reason"] = "A long reason. " * 14
    after = [
        render([snap(doc)], NOW, campaign_data=DATA)
        for render in (board.render_html, board.render_markdown)
    ]
    for old, new in zip(before, after):
        assert 0 < len(new.encode()) - len(old.encode()) < 500_000


def test_producer_text_is_escaped(doc):
    bad = '<img src=x onerror="1">|[a](https://x.invalid)\\|`'
    probe = made.probe(
        "smoothness", "failed", path=f"results/{bad}", reason=bad, expectation=bad, metric=bad,
        unit=bad, threshold_id=bad, counts={"evaluations": 1, "failures": 0, "rejected": 0, bad: 1},
    )  # fmt: skip
    new = weak(doc, probes={"smoothness": probe, bad: copy.deepcopy(probe)})
    new.update(
        setup_id=f"jax_{bad}", host_class=bad, release_pin=bad, limitations=[bad], instrument=bad,
        setup={"backend": bad, "device": bad}, **{"class": bad},
    )  # fmt: skip
    new["likelihood"] = {"dataset_type": "weak", "variant": bad}
    new["properties"]["points"][0]["description"] = bad
    new["properties"]["parameterisation"].update(description=bad, n_parameters=None)
    new["properties"]["parameterisation"]["unknowns"] = {"n_parameters": bad}
    old = made.earlier(new)
    old["properties"]["probes"]["smoothness"]["status"] = bad
    made.add(doc, old)
    doc["failures"] = [failure(measurement="properties", detail=bad, instrument=bad)]
    view = [snap(doc)]
    page = gradients.glance_html(view, NOTES) + section(doc)
    md = "\n".join(gradients.glance_markdown(view, NOTES)) + "\n" + markdown(doc)
    assert "<img" not in page and "&lt;img" in page and "<img" not in md
    assert "[a](" not in md
    widths = {12: 0, 13: 0}
    for line in md.splitlines():
        if line.startswith("| "):
            widths[len(re.findall(r"(?<!\\)(?:\\\\)*\|", line))] += 1
    assert all(widths.values())


# ---- the page never says more than the records ----


def stable(*names, status="passed"):
    return {name: made.probe(name, status) for name in names}


def test_stable_is_never_pieced_together_from_two_set_ups(doc):
    weak(doc, "gpu", stable("prior_finite"))
    weak(doc, "cpu", stable("repeatability", "parameter_limits"))
    word, tone, lines = cell(doc, STABLE)
    assert (word, tone) == ("Not measured", "muted")
    assert [text for text, _ in lines] == [
        "returns a value",
        "2 of 3 checks pass",
        "JAX CPU",
        "same answer twice",
        "parameter limits",
        "1 of 3 checks pass",
        "JAX GPU",
    ]
    # One failure is enough, whatever else that record or another one leaves out.
    weak(doc, "gpu", stable("prior_finite", status="failed"), id="b", setup_id="jax_gpu_b_fp64")
    assert cell(doc, STABLE)[0] == "Not stable"


@pytest.mark.parametrize("status", ["not_measured", "unsupported"])
def test_a_record_where_nothing_ran_is_not_a_pass_or_a_measurement(doc, status):
    weak(doc, probes={name: made.probe(name, status) for name in properties.CHECKS})
    f = properties.facts(doc)
    assert f.checked == 0 and properties.badge([snap(doc)]) == "0 of 40 measured"
    assert properties.findings(f) == ["No check ran. The table says why."]
    for text in (section(doc), markdown(doc)):
        assert "every check that ran passes" not in text and "No check ran." in text
        assert "0 of 40 rows have been checked" in text
    assert properties.GLANCE_EMPTY in gradients.glance_html([snap(doc)], NOTES)
    # A later day on which nothing ran does not hide the day that has a result.
    weak(doc, "cpu", stable("prior_finite"), measured_at="2026-12-01T00:00:00Z")
    assert properties.findings(properties.facts(doc)) == [
        "Measured on 2026-12-01: every check that ran passes."
    ]


def test_every_set_up_keeps_its_own_class_label(doc):
    probes = stable("smoothness")
    secondary = {"class": "secondary"}
    weak(doc, "cpu", probes, **secondary)
    weak(doc, "gpu", probes, **secondary)
    assert cell(doc, SMOOTH)[2] == [
        ("JAX CPU, secondary", "warn"),
        ("JAX GPU, secondary", "warn"),
    ]
    weak(doc, "gpu", probes, id="b", setup_id="jax_gpu_b_fp64")
    assert cell(doc, SMOOTH)[2] == [
        ("JAX CPU, secondary", "warn"),
        ("JAX GPU", "muted"),
        ("JAX GPU, secondary", "warn"),
    ]


def test_a_run_that_stopped_is_shown_beside_a_result(doc):
    weak(doc, "gpu", stable("smoothness"))
    doc["failures"] = [
        failure(
            measurement="properties",
            likelihood={"dataset_type": "weak", "variant": "isothermal"},
            instrument="simple",
        )
    ]
    line = "Failed: out of memory on JAX CPU"
    assert cell(doc, SMOOTH) == ("Smooth", "ok", [("JAX GPU", "muted"), (line, "warn")])
    assert "Smooth (JAX GPU, " + line + ")" in "\n".join(
        gradients.glance_markdown([snap(doc)], NOTES)
    )
    assert (
        "1 run stopped without a result: Weak lensing, isothermal, Simulated (out of memory on "
        "JAX CPU)." in properties.unknown_text(properties.facts(doc))
    )


def test_a_finding_names_the_backend_variant_and_size(doc):
    failed = stable("smoothness", status="failed")
    weak(doc, "gpu", failed, model_variant="triangle", regime="source_pixels_1500")
    [text] = properties.findings(properties.facts(doc))
    where = "on JAX GPU, triangle variant, source size source_pixels_1500, for Weak lensing"
    assert where in text
    assert cell(doc, SMOOTH)[0] == "Not measured"
    # The same reason on another set-up is a finding of its own.
    weak(doc, "cpu", failed, **{"class": "secondary"})
    found = properties.findings(properties.facts(doc))
    assert len(found) == 2 and "on JAX CPU, secondary, for Weak lensing" in found[0]


def test_checks_a_record_leaves_out_are_still_unknown(doc):
    weak(doc, probes=stable("smoothness"))
    text = properties.unknown_text(properties.facts(doc))
    assert "counted in each record: not measured 5." in text


def test_a_hostile_evidence_path_cannot_leave_its_link(doc):
    path = "results/a) [x](//e.invalid)|<b>\r\n# b"
    probe = made.probe("smoothness", "failed", path=path, reason="one\rtwo\u2028three\x0bfour")
    new = weak(doc, probes={"smoothness": probe})
    old = made.earlier(new, smoothness="passed")
    for r in (new, old):
        r["evidence"]["path"] = path + r["status"]
    made.add(doc, old)
    md, html = markdown(doc), section(doc)
    quoted = "/results/a%29%20%5Bx%5D%28//e.invalid%29%7C%3Cb%3E%0D%0A%23%20b"
    for end in ("", "current", "superseded"):
        assert f"{quoted}{end})" in md and f'{quoted}{end}">' in html
    assert "[x](" not in md and "\r" not in md and "one two three four" in md
    assert md.splitlines() == md.removesuffix("\n").split("\n")
    # The paths the live capture uses are left exactly as they are.
    plain_path = "results/imaging/mge/hst/jax_cpu_na_fp64/hpc_ral_cpu/gradient-1.5.json"
    url = evidence._evidence_url(snap(doc), {"path": plain_path})
    assert url.endswith(f"/{plain_path}")


def test_markdown_has_every_link_and_row_that_html_has(doc):
    probe = made.probe("smoothness", path="results/own.json")
    new = weak(doc, probes={"smoothness": probe}, regime="source_pixels_1500")
    made.add(doc, made.earlier(new, smoothness="failed"))
    html, md = section(doc), markdown(doc)
    base = f"https://github.com/PyAutoLabs/autolens_profiling/blob/{'a' * 40}"
    assert f'{base}/results/own.json">evidence</a>' in html
    assert f"[evidence]({base}/results/own.json)" in md
    assert f'{base}/results/earlier/properties.json">earlier evidence</a>' in html
    assert f"[earlier evidence]({base}/results/earlier/properties.json)" in md
    assert html.count("<td>Default</td>") == md.count("| Default | Not measured |") == 40
    line = next(x for x in md.splitlines() if x.startswith("| Weak lensing") and "Default" in x)
    assert "another source size only" in line


@pytest.mark.parametrize(
    "status,text", [("not_measured", "not measured"), ("unsupported", "cannot be checked")]
)
def test_a_set_up_without_a_result_never_hides_one_that_has_it(doc, status, text):
    weak(doc, "gpu", stable("smoothness"))
    numba = {"setup": {"backend": "numba", "device": "cpu"}, "class": "secondary"}
    other = weak(doc, "cpu", {"smoothness": made.probe("smoothness", status)}, **numba)
    expected = (
        "Smooth",
        "ok",
        [("JAX GPU", "muted"), (f"{text} on numba CPU, secondary", "muted")],
    )
    assert cell(doc, SMOOTH) == expected
    if status == "not_measured":
        other["properties"]["probes"] = stable("repeatability")
        assert cell(doc, SMOOTH) == expected
    # Two set-ups that would read the same are told apart by their set-up id and machine.
    other.update(setup={"backend": "jax", "device": "gpu"}, setup_id="jax_gpu_b_fp64")
    other["class"] = "optimal"
    assert cell(doc, SMOOTH)[2][1][0].startswith(f"{text} on JAX GPU (jax_gpu_b, ")


@pytest.mark.parametrize(
    "value,text",
    [(999.7, "999.7"), (0, "0"), (4200.0, "4,200"), (0.248, "0.248"), (2e-10, "2e-10")]
    + [(-12345.6, "-12,346"), (100, "100"), (3.2e9, "3.2e+09"), (None, "not known")],
)
def test_numbers_keep_their_whole_digits(value, text):
    assert properties._number(value) == text


def test_a_value_and_its_limit_never_read_the_same_unless_they_are(doc):
    def lines(value, tolerance):
        probe = made.probe("smoothness", "failed", value=value, tolerance=tolerance)
        return properties.measured_lines(probe)[:2]

    assert lines(0.0100001, 0.01) == ["jump fraction: 0.0100001", "limit 0.01, smooth_v1"]
    assert lines(1.00000001e-8, 1e-8) == [
        "jump fraction: 1.00000001e-08",
        "limit 1e-08, smooth_v1",
    ]
    assert lines(0.01, 0.01) == ["jump fraction: 0.01", "limit 0.01, smooth_v1"]


def test_counts_and_grammar(doc):
    counts = {"evaluations": 1234567, "failures": 1, "rejected": 0, "slow": 2345678}
    probes = {"prior_finite": made.probe("prior_finite", "failed", counts=counts)}
    weak(doc, probes=probes, **{"class": "secondary"})
    html = section(doc)
    assert "1 fault, 0 declined, of 1,234,567" in html and "slow: 2,345,678" in html
    assert "0 of 1 record uses the optimal set-up; any other is labelled." in html


def test_the_method_text_opens_with_the_shared_rule(doc):
    for text in (section(doc), markdown(doc)):
        assert text.index(properties.METHOD_RULE) < text.index("256 models drawn from the prior")
        for check in properties.CHECKS.values():
            assert check.method in text and check.misses in text


def test_a_reported_only_local_shape_shows_its_value_and_reason(doc):
    reason = "Reported only: no limit is set, so it neither passes nor fails"
    shape = made.probe("local_shape", "inconclusive", value=141.0, reason=reason)
    weak(doc, probes={"local_shape": shape})
    row_html = plain(table(section(doc)))
    for text in (row_html, markdown(doc)):
        assert "condition number: 141" in text and reason in text and "Unclear" in text
    assert "Fails" not in row_html and "Passes" not in row_html


def test_models_only_numpy_declines_are_named_and_are_not_faults(doc):
    new = weak(doc)
    probe = new["properties"]["probes"]["prior_finite"]
    assert properties.measured_lines(probe) == [
        "0 faults, 10 declined, of 256",
        "declined by NumPy but finite on JAX: 7",
    ]
    for text in (plain(table(section(doc))), markdown(doc)):
        assert "declined by NumPy but finite on JAX: 7" in text


# ---- the shape of phase 5's two pilot records (test data) ----

POINT = ("point_source_source", "source_plane", "simple")


@pytest.mark.parametrize(("name", "key"), [("weak", WEAK), ("point", POINT)])
def test_a_pilot_record_gives_its_limits_in_their_own_units(doc, name, key):
    found = made.pilots()[name]
    points = [{"id": i, "description": i} for i in ("simulator_truth", "prior_median")]
    new = made.record(row(doc, *key).speed("cpu"), found)
    new["properties"]["points"] = points
    made.add(doc, new)
    html, md = plain(table(section(doc))), markdown(doc)
    bias = {"weak": "-0.006461 ± 0.003931", "point": "0.01477 ± 0.07213"}[name]
    assert properties.measured_lines(found["mock_truth"]) == [
        f"chi squared bias: {bias} fraction of the expected chi-squared",
        "limit 3 standard errors",
        "0 faults, 0 declined, of 32",
    ]
    assert properties.measured_lines(found["smoothness"])[1] == "limit 0.001 of the slice's range"
    for text in (html, md):
        assert "limit 3 standard errors" in text
        for zero in ("gradients: 0", "nan: 0", "infinite: 0", "exceptions: 0"):
            assert zero not in text
    for column in (SMOOTH, MOCK):
        assert "Unclear" in cell(doc, column, key)[0]
    stable = {"weak": "Unclear", "point": "Stable"}[name]
    assert cell(doc, STABLE, key)[0] == stable
    repeat = properties.measured_lines(found["repeatability"])
    assert ("limit 1e-06 in log-likelihood" in repeat) == (name == "weak")


def test_only_the_kinds_of_fault_that_happened_are_shown():
    counts = {"evaluations": 30, "failures": 4, "rejected": 0, "infinite": 0, "exceptions": 0}
    lines = properties.measured_lines({"counts": counts | {"nan": 3, "gradients": 1}})
    assert lines == ["4 faults, 0 declined, of 30", "faults: 3 not a number, 1 bad gradient"]
    unknown = {"nan": None, "unknowns": {"nan": "not counted"}}
    assert "nan: not known" in properties.measured_lines({"counts": counts | unknown})


def test_an_unknown_limit_is_shown_bare_with_its_id():
    probe = {"tolerance": 3.0, "threshold_id": "mock_bias_se_v2"}
    assert properties.measured_lines(probe) == ["limit 3, mock_bias_se_v2"]
    probe = {"tolerance": None, "unknowns": {"tolerance": "not agreed"}}
    probe["threshold_id"] = "mock_bias_se_v1"
    assert properties.measured_lines(probe) == ["limit not known (not agreed), mock_bias_se_v1"]


# ---- no prior limits to test ----

NO_LIMITS = {"parameter_limits": ("unsupported", "No free parameter has a finite prior limit")}


def without_limits(**statuses):
    """A record's Stable? checks where no parameter has a finite prior limit."""
    found = {n: made.probe(n, statuses.get(n, "passed")) for n in STABLE.checks}
    status, reason = NO_LIMITS["parameter_limits"]
    found["parameter_limits"] = made.probe("parameter_limits", status, reason=reason)
    return found


def test_stable_skips_the_limits_when_there_are_none_to_test(doc):
    weak(doc, probes=without_limits())
    lines = [("2 of 2 checks that apply", "muted"), ("no prior limits to test", "muted")]
    assert cell(doc, STABLE) == ("Stable", "ok", [*lines, ("JAX GPU", "muted")])
    row_html = plain(table(section(doc)))
    assert "Cannot be checked" in row_html and NO_LIMITS["parameter_limits"][1] in row_html
    for text in (section(doc), markdown(doc)):
        assert "cannot be checked 1" not in text
        assert "not counted for 1 record with no prior limits to test." in text


@pytest.mark.parametrize("check", ["prior_finite", "repeatability"])
@pytest.mark.parametrize(
    ("status", "word"),
    [
        ("failed", "Not stable"),
        ("inconclusive", "Unclear"),
        ("not_measured", "Not measured"),
        ("unsupported", "Cannot be checked"),
    ],
)
def test_the_two_checks_that_apply_must_both_pass(doc, check, status, word):
    weak(doc, probes=without_limits(**{check: status}))
    found, _, lines = cell(doc, STABLE)
    texts = [text for text, _ in lines]
    assert found == word and any(properties.CHECKS[check].name in text for text in texts)
    assert "1 of 2 checks that apply pass" in texts and "no prior limits to test" in texts


@pytest.mark.parametrize(
    ("status", "word"),
    [("not_measured", "Not measured"), ("inconclusive", "Unclear"), ("failed", "Not stable")],
)
def test_only_limits_that_cannot_be_checked_are_skipped(doc, status, word):
    found = without_limits() | {"parameter_limits": made.probe("parameter_limits", status)}
    weak(doc, probes=found)
    assert cell(doc, STABLE)[0] == word
    assert ("2 of 3 checks pass", "muted") in cell(doc, STABLE)[2]


def test_limits_left_out_of_a_record_are_not_skipped(doc):
    found = without_limits()
    del found["parameter_limits"]
    weak(doc, probes=found)
    assert cell(doc, STABLE)[0] == "Not measured"


def test_nothing_else_ran_is_not_stable(doc):
    found = without_limits()
    weak(doc, probes={"parameter_limits": found["parameter_limits"]})
    assert cell(doc, STABLE) == ("Not measured", "muted", [("JAX GPU", "muted")])


def test_each_set_up_is_judged_on_its_own_limits(doc):
    three = {n: made.probe(n) for n in STABLE.checks}
    weak(doc, probes=three)
    second = weak(doc, "cpu", without_limits())
    word, _, lines = cell(doc, STABLE)
    assert word == "Stable" and [text for text, _ in lines] == [
        "2 of 2 checks that apply", "no prior limits to test on JAX CPU", "JAX CPU", "JAX GPU",
    ]  # fmt: skip
    # The limits of one set-up never stand in for a check the other did not pass.
    second["properties"]["probes"]["repeatability"] = made.probe("repeatability", "failed")
    assert cell(doc, STABLE)[0] == "Not stable"


def test_a_stopped_run_still_shows_beside_a_skipped_check(doc):
    weak(doc, probes=without_limits())
    likelihood = {"dataset_type": "weak", "variant": "isothermal"}
    stopped = failure(measurement="properties", likelihood=likelihood, instrument="simple")
    doc["failures"] = [stopped]
    word, _, lines = cell(doc, STABLE)
    assert word == "Stable" and lines[-1] == ("Failed: out of memory on JAX CPU", "warn")


def test_the_limits_note_names_every_set_up_it_describes(doc):
    weak(doc, probes=without_limits())
    weak(doc, "cpu", without_limits())
    texts = [text for text, _ in cell(doc, STABLE)[2]]
    [note] = [text for text in texts if text.startswith("no prior limits")]
    assert note in (
        "no prior limits to test on JAX CPU and JAX GPU",
        "no prior limits to test on JAX GPU and JAX CPU",
    )


def test_the_limits_note_is_named_beside_a_set_up_without_a_result(doc):
    weak(doc, probes=without_limits())
    weak(doc, "cpu", {n: made.probe(n, "not_measured") for n in STABLE.checks})
    texts = [text for text, _ in cell(doc, STABLE)[2]]
    assert "no prior limits to test on JAX GPU" in texts and "not measured on JAX CPU" in texts


@pytest.mark.parametrize("status", ["failed", "inconclusive"])
def test_both_checks_are_named_when_neither_that_applies_passes(doc, status):
    weak(doc, probes=without_limits(prior_finite=status, repeatability=status))
    texts = [text for text, _ in cell(doc, STABLE)[2]]
    assert any("returns a value" in t for t in texts)
    assert any("same answer twice" in t for t in texts)
    assert "0 of 2 checks that apply pass" in texts


def test_two_hosts_with_one_name_say_which_has_no_limits(doc):
    weak(doc, probes={n: made.probe(n) for n in STABLE.checks})
    second = weak(doc, probes=without_limits(), host_class="hpc_other_gpu")
    second["id"] += "-other"
    word, _, lines = cell(doc, STABLE)
    [note] = [text for text, _ in lines if text.startswith("no prior limits")]
    assert word == "Stable" and note.startswith("no prior limits to test on JAX GPU (")
    assert "hpc_other_gpu)" in note and "hpc_a100" not in note


# ---- the gradient answer beside a likelihood that is not smooth ----


def use_cells(doc):
    """The last at-a-glance cell of the weak-lensing row, in HTML and in Markdown."""
    html = gradients.glance_html([snap(doc)], NOTES)
    start = html.index(f'<tr data-row="{escape(row(doc, *WEAK).key)}">')
    line = html[start:].split("</tr>")[0]
    [md] = [
        text
        for text in gradients.glance_markdown([snap(doc)], NOTES)
        if text.startswith("| Weak lensing, isothermal |")
    ]
    return line.rsplit("<td>", 1)[1], md.split(" | ")[-1].rstrip(" |")


def test_a_failed_smoothness_check_turns_the_advice_to_not_yet(doc):
    assert gradients.use_gradient(row(doc, *WEAK)) == ("Reasonable to try", "ok", "")
    before = gradients.section_html([snap(doc)], NOTES)
    page = board.render_html([snap(doc)], NOW, campaign_data=DATA)
    weak(doc, probes=stable("smoothness", status="failed"))
    html, md = use_cells(doc)
    assert plain(html).split() == "Not yet the likelihood is not smooth".split()
    assert md == "Not yet (the likelihood is not smooth)"
    # The style is that of any other "Not yet", and the gradient result itself does not change.
    assert gradients.use_gradient(row(doc, *WEAK))[1] == gradients.WORDS["mismatch"][1]
    assert gradients.row_result(row(doc, *WEAK), NOTES, "lens")[0] == "Matches"
    assert gradients.section_html([snap(doc)], NOTES) == before
    # No other place on the page still gives this row the old advice.
    after = board.render_html([snap(doc)], NOW, campaign_data=DATA)
    assert after.count("Reasonable to try") == page.count("Reasonable to try") - 1


@pytest.mark.parametrize("status", ["passed", "inconclusive", "not_measured", "unsupported"])
def test_only_a_failed_smoothness_check_changes_the_advice(doc, status):
    before = use_cells(doc)
    probe = made.probe("smoothness", status)
    if status == "inconclusive":
        probe["counts"].update(directions_smooth=1, directions_rough=2)
    weak(doc, probes={"smoothness": probe})
    assert use_cells(doc) == before


@pytest.mark.parametrize("other", [{"model_variant": "triangle"}, {"regime": "source_pixels_1500"}])
def test_another_variant_or_size_does_not_change_the_advice(doc, other):
    before = use_cells(doc)
    weak(doc, probes=stable("smoothness", status="failed"), **other)
    assert use_cells(doc) == before


def test_a_superseded_failure_does_not_change_the_advice(doc):
    before = use_cells(doc)
    new = weak(doc, probes=stable("smoothness"))
    made.add(doc, made.earlier(new, smoothness="failed"))
    assert use_cells(doc) == before


@pytest.mark.parametrize("answer", ["Not yet", "Not shown to work"])
def test_an_answer_that_is_already_negative_keeps_its_word_and_reason(doc, answer):
    key = next(
        (*r.likelihood, r.instrument)
        for r in rows(doc)
        if gradients.use_gradient(r)[0] == answer and r.speed("gpu")
    )
    before = gradients.use_gradient(row(doc, *key))
    base = row(doc, *key).speed("gpu")
    made.add(doc, made.record(base, stable("smoothness", status="failed")))
    assert gradients.use_gradient(row(doc, *key)) == before and before[2] == ""


@pytest.mark.parametrize("other", ["passed", "inconclusive"])
def test_one_failed_set_up_is_enough_and_is_named(doc, other):
    weak(doc, "gpu", stable("smoothness", status=other))
    weak(doc, "cpu", stable("smoothness", status="failed"))
    reason = "the likelihood is not smooth on JAX CPU"
    assert gradients.use_gradient(row(doc, *WEAK))[::2] == ("Not yet", reason)
    assert use_cells(doc)[1] == f"Not yet ({reason})"
