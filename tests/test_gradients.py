"""The at-a-glance table and the Gradients section: rows, words, reasons, notes and layout."""

import copy
import dataclasses
import json
import re
from collections import Counter

import pytest
import yaml
from conftest import SHA_A, fixture_doc

from pulse import ORGAN_ROOT, board, catalogue, gradients, setup_browser
from pulse.ingest import Snapshot
from pulse.registry import Instance

NOW = "2026-12-22T00:00:00Z"
DATA = {"campaigns": [], "tasks": []}
NOTES = gradients.load_notes()


@pytest.fixture
def doc():
    """Every current runtime and gradient record of the 2026-12-22 lens capture, trimmed."""
    return fixture_doc("v3_gradient_board.json")


def snap(doc, version=3):
    instance = Instance(
        "lens",
        "autolens_profiling",
        "dashboard/catalogue.json",
        f"profiling-summary@{version}",
        "https://example.invalid",
        github="PyAutoLabs/autolens_profiling",
    )
    return Snapshot(instance, "ok", "remote", doc, SHA_A, NOW, refreshed_at=NOW)


def row(doc, dataset_type, variant, instrument):
    return next(
        r
        for r in gradients.rows(doc)
        if r.likelihood == (dataset_type, variant) and r.instrument == instrument
    )


def answer(doc, *key, notes=NOTES):
    return gradients.row_result(row(doc, *key), notes, "lens")


def records(doc, *key, device=None):
    return [
        r for r in row(doc, *key).gradients if device in (None, (r.get("setup") or {})["device"])
    ]


def failure(**changes):
    return {
        "likelihood": {"dataset_type": "imaging", "variant": "delaunay"},
        "instrument": "ao",
        "setup_id": "jax_cpu_sparse_fp64",
        "host_class": "hpc_ral_cpu",
        "model_variant": "default",
        "regime": "standard",
        "measurement": "gradient",
        "reason": "out_of_memory",
        "detail": "Killed at 512 GB",
        "evidence": {"path": "scripts/gradient_p6.py", "fragment": "P6_OOM"},
        "release_pin": "2026.10.25.1",
        "measured_at": None,
        **changes,
    }


def gradient_table(html):
    return re.search(r'<table class="evidence-table gradient-table">.*?</table>', html, re.S)[0]


# ---- rows and counts ----


def test_the_captured_evidence_gives_the_audited_counts(doc):
    f = gradients.facts(doc, NOTES, "lens")
    assert (len(f.rows), len(f.records), f.measured) == (40, 77, 39)
    assert len({r.likelihood for r in f.rows}) == 23
    assert f.optimal == {"cpu": (12, 37), "gpu": (34, 40)}
    assert f.record_words == {
        "Not smooth": 42,
        "Matches": 12,
        "Wrong here": 11,
        "Not settled": 8,
        "Flat steps": 4,
    }
    assert f.words == {
        "Not smooth": 22,
        "Matches": 6,
        "Wrong here": 5,
        "Not settled": 4,
        "CPU and GPU differ": 1,
        "Flat steps": 1,
        "Not measured": 1,
    }
    assert f.releases == {"2026.10.25.1": 73, "2026.12.1.1": 4}


def test_the_committed_capture_is_shown_whole():
    """Counted straight from the JSON: the nightly refresh may change the numbers, not this."""
    raw = json.loads((ORGAN_ROOT / "snapshots/lens.json").read_text())["summary"]
    cells, count, optimal = set(), 0, Counter()
    for r in raw["records"]:
        if r["status"] == "current" and r["measurement"] in ("runtime", "gradient"):
            cells.add((*r["likelihood"].values(), r["instrument"]))
        if r["status"] == "current" and r["measurement"] == "gradient":
            count += 1
            optimal[r["setup"]["device"]] += r["class"] == "optimal"
    for f in raw.get("failures") or []:
        if f["measurement"] in ("runtime", "gradient"):
            cells.add((*f["likelihood"].values(), f["instrument"]))
    f = gradients.facts(raw, NOTES, "lens")
    assert {(*r.likelihood, r.instrument) for r in f.rows} == cells
    assert len(f.rows) == len(cells)
    assert len(f.records) == count
    assert {d: n for d, (n, _) in f.optimal.items()} == {d: optimal[d] for d in ("cpu", "gpu")}
    table = gradient_table(gradients.section_html([snap(raw)], NOTES))
    assert table.count(">evidence</a>") >= count


def test_every_record_is_in_the_table_and_nothing_is_an_example(doc):
    html = gradients.section_html([snap(doc)], NOTES)
    table = gradient_table(html)
    for r in doc["records"]:
        if r["measurement"] == "gradient":
            assert r["evidence"]["path"] in table
    assert table.count(">evidence</a>") == 77
    page = html + gradients.glance_html([snap(doc)], NOTES)
    assert "example" not in page.lower() and "placeholder" not in page.lower()


# ---- speed ----


def test_numba_shows_the_estimate_and_jax_its_measured_time(doc):
    numba = row(doc, "imaging", "delaunay", "hst").speed("cpu")
    assert gradients.speed_label(numba) == "numba"
    assert gradients.speed_value(numba) == setup_browser.twelve_core_s(numba)
    assert gradients.speed_value(numba) != setup_browser.runtime_s(numba)
    jax = row(doc, "imaging", "mge", "hst").speed("cpu")
    assert gradients.speed_label(jax) == "JAX, 8 cores"
    assert gradients.speed_value(jax) == setup_browser.runtime_s(jax)
    jax["resources"]["cpus_per_eval"] = 4
    assert gradients.speed_label(jax) == "JAX, 4 cores"
    jax["resources"] = {}
    assert gradients.speed_label(jax) == "JAX, cores not recorded"


def test_speed_takes_the_best_class_and_labels_the_rest(doc):
    hard = row(doc, "multi_galaxy_hard", "delaunay", "hst")
    assert hard.speed("gpu")["class"] == "experimental"
    html = gradients.glance_html([snap(doc)], NOTES)
    line = re.search(r"<tr data-row=\"\[[^>]*multi_galaxy_hard[^>]*delaunay.*?</tr>", html)[0]
    assert "experimental" in line
    # Two secondary set-ups tie; the one with a measured gradient is shown, whatever its speed.
    cube = row(doc, "datacube", "delaunay", "sma")
    assert cube.speed("gpu")["setup_id"] == "jax_gpu_sparse_fp64_wtilde"
    cube.speed("gpu")["projected_node_throughput"]["per_call_s"] = 1e9
    assert cube.speed("gpu")["setup_id"] == "jax_gpu_sparse_fp64_wtilde"


def test_other_variants_and_sizes_never_give_the_speed(doc):
    for r in doc["records"]:
        if r["measurement"] == "runtime" and r["instrument"] == "hst":
            r["regime"] = "source_pixels_784"
    assert row(doc, "imaging", "mge", "hst").speed("cpu") is None


@pytest.mark.parametrize(
    "value,text",
    [(8.9e-6, "8.9 µs"), (0.00039, "0.39 ms"), (0.0163, "16.3 ms"), (0.348, "348 ms")]
    + [(1.44, "1.4 s"), (190.2, "190 s"), (None, "—"), (0.09996, "100 ms"), (0.9996, "1.0 s")],
)
def test_times_read_in_a_sensible_unit(value, text):
    assert gradients.seconds(value) == text


# ---- words ----


def _record(classes, status="fail", **block):
    return {
        "likelihood": {"dataset_type": "weak", "variant": "x"},
        "instrument": "simple",
        "setup": {"device": "cpu"},
        "gradient": {"fd_status": status, "fd_sweep_classes": classes, "finite": True, **block},
    }


@pytest.mark.parametrize(
    "classes,status,word,tone",
    [
        (["agree"] * 3, "pass", "Matches", "ok"),
        (["agree", "mismatch", "agree"], "fail", "Wrong here", "bad"),
        (["no_plateau", "mismatch", "zero"], "fail", "Wrong here", "bad"),
        (["zero"] * 3, "fail", "Flat steps", "warn"),
        (["agree", "agree", "zero"], "fail", "Flat steps", "warn"),
        (["zero", "no_plateau", "agree"], "fail", "Not settled", "warn"),
        (["agree"] * 2, "fail", "Not checked", "warn"),
        (None, "fail", "Not checked", "warn"),
        (None, "not_assessed", "Not checked", "warn"),
    ],
)
def test_words_come_from_the_recorded_classes(classes, status, word, tone):
    assert gradients.result(_record(classes, status)) == (word, tone)


def test_a_gradient_that_is_not_finite_never_reads_as_a_match():
    assert gradients.result(_record(["agree"] * 3, finite=False))[0] == "Not finite"


def test_a_record_without_a_block_still_renders(doc):
    target = records(doc, "weak", "isothermal", "simple", device="cpu")[0]
    target.pop("gradient")
    assert gradients.record_class(target) is None
    assert "Not checked" in gradients.section_html([snap(doc)], NOTES)
    assert gradients.glance_markdown([snap(doc)], NOTES)


@pytest.mark.parametrize(
    "key,word,use",
    [
        (("weak", "isothermal", "simple"), "Matches", "Reasonable to try"),
        (("imaging", "mge", "hst"), "Wrong here", "Not yet"),
        (("imaging", "delaunay", "hst"), "Not smooth", "Not shown to work"),
        (("imaging", "rectangular", "ao"), "Not smooth", "Not shown to work"),
        (("interferometer", "rectangular", "sma"), "Not settled", "Not shown to work"),
        (("point_source_image", "image_plane", "simple"), "Flat steps", "Not shown to work"),
        (("group", "delaunay", "euclid"), "CPU and GPU differ", "Not shown to work"),
        (("cluster", "image_plane", "simple"), "Not measured", "Unknown"),
    ],
)
def test_rows_answer_in_plain_words(doc, key, word, use):
    assert answer(doc, *key)[0] == word
    assert gradients.use_gradient(row(doc, *key))[0] == use


def test_a_cpu_gpu_disagreement_names_both(doc):
    assert answer(doc, "group", "delaunay", "euclid")[2] == "CPU: Wrong here; GPU: Not smooth"


def test_two_records_on_one_device_are_both_shown(doc):
    first = records(doc, "weak", "isothermal", "simple", device="cpu")[0]
    second = copy.deepcopy(first)
    second.update(id="second", setup_id="jax_cpu_na_fp64")
    second["gradient"].update(
        fd_status="fail", fd_sweep_classes=["mismatch"] * 3, grad_over_forward=7.77
    )
    doc["records"].append(second)
    word, _, detail = answer(doc, "weak", "isothermal", "simple")
    assert word == "Results differ"
    assert detail == "CPU: Matches; CPU: Wrong here; GPU: Matches"
    glance = gradients.glance_html([snap(doc)], NOTES)
    line = re.search(r'<tr data-row="[^>]*weak.*?</tr>', glance)[0]
    assert "4.8×" in line and "7.8×" in line


# ---- the replaced solver ----


def test_the_current_cluster_solver_reads_as_not_measured(doc):
    cluster = row(doc, "cluster", "image_plane", "simple")
    assert len(cluster.gradients) == 2 and cluster.current == []
    assert answer(doc, *("cluster", "image_plane", "simple")) == (
        "Not measured",
        "muted",
        "older solver only",
    )
    table = gradient_table(gradients.section_html([snap(doc)], NOTES))
    assert "No gradient for the default likelihood: older solver only." in table
    assert table.count("triangle variant, not the default") == 2
    # Once the default likelihood is measured, that record answers and the older ones stay listed.
    new = copy.deepcopy(cluster.gradients[0])
    new.update(id="new", model_variant="default")
    doc["records"].append(new)
    assert answer(doc, "cluster", "image_plane", "simple")[0] == "Flat steps"


def test_the_older_solver_wording_follows_the_producers_declaration(doc):
    for r in doc["records"]:
        r["limitations"] = []
    assert answer(doc, "cluster", "image_plane", "simple")[2] == "triangle variant only"
    for r in records(doc, "weak", "isothermal", "simple"):
        r["regime"] = "source_pixels_1500"
    assert answer(doc, "weak", "isothermal", "simple")[2] == "another source size only"


# ---- failures ----


def test_failures_say_what_went_wrong(doc):
    doc["failures"] = [
        failure(),
        failure(
            likelihood={"dataset_type": "weak", "variant": "new"},
            instrument="simple",
            measurement="runtime",
            reason="timeout",
        ),
        failure(measurement="compile", instrument="nowhere"),
    ]
    glance = gradients.glance_html([snap(doc)], NOTES)
    ao = re.search(r'<tr data-row="[^>]*delaunay&quot;, &quot;ao.*?</tr>', glance)[0]
    assert "Failed: out of memory" in ao and "Not smooth" in ao
    assert "Failed: ran out of time" in glance and "nowhere" not in glance
    table = gradient_table(gradients.section_html([snap(doc)], NOTES))
    assert "Failed: out of memory" in table and "Killed at 512 GB" in table
    md = "\n".join(
        gradients.glance_markdown([snap(doc)], NOTES)
        + gradients.section_markdown([snap(doc)], NOTES)
    )
    assert md.count("Failed: out of memory") == 2 and "Failed: ran out of time" in md


def test_a_capture_with_only_a_failed_gradient_still_shows_it(doc):
    doc["records"] = [r for r in doc["records"] if r["measurement"] == "runtime"]
    doc["failures"] = [failure()]
    html = gradients.section_html([snap(doc)], NOTES)
    md = "\n".join(gradients.section_markdown([snap(doc)], NOTES))
    for text in (html, md):
        assert "Killed at 512 GB" in text and "No gradient has been measured yet." in text
        assert "to within the set limit" in text


# ---- notes ----


def test_every_committed_note_is_in_use_and_sourced(doc):
    assert NOTES and gradients.unmatched_notes(NOTES, [snap(doc)]) == []
    rough = next(n for n in NOTES if n.id == "delaunay-triangle-flips")
    assert rough.accepted_by_human and rough.accepted_source
    assert [n.id for n in NOTES if n.accepted_by_human] == [rough.id]
    assert rough.accepted_source.endswith("#L306")
    rectangular = [n for n in NOTES if n.id.startswith("rectangular-")]
    assert rectangular and all("nobody has ruled" in n.note for n in rectangular)


def test_the_accepted_ruling_covers_only_what_was_measured_then(doc):
    rough = next(n for n in NOTES if n.id == "delaunay-triangle-flips")
    before = [r for r in gradient_records(doc, "delaunay") if r["measured_at"] < "2026-11-03"]
    for r in gradient_records(doc, "delaunay"):
        expected = r in before and gradients.record_class(r) == "no_plateau"
        assert rough.applies("lens", r) is expected
    # A new likelihood or instrument starts without the ruling; a covered row keeps it.
    record = copy.deepcopy(records(doc, "datacube", "delaunay", "alma")[0])
    record.update(measured_at="2027-01-01T00:00:00Z", release_pin="2027.1.1.1")
    assert rough.applies("lens", record)
    record["instrument"] = "jvla"
    assert not rough.applies("lens", record)
    record.update(instrument="hst", likelihood={"dataset_type": "imaging", "variant": "new"})
    assert not rough.applies("lens", record)
    [hard] = records(doc, "multi_galaxy_hard", "delaunay", "hst")
    [note] = gradients.notes_for(hard, NOTES, "lens")
    assert not note.accepted_by_human and "matches at very small steps" in note.note


def gradient_records(doc, prefix):
    return [
        r
        for r in doc["records"]
        if r["measurement"] == "gradient" and r["likelihood"]["variant"].startswith(prefix)
    ]


def test_every_rectangular_row_has_its_own_result(doc):
    def text(*key):
        found = {n for r in records(doc, *key) for n, _ in gradients.reasons(r, NOTES, "lens")}
        assert len(found) == 1
        return found.pop()

    for key in (("imaging", "hst"), ("imaging", "euclid"), ("group", "euclid")):
        assert "matches only at the very smallest steps" in text(key[0], "rectangular", key[1])
    assert "0.6% to 19% off" in text("imaging", "rectangular", "ao")
    assert "1.5% to 3% off" in text("imaging", "rectangular", "jwst")
    assert "7% off in the third" in text("multi_galaxy", "rectangular", "hst")


def card(doc, title, notes=NOTES):
    parts = dict(gradients.cards(gradients.facts(doc, notes, "lens")))[title]
    return "".join(p if isinstance(p, str) else p[0] for p in parts)


def test_the_unknown_card_counts_causes_and_names_cpu_gpu_gaps(doc):
    unknown = card(doc, "What is still unknown")
    false = {n.id for n in NOTES if not n.cause_known}
    rows = {
        (*r["likelihood"].values(), r["instrument"])
        for r in doc["records"]
        if r["measurement"] == "gradient" and r["model_variant"] == "default"
        for n in gradients.notes_for(r, NOTES, "lens")
        if n.id in false
    }
    assert f"The cause is not confirmed for {len(rows)} of 40 rows; the Why column" in unknown
    assert (
        "CPU and GPU disagree: Imaging, Delaunay pixels (JWST); Imaging, Delaunay pixels, natural "
        "neighbour; Interferometer, Delaunay pixels (JVLA); Group, Delaunay pixels." in unknown
    )
    # Without the notes, only the row whose recorded classes differ is named.
    bare = card(doc, "What is still unknown", notes=[])
    assert "CPU and GPU disagree: Group, Delaunay pixels." in bare
    assert "not confirmed for" not in bare


def test_each_later_fix_is_counted_against_the_releases(doc):
    old = card(doc, "How old is this?")
    assert "PyAutoArray#672 came after 73 of the 77 and was checked: it changes none" in old
    assert "PyAutoGalaxy#862 came after all 77 and has not been checked against them." in old
    html = gradients.section_html([snap(doc)], NOTES)
    md = "\n".join(gradients.section_markdown([snap(doc)], NOTES))
    for fix in gradients.FIXES:
        assert f'<a href="{fix.url}">{fix.name}</a>' in html
        assert f"[{fix.name}]({fix.url})" in md

    def pin(release):
        for r in doc["records"]:
            r["release_pin"] = release
        return card(doc, "How old is this?")

    # 2026.11.12.1 is newer than 2026.11.4.1, though it sorts before it as text.
    middle = pin("2026.11.12.1")
    assert "#672" not in middle and "PyAutoGalaxy#862 came after all 77" in middle
    for release in ("2026.12.16.1", "2027.1.1.1", None, "main"):
        assert "fixes have landed" not in pin(release)


def test_the_older_error_is_explained_before_the_table(doc):
    html = gradients.section_html([snap(doc)], NOTES)
    md = "\n".join(gradients.section_markdown([snap(doc)], NOTES))
    assert html.count("“Error” is") == md.count("“Error” is") == 1
    assert html.index("“Error” is") < html.index('gradient-table"')
    assert md.index("“Error” is") < md.index("| Likelihood |")


def test_a_cost_from_a_set_up_that_is_not_optimal_is_labelled(doc):
    delaunay = row(doc, "imaging", "delaunay", "hst")
    assert "secondary" in gradients._cost_html(delaunay, "cpu")
    assert gradients._md_cost(delaunay, "cpu").endswith("×, secondary")
    assert "optimal" not in gradients._cost_html(delaunay, "gpu")
    assert "secondary" not in gradients._cost_html(delaunay, "gpu")


@pytest.mark.parametrize("cost", [0.5, 11.6, 6999, 7001, 8e6, 3e12])
def test_the_cost_chart_draws_any_ratio(doc, cost):
    records(doc, "weak", "isothermal", "simple")[0]["gradient"]["grad_over_forward"] = cost
    chart = gradients._cost_chart(gradients.rows(doc))
    marks = [float(v) for v in re.findall(r' (?:cx|x)="([\d.]+)"', chart)]
    assert marks and max(marks) <= 640
    assert chart.count("<line") <= 9


def test_note_text_makes_no_markdown_link(doc):
    notes = [dataclasses.replace(n, note="See [here](https://example.invalid/x).") for n in NOTES]
    md = "\n".join(gradients.section_markdown([snap(doc)], notes))
    assert "[here](" not in md and r"\[here\](" in md


def test_a_note_stops_applying_when_the_class_changes(doc):
    key = ("imaging", "delaunay_nn", "hst")
    assert answer(doc, *key)[0] == "Not smooth"
    for r in records(doc, *key):
        r["gradient"].update(fd_status="pass", fd_sweep_classes=["agree"] * 3)
    assert answer(doc, *key)[0] == "Matches"
    assert gradients.notes_for(records(doc, *key)[0], NOTES, "lens") == []
    assert gradients.unmatched_notes(NOTES, [snap(doc)]) == [
        "cpu-gpu-gap-imaging-natural-neighbour"
    ]
    assert "cpu-gpu-gap-imaging-natural-neighbour" not in gradients.section_html([snap(doc)], NOTES)


def test_a_result_without_a_note_names_no_cause(doc):
    assert answer(doc, "imaging", "delaunay", "hst", notes=[])[0] == "Not settled"
    record = records(doc, "imaging", "delaunay", "hst")[0]
    [(text, note)] = gradients.reasons(record, [], "lens")
    assert note is None and text.endswith("No cause is recorded.")


def test_notes_belong_to_one_producer(doc):
    record = records(doc, "imaging", "delaunay", "hst")[0]
    assert gradients.notes_for(record, NOTES, "lens")
    assert gradients.notes_for(record, NOTES, "galaxy") == []


GOOD = {
    "id": "a-note",
    "likelihood": {"dataset_type": "imaging", "variant": "delaunay"},
    "applies_to_class": "no_plateau",
    "label": "Not smooth",
    "note": "It is rough.",
    "evidence": ["https://example.invalid/a"],
    "recorded_on": "2026-11-02",
    "cause_known": False,
    "accepted_by_human": False,
}


def _notes(root, item=None, **changes):
    entry = {k: v for k, v in {**GOOD, **changes}.items() if v is not ...}
    document = {"schema": 1, "notes": {"lens": [entry] if item is None else item}}
    (root / gradients.NOTES_FILE).write_text(yaml.safe_dump(document))
    return gradients.load_notes(root)


def test_a_minimal_note_loads(tmp_path):
    assert gradients.load_notes(tmp_path) == []
    [note] = _notes(tmp_path)
    assert note.label == "Not smooth" and note.selectors[0].dataset_types == ("imaging",)
    assert _notes(tmp_path, accepted_by_human=True, accepted_source="https://example.invalid/r")


@pytest.mark.parametrize(
    "changes,needle",
    [
        ({"applies_to_class": "wrong"}, "applies_to_class"),
        ({"applies_to_class": ["zero"]}, "applies_to_class"),
        ({"label": "Fine"}, "label"),
        ({"label": ["Not smooth"]}, "label"),
        ({"applies_to_class": "mismatch"}, "label"),
        ({"note": " "}, "note"),
        ({"evidence": []}, "evidence"),
        ({"evidence": ["javascript:alert(1)"]}, "https link"),
        ({"evidence": ['https://x.invalid/"><script>']}, "https link"),
        ({"recorded_on": "yesterday"}, "recorded_on"),
        ({"cause_known": ...}, "missing"),
        ({"cause_known": "no"}, "cause_known"),
        ({"cpu_gpu_gap": "yes"}, "cpu_gpu_gap"),
        ({"second_point": "maybe"}, "second_point"),
        ({"second_point": []}, "second_point"),
        ({"likelihood": []}, "likelihood"),
        ({"accepted_by_human": "yes"}, "accepted_by_human"),
        ({"accepted_by_human": True}, "accepted_source"),
        ({"accepted_source": "https://example.invalid"}, "accepted_source"),
        ({"id": "Bad Id"}, "id"),
        ({"note": ...}, "missing"),
        ({"extra": 1}, "unknown"),
        ({"likelihood": {"dataset_type": "imaging"}}, "missing"),
        ({"likelihood": {"dataset_type": "optics", "variant": "x"}}, "unknown"),
        ({"likelihood": {"dataset_type": "imaging", "variant": "x", "device": "tpu"}}, "device"),
        ({"likelihood": "imaging"}, "mapping"),
    ],
)
def test_malformed_notes_are_refused(tmp_path, changes, needle):
    with pytest.raises(ValueError, match=gradients.NOTES_FILE) as error:
        _notes(tmp_path, **changes)
    assert needle in str(error.value)


@pytest.mark.parametrize(
    "text", ["schema: 1\nnotes: [", "", "[]", "schema: 2\nnotes: {}", "schema: 1\nnotes: []"]
)
def test_a_broken_notes_file_is_refused(tmp_path, text):
    (tmp_path / gradients.NOTES_FILE).write_text(text)
    with pytest.raises(ValueError, match=gradients.NOTES_FILE):
        gradients.load_notes(tmp_path)


def test_repeated_note_ids_are_refused(tmp_path):
    with pytest.raises(ValueError, match="repeated"):
        _notes(tmp_path, item=[GOOD, GOOD])


# ---- more than one point ----

MGE = ("imaging", "mge", "euclid")
OK = {"status": "pass", "finite": True, "sweep_classes": ["agree"] * 3, "causes": [None] * 3}
BAD = {
    "status": "fail",
    "finite": True,
    "sweep_classes": ["mismatch"] * 3,
    "causes": ["rough_function", "wrong_gradient", "rough_function"],
}
ROUGH = {**BAD, "sweep_classes": ["no_plateau"] * 3, "causes": ["insufficient_evidence"] * 3}
FLAT = {**BAD, "sweep_classes": ["zero"] * 3, "causes": ["precision_limited"] * 3}
NAN = {**BAD, "finite": False, "sweep_classes": None, "causes": None, "reason": "NaN in 2 of 9."}
SKIPPED = {**NAN, "status": "not_assessed", "finite": None, "reason": "No finite value"}


def set_points(record, *points):
    """Give a record these points, with a verdict and first-point fields that agree with them."""
    told = [p["status"] for p in points]
    status = next((s for s in ("fail", "not_assessed") if s in told), "pass")
    record["gradient"].update(
        fd_status=status,
        fd_sweep_classes=points[0]["sweep_classes"] or [],
        finite=points[0]["finite"] is not False,
        hazard=status == "fail",
        hazard_reasons=["it fails"] if status == "fail" else [],
        points=[
            {"id": f"p{i}", "description": f"Place {i}", **copy.deepcopy(p)}
            for i, p in enumerate(points)
        ],
    )


def both(doc, *points, key=MGE):
    for r in records(doc, *key):
        set_points(r, *points)


@pytest.mark.parametrize(
    "points,word,detail,use",
    [
        ((OK, OK), "Matches", "at both points", ("Reasonable to try", "ok", "")),
        (
            (BAD, OK),
            "Wrong at one point",
            "matches at the second point; likely causes: rough likelihood, wrong gradient",
            ("Not yet", "warn", "it fails at one point"),
        ),
        (
            (NAN, OK),
            "Not finite at one point",
            "matches at the second point",
            ("Not yet", "warn", "it fails at one point"),
        ),
        (
            (FLAT, OK),
            "Flat steps at one point",
            "matches at the second point; likely cause: slope too small to measure",
            ("Not yet", "warn", "it fails at one point"),
        ),
        (
            (OK, NAN),
            "Not finite",
            "at the second point only",
            ("Not shown to work", "warn", ""),
        ),
        (
            (OK, BAD),
            "Wrong here",
            "at the second point only; likely causes: rough likelihood, wrong gradient",
            ("Not yet", "bad", ""),
        ),
        (
            (ROUGH, ROUGH),
            "Not settled",
            "at both points; cause unclear",
            ("Not shown to work", "warn", ""),
        ),
        (
            (BAD, FLAT),
            "Wrong here",
            "flat steps at the second point; likely causes: slope too small to measure, "
            "rough likelihood, wrong gradient",
            ("Not yet", "bad", ""),
        ),
        (
            (OK, SKIPPED),
            "Matches at one point",
            "second point not checked",
            ("Not shown to work", "warn", ""),
        ),
        (
            (BAD, SKIPPED),
            "Wrong here",
            "second point not checked; likely causes: rough likelihood, wrong gradient",
            ("Not yet", "bad", ""),
        ),
        ((OK, OK, NAN), "Not finite", "matches at 2 of 3 points", None),
    ],
)
def test_the_result_names_the_points_it_holds_for(doc, points, word, detail, use):
    both(doc, *points)
    check = catalogue._Check()
    catalogue._gradient(check, records(doc, *MGE)[0]["gradient"], "example")
    assert check.errors == []
    assert (answer(doc, *MGE)[0], answer(doc, *MGE)[2]) == (word, detail)
    assert use is None or gradients.use_gradient(row(doc, *MGE)) == use
    for text in (
        gradients.glance_html([snap(doc)], NOTES),
        "\n".join(gradients.glance_markdown([snap(doc)], NOTES)),
    ):
        assert word in text and detail in text


def test_a_record_of_one_point_does_not_disagree_with_a_fuller_one(doc):
    [cpu] = records(doc, *MGE, device="cpu")
    set_points(cpu, BAD, OK)
    word, _, detail = answer(doc, *MGE)
    assert word == "Wrong at one point" and detail.endswith("; second point checked on CPU only")
    set_points(cpu, OK, OK)
    assert answer(doc, *MGE)[::2] == (
        "CPU and GPU differ",
        "CPU: Matches; GPU: Wrong here",
    )
    assert gradients.use_gradient(row(doc, *MGE))[0] == "Not shown to work"


@pytest.mark.parametrize(
    "cpu,gpu,word,detail,use",
    [
        (
            (FLAT, SKIPPED),
            (FLAT,),
            "Flat steps",
            "second point not checked; likely cause: slope too small to measure",
            ("Not shown to work", "warn", ""),
        ),
        (
            (OK, SKIPPED),
            (OK, OK),
            "Matches",
            "at both points; second point checked on GPU only",
            ("Not shown to work", "warn", "second point not checked on CPU"),
        ),
        (
            (NAN, SKIPPED),
            (NAN, OK),
            "Not finite at one point",
            "matches at the second point; second point checked on GPU only",
            ("Not yet", "warn", "it fails at one point"),
        ),
        ((OK, OK), (OK,), "Matches", "at both points; second point checked on CPU only", None),
        ((OK, SKIPPED), (OK,), "Matches at one point", "second point not checked", None),
        ((OK, NAN), (OK, OK), "CPU and GPU differ", "CPU: Not finite; GPU: Matches", None),
    ],
)
def test_an_unchecked_point_is_no_disagreement(doc, cpu, gpu, word, detail, use):
    set_points(records(doc, *MGE, device="cpu")[0], *cpu)
    set_points(records(doc, *MGE, device="gpu")[0], *gpu)
    assert answer(doc, *MGE)[::2] == (word, detail)
    assert use is None or gradients.use_gradient(row(doc, *MGE)) == use


def test_the_word_key_explains_each_one_point_result(doc):
    def key():
        return {w: text for w, _, text in gradients.word_key(records(doc, *MGE))}

    assert not {"… at one point", "Matches at one point"} & set(key())
    both(doc, BAD, OK)
    assert "fails at the first" in key()["… at one point"] and "Matches at one point" not in key()
    both(doc, OK, SKIPPED)
    assert "not checked" in key()["Matches at one point"] and "… at one point" not in key()


def test_the_circle_note_never_contradicts_a_second_point(doc):
    def notes(key):
        return [n.id for n in gradients.notes_for(records(doc, *key)[0], NOTES, "lens")]

    hubble = ("imaging", "mge", "hst")
    assert (notes(MGE), notes(hubble)) == (["mge-circle-other"], ["mge-circle-hubble"])
    for points, expected in (((BAD, OK), ["mge-circle-hubble"]), ((BAD, BAD), [])):
        both(doc, *points)
        both(doc, *points, key=hubble)
        assert (notes(MGE), notes(hubble)) == ([], expected)
    both(doc, BAD, SKIPPED)
    assert notes(MGE) == ["mge-circle-other"]


def test_each_point_and_its_causes_are_told(doc):
    before = card(doc, "What is still unknown")
    both(doc, {**BAD, "continuity": {"status": "failed", "reason": "It jumps."}}, NAN)
    html = html_text(gradients.section_html([snap(doc)], NOTES))
    md = "\n".join(gradients.section_markdown([snap(doc)], NOTES))
    for text in (html, md):
        assert "First point: 0 of 3 directions agree. Likely cause, by direction: rough" in text
        assert "rough likelihood (2), wrong gradient (1). Second point: the gradient is" in text
        assert "not a finite number. NaN in 2 of 9." in text
        assert "not a proof" in text
    assert "First point: Place 0. Directions: different value (rough likelihood);" in html
    assert "Slopes on either side: fails (It jumps)." in html
    assert "have no recorded cause" not in before + card(doc, "What is still unknown")


def test_the_number_of_points_is_true_for_any_mix(doc):
    def said():
        return card(doc, "What is still unknown"), gradients.glance_notes([gradients.rows(doc)])[-2]

    total = sum(r["measurement"] == "gradient" for r in doc["records"])
    text, caveat = said()
    assert gradients.ONE_POINT in text and "check at one point." in caveat
    both(doc, BAD, SKIPPED)
    assert gradients.ONE_POINT in said()[0]
    both(doc, BAD, OK)
    text, caveat = said()
    assert f"2 of {total} gradients were checked at two points, the rest at one." in text
    assert "a few points at most" in caveat and "fails at one of the points" in caveat
    for r in doc["records"]:
        if r["measurement"] == "gradient":
            set_points(r, OK, OK)
    assert gradients.TWO_POINTS in said()[0]
    assert "does not prove" in said()[1]


def test_old_records_say_nothing_of_a_second_point(doc):
    page = gradients.glance_html([snap(doc)], NOTES) + gradients.section_html([snap(doc)], NOTES)
    for text in (
        "second point",
        "at one point</b>",
        "Likely cause, by",
        'class="points"',
        "Laptop",
    ):
        assert text not in page


def test_a_laptop_check_is_listed_apart_and_never_answers(doc):
    old = copy.deepcopy(records(doc, *MGE, device="cpu")[0])
    old.update(id="laptop", status="superseded", host_class="local_laptop")
    set_points(old, BAD, OK)
    doc["records"].append(old)
    assert answer(doc, *MGE)[0] == "Wrong here"
    html = html_text(gradients.section_html([snap(doc)], NOTES))
    md = "\n".join(gradients.section_markdown([snap(doc)], NOTES))
    for text in (html, md):
        assert "Laptop checks" in text and "Earlier results" not in text
        assert "Euclid, CPU: Wrong at one point" in text and "… at one point" in text
        assert gradients.ONE_POINT not in text
        assert "Each gradient in the table was checked at one point in parameter space." in text
        assert "Some results listed below the table were checked at more than one." in text
    [line] = [x for x in md.splitlines() if x.startswith("- Imaging") and "at one point" in x]
    assert line.endswith("/gradient.json)") and "[evidence](https://github.com/" in line


# ---- the board ----


def test_the_board_places_and_links_both_sections(doc):
    page = board.render_html([snap(doc)], NOW, campaign_data=DATA)
    order = ['id="at-a-glance"', 'id="profiling-timings"', 'id="gradients"', 'id="inference-ti']
    places = [page.index(text) for text in order]
    assert places == sorted(places)
    nav = re.search(r'<nav class="board-nav".*?</nav>', page, re.S)[0]
    assert 'href="#at-a-glance"' in nav and 'href="#gradients"' in nav
    assert '<span class="section-badge">39 of 40 measured</span>' in page
    text = html_text(page)
    assert "A fail does not always mean a wrong gradient" in text
    assert "Each gradient was checked at one point" in text
    assert "does not prove that a likelihood suits gradient searches" in text
    # Every link to a reason has its target.
    linked = set(re.findall(r'href="#(gradient-note-[^"]+)"', page))
    assert linked and all(f'id="{key}"' in page for key in linked)
    md = board.render_markdown([snap(doc)], NOW, campaign_data=DATA)
    heads = ["## Every likelihood at a glance", "## Profiling Timings", "## Gradients"]
    assert [md.index(h) for h in heads] == sorted(md.index(h) for h in heads)
    assert "| Weak lensing, isothermal | Simulated |" in md and "older solver only" in md


def html_text(page):
    return re.sub(r"<[^>]+>", "", page)


def test_the_sections_add_no_hidden_pages_and_stay_small(doc):
    view = [snap(doc)]
    added = gradients.glance_html(view, NOTES) + gradients.section_html(view, NOTES)
    assert "detail-page" not in added
    assert len(added.encode()) < 200_000


def test_a_capture_without_gradients_says_so(doc):
    doc["records"] = [r for r in doc["records"] if r["measurement"] == "runtime"]
    page = board.render_html([snap(doc)], NOW, campaign_data=DATA)
    assert "No gradient has been measured yet." in page and 'class="section-badge"' not in page
    assert "Gradient<br>correct?" in page
    assert "No gradient has been measured yet." in board.render_markdown(
        [snap(doc)], NOW, campaign_data=DATA
    )


def test_older_contracts_render_without_the_sections():
    old = fixture_doc("setup_summary_v2.json")
    page = board.render_html([snap(old, 2)], NOW, campaign_data=DATA)
    md = board.render_markdown([snap(old, 2)], NOW, campaign_data=DATA)
    assert 'id="gradients"' not in page and "#at-a-glance" not in page
    assert "## Gradients" not in md and gradients.GLANCE_TITLE not in md


def test_a_first_result_and_its_replacement_are_both_kept(doc):
    assert "Earlier results" not in gradients.section_html([snap(doc)], NOTES)
    old = copy.deepcopy(records(doc, "weak", "isothermal", "simple")[0])
    old.update(id="old", status="superseded", measured_at="2026-09-01T00:00:00Z")
    old["gradient"].update(fd_status="fail", fd_sweep_classes=["mismatch"] * 3)
    doc["records"].append(old)
    assert len(gradients.facts(doc, NOTES, "lens").records) == 77
    html = gradients.section_html([snap(doc)], NOTES)
    assert "Earlier results" in html and "Wrong here, 4.8×, 2026-09-01" in html
    assert "Wrong here, 4.8×, 2026-09-01" in "\n".join(
        gradients.section_markdown([snap(doc)], NOTES)
    )


def test_captured_text_is_escaped(doc):
    bad = '<img src=x onerror="1">|'
    target = records(doc, "weak", "isothermal", "simple", device="cpu")[0]
    target.update(instrument=bad, release_pin=bad, setup_id=f"jax_cpu_{bad}", **{"class": bad})
    target["evidence"]["path"] = f"results/{bad}.json"
    target["likelihood"] = {"dataset_type": "weak", "variant": bad}
    doc["failures"] = [failure(detail=bad, instrument=bad)]
    view = [snap(doc)]
    page = gradients.glance_html(view, NOTES) + gradients.section_html(view, NOTES)
    md = "\n".join(gradients.glance_markdown(view, NOTES) + gradients.section_markdown(view, NOTES))
    assert "<img" not in page and "&lt;img" in page
    assert "<img" not in md
    for line in md.splitlines():
        if line.startswith("| "):
            assert len(re.findall(r"(?<!\\)\|", line)) in (12, 11)
