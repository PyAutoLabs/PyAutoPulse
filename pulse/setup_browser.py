"""Render setup navigation from captured v2/v3 evidence; never select scientific truth.

A v3 (lifecycle) catalogue renders a runtime-only table: filters Class (All by
default) → Dataset type → Model → Instrument → Hardware class, one row per
``runtime`` record showing ``status: current`` rows unless History is ticked.
Runtime is the producer's vmap per-call time and Est. 12 CPU its
``estimated_12_core`` value (numba CPU only), both rounded for display; each row
opens a detail page. The producer declares class and status; the board ranks
nothing, picks no fastest row and shows archived records only as a count.
"""

from __future__ import annotations

import html
import importlib.util
import json
import math
import os
import re
from pathlib import Path
from urllib.parse import quote, urlencode

from pulse import ORGAN_ROOT, catalogue
from pulse.ingest import RAW_FILE


def theme():
    candidates = [Path(os.environ["PYAUTO_BRAIN"])] if os.environ.get("PYAUTO_BRAIN") else []
    candidates += [ORGAN_ROOT.parent / "PyAutoBrain", ORGAN_ROOT / "_brain"]
    for root in candidates:
        path = root / "board/_theme.py"
        if path.is_file():
            spec = importlib.util.spec_from_file_location("pulse_board_theme", path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module
    raise RuntimeError("Shared theme unavailable: set PYAUTO_BRAIN to a PyAutoBrain checkout.")


def assets():
    return (
        (ORGAN_ROOT / "pulse/setup_browser.css").read_text(),
        (ORGAN_ROOT / "pulse/measurement_presentation.js").read_text()
        + "\n"
        + (ORGAN_ROOT / "pulse/setup_browser.js").read_text(),
    )


CLASS_OPTIONS = (
    ("all", "All"),
    ("optimal", "Optimal"),
    ("secondary", "Secondary"),
    ("experimental", "Experimental"),
)
# The selector order after Class; each is a data-* attribute on every row.
FILTERS = (
    ("dataset_type", "Dataset type"),
    ("variant", "Model"),
    ("instrument", "Instrument"),
    ("host_class", "Hardware class"),
)
PRECISIONS = ("fp64", "fp32", "fp16", "bf16", "mixed")
PNT = "projected_node_throughput"
KNOWLEDGE_BASE_URL = "https://github.com/PyAutoLabs/PyAutoPulse/blob/main/knowledge/"
DP = 5  # display rounding of every per-call time (presentation only)


def knowledge_pages(root: Path = ORGAN_ROOT) -> list[tuple[str, str]]:
    """``(title, url)`` for every ``knowledge/*.md`` page, ordered by file name.

    The title is the page's first ``# `` heading (the file stem if it has none).
    """
    pages = []
    for path in sorted((Path(root) / "knowledge").glob("*.md")):
        title = next(
            (ln[2:].strip() for ln in path.read_text().splitlines() if ln.startswith("# ")),
            path.stem,
        )
        pages.append((title, KNOWLEDGE_BASE_URL + path.name))
    return pages


def _knowledge_html() -> str:
    links = "".join(
        f'<p data-id="knowledge-link"><a href="{html.escape(url)}" target="_blank" '
        f'rel="noopener" title="Opens in a new tab">{html.escape(title)}</a></p>'
        for title, url in knowledge_pages()
    )
    return f'<div data-id="knowledge-links">{links}</div>'


def extra_information_html() -> str:
    """The top-level "Extra Information" board section: every knowledge page link."""
    return (
        '<section id="extra-information"><h2>Extra Information</h2>'
        + _knowledge_html()
        + "</section>"
    )


def extra_information_markdown() -> str:
    """The Markdown twin of :func:`extra_information_html`."""
    links = [f"- [{title}]({url})" for title, url in knowledge_pages()]
    return "\n".join(["## Extra Information", "", *links, ""])


def lifecycle(doc) -> bool:
    return isinstance(doc, dict) and doc.get("version") == 3


def _row_fields(record):
    likelihood = record.get("likelihood") or {}
    return {
        "class": record.get("class"),
        "status": record.get("status"),
        "dataset_type": likelihood.get("dataset_type"),
        "variant": likelihood.get("variant"),
        "instrument": record.get("instrument"),
        "host_class": record.get("host_class"),
    }


def precision(setup_id) -> str | None:
    """The precision token a setup id carries (``fp64``, ``fp32``, ``mixed``…), if any."""
    return next((t for t in str(setup_id or "").split("_") if t in PRECISIONS), None)


def setup_label(setup_id) -> str:
    """The setup id without its precision token or an ``na`` operator token.

    ``jax_gpu_sparse_fp64`` → ``jax_gpu_sparse``; ``jax_cpu_na_fp64`` → ``jax_cpu``.
    """
    return "_".join(t for t in str(setup_id or "").split("_") if t not in PRECISIONS and t != "na")


def row_order(record) -> tuple:
    """Display order: dataset type → model → instrument → setup → hardware → variant."""
    likelihood = record.get("likelihood") or {}
    return (
        str(likelihood.get("dataset_type")),
        str(likelihood.get("variant")),
        str(record.get("instrument")),
        setup_label(record.get("setup_id")),
        str(record.get("host_class")),
        variant_label(shown_variant(record), record.get("setup_id")),
    )


_SOLVER_CHANGE = re.compile(r"^point_solver_change: .*?\bchanged from (\w+) to (\w+)\b")


def shown_variant(record) -> str | None:
    """The model variant to display; the record's key is never changed.

    The producer marks the canonical rows of a cell whose point solver changed with a
    ``point_solver_change: ... changed from <old> to <new>`` limitation on its ``default``
    variant. Those rows display ``<new>`` (e.g. ``certified``) so they read beside the
    ``<old>`` variant's rows. Display only: ids, keys and class stay the producer's.
    """
    variant = record.get("model_variant")
    if variant != "default":
        return variant
    for note in record.get("limitations") or []:
        match = _SOLVER_CHANGE.match(str(note))
        if match:
            return match[2]
    return variant


def variant_label(model_variant, setup_id) -> str:
    """The lens-light variant, with a non-fp64 precision appended (``default · mixed``)."""
    p = precision(setup_id)
    return str(model_variant) if p in (None, "fp64") else f"{model_variant} · {p}"


def runtime_rows(doc) -> list[dict]:
    """The v3 ``runtime`` records the table shows (current, and superseded with History)."""
    rows = [
        r
        for r in (doc or {}).get("records") or []
        if isinstance(r, dict)
        and r.get("measurement") == "runtime"
        and r.get("status") in ("current", "superseded")
    ]
    return sorted(
        rows,
        key=lambda r: (
            *row_order(r),
            str(r.get("regime")),
            r.get("status") != "current",
            str(r.get("measured_at") or ""),
            str(r.get("id")),
        ),
    )


def default_visible(record) -> bool:
    """The default view: every class, current status, no other filter."""
    return record.get("status") == "current"


def not_measured(doc) -> list[dict]:
    """Optimal planned cells with no current record on their key (producer-declared)."""
    current = [r for r in doc.get("records") or [] if r.get("status") == "current"]
    return [
        cell
        for cell in doc.get("planned_cells") or []
        if cell.get("class") == "optimal" and not any(catalogue.covers(r, cell) for r in current)
    ]


def _cell_label(cell):
    likelihood = cell.get("likelihood") or {}
    return (
        f"{likelihood.get('dataset_type')}/{likelihood.get('variant')} · {cell.get('instrument')} · "
        f"{cell.get('setup_id')} · {cell.get('host_class')} · {cell.get('model_variant')} · "
        f"{cell.get('measurement')}"
    )


def _real(value) -> bool:
    return isinstance(value, int | float) and not isinstance(value, bool)


def fixed(value, dp: int = DP) -> str | None:
    """``value`` rounded to ``dp`` decimal places for display, else None."""
    return f"{value:.{dp}f}" if _real(value) else None


def runtime_s(record):
    """The producer's vmap per-call time (``projected_node_throughput.per_call_s``)."""
    block = record.get(PNT)
    return block.get("per_call_s") if isinstance(block, dict) else None


def twelve_core_s(record):
    """The producer's ``estimated_12_core.value_s`` (numba CPU records only)."""
    block = record.get("estimated_12_core")
    return block.get("value_s") if isinstance(block, dict) else None


def _number(value):
    return f"{value:g}" if _real(value) else "?"


def node_throughput(record):
    """``(kind, text, detail)`` for the producer's declared projection, never computed here.

    ``kind`` is ``projected``, ``not_projected`` or ``None`` (no block declared).
    ``detail`` is the explanation: η, its source, the bounding limit, the per-call
    basis and what is not modelled.
    """
    block = record.get(PNT)
    if not isinstance(block, dict):
        return None, "no node projection declared", ""
    if block.get("status") != "projected" or not block.get("hosts"):
        return "not_projected", f"not projected: {block.get('reason') or 'no reason given'}", ""
    host = block["hosts"][0]
    eta = block.get("parallel_efficiency") or {}
    limits = ", ".join(f"{k} {_number(v)}" for k, v in (host.get("limits") or {}).items())
    modelled = block.get("not_modelled")
    if isinstance(modelled, list):
        modelled = "; ".join(str(m) for m in modelled)
    text = (
        f"{_number(host.get('calls_per_s'))} calls/s · {_number(host.get('workers'))} workers "
        f"({host.get('bound_by')}-bound) on {host.get('host')}"
    )
    detail = (
        f"Projected, not measured. η (parallel efficiency) {_number(eta.get('value'))}"
        + (f" ({eta['kind']})" if eta.get("kind") else "")
        + f", source: {eta.get('source')}. Bound by {host.get('bound_by')} "
        f"(worker caps: {limits}). Per call {_number(block.get('per_call_s'))} s from "
        f"{block.get('per_call_source')}. Not modelled: {modelled}"
    )
    return "projected", text, detail


def _e(value) -> str:
    return html.escape(str(value), quote=True)


def time_cell(value, title: str, missing: str, bars=None) -> str:
    """A right-aligned 5-DP time cell; the exact value stays in the tooltip.

    Weight comes from the row: CSS bolds ``tr[data-class="optimal"]`` rows only.
    With a :class:`GroupBars`, a thin bar (hidden from screen readers) follows the
    number and the tooltip adds the slowdown ratio; a missing or non-positive value,
    or a group with no reference time, draws none.
    """
    shown = fixed(value)
    if shown is None:
        return f"<td class='num'><span class='muted' title='{_e(missing)}'>—</span></td>"
    ratio = bars.ratio(value) if bars else None
    tip = f"{value} s · {title}"
    bar = ""
    if ratio is not None:
        tip += f" · {ratio:.1f}× the fastest on this instrument in this group"
        bar = (
            f"<span class='time-track' aria-hidden='true'><span class='bar-{bar_tone(ratio)}' "
            f"style='width:{bar_width(ratio):.1f}%'></span></span>"
        )
    return f"<td class='num'><span class='time' title='{_e(tip)}'>{shown}</span>{bar}</td>"


# The Profiling Timings bars: each time as a slowdown ratio to the fastest Runtime or
# Est. 12 CPU of its instrument in its heading group (default-visible rows), on a log scale from 1× (a
# short stub) to 10× (full width, capped). Presentation only: the board divides two
# displayed times of one producer group for a bar's length and colour, never for a
# verdict, a ranking or a table value.
BAR_FLOOR = 4.0  # % of the track the 1× reference keeps, so it stays visible
BAR_CAP = 10.0
BAR_CAPTION = (
    "Bars: time relative to the fastest Runtime or Est. 12 CPU for the same instrument "
    "in the same group (log scale, capped at 10×). Green under 2×, yellow 2–10×, "
    "red 10× or slower."
)


def bar_width(ratio: float) -> float:
    """1× → the floor, 10× and beyond → 100 %, log10 in between."""
    t = min(1.0, max(0.0, math.log10(max(ratio, 1.0)) / math.log10(BAR_CAP)))
    return BAR_FLOOR + (100.0 - BAR_FLOOR) * t


def bar_tone(ratio: float) -> str:
    """``ok`` under 2×, ``warn`` from 2× to under 10×, ``bad`` at 10× or slower."""
    return "ok" if ratio < 2 else "warn" if ratio < BAR_CAP else "bad"


def _times(record) -> list:
    return [runtime_s(record), twelve_core_s(record)]


class GroupBars:
    """One heading group's reference: its fastest default-visible Runtime or Est. 12 CPU.

    A group with no default-visible time (history only) falls back to its fastest
    time over every row, so revealed history still reads against its own group.
    """

    def __init__(self, group):
        def fastest(rows):
            values = [v for r in rows for v in _times(r) if _real(v) and v > 0]
            return min(values) if values else None

        self.reference = fastest([r for r in group if default_visible(r)]) or fastest(group)

    def ratio(self, value) -> float | None:
        if self.reference is None or not _real(value) or value <= 0:
            return None
        return max(1.0, value / self.reference)


def instrument_bars(group) -> dict:
    """One :class:`GroupBars` per instrument of a heading group.

    Instruments differ in data size, so a bar compares setups of one likelihood on
    the same instrument (which hardware runs it fastest), never across instruments.
    """
    instruments = dict.fromkeys(r.get("instrument") for r in group)
    return {i: GroupBars([r for r in group if r.get("instrument") == i]) for i in instruments}


def detail_href(view: str, instance: str, record_id: str) -> str:
    """The same-page route of one detail page (``?view=setup|run&instance=&record=``)."""
    return "?" + urlencode({"view": view, "instance": instance, "record": record_id})


def open_link(view: str, instance: str, record_id: str, label: str) -> str:
    return (
        f'<td class="open"><a class="row-open" data-detail-link '
        f'href="{_e(detail_href(view, instance, record_id))}" '
        f'aria-label="{_e(label)}" title="{_e(label)}">›</a></td>'
    )


def selectors(instance_key: str, keys, values_of, with_class: bool) -> str:
    """The filter buttons over server-rendered rows (shared by both timing tables)."""
    fields = []
    if with_class:
        fields.append(
            f'<label for="lifecycle-{_e(instance_key)}-class">Class'
            f'<select id="lifecycle-{_e(instance_key)}-class" data-filter="class">'
            + "".join(
                f'<option value="{v}"{" selected" if v == "all" else ""}>{t}</option>'
                for v, t in CLASS_OPTIONS
            )
            + "</select></label>"
        )
    for key, title in keys:
        fields.append(
            f'<label for="lifecycle-{_e(instance_key)}-{key}">{title}'
            f'<select id="lifecycle-{_e(instance_key)}-{key}" data-filter="{key}">'
            '<option value="" selected>All</option>'
            + "".join(f'<option value="{_e(v)}">{_e(v)}</option>' for v in values_of(key))
            + "</select></label>"
        )
    return f'<div class="selectors lifecycle-selectors">{"".join(fields)}</div>'


def tally(count: int, history: bool) -> str:
    """The green results tally, top right, above History when there is one."""
    noun = "result" if count == 1 else "results"
    tip = "Current results (superseded excluded)" if history else "Results in this table"
    return (
        f'<div class="table-tools"><span class="tally" data-id="tally" title="{tip}">'
        f"{count} {noun}</span>"
        + (
            '<label class="history-toggle"><input type="checkbox" data-filter="history"> '
            "History (include superseded)</label>"
            if history
            else ""
        )
        + "</div>"
    )


# Categorical columns hidden while every visible row shares one value; the caption
# above the table names the shared values. Filters and detail pages keep them all.
PHRASES = {
    "regime": "{} size",
    "lens_light": "{} lens light",
    "class": "{}",
    "sampler": "{} sampler",
    "cores": "{} cores",
}


def constant_columns(rows, columns) -> dict[str, str]:
    """``{key: value}`` for each ``(key, value_of)`` column one value spans (rows ≥ 1)."""
    out = {}
    for key, value_of in columns:
        values = {str(value_of(r)) for r in rows}
        if len(values) == 1:
            out[key] = values.pop()
    return out


def constant_caption(constants: dict[str, str]) -> str:
    return (
        "All rows: " + " · ".join(PHRASES[k].format(v) for k, v in constants.items())
        if constants
        else ""
    )


def caption_html(constants) -> str:
    text = constant_caption(constants)
    return (
        f'<p class="constant-caption" data-id="constant-caption"{"" if text else " hidden"}>'
        f"{_e(text)}</p>"
    )


# Column headers are two lines: the name, then its unit in brackets (italic, muted).
UNITS = {
    "Runtime": "s",
    "Est. 12 CPU": "s",
    "Profiling runtime": "s",
    "Cores": "cores",
    "Wall": "s",
    "Likelihood evals": "evals",
    "Implied time": "s / eval",
}


def head_label(name: str) -> str:
    unit = UNITS.get(name)
    return (
        f'<span class="th-name">{_e(name)}</span>'
        f'<span class="th-unit">{"(" + _e(unit) + ")" if unit else "&nbsp;"}</span>'
    )


def md_title(name: str) -> str:
    """One-line Markdown header: the unit in brackets after the name."""
    unit = UNITS.get(name)
    return f"{name} ({unit})" if unit else name


def th(name: str, cls: str = "") -> str:
    klass = f' class="{cls}"' if cls else ""
    return f"<th{klass}>{head_label(name)}</th>"


def col_th(key, title, constants, cls="") -> str:
    hidden = " hidden" if key in constants else ""
    klass = f' class="{cls}"' if cls else ""
    return (
        f'<th data-col="{key}" data-phrase="{_e(PHRASES[key])}"{klass}{hidden}>'
        f"{head_label(title)}</th>"
    )


def col_td(key, value, constants, cls="") -> str:
    hidden = " hidden" if key in constants else ""
    klass = f' class="{cls}"' if cls else ""
    return f'<td data-col="{key}" data-value="{_e(value)}"{klass}{hidden}>{_e(value)}</td>'


def lens_light(record) -> str:
    return variant_label(shown_variant(record), record.get("setup_id"))


PROFILING_HIDEABLE = (
    ("regime", lambda r: r.get("regime")),
    ("lens_light", lens_light),
    ("class", lambda r: r.get("class")),
)


# Each likelihood (dataset type, model) is one <tbody> led by a heading row naming it,
# its project and how many setups and hardware classes it has in the default view.
# Instrument stays an ordinary column. The heading hides (JS) while no row under it shows.
LIFECYCLE_COLUMNS = 9  # Instrument … Class, plus the Open cell
ACRONYMS = {"mge": "MGE", "nn": "NN", "rtu": "RTU", "hst": "HST", "jwst": "JWST", "sma": "SMA"}


def _words(value) -> str:
    return " ".join(ACRONYMS.get(w, w) for w in str(value).split("_"))


def likelihood_key(record) -> tuple[str, str]:
    likelihood = record.get("likelihood") or {}
    return str(likelihood.get("dataset_type")), str(likelihood.get("variant"))


def likelihood_title(key) -> str:
    """``("multi_galaxy", "delaunay_nn")`` → ``Multi galaxy, Delaunay NN``.

    The catalogue carries no human likelihood label, so the producer's keys are made
    readable: underscores become spaces, known acronyms are upper-cased and each part
    starts with a capital letter.
    """
    parts = [_words(k) for k in key]
    return ", ".join(p[:1].upper() + p[1:] for p in parts)


def likelihood_groups(records) -> list[tuple[tuple[str, str], list[dict]]]:
    """``records`` (already in :func:`row_order`) split by likelihood, order kept."""
    groups: dict[tuple[str, str], list[dict]] = {}
    for r in records:
        groups.setdefault(likelihood_key(r), []).append(r)
    return list(groups.items())


def _plural(n: int, noun: str) -> str:
    return f"{n} {noun}{'' if n == 1 else 'es' if noun.endswith('s') else 's'}"


def group_summary(group) -> str:
    """``5 setups on 2 hardware classes`` over the group's default-visible rows.

    A setup is one row (as in the board's "current runtime setups"), so the group
    counts add up to the tally; hardware classes are the distinct ones among them.
    """
    shown = [r for r in group if default_visible(r)]
    if not shown:
        return "superseded results only (tick History)"
    hosts = {str(r.get("host_class")) for r in shown}
    return f"{_plural(len(shown), 'setup')} on {_plural(len(hosts), 'hardware class')}"


def project_name(instance) -> str:
    from pulse.board import project_label  # board imports this module

    return project_label(instance)


def group_head(key, group, project: str) -> str:
    hidden = "" if any(default_visible(r) for r in group) else " hidden"
    return (
        f'<tr class="group-head"{hidden}><th colspan="{LIFECYCLE_COLUMNS}" scope="rowgroup">'
        f'{_e(likelihood_title(key))} <span class="muted">· {_e(project)} · '
        f"{_e(group_summary(group))}</span></th></tr>"
    )


def _lifecycle_row(r, instance, constants, bars=None) -> str:
    e = _e
    attrs = "".join(f' data-{k.replace("_", "-")}="{e(v)}"' for k, v in _row_fields(r).items())
    hidden = "" if default_visible(r) else " hidden"
    block = r.get(PNT) if isinstance(r.get(PNT), dict) else {}
    return (
        f'<tr data-record="{e(r.get("id"))}"{attrs}{hidden}>'
        f"<td>{e(r.get('instrument'))}</td>"
        + col_td("regime", r.get("regime"), constants)
        + f"<td><code>{e(setup_label(r.get('setup_id')))}</code></td>"
        f"<td>{e(r.get('host_class'))}</td>"
        + col_td("lens_light", lens_light(r), constants)
        + time_cell(
            runtime_s(r),
            f"per call, {block.get('per_call_source') or 'source not declared'}",
            "no vmap per-call time declared",
            bars,
        )
        + time_cell(
            twelve_core_s(r),
            "producer estimate at 12 cores",
            "numba CPU setups only",
            bars,
        )
        + col_td("class", r.get("class"), constants)
        + open_link("setup", instance.instance, r.get("id"), "Open this setup's details")
        + "</tr>"
    )


def _render_lifecycle(snapshot):
    doc = snapshot.doc
    instance = snapshot.instance
    e = _e
    records = runtime_rows(doc)
    filters = selectors(
        instance.instance,
        FILTERS,
        lambda key: sorted({str(_row_fields(r)[key]) for r in records}),
        with_class=True,
    )
    constants = constant_columns([r for r in records if default_visible(r)], PROFILING_HIDEABLE)
    project = project_name(instance)
    rows = []
    for key, group in likelihood_groups(records):
        bars = instrument_bars(group)
        rows.append(f"<tbody data-group>{group_head(key, group, project)}")
        rows += [_lifecycle_row(r, instance, constants, bars[r.get("instrument")]) for r in group]
        rows.append("</tbody>")
    visible = sum(default_visible(r) for r in records)
    missing = not_measured(doc)
    coverage = (
        f'<details class="lifecycle-coverage" data-id="coverage"><summary>Coverage: '
        f"{len(missing)} optimal cell{'' if len(missing) == 1 else 's'} not measured</summary>"
        + (
            "<ul>" + "".join(f"<li>{e(_cell_label(c))}</li>" for c in missing) + "</ul>"
            if missing
            else "<p>Every planned optimal cell has a current record.</p>"
        )
        + "</details>"
    )
    return (
        f'<section class="setup-browser lifecycle-browser" data-setup-browser="{e(instance.instance)}" '
        f'data-lifecycle aria-label="{e(instance.repo)} setups">'
        + filters
        + tally(visible, history=True)
        + caption_html(constants)
        + '<div class="tablewrap"><table class="lifecycle-table"><thead><tr>'
        + th("Instrument")
        + col_th("regime", "Source size", constants)
        + th("Setup")
        + th("Hardware class")
        + col_th("lens_light", "Lens light", constants)
        + th("Runtime", "num")
        + th("Est. 12 CPU", "num")
        + col_th("class", "Class", constants)
        + "<th class='open'><span class='visually-hidden'>Details</span></th>"
        f"</tr></thead>{''.join(rows)}</table></div>"
        + f'<p class="bar-caption muted" data-id="bar-caption">{e(BAR_CAPTION)}</p>'
        + f'<p class="empty" data-id="no-rows"{" hidden" if visible else ""}>'
        "No record matches this selection.</p>" + coverage + "</section>"
    )


# ------------------------------------------------ v3: per-row detail pages ---

SIBLING_KEY = ("instrument", "setup_id", "host_class", "model_variant", "regime")
PANELS = (
    ("runtime", "Likelihood runtime"),
    ("breakdown", "Likelihood breakdown"),
    ("compile", "Compilation and setup"),
    ("memory_host", "Memory (host)"),
    ("memory_device", "Memory (device)"),
    ("parity", "Parity"),
)


def sibling_key(record) -> str:
    """The cell a record belongs to: likelihood, instrument, setup, hardware, variant, regime."""
    return json.dumps(
        [record.get("likelihood"), *(record.get(k) for k in SIBLING_KEY)], sort_keys=True
    )


def _fmt(value, unit) -> str:
    """Four significant figures in the record's own unit (display only)."""
    return f"{value:.4g} {unit}" if _real(value) else "—"


def _metric_label(name: str) -> str:
    return name.removeprefix("steps.")


def _metric_panel(records, title, axis) -> str:
    """One metric-panel of the old setup page: a bar per value within each record."""
    e = _e
    if not records:
        return (
            f'<details class="metric-panel" data-axis="{axis}"><summary>{e(title)}</summary>'
            f'<p class="empty">No {e(title.lower())} recorded for this setup.</p></details>'
        )
    parts = [f'<details class="metric-panel" data-axis="{axis}" open><summary>{e(title)}</summary>']
    for r in records:
        values = {k: v for k, v in (r.get("values") or {}).items() if _real(v)}
        unit = r.get("unit")
        total = values.get("component_total") if axis == "breakdown" else None
        scale = "component total" if total else "largest value"
        denominator = total or max((abs(v) for v in values.values()), default=0)
        caption = f"{scale.capitalize()} · {unit} · {r.get('status')} · measured " + str(
            r.get("measured_at") or "—"
        )
        if axis == "parity":
            parts.append(
                f"<p class='metric-meta scale-caption'>{e(unit)} · {e(r.get('status'))}</p>"
            )
            parts.append(
                '<dl class="config">'
                + "".join(
                    f"<dt>{e(_metric_label(k))}</dt><dd><strong class='metric-value' "
                    f"title='{e(v)}'>{e(f'{v:.4g}')}</strong></dd>"
                    for k, v in values.items()
                )
                + "</dl>"
            )
            continue
        parts.append(f"<p class='metric-meta scale-caption'>{e(caption)}</p>")
        labelled = {k: v for k, v in values.items() if k.startswith("steps.")}
        if axis == "breakdown" and labelled:
            # The producer's labelled step list is the panel. A raw key is dropped only
            # as the unambiguous twin of ONE labelled step (see step_twins).
            main = {k: v for k, v in values.items() if k == "component_total" or k in labelled}
            twins = step_twins(values)
            rest = {k: v for k, v in values.items() if k not in main and k not in twins}
        else:
            main, rest = values, {}
        parts.append(_metric_rows(main, unit, denominator, scale))
        if rest:
            parts.append(
                "<details class='timing-diagnostics' data-id='recorded-keys'>"
                f"<summary>All recorded keys ({len(rest)} without a labelled step)</summary>"
                "<p class='metric-meta'>Raw producer keys: cumulative prefixes and sub-steps "
                "overlap the steps above and are not additional likelihood steps. Keys whose "
                "value is identical to a labelled step are omitted.</p>"
                + _metric_rows(rest, unit, denominator, scale)
                + "</details>"
            )
    parts.append("</details>")
    return "".join(parts)


_GENERIC_TOKENS = {"jit", "steady", "per", "call", "s", "steps", "sparse", "dense", "vmap"}


def _tokens(name: str) -> set[str]:
    return {t for t in re.split(r"[^a-z0-9]+", name.lower()) if t} - _GENERIC_TOKENS


def step_twins(values: dict) -> set[str]:
    """Raw keys that duplicate exactly one labelled ``steps.*`` entry.

    A raw key is a twin only when its value equals one labelled step's value, no
    other step and no other raw key records that value, and its name shares a
    word with the step label. Any ambiguity keeps every key on show.
    """
    steps, raws = {}, {}
    for k, v in values.items():
        if k == "component_total":
            continue
        (steps if k.startswith("steps.") else raws).setdefault(v, []).append(k)
    twins = set()
    for v, labelled in steps.items():
        candidates = raws.get(v, [])
        if len(labelled) == 1 and len(candidates) == 1:
            if _tokens(labelled[0]) & _tokens(candidates[0]):
                twins.add(candidates[0])
    return twins


def _metric_rows(values, unit, denominator, scale) -> str:
    e = _e
    parts = ["<ul class='metric-list'>"]
    ordered = sorted(values.items(), key=lambda kv: (kv[0] != "component_total", -kv[1]))
    for k, v in ordered:
        width = min(100.0, 100 * abs(v) / denominator) if denominator else 0
        kind = " data-kind='total'" if k == "component_total" else ""
        parts.append(
            f"<li class='metric-row' data-metric='{e(k)}'{kind}>"
            f"<div class='metric-title'><span>{e(_metric_label(k))}</span>"
            f"<strong class='metric-value' title='Exact recorded value: {e(v)} {e(unit)}'>"
            f"{e(_fmt(v, unit))}</strong></div>"
            f"<div class='bar-track' aria-hidden='true'><div class='bar' "
            f"style='width:{width:.1f}%' data-scale='{e(scale)}'></div></div></li>"
        )
    parts.append("</ul>")
    return "".join(parts)


def _dl(pairs) -> str:
    return (
        '<dl class="config">'
        + "".join(f"<dt>{_e(k)}</dt><dd>{v}</dd>" for k, v in pairs if v not in (None, "", "None"))
        + "</dl>"
    )


def _text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, list):
        return _e("; ".join(str(v) for v in value))
    return _e(value)


def _headline(label, value_html, note="") -> str:
    note_html = f"<span class='headline-note'>{_e(note)}</span>" if note else ""
    return (
        f"<div class='headline-row'><dt>{_e(label)}</dt><dd>"
        f"<strong class='headline-value'>{value_html}</strong>{note_html}</dd></div>"
    )


def _seconds(value, missing="not recorded") -> str:
    shown = fixed(value)
    return f"<span title='{_e(value)} s'>{shown} s</span>" if shown else _e(missing)


def detail_title(project: str, record) -> str:
    likelihood = record.get("likelihood") or {}
    return " / ".join(
        str(x)
        for x in (
            project,
            likelihood.get("dataset_type"),
            likelihood.get("variant"),
            record.get("instrument"),
            setup_label(record.get("setup_id")),
            record.get("host_class"),
            variant_label(shown_variant(record), record.get("setup_id")),
        )
    )


def _evidence_dir(record) -> str | None:
    path = (record.get("evidence") or {}).get("path")
    return path.rsplit("/", 1)[0] if isinstance(path, str) and "/" in path else None


def _day(record) -> str | None:
    stamp = record.get("measured_at")
    return stamp[:10] if isinstance(stamp, str) and len(stamp) >= 10 else None


def tied_siblings(record, siblings) -> list[dict]:
    """The sibling records the detail page shows beside a runtime row.

    A current row shows the current records of its cell. A superseded row shows
    only superseded records tied to the same run: the same ``run_id``, or evidence
    in the same producer results directory measured on the same UTC calendar date
    (a directory alone can hold several runs). Nothing is tied by date proximity.
    """
    others = [r for r in siblings if r is not record and r.get("status") == record.get("status")]
    if record.get("status") != "superseded":
        return others
    home, day = _evidence_dir(record), _day(record)
    return [
        r
        for r in others
        if r.get("run_id") == record.get("run_id")
        or (home and _evidence_dir(r) == home and day and _day(r) == day)
    ]


def fit_figure_html(snapshot, record, title: str) -> str:
    """The record's ``kind: fit`` figure, shown from its commit-pinned raw URL.

    Display only: Pulse links the producer's PNG at the captured commit and never
    copies, re-renders or judges it. Empty when there is no fit figure or no commit.
    """
    path = next(
        (
            f.get("path")
            for f in record.get("figures") or []
            if isinstance(f, dict) and f.get("kind") == "fit" and isinstance(f.get("path"), str)
        ),
        None,
    )
    if not path or not snapshot.commit or not snapshot.instance.github:
        return ""
    url = RAW_FILE.format(
        github=snapshot.instance.github, sha=snapshot.commit, path=quote(path, safe="/")
    )
    return (
        '<details class="metric-panel" data-axis="fit-figure" open><summary>Fit figure</summary>'
        f'<figure class="fit-figure"><img loading="lazy" src="{_e(url)}" '
        f'alt="{_e(f"Fit figure for {title}")}" style="max-width:100%;height:auto">'
        f"<figcaption><code>{_e(path)}</code></figcaption></figure></details>"
    )


def detail_page(snapshot, record, siblings, back: str, project: str) -> str:
    """The old per-setup page, server-rendered for one runtime row (hidden until routed)."""
    e = _e
    instance = snapshot.instance
    title = detail_title(project, record)
    values = record.get("values") or {}
    block = record.get(PNT) if isinstance(record.get(PNT), dict) else {}
    kind, node_text, _detail = node_throughput(record)
    node_html = e(node_text) + (
        " <span class='projected-badge'>projected</span>" if kind == "projected" else ""
    )
    headline = [
        _headline(
            "Runtime (vmap per call)",
            _seconds(runtime_s(record), "no vmap per-call time declared"),
            f"Producer: projected_node_throughput.per_call_s from "
            f"{block.get('per_call_source') or 'an undeclared source'}",
        )
    ]
    for metric in ("single_jit_median", "single_jit_block", "vmap.per_call", "vmap.batch_time"):
        if metric in values:
            headline.append(_headline(metric, _seconds(values[metric])))
    est = (
        record.get("estimated_12_core") if isinstance(record.get("estimated_12_core"), dict) else {}
    )
    headline.append(
        _headline(
            "Est. 12 CPU",
            _seconds(twelve_core_s(record), "numba CPU setups only"),
            (est.get("ruling") or "") if est else "",
        )
    )
    headline.append(_headline("Node throughput", node_html))
    same = tied_siblings(record, siblings)
    untied = record.get("status") == "superseded" and not same
    panels = []
    for axis, panel_title in PANELS:
        rows = [record] if axis == "runtime" else [r for r in same if r.get("measurement") == axis]
        if axis == "memory_device" and not rows:
            continue
        panels.append(_metric_panel(rows, panel_title, axis))
    validation = record.get("validation") or {}
    status = _dl(
        [
            ("Class", _text(record.get("class"))),
            ("Status", _text(record.get("status"))),
            ("Decision", _text(record.get("decision_id") or "—")),
            (
                "Validation",
                _text(
                    f"{validation.get('status')}: {validation.get('reason')}"
                    if validation
                    else None
                ),
            ),
            ("Limitations", _text(record.get("limitations"))),
            ("Superseded by", _text(record.get("superseded_by"))),
            ("Source size", _text(record.get("regime"))),
            ("Lens light", _text(lens_light(record))),
            ("Release pin", _text(record.get("release_pin"))),
            ("Measured on release", _text(record.get("measured_release_pin"))),
            ("Measured at", _text(record.get("measured_at"))),
            ("Run", f"<code>{_text(record.get('run_id'))}</code>"),
            ("Record", f"<code>{_text(record.get('id'))}</code>"),
        ]
    )
    identity = record.get("identity") or {}
    resources = record.get("resources") or {}
    setup = record.get("setup") or {}
    config = _dl(
        [("Setup id", f"<code>{_text(record.get('setup_id'))}</code>")]
        + [(f"Setup {k}", _text(v)) for k, v in setup.items()]
        + [
            ("Device", _text(identity.get("device"))),
            ("Backend", _text(identity.get("backend"))),
            ("Precision", _text(identity.get("precision"))),
            ("Library version", _text(identity.get("library_version"))),
            ("Host", _text((record.get("provenance") or {}).get("host"))),
            ("CPUs per evaluation", _text(resources.get("cpus_per_eval"))),
            ("Peak RSS (GB)", _text(resources.get("peak_rss_gb"))),
            ("Resources note", _text(resources.get("reason"))),
        ]
    )
    links = {}
    for r in [record, *same]:
        ev = r.get("evidence") or {}
        if ev.get("path"):
            links.setdefault(ev["path"], f"{r.get('measurement')} evidence")
        for fig in r.get("figures") or []:
            links.setdefault(fig["path"], f"{fig.get('kind')} figure")
    evidence = "".join(
        f'<li><a href="{e(instance.blob_url(snapshot.commit, quote(path, safe="/")))}">'
        f"{e(label)}</a> <code>{e(path)}</code></li>"
        for path, label in links.items()
    )
    history = sorted(
        (r for r in siblings if r.get("measurement") == "runtime"),
        key=lambda r: str(r.get("measured_at") or ""),
        reverse=True,
    )
    history_items = "".join(
        "<li>"
        + (
            f"<b>{e(r.get('status'))}</b> (this page)"
            if r is record
            else f'<a data-detail-link href="{e(detail_href("setup", instance.instance, r.get("id")))}">'
            f"{e(r.get('status'))}</a>"
        )
        + f" · measured {e(r.get('measured_at') or '—')} · runtime "
        f"{e(fixed(runtime_s(r)) or '—')} s · <code>{e(r.get('id'))}</code></li>"
        for r in history
    )
    return (
        f'<article class="detail-page" data-view="setup" data-instance="{e(instance.instance)}" '
        f'data-record="{e(record.get("id"))}" data-title="{e(title)}" hidden>'
        f'<a class="back-link" data-detail-link data-back href="{e(back)}">← Profiling Timings</a>'
        f"<h2>{e(title)}</h2>"
        f"<p class='metric-meta'>Source size {e(record.get('regime'))} · lens light "
        f"{e(lens_light(record))} · class {e(record.get('class'))} · "
        f"status {e(record.get('status'))} · measured {e(record.get('measured_at') or '—')}</p>"
        f'<section class="headline-metrics" aria-label="Headline timings"><dl class="headline-list">'
        + "".join(headline)
        + "</dl></section>"
        + (
            "<p class='metric-meta' data-id='no-siblings'>No sibling measurements tied to "
            "this run; see History for the other records of this setup.</p>"
            if untied
            else ""
        )
        + fit_figure_html(snapshot, record, title)
        + "".join(panels)
        + '<details class="metric-panel" data-axis="status" open><summary>Status, decision and '
        "validation</summary>" + status + "</details>"
        '<details class="metric-panel" data-axis="configuration"><summary>Configuration</summary>'
        + config
        + "</details>"
        '<details class="metric-panel" data-axis="evidence" open><summary>Evidence</summary>'
        f'<ul class="evidence-list">{evidence or "<li>No evidence recorded.</li>"}</ul></details>'
        '<details class="metric-panel" data-axis="history" open><summary>History</summary>'
        f'<ul class="evidence-list">{history_items}</ul></details>'
        "</article>"
    )


def detail_pages(snapshot, back: str, project: str) -> str:
    """One hidden detail page per table row of a v3 capture (empty for other versions)."""
    doc = snapshot.doc or {}
    if not lifecycle(doc):
        return ""
    by_key: dict[str, list] = {}
    for r in doc.get("records") or []:
        if isinstance(r, dict):
            by_key.setdefault(sibling_key(r), []).append(r)
    return "".join(
        detail_page(snapshot, r, by_key.get(sibling_key(r), [r]), back, project)
        for r in runtime_rows(doc)
    )


def page_ids(snapshot) -> set[str]:
    """The record ids that have a detail page in this capture."""
    return {r.get("id") for r in runtime_rows(snapshot.doc)} if lifecycle(snapshot.doc) else set()


def render(snapshot):
    doc = snapshot.doc or {}
    if lifecycle(doc):
        return _render_lifecycle(snapshot)
    if doc.get("version") != 2:
        return ""
    instance = snapshot.instance
    payload = {
        "catalogue": doc,
        "instance": instance.instance,
        "label": instance.repo.removesuffix("_profiling").replace("autolens", "PyAutoLens"),
        "repo": instance.github_url,
        "commit": snapshot.commit,
        "shard_base": f"https://raw.githubusercontent.com/{instance.github}/{snapshot.commit}/{instance.summary_path.rsplit('/', 1)[0]}/",
        "local": snapshot.source == "local",
    }
    # A local checkout's dirty files have no immutable remote representation.
    payload["remote_shards"] = bool(snapshot.commit and snapshot.source == "remote")
    encoded = (
        json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
        .replace("<", "\\u003c")
        .replace("&", "\\u0026")
    )
    fallback = []
    for setup in doc.get("setups", []):
        ev = setup.get("evidence")
        if ev:
            url = instance.blob_url(snapshot.commit, quote(ev["path"], safe="/"))
            fallback.append(
                f'<li><a href="{html.escape(url, quote=True)}">{html.escape(setup["dataset"])} / {html.escape(setup["model"])} / {html.escape(setup.get("instrument") or "unspecified")} — {html.escape(ev["path"])}</a></li>'
            )
    return (
        f'<section class="setup-browser" data-setup-browser="{html.escape(instance.instance)}" aria-label="{html.escape(instance.repo)} setups">'
        '<script type="application/json" class="setup-payload">' + encoded + "</script>"
        '<p data-id="load-status" role="status" aria-live="polite"></p>'
        '<div data-id="navigation"></div><section data-id="results" aria-label="Selected setup" hidden></section>'
        "<noscript><details><summary>Original setup evidence (JavaScript disabled)</summary><ul>"
        + "".join(fallback)
        + "</ul></details></noscript></section>"
    )


def _md_time(value) -> str:
    shown = fixed(value)
    return f"**{shown}**" if shown is not None else "—"


def md_table(head, rows, constants) -> list[str]:
    """A Markdown table without the constant columns; ``head`` is ``(key|None, title, align)``.

    A ``str`` row is a group heading written whole into the first column.
    """
    keep = [i for i, (key, _, _) in enumerate(head) if key not in constants]
    lines = [
        "| " + " | ".join(md_title(head[i][1]) for i in keep) + " |",
        "|" + "".join("---:|" if head[i][2] == "r" else "---|" for i in keep),
    ]
    for row in rows:
        if isinstance(row, str):  # a group heading: bold, alone in the first column
            lines.append("| " + " | ".join([row] + [""] * (len(keep) - 1)) + " |")
        else:
            lines.append("| " + " | ".join(str(row[i]) for i in keep) + " |")
    caption = constant_caption(constants)
    return ([caption, ""] if caption else []) + lines


PROFILING_MD_HEAD = (
    (None, "Instrument", "l"),
    ("regime", "Source size", "l"),
    (None, "Setup", "l"),
    (None, "Hardware class", "l"),
    ("lens_light", "Lens light", "l"),
    (None, "Runtime", "r"),
    (None, "Est. 12 CPU", "r"),
    ("class", "Class", "l"),
)


def _md_row(r, esc) -> list[str]:
    return [
        esc(r.get("instrument")),
        esc(r.get("regime")),
        f"`{esc(setup_label(r.get('setup_id')))}`",
        esc(r.get("host_class")),
        esc(lens_light(r)),
        _md_time(runtime_s(r)),
        _md_time(twelve_core_s(r)),
        esc(r.get("class")),
    ]


def _markdown_lifecycle(snapshot):
    doc = snapshot.doc
    name = snapshot.instance.repo.removesuffix("_profiling")
    current = [r for r in runtime_rows(doc) if default_visible(r)]
    esc = lambda v: html.escape(str(v)).replace("|", "\\|")  # noqa: E731
    project = project_name(snapshot.instance)
    rows = []
    for key, group in likelihood_groups(current):
        rows.append(f"**{esc(likelihood_title(key))}** · {esc(project)} · {group_summary(group)}")
        rows += [_md_row(r, esc) for r in group]
    lines = [
        f"<details><summary>{html.escape(name)} — current runtime setups</summary>",
        "",
        f"[Interactive setup browser]({snapshot.instance.dashboard_url})",
        "",
        f"{len(current)} current result{'' if len(current) == 1 else 's'}.",
        "",
        *md_table(PROFILING_MD_HEAD, rows, constant_columns(current, PROFILING_HIDEABLE)),
    ]
    missing = not_measured(doc)
    lines += ["", f"Coverage: {len(missing)} optimal cell(s) not measured.", ""]
    lines += [f"- {esc(_cell_label(c))}" for c in missing]
    lines += ["", "</details>", ""]
    return lines


def markdown(snapshot):
    doc = snapshot.doc or {}
    if lifecycle(doc):
        return _markdown_lifecycle(snapshot)
    lines = [
        f"<details><summary>{snapshot.instance.repo.removesuffix('_profiling')} — choose a setup</summary>",
        "",
        f"[Interactive setup browser]({snapshot.instance.dashboard_url})",
        "",
    ]
    for dataset in sorted({s["dataset"] for s in doc.get("setups", [])}):
        lines += [f"<details><summary>{html.escape(dataset)}</summary>", ""]
        for model in sorted({s["model"] for s in doc["setups"] if s["dataset"] == dataset}):
            lines += [
                f"- **{html.escape(model)}**: "
                + ", ".join(
                    sorted(
                        {
                            html.escape(s.get("instrument") or "unspecified")
                            for s in doc["setups"]
                            if s["dataset"] == dataset and s["model"] == model
                        }
                    )
                )
            ]
        lines += ["", "</details>", ""]
    lines += ["</details>", ""]
    return lines
