"""Browser transport uses the captured commit, not the producer's build revision."""

import json
import re
from dataclasses import replace

from conftest import SHA_A, fixture_doc

from pulse import board, setup_browser
from pulse.ingest import Snapshot
from pulse.registry import Instance


def capture():
    instance = Instance(
        "lens",
        "autolens_profiling",
        "dashboard/catalogue.json",
        "profiling-summary@2",
        "https://example.invalid",
        github="PyAutoLabs/autolens_profiling",
    )
    return Snapshot(
        instance,
        "ok",
        "remote",
        fixture_doc("setup_summary_v2.json"),
        SHA_A,
        "2026-10-05T00:00:00Z",
    )


def payload(page):
    return json.loads(re.search(r'class="setup-payload">(.*?)</script>', page, re.S)[1])


def test_transport_is_pinned_to_capture_not_producer():
    snapshot = capture()
    data = payload(setup_browser.render(snapshot))
    assert data["commit"] != data["catalogue"]["producer_revision"]
    assert (
        data["shard_base"]
        == f"https://raw.githubusercontent.com/PyAutoLabs/autolens_profiling/{SHA_A}/dashboard/"
    )
    assert data["remote_shards"] is True
    assert (
        payload(setup_browser.render(replace(snapshot, source="local", dirty=True)))[
            "remote_shards"
        ]
        is False
    )


def test_embedded_catalogue_cannot_end_script_element():
    snapshot = capture()
    snapshot.doc["setups"][0]["model"] = '</script><script>alert("unsafe")</script>'
    page = setup_browser.render(snapshot)
    assert "</script><script>alert" not in page
    assert payload(page)["catalogue"] == snapshot.doc


def test_legacy_and_failed_capture_remain_accessible():
    snapshot = capture()
    assert setup_browser.render(replace(snapshot, doc=fixture_doc("lens_summary_v1.json"))) == ""
    page = board.render_html(
        [replace(snapshot, outcome="unavailable", cached=True, errors=["offline"])]
    )
    assert "capture, qualification and legacy diagnostics" not in page
    assert "cached" in page.lower()
    assert 'data-setup-browser="lens"' in page
    assert "Original setup evidence (JavaScript disabled)" in page


def test_markdown_keeps_diagnostics_collapsed():
    page = board.render_markdown([capture()])
    assert "<details><summary>Capture, qualification and legacy diagnostics" in page
    assert "| Where | Count |" not in page


def test_real_browser_fixture_preserves_capture_hashes_and_setup_identity():
    import hashlib
    from pathlib import Path

    from pulse import catalogue

    fixture = json.loads((Path(__file__).parent / "fixtures/browser_measurements.json").read_text())
    assert len(fixture["capture_commit"]) == 40
    assert catalogue.validate(fixture["catalogue"]) == []
    for manifest in fixture["catalogue"]["evidence_shards"]:
        raw = fixture["shards"][manifest["path"]]
        assert hashlib.sha256(raw.encode()).hexdigest() == manifest["sha256"]
        shard = json.loads(raw)
        assert catalogue.validate(shard) == []
        assert len(shard["records"]) == manifest["records"]
        assert shard["setups"] == [
            setup for setup in fixture["catalogue"]["setups"] if setup["id"] == manifest["setup_id"]
        ]


# ------------------------------------------------ v3: Class-first browser ---


def lifecycle_capture():
    snapshot = capture()
    return replace(snapshot, doc=fixture_doc("setup_summary_v3.json"))


def test_v3_first_select_is_class_with_all_selected():
    page = setup_browser.render(lifecycle_capture())
    selects = re.findall(r"<select[^>]*data-filter=\"([a-z_]+)\"[^>]*>(.*?)</select>", page, re.S)
    assert [key for key, _ in selects] == [
        "class",
        "dataset_type",
        "variant",
        "instrument",
        "host_class",
    ]
    options = re.findall(r'<option value="([a-z]+)"( selected)?>', selects[0][1])
    assert options == [
        ("all", " selected"),
        ("optimal", ""),
        ("secondary", ""),
        ("experimental", ""),
    ]
    assert 'data-filter="history"' in page and "checked" not in page
    assert "data-view" not in page and "Measurement" not in page


def test_v3_table_is_runtime_only_with_the_human_columns():
    page = setup_browser.render(lifecycle_capture())
    head = re.findall(r'<span class="th-name">([^<]*)</span>', page)
    units = re.findall(r'<span class="th-unit">([^<]*)</span>', page)
    assert units[:8] == ["&nbsp;"] * 5 + ["(s)", "(s)", "&nbsp;"]
    assert head[:8] == [
        "Instrument",
        "Source size",
        "Setup",
        "Hardware class",
        "Lens light",
        "Runtime",
        "Est. 12 CPU",
        "Class",
    ]
    rows = dict(re.findall(r'<tr data-record="([^"]+)"[^>]*?( hidden)?>', page))
    assert "imaging-delaunay-hst-a100-breakdown" not in rows  # runtime only
    assert rows["imaging-delaunay-hst-a100-runtime"] == ""
    assert rows["imaging-delaunay-hst-ral-runtime"] == ""  # default class: All
    assert rows["imaging-delaunay-hst-a100-mixed"] == ""
    assert rows["imaging-delaunay-hst-a100-runtime-old"] == " hidden"  # superseded
    assert 'data-status="archived"' not in page


def _row(page, rid):
    return re.search(rf'<tr data-record="{rid}".*?</tr>', page, re.S)[0]


def test_v3_runtime_is_the_producer_vmap_per_call_in_5dp():
    doc = lifecycle_capture().doc
    ral = next(r for r in doc["records"] if r["id"] == "imaging-delaunay-hst-ral-runtime")
    page = setup_browser.render(lifecycle_capture())
    row = _row(page, "imaging-delaunay-hst-ral-runtime")
    cells = re.findall(r"<td class='num'>(.*?)</td>", row)
    expected = f"{ral['projected_node_throughput']['per_call_s']:.5f}"
    assert f">{expected}</span>" in cells[0]
    assert f">{ral['estimated_12_core']['value_s']:.5f}</span>" in cells[1]
    assert "single_jit" not in row and "(single_call)" not in row
    a100 = _row(page, "imaging-delaunay-hst-a100-runtime")
    assert "numba CPU setups only" in re.findall(r"<td class='num'>(.*?)</td>", a100)[1]


def test_v3_setup_drops_precision_only_and_precision_becomes_a_variant():
    assert setup_browser.setup_label("jax_gpu_sparse_fp64") == "jax_gpu_sparse"
    assert setup_browser.setup_label("numba_cpu_sparse_fp64_wtilde") == "numba_cpu_sparse_wtilde"
    assert setup_browser.setup_label("jax_gpu_sparse_mixed_wtilde") == "jax_gpu_sparse_wtilde"
    assert setup_browser.variant_label("default", "jax_gpu_dense_fp64") == "default"
    assert setup_browser.variant_label("default", "jax_gpu_dense_mixed") == "default · mixed"
    assert setup_browser.variant_label("light_fixed", "x_fp32") == "light_fixed · fp32"
    page = setup_browser.render(lifecycle_capture())
    mixed = _row(page, "imaging-delaunay-hst-a100-mixed")
    assert "<code>jax_gpu_dense</code>" in mixed and ">default · mixed</td>" in mixed


def test_v3_tally_counts_current_results_and_clutter_is_gone():
    page = setup_browser.render(lifecycle_capture())
    tally = re.search(r'data-id="tally"[^>]*>([^<]*)<', page)[1]
    assert tally == "4 results"
    assert page.index('data-id="tally"') < page.index('data-filter="history"')
    for clutter in ("superseded (shown with History)", "ranks nothing", "decision rules"):
        assert clutter not in page


def test_v3_every_row_opens_its_detail_page():
    page = setup_browser.render(lifecycle_capture())
    row = _row(page, "imaging-delaunay-hst-a100-runtime")
    href = re.search(r'class="row-open" data-detail-link href="([^"]+)"', row)[1]
    assert href == "?view=setup&amp;instance=lens&amp;record=imaging-delaunay-hst-a100-runtime"


def test_v3_coverage_lists_optimal_cells_without_a_current_record():
    page = setup_browser.render(lifecycle_capture())
    coverage = re.search(r'data-id="coverage">(.*?)</details>', page, re.S)[1]
    assert "1 optimal cell not measured" in coverage
    assert "euclid" in coverage and "numba_cpu_sparse_fp64" not in coverage
    assert setup_browser.not_measured(lifecycle_capture().doc)[0]["instrument"] == "euclid"


def test_v3_bypasses_the_v2_payload_and_heuristics():
    page = setup_browser.render(lifecycle_capture())
    assert "setup-payload" not in page and "data-lifecycle" in page
    v2 = setup_browser.render(capture())
    assert "data-lifecycle" not in v2 and "setup-payload" in v2


def test_v3_node_throughput_is_described_with_its_basis():
    doc = lifecycle_capture().doc
    ral = next(r for r in doc["records"] if r["id"] == "imaging-delaunay-hst-ral-runtime")
    kind, text, detail = setup_browser.node_throughput(ral)
    assert kind == "projected"
    assert text == "190.5 calls/s · 40 workers (memory-bound) on ral_cpu_node"
    for needle in (
        "Projected, not measured",
        "η (parallel efficiency) 1 (upper bound)",
        "Bound by memory (worker caps: cores 236, memory 40)",
        "warm_iid_median_s",
    ):
        assert needle in detail, (needle, detail)
    sma = next(r for r in doc["records"] if r["id"] == "interferometer-mge-sma-ral-runtime")
    assert setup_browser.node_throughput(sma)[1].startswith("not projected: peak_rss_gb not")


def test_v3_markdown_shows_the_runtime_table():
    lines = "\n".join(setup_browser.markdown(lifecycle_capture()))
    assert "| Runtime (s) | Est. 12 CPU (s) | Class |" in lines
    assert "| Instrument | Source size | Setup |" in lines and "| Dataset type |" not in lines
    assert "| **Imaging, Delaunay** · PyAutoLens · 3 setups on 2 hardware classes |" in lines
    assert "| hst | standard | `jax_gpu_dense` | hpc_a100 | default |" in lines
    assert "| **Interferometer, MGE** · PyAutoLens · 1 setup on 1 hardware class |" in lines
    assert lines.index("**Imaging, Delaunay**") < lines.index("`jax_gpu_dense`")
    assert "imaging-delaunay-hst-a100-runtime-old" not in lines


def test_v3_links_every_knowledge_page_under_extra_information():
    from pulse import ORGAN_ROOT

    files = sorted((ORGAN_ROOT / "knowledge").glob("*.md"))
    pages = setup_browser.knowledge_pages()
    assert [url.rsplit("/", 1)[1] for _, url in pages] == [f.name for f in files]
    assert "cpu_parallel_vs_gpu_batched.md" in [f.name for f in files]
    for (title, url), path in zip(pages, files, strict=True):
        assert url == f"https://github.com/PyAutoLabs/PyAutoPulse/blob/main/knowledge/{path.name}"
        assert path.read_text().startswith(f"# {title}\n")
    assert "Extra Information" not in setup_browser.render(lifecycle_capture())
    page = setup_browser.extra_information_html()
    assert page.startswith('<section id="extra-information"><h2>Extra Information</h2>')
    assert page.index("Extra Information") < page.index('data-id="knowledge-links"')
    links = re.findall(r'data-id="knowledge-link">(.*?)</p>', page, re.S)
    assert len(links) == len(pages)
    for (title, url), link in zip(pages, links, strict=True):
        assert f'href="{url}"' in link and 'target="_blank"' in link
        assert f">{title}</a>" in link
    assert "Extra Information" not in "\n".join(setup_browser.markdown(lifecycle_capture()))
    markdown = setup_browser.extra_information_markdown()
    assert markdown.index("## Extra Information") < markdown.index(f"- [{pages[0][0]}]")
    for title, url in pages:
        assert f"- [{title}]({url})" in markdown


def test_knowledge_pages_reads_titles_and_orders_by_file_name(tmp_path):
    (tmp_path / "knowledge").mkdir()
    (tmp_path / "knowledge/b_page.md").write_text("Intro\n# Second page\n\n## Sub\n")
    (tmp_path / "knowledge/a_page.md").write_text("# First page\n")
    (tmp_path / "knowledge/c_page.md").write_text("no heading\n")
    (tmp_path / "knowledge/notes.txt").write_text("# ignored\n")
    base = "https://github.com/PyAutoLabs/PyAutoPulse/blob/main/knowledge/"
    assert setup_browser.knowledge_pages(tmp_path) == [
        ("First page", base + "a_page.md"),
        ("Second page", base + "b_page.md"),
        ("c_page", base + "c_page.md"),
    ]


# ------------------------------------------- v3: per-row detail pages ---


def _article(pages, rid):
    return re.search(
        rf'<article class="detail-page"[^>]*data-record="{rid}".*?</article>', pages, re.S
    )[0]


def test_v3_detail_page_per_runtime_row_restores_the_full_breakdown():
    pages = setup_browser.detail_pages(lifecycle_capture(), "#profiling-pyautolens", "PyAutoLens")
    ids = re.findall(r'<article class="detail-page"[^>]*data-record="([^"]+)"', pages)
    assert sorted(ids) == sorted(
        r["id"] for r in setup_browser.runtime_rows(lifecycle_capture().doc)
    )
    assert pages.count("<article") == pages.count(" hidden>")
    a100 = _article(pages, "imaging-delaunay-hst-a100-runtime")
    assert (
        "<h2>PyAutoLens / imaging / delaunay / hst / jax_gpu_dense / hpc_a100 / default</h2>"
        in a100
    )
    breakdown = re.search(r'data-axis="breakdown".*?</details>', a100, re.S)[0]
    for metric in ("component_total", "mapping", "inversion"):
        assert f"data-metric='{metric}'" in breakdown
    assert "width:100.0%" in breakdown  # component_total is the scale
    assert 'href="#profiling-pyautolens"' in a100 and "← Profiling Timings" in a100
    # History lists the superseded runtime on the same key as a link to its own page.
    history = re.search(r'data-axis="history".*?</details>', a100, re.S)[0]
    assert "record=imaging-delaunay-hst-a100-runtime-old" in history
    assert "(this page)" in history


def test_v3_detail_page_carries_twelve_core_node_throughput_and_status():
    pages = setup_browser.detail_pages(lifecycle_capture(), "#x", "PyAutoLens")
    ral = _article(pages, "imaging-delaunay-hst-ral-runtime")
    assert "Est. 12 CPU" in ral and "0.03500 s" in ral
    assert "190.5 calls/s · 40 workers (memory-bound) on ral_cpu_node" in ral
    assert "projected-badge" in ral
    # The projection's basis note is not shown on the page (human review 2026-12-09).
    assert "Projected, not measured" not in ral and "Not modelled" not in ral
    for label in ("Class", "Status", "Decision", "Configuration", "Evidence"):
        assert label in ral
    assert "single_call" in ral
    # The superseded page shows only superseded siblings (none here), never current ones.
    old = _article(pages, "imaging-delaunay-hst-a100-runtime-old")
    assert "data-metric='mapping'" not in old


def test_v3_detail_pages_sit_in_the_hidden_route_container():
    page = board.render_html([lifecycle_capture()], campaign_data={"campaigns": [], "tasks": []})
    container = page.index('id="detail-pages"')
    assert container < page.index('id="profiling-timings"')
    assert 'id="detail-pages" hidden' in page and 'id="detail-route-status"' in page
    assert setup_browser.page_ids(lifecycle_capture()) >= {"imaging-delaunay-hst-a100-runtime"}


def test_rows_are_ordered_by_likelihood_instrument_setup_hardware_variant():
    rows = setup_browser.runtime_rows(lifecycle_capture().doc)
    keys = [setup_browser.row_order(r) for r in rows]
    assert keys == sorted(keys)
    assert rows[0]["likelihood"]["dataset_type"] == "imaging"
    assert rows[-1]["likelihood"]["dataset_type"] == "interferometer"


def test_setup_label_drops_an_na_operator_token():
    assert setup_browser.setup_label("jax_cpu_na_fp64") == "jax_cpu"
    assert setup_browser.setup_label("jax_gpu_na_fp64") == "jax_gpu"


def test_breakdown_shows_one_entry_per_labelled_step():
    record = {
        "status": "current",
        "unit": "s",
        "values": {
            "component_total": 0.1,
            "steps.Regularized reconstruction": 0.03,
            "reconstruction_jit.steady_per_call_s": 0.03,
            "steps.Curvature matrix (F)": 0.05,
            "curvature_matrix_sparse_jit.steady_per_call_s": 0.05,
            "interpolator_prefix": 0.008,
        },
    }
    panel = setup_browser._metric_panel([record], "Likelihood breakdown", "breakdown")
    main, rest = panel.split("data-id='recorded-keys'")
    assert "data-metric='steps.Regularized reconstruction'" in main
    assert "reconstruction_jit" not in panel and "curvature_matrix_sparse_jit" not in panel
    assert "data-metric='interpolator_prefix'" in rest and "interpolator_prefix" not in main
    assert "All recorded keys (1 without a labelled step)" in rest
    assert "width:30.0%" in main  # scaled to component_total


def test_a_raw_key_is_dropped_only_as_the_unambiguous_twin_of_one_step():
    values = {
        "component_total": 1.0,
        "steps.Data vector (D)": 0.2,
        "data_vector_jit.steady_per_call_s": 0.2,  # the one twin
        "steps.Lens light images": 0.0,
        "psf_weighted_data_jit.steady_per_call_s": 0.0,  # unrelated, same value
        "steps.Ray-trace mesh grid": 0.3,
        "ray_trace_mesh_jit.steady_per_call_s": 0.3,
        "ray_trace_mesh_prefix": 0.3,  # several raw keys share 0.3: ambiguous
        "steps.Curvature matrix (F)": 0.4,
        "steps.Regularization matrix (H)": 0.4,  # several steps share 0.4
        "curvature_matrix_jit.steady_per_call_s": 0.4,
    }
    assert setup_browser.step_twins(values) == {"data_vector_jit.steady_per_call_s"}


def test_superseded_pages_show_only_siblings_tied_to_the_same_run():
    def rec(rid, measurement, status, run, path, day="2026-09-08"):
        return {
            "id": rid,
            "measurement": measurement,
            "status": status,
            "run_id": run,
            "evidence": {"path": path},
            "measured_at": f"{day}T00:00:00Z",
        }

    row = rec("r", "runtime", "superseded", "run-a", "results/x/exp1/runtime.json")
    same_dir = rec("b1", "breakdown", "superseded", "run-b", "results/x/exp1/breakdown.json")
    same_run = rec("c1", "compile", "superseded", "run-a", "results/x/exp1/runtime.json")
    other = rec("b2", "breakdown", "superseded", "run-c", "results/x/exp2/breakdown.json")
    current = rec("b3", "breakdown", "current", "run-d", "results/x/breakdown.json")
    siblings = [row, same_dir, same_run, other, current]
    assert setup_browser.tied_siblings(row, siblings) == [same_dir, same_run]
    now = rec("n", "runtime", "current", "run-e", "results/x/runtime.json")
    assert setup_browser.tied_siblings(now, [now, current, other]) == [current]
    pages = setup_browser.detail_pages(lifecycle_capture(), "#x", "PyAutoLens")
    old = _article(pages, "imaging-delaunay-hst-a100-runtime-old")
    assert "No sibling measurements tied to this run" in old
    assert "No sibling measurements" not in _article(pages, "imaging-delaunay-hst-a100-runtime")


def test_a_shared_directory_ties_only_records_from_the_same_day():
    def rec(rid, measurement, run, day):
        return {
            "id": rid,
            "measurement": measurement,
            "status": "superseded",
            "run_id": run,
            "evidence": {"path": f"results/x/history/{measurement}.json"},
            "measured_at": f"{day}T00:00:00Z",
        }

    row = rec("r", "runtime", "run-a", "2026-09-08")
    same_day = rec("b1", "breakdown", "run-b", "2026-09-08")
    older = rec("b2", "breakdown", "run-c", "2026-07-11")
    assert setup_browser.tied_siblings(row, [row, same_day, older]) == [same_day]
    assert setup_browser.tied_siblings(row, [row, older]) == []


def test_constant_columns_are_hidden_server_side_with_a_caption():
    snapshot = lifecycle_capture()
    # Keep only current rows sharing one source size, lens light and class.
    snapshot.doc["records"] = [
        r
        for r in snapshot.doc["records"]
        if r["id"] in ("imaging-delaunay-hst-a100-runtime", "imaging-delaunay-hst-a100-runtime-old")
    ] + [
        dict(r, **{"class": "optimal"})
        for r in snapshot.doc["records"]
        if r["id"] == "imaging-delaunay-hst-ral-runtime"
    ]
    page = setup_browser.render(snapshot)
    caption = re.search(r'data-id="constant-caption">([^<]*)<', page)[1]
    assert caption == "All rows: standard size · default lens light · optimal"
    for key in ("regime", "lens_light", "class"):
        assert re.search(rf'<th data-col="{key}"[^>]* hidden>', page)
        assert re.findall(rf'<td data-col="{key}"[^>]*?( hidden)?>', page) == [" hidden"] * 3
    for name in ("Instrument", "Setup"):  # never hidden
        assert f'<th><span class="th-name">{name}</span>' in page
    md = "\n".join(setup_browser.markdown(snapshot))
    assert "All rows: standard size · default lens light · optimal" in md
    assert "| Source size |" not in md and "| Lens light |" not in md and "| Class |" not in md
    assert "| Instrument | Setup | Hardware class | Runtime (s) |" in md


def test_columns_with_differing_visible_values_stay():
    page = setup_browser.render(lifecycle_capture())
    assert re.search(r'data-id="constant-caption" hidden>', page)
    assert not re.search(r'<th data-col="[a-z_]+"[^>]* hidden>', page)


def size_variant_capture():
    """The A100 runtime + breakdown also measured at a declared size (regime source_pixels_784)."""
    snapshot = lifecycle_capture()
    doc = snapshot.doc
    for rid in ("imaging-delaunay-hst-a100-runtime", "imaging-delaunay-hst-a100-breakdown"):
        record = next(r for r in doc["records"] if r["id"] == rid)
        doc["records"].append(
            dict(record, id=rid + "-784", regime="source_pixels_784", run_id="run-784")
        )
    doc["coverage"]["observed"].update(records=8, current=7)
    return snapshot


def test_a_size_variant_row_renders_beside_its_standard_row():
    from pulse import summary

    snapshot = size_variant_capture()
    assert summary.validate(snapshot.doc) == []
    # The size variant neither opens nor closes a coverage gap (coverage stays as before).
    assert [c["instrument"] for c in setup_browser.not_measured(snapshot.doc)] == ["euclid"]
    page = setup_browser.render(snapshot)
    for rid in ("imaging-delaunay-hst-a100-runtime", "imaging-delaunay-hst-a100-runtime-784"):
        assert _row(page, rid)
    assert 'data-value="source_pixels_784"' in _row(page, "imaging-delaunay-hst-a100-runtime-784")
    # Only the two sizes of one cell visible: Source size differs, so it is not hidden.
    snapshot.doc["records"] = [
        r
        for r in snapshot.doc["records"]
        if r["id"] in ("imaging-delaunay-hst-a100-runtime", "imaging-delaunay-hst-a100-runtime-784")
    ]
    page = setup_browser.render(snapshot)
    assert re.search(r'<th data-col="regime"[^>]*>', page)
    assert not re.search(r'<th data-col="regime"[^>]* hidden>', page)
    assert re.search(r'<th data-col="lens_light"[^>]* hidden>', page)
    md = "\n".join(setup_browser.markdown(snapshot))
    assert "| Source size |" in md and "source_pixels_784" in md


def test_detail_pages_never_mix_two_source_sizes():
    pages = setup_browser.detail_pages(size_variant_capture(), "#x", "PyAutoLens")
    standard = _article(pages, "imaging-delaunay-hst-a100-runtime")
    size = _article(pages, "imaging-delaunay-hst-a100-runtime-784")
    assert "imaging-delaunay-hst-a100-runtime-784" not in standard
    assert "record=imaging-delaunay-hst-a100-runtime-old" in standard
    assert "record=imaging-delaunay-hst-a100-runtime-old" not in size
    assert "Source size source_pixels_784" in size
    assert "source_pixels_784" not in standard
    for article in (standard, size):  # each size shows its own breakdown, once
        breakdown = re.search(r'data-axis="breakdown".*?</details>', article, re.S)[0]
        assert breakdown.count("data-metric='mapping'") == 1


def test_v3_time_cells_are_not_forced_bold_optimal_rows_carry_the_class():
    page = setup_browser.render(lifecycle_capture())
    assert "<b " not in re.search(r"<tbody data-group>.*</tbody>", page, re.S)[0]
    optimal = re.search(r'<tr data-record="imaging-delaunay-hst-a100-runtime"[^>]*>', page)[0]
    secondary = re.search(r'<tr data-record="imaging-delaunay-hst-ral-runtime"[^>]*>', page)[0]
    assert 'data-class="optimal"' in optimal and 'data-class="secondary"' in secondary
    css, _ = setup_browser.assets()
    assert re.search(r'tr\[data-class="optimal"\] td \{\s*font-weight: 700;', css)


def test_v3_detail_page_embeds_the_fit_figure_from_the_pinned_commit():
    snapshot = lifecycle_capture()
    pages = setup_browser.detail_pages(snapshot, "#x", "PyAutoLens")
    a100 = _article(pages, "imaging-delaunay-hst-a100-runtime")
    url = (
        f"https://raw.githubusercontent.com/PyAutoLabs/autolens_profiling/{snapshot.commit}/"
        "figures/imaging_delaunay_hst.png"
    )
    img = re.search(r"<img [^>]*>", a100)[0]
    assert f'src="{url}"' in img and 'loading="lazy"' in img
    assert 'alt="Fit figure for PyAutoLens / imaging' in img and "max-width:100%" in img
    # The evidence link stays, at the same commit.
    assert "fit figure</a>" in a100
    # A record without a fit figure shows none.
    assert "<img" not in _article(pages, "imaging-delaunay-hst-ral-runtime")
    assert setup_browser.fit_figure_html(replace(snapshot, commit=None), {"figures": []}, "t") == ""


def test_canonical_rows_of_a_solver_change_display_the_new_solver():
    snapshot = lifecycle_capture()
    doc = json.loads(json.dumps(snapshot.doc))
    rec = next(r for r in doc["records"] if r["id"] == "imaging-delaunay-hst-a100-runtime")
    old = next(r for r in doc["records"] if r["id"] == "imaging-delaunay-hst-ral-runtime")
    rec["limitations"] = [
        "point_solver_change: 2026-12-06 the canonical image-plane point solver changed from "
        "triangle to certified (human): reason. Rows of the triangle solver are model variant "
        "triangle (catalogue/solver_changes.json; evidence)"
    ]
    old["model_variant"] = "triangle"
    assert setup_browser.shown_variant(rec) == "certified"
    assert setup_browser.shown_variant(old) == "triangle"
    assert rec["model_variant"] == "default"  # the key is untouched
    page = setup_browser.render(replace(snapshot, doc=doc))
    row = _row(page, "imaging-delaunay-hst-a100-runtime")
    assert 'data-col="lens_light" data-value="certified"' in row and 'data-class="optimal"' in row
    assert 'data-record="imaging-delaunay-hst-a100-runtime"' in row
    pages = setup_browser.detail_pages(replace(snapshot, doc=doc), "#x", "PyAutoLens")
    assert "/ certified" in re.search(r'data-title="([^"]*)"', _article(pages, rec["id"]))[1]
    # No solver-change note: default stays default.
    plain = next(r for r in doc["records"] if r["id"] == "interferometer-mge-sma-ral-runtime")
    assert setup_browser.shown_variant(plain) == plain.get("model_variant")


# ------------------------------------- v3: one heading row per likelihood ---


def _groups(page):
    return re.findall(r"<tbody data-group>(.*?)</tbody>", page, re.S)


def test_v3_rows_are_grouped_by_likelihood_under_a_heading_row():
    page = setup_browser.render(lifecycle_capture())
    groups = _groups(page)
    assert len(groups) == 2
    heads = [re.search(r'<tr class="group-head"[^>]*>(.*?)</tr>', g, re.S)[1] for g in groups]
    assert 'colspan="9" scope="rowgroup"' in heads[0]
    text = [re.sub(r"<[^>]+>", "", h) for h in heads]
    assert text == [
        "Imaging, Delaunay · PyAutoLens · 3 setups on 2 hardware classes",
        "Interferometer, MGE · PyAutoLens · 1 setup on 1 hardware class",
    ]
    # Every row sits in its likelihood's group and still carries its filter attributes.
    assert 'data-record="imaging-delaunay-hst-a100-runtime-old"' in groups[0]
    assert 'data-variant="mge"' in groups[1] and 'data-variant="delaunay"' not in groups[1]
    for g in groups:
        assert g.count("<tr data-record=") == g.count('data-dataset-type="')
    # Dataset type and model moved into the heading; Instrument stays a column.
    thead = re.search(r"<thead>.*?</thead>", page, re.S)[0]
    assert "Dataset type" not in thead and ">Model<" not in thead and ">Instrument<" in thead
    assert "<td>imaging</td>" not in page and "<td>hst</td>" in page


def test_v3_group_heading_hides_when_only_history_rows_remain():
    snapshot = lifecycle_capture()
    for r in snapshot.doc["records"]:
        if r["likelihood"]["variant"] == "mge":
            r["status"] = "superseded"
    page = setup_browser.render(snapshot)
    mge = _groups(page)[1]
    assert re.search(r'<tr class="group-head" hidden>', mge)
    assert "superseded results only (tick History)" in mge
    assert 'class="group-head" hidden' not in _groups(page)[0]


def test_likelihood_title_is_readable():
    assert setup_browser.likelihood_title(("group", "delaunay")) == "Group, Delaunay"
    assert setup_browser.likelihood_title(("multi_galaxy", "delaunay_nn")) == (
        "Multi galaxy, Delaunay NN"
    )
    assert setup_browser.likelihood_title(("point_source_image", "image_plane")) == (
        "Point source image, Image plane"
    )


def test_group_headings_hide_with_their_rows_in_the_filter_script():
    _, js = setup_browser.assets()
    assert 'querySelectorAll("tr.group-head")' in js
    assert '.closest("tbody").querySelectorAll("tr[data-record]")' in js


# --------------------------------- v3: per-group slowdown bars on the times ---


def _bars(cell_html):
    return re.findall(r"<span class='bar-([a-z]+)' style='width:([0-9.]+)%'>", cell_html)


def test_bar_width_is_log_from_a_floor_at_1x_to_full_at_10x_and_capped():
    floor = setup_browser.BAR_FLOOR
    assert setup_browser.bar_width(1.0) == floor
    assert abs(setup_browser.bar_width(10**0.5) - (floor + (100 - floor) / 2)) < 1e-9  # ~3.16×
    assert setup_browser.bar_width(10.0) == 100.0
    assert setup_browser.bar_width(25.0) == 100.0
    assert setup_browser.bar_width(0.5) == floor


def test_bar_tone_thresholds():
    tone = setup_browser.bar_tone
    assert (tone(1.0), tone(1.99), tone(2.0), tone(9.99), tone(10.0), tone(40.0)) == (
        "ok",
        "ok",
        "warn",
        "warn",
        "bad",
        "bad",
    )


def test_group_reference_is_the_fastest_time_over_both_columns_of_current_rows():
    snapshot = lifecycle_capture()
    records = setup_browser.runtime_rows(snapshot.doc)
    imaging = dict(setup_browser.likelihood_groups(records))[("imaging", "delaunay")]
    bars = setup_browser.GroupBars(imaging)
    shown = [r for r in imaging if setup_browser.default_visible(r)]
    times = [v for r in shown for v in setup_browser._times(r) if v]
    assert bars.reference == min(times)
    assert bars.ratio(bars.reference) == 1.0
    assert bars.ratio(bars.reference / 2) == 1.0  # a faster history row reads as 1×
    assert abs(bars.ratio(bars.reference * 3) - 3.0) < 1e-9
    assert bars.ratio(None) is None and bars.ratio(0) is None
    # The Est. 12 CPU column of one row and the Runtime column of another share it.
    page = setup_browser.render(snapshot)
    ral = _row(page, "imaging-delaunay-hst-ral-runtime")
    record = next(r for r in shown if r["id"] == "imaging-delaunay-hst-ral-runtime")
    expected = [
        (setup_browser.bar_tone(bars.ratio(v)), f"{setup_browser.bar_width(bars.ratio(v)):.1f}")
        for v in setup_browser._times(record)
    ]
    assert _bars(ral) == expected
    a100 = _row(page, "imaging-delaunay-hst-a100-runtime")
    assert "× the fastest on this instrument in this group" in a100 and "aria-hidden='true'" in a100


def test_each_instrument_in_a_group_has_its_own_reference():
    # A much faster setup on another instrument must not turn the HST bars red.
    snapshot = lifecycle_capture()
    records = setup_browser.runtime_rows(snapshot.doc)
    imaging = dict(setup_browser.likelihood_groups(records))[("imaging", "delaunay")]
    euclid = {**imaging[0], "id": "imaging-delaunay-euclid", "instrument": "euclid"}
    bars = setup_browser.instrument_bars([*imaging, euclid])
    assert set(bars) == {"hst", "euclid"}
    assert bars["hst"].reference == setup_browser.GroupBars(imaging).reference
    assert bars["euclid"].reference == setup_browser.runtime_s(euclid)
    assert bars["euclid"].ratio(setup_browser.runtime_s(euclid)) == 1.0


def test_each_group_has_its_own_reference():
    page = setup_browser.render(lifecycle_capture())
    sma = _row(page, "interferometer-mge-sma-ral-runtime")  # alone in its group: 1×, green
    assert _bars(sma) == [("ok", f"{setup_browser.BAR_FLOOR:.1f}")]
    assert "1.0× the fastest on this instrument in this group" in sma


def test_a_missing_time_draws_no_bar():
    page = setup_browser.render(lifecycle_capture())
    cells = re.findall(
        r"<td class='num'>(.*?)</td>", _row(page, "imaging-delaunay-hst-a100-runtime")
    )
    assert "—" in cells[1] and "class='time-track'" not in cells[1]
    assert "class='time-track'" in cells[0]


def test_bar_caption_explains_ratio_and_bands_without_raw_numbers():
    snapshot = lifecycle_capture()
    page = setup_browser.render(snapshot)
    caption = re.search(r'data-id="bar-caption">([^<]*)<', page)[1]
    assert caption == (
        "Bars: time relative to the fastest Runtime or Est. 12 CPU for the same instrument "
        "in the same group (log scale, capped at 10×). Green under 2×, yellow 2–10×, "
        "red 10× or slower."
    )
    assert page.index("</table>") < page.index('data-id="bar-caption"')
    assert "class='time-track'" not in "\n".join(setup_browser.markdown(snapshot))


def test_inference_time_cells_draw_no_bar():
    assert "class='time-track'" not in setup_browser.time_cell(1.5, "t", "m")
