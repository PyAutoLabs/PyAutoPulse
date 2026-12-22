"""Build the board (``dashboard.md`` + ``dashboard.html``, plus ``badge.json`` and
the ``state.json`` organ-cockpit feed) from the ingested snapshots.

The campaign control room comes first. The evidence section has one row per registered project: scope, evidence time,
last fetch (with the resolved commit), coverage, and three separate columns
for the three notions the spec keeps apart — **integrity** (transport and
schema: ok / invalid / unavailable / unsupported / cached), **freshness**
(``valid_until``; when the producer declares none, "freshness policy
unspecified" with the evidence's age at fetch, never an invented TTL) and
**qualification** (how many records and comparisons the producer itself marks
qualified). Then one detail section per instance shows the producer's own
``limitations[]`` verbatim, its refused (excluded) rows, and its own
``comparisons[]`` grouped by hardware identity, each with links to its two
records' evidence at the captured commit and a ``/profiling triage <key>``
manual handoff. Pairs the reader refuses (axis mismatch, changed hardware,
missing endpoint) are listed apart with the reason and no ratio.

The measurements sit in two sections, each opening per project (PyAutoFit,
PyAutoLens; the label is the registry row's first ``library_refs`` entry):
**Profiling Timings** (the ``profiling-summary`` instances: the v2 setup
browser, or the v3 runtime table with one detail page per row) and
**Inference Timings** (the ``walltime-validation@1`` instances, one full-fit run
per row, each opening its own run page). A ``profiling-summary@3`` instance
also adds its producer-declared lifecycle counts (current / superseded /
archived) to its status lines. When one has rows, **Every likelihood at a glance**
opens the measurements, and **Likelihood Properties** (``pulse/properties.py``) and
**Gradients** (``pulse/gradients.py``) follow Profiling Timings.

The board never recomputes a ratio, never combines records whose axis or
hardware differs, never ranks cells across projects and never emits a
release verdict. Its output is deterministic: the pages carry no wall-clock
stamp (every time shown comes from a receipt or snapshot) and ``state.json``'s
``updated`` moves only when the feed's content does.
"""

from __future__ import annotations

import html
import json
import re
from collections import OrderedDict
from datetime import UTC, datetime
from pathlib import Path

from pulse import (
    ORGAN_ROOT,
    campaigns,
    catalogue,
    decisions,
    gradients,
    properties,
    script_timings,
    setup_browser,
)
from pulse import summary as summary_mod
from pulse.ingest import Snapshot

PAGES_URL = "https://pyautolabs.github.io/PyAutoPulse/"
REPO_URL = "https://github.com/PyAutoLabs/PyAutoPulse"
STATE_SCHEMA_VERSION = 1  # the organ-cockpit feed contract (PyAutoBrain/board/state_schema.json)
FRESHNESS_DAYS = 90  # presentation only: when an unspecified-policy feed is called out
MARKER = re.compile(r"<!-- pulse:instance name=(\S+) receipt=(\S+) outcome=(\S+) shown=(\S+) -->")


# ------------------------------------------------------------- per view ---


def _short(sha: str | None) -> str:
    return sha[:8] if sha else "—"


def _date(stamp: str | None) -> str:
    return stamp[:10] if isinstance(stamp, str) else "—"


def _days(later: str | None, earlier: str | None) -> int | None:
    a, b = summary_mod.parse_utc(later), summary_mod.parse_utc(earlier)
    if a is None or b is None:
        return None
    return max(0, (a - b).days)


def is_walltime(s: Snapshot) -> bool:
    return (s.doc or {}).get("schema") == "walltime-validation"


def is_catalogue(doc: dict | None) -> bool:
    """A setup catalogue (v2/v3) or the wall-time axis: the browser layout."""
    doc = doc or {}
    return doc.get("schema") == "walltime-validation" or doc.get("version") in (2, 3)


PROJECTS = ("PyAutoFit", "PyAutoLens")  # section order; other projects follow
INSIGHT_URL = "https://pyautolabs.github.io/PyAutoInsight/"
_REPO_PROJECT = {
    "autofit": "PyAutoFit",
    "autolens": "PyAutoLens",
    "autogalaxy": "PyAutoGalaxy",
    "autoarray": "PyAutoArray",
    "autocti": "PyAutoCTI",
}


def project_label(instance) -> str:
    """The project a registry row belongs to: its first ``library_refs`` entry."""
    refs = getattr(instance, "library_refs", ()) or ()
    if refs:
        return refs[0]
    return _REPO_PROJECT.get(instance.repo.split("_", 1)[0], instance.repo)


def project_slug(label: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", label.lower()).strip("-")


def by_project(views) -> OrderedDict[str, list[Snapshot]]:
    """Snapshots grouped by project label, PROJECTS order first, registry order kept."""
    groups: OrderedDict[str, list] = OrderedDict((p, []) for p in PROJECTS)
    for s in views:
        groups.setdefault(project_label(s.instance), []).append(s)
    return groups


def lifecycle(s: Snapshot) -> str | None:
    """``N current · N superseded · N archived`` for a v3 capture, else None."""
    doc = catalogue.timing_doc(s.doc)
    if doc.get("schema") != "profiling-summary" or doc.get("version") != 3:
        return None
    c = catalogue.lifecycle_counts(doc)
    return (
        f"{c['current']} current · {c['superseded']} superseded · {c['archived']} archived "
        "(producer-declared)"
    )


def records(s: Snapshot) -> list[dict]:
    """The records every total and state counts: property records are not timings."""
    return list(catalogue.timing_doc(s.doc).get("records") or [])


def comparisons(s: Snapshot) -> list[dict]:
    return list((s.doc or {}).get("comparisons") or [])


def pairs(s: Snapshot) -> list[summary_mod.Pair]:
    return summary_mod.pair(s.doc) if s.doc else []


def integrity(s: Snapshot) -> str:
    """Transport + schema integrity of the latest read."""
    if s.source == "local":
        dirty = {True: "dirty", False: "clean", None: "state unknown"}[s.dirty]
        where = f"local checkout {_short(s.commit)} ({dirty})"
        return where if not s.failed else f"{s.outcome} · {where}"
    if not s.failed:
        return "ok"
    if s.cached:
        return f"cached · latest fetch {s.outcome}"
    return s.outcome


def evidence(s: Snapshot) -> str:
    if not s.doc:
        return "—"
    ev = s.doc.get("evidence_updated_at")
    if ev is None:
        return f"unknown ({s.doc.get('evidence_updated_at_reason') or 'no reason given'})"
    return _date(ev)


def freshness(s: Snapshot, now: str | None = None) -> str:
    """Evidence freshness against the producer's own policy, never a global TTL."""
    if not s.doc:
        return "—"
    ev = s.doc.get("evidence_updated_at")
    vu = s.doc.get("valid_until")
    if vu is not None:
        if now is not None and summary_mod.parse_utc(now) > summary_mod.parse_utc(vu):
            return f"stale (valid_until {_date(vu)} passed)"
        return f"valid until {_date(vu)}"
    if ev is None:
        return "freshness policy unspecified · evidence time unknown"
    age = _days(s.fetched_at, ev)
    at = f" at fetch {_date(s.fetched_at)}" if s.fetched_at else ""
    aged = f"age {age} d{at}" if age is not None else "age unknown"
    return f"freshness policy unspecified · {aged}"


def qualification(s: Snapshot) -> str:
    """The producer's own qualification flags, counted, never upgraded."""
    if not s.doc:
        return "—"
    recs, comps = records(s), comparisons(s)
    if not recs:
        return "no measurements"
    if is_walltime(s):
        return f"{len(recs)} full-fit records (walltime-validation carries no qualification flag)"
    q = summary_mod.qualified_records(catalogue.timing_doc(s.doc))
    cq = sum(1 for c in comps if c.get("qualified") is True)
    return f"{q}/{len(recs)} records · {cq}/{len(comps)} comparisons qualified"


def coverage(s: Snapshot) -> str:
    if not s.doc:
        return "—"
    if not records(s):
        return "no measurements"
    cov = catalogue.timing_doc(s.doc).get("coverage") or {}
    obs = cov.get("observed") or {}
    parts = [f"{v} {k}" for k, v in obs.items()]
    parts.append(f"{len(cov.get('excluded') or [])} excluded")
    return " · ".join(parts)


def last_fetch(s: Snapshot) -> str:
    if s.source == "local":
        return f"local read · {_short(s.commit)}"
    if s.fetched_at is None and s.attempt_at is None:
        return "never"
    if s.cached:
        return f"{_date(s.fetched_at)} @ {_short(s.commit)} (attempt {_date(s.attempt_at)} failed)"
    if s.doc:
        return f"{_date(s.fetched_at)} @ {_short(s.commit)}"
    return f"attempt {_date(s.attempt_at)} failed"


def drifted(s: Snapshot) -> list[summary_mod.Pair]:
    return [p for p in pairs(s) if not p.refused and p.comparison.get("status") == "drifted"]


def triage_line(p: summary_mod.Pair) -> str:
    return f"/profiling triage {p.key}"


def receipt_url(s: Snapshot) -> str:
    return f"{REPO_URL}/blob/main/receipts/{s.instance.instance}.json"


def counts(views) -> list[tuple[str, int]]:
    """The head-of-page counts a cockpit strip can read."""
    return [
        ("Projects", len(views)),
        ("Records", sum(len(records(s)) for s in views)),
        ("Comparisons", sum(len(comparisons(s)) for s in views)),
        ("Drifted", sum(len(drifted(s)) for s in views)),
        ("Refused pairs", sum(sum(1 for p in pairs(s) if p.refused) for s in views)),
        ("Cached", sum(1 for s in views if s.cached)),
        ("Failed", sum(1 for s in views if s.failed and not s.cached)),
    ]


def _grouped(s: Snapshot) -> OrderedDict[str, list[summary_mod.Pair]]:
    """Accepted pairs by hardware group, producer order kept (never ranked);
    refused pairs last."""
    groups: OrderedDict[str, list] = OrderedDict()
    for p in pairs(s):
        if not p.refused:
            groups.setdefault(p.group, []).append(p)
    refused = [p for p in pairs(s) if p.refused]
    if refused:
        groups["refused"] = refused
    return groups


def _ratio(p: summary_mod.Pair) -> str:
    if p.refused:
        return "not shown (refused)"
    r = p.comparison.get("ratio")
    return "—" if r is None else json.dumps(r)


def _endpoint(s: Snapshot, p: summary_mod.Pair, end: str) -> tuple[str, str | None]:
    """(label, evidence URL at the captured commit) for one endpoint."""
    ref = p.comparison.get(end)
    rec = getattr(p, end)
    if ref is None:
        return "—", None
    if rec is None:
        return str(ref), None
    ev = rec.get("evidence") or {}
    url = s.instance.blob_url(s.commit, ev["path"])
    frag = ev.get("fragment")
    return (f"{ref} [{frag}]" if frag else str(ref)), url


def marker(s: Snapshot) -> str:
    receipt = s.attempt_commit or "none"
    shown = s.commit or "none"
    return (
        f"<!-- pulse:instance name={s.instance.instance} receipt={receipt} "
        f"outcome={s.outcome} shown={shown} -->"
    )


def markers(text: str) -> dict[str, dict]:
    """``{instance: {receipt, outcome, shown}}`` as recorded in a dashboard.md."""
    return {
        name: {"receipt": receipt, "outcome": outcome, "shown": shown}
        for name, receipt, outcome, shown in MARKER.findall(text or "")
    }


# ------------------------------------------------------------- markdown ---

LEDE = (
    "The cross-project view of the organism's profiling. Each `<lib>_profiling` project repo "
    "runs its producers, keeps its results and drift policy, and publishes a "
    "`profiling-summary` file. This page reads each file at one resolved commit, validates the "
    "exchange contract and shows what the producer says: it recomputes no ratio, combines no "
    "timings whose axis or hardware differs, ranks nothing across projects and issues no "
    "verdict. Judgment belongs to the Brain's profiling conductor (`/profiling triage`)."
)
NOTIONS = (
    "Three notions are kept apart: **integrity** is whether the file was fetched and meets the "
    "contract; **freshness** is the evidence's age against the producer's own `valid_until` "
    '(none declared → "freshness policy unspecified"); **qualification** is the producer\'s own '
    "flag on each record and comparison. Healthy transport never makes unknown quality green."
)


def _md_escape(text: str) -> str:
    return str(text).replace("|", "\\|").replace("\n", " ")


def _status_lines(s: Snapshot, now: str | None = None) -> list[str]:
    inst = s.instance
    out = []
    if s.source == "local":
        out.append(
            f"**Local read:** `{Path(s.checkout or '?').name}` at `{_short(s.commit)}` "
            f"({'dirty' if s.dirty else 'clean' if s.dirty is False else 'state unknown'}) — "
            "not a published capture; no receipt written."
        )
        out.append("")
    if s.cached:
        out.append(
            f"**Cached:** showing the last good capture (commit `{_short(s.commit)}`, fetched "
            f"{s.fetched_at}, evidence {evidence(s)}). The latest fetch ({s.attempt_at}) "
            f"was **{s.outcome}**: {'; '.join(s.errors) or 'no error recorded'}."
        )
    elif s.failed:
        out.append(f"**{s.outcome.capitalize()}:** {'; '.join(s.errors) or 'no error recorded'}.")
    if s.doc:
        doc = s.doc
        pol = doc.get("comparison_policy") or {}
        rev = doc.get("producer_revision")
        out += [
            f"Project `{doc.get('project')}`, scope `{doc.get('scope')}`, read from "
            f"[{inst.github}]({inst.github_url}) `{inst.summary_path}` at "
            f"[`{_short(s.commit)}`]({inst.tree_url(s.commit)}); producer revision "
            f"`{_short(rev)}`; generated {doc.get('generated_at')}; comparison policy "
            f"`{pol.get('id')}`. [Project dashboard]({inst.dashboard_url}) · "
            f"[receipt]({receipt_url(s)}).",
            "",
            f"- **Integrity:** {integrity(s)}",
            f"- **Freshness:** {freshness(s, now)} (evidence {evidence(s)})",
            f"- **Qualification:** {qualification(s)}",
        ]
        if lifecycle(s):
            out.append(f"- **Lifecycle:** {lifecycle(s)}")
    return out


def _md_detail(s: Snapshot, now: str | None = None) -> list[str]:
    inst = s.instance
    out = ["", f"## {inst.instance}", "", marker(s), ""]
    out += _status_lines(s, now)
    if not s.doc:
        return out
    if not records(s):
        out += [
            "",
            "**No measurements.** The producer published a valid, empty feed — this is not "
            '"all measurements passed".',
        ]
    lims = s.doc.get("limitations") or []
    out += ["", f"### {inst.instance} / limitations", ""]
    out += [f"- {_md_escape(x)}" for x in lims] or ["- none declared"]
    excluded = (s.doc.get("coverage") or {}).get("excluded") or []
    if excluded:
        out += ["", f"### {inst.instance} / excluded by the producer", ""]
        for x in excluded:
            ev = x.get("evidence") or {}
            out.append(
                f"- `{x.get('id')}`: {_md_escape(x.get('reason'))} "
                f"([evidence]({inst.blob_url(s.commit, ev.get('path'))}))"
            )
    for group, items in _grouped(s).items():
        title = (
            "refused by the reader (never combined)"
            if group == "refused"
            else f"comparisons on {group}"
        )
        out += [
            "",
            f"### {inst.instance} / {title}",
            "",
            "| Comparison | Policy | Axis · metric | Baseline → candidate | Ratio (producer) "
            "| Status | Qualified | Reasons | Triage |",
            "|---|---|---|---|---:|---|---|---|---|",
        ]
        for p in items:
            c = p.comparison
            ends = []
            for end in ("baseline", "candidate"):
                label, url = _endpoint(s, p, end)
                ends.append(f"[{label}]({url})" if url else label)
            reasons = "; ".join(list(c.get("reasons") or []) + p.refused) or "—"
            out.append(
                f"| `{_md_escape(p.key)}` | {c.get('policy')} | {c.get('axis')} · "
                f"{c.get('metric')} | {' → '.join(ends)} | {_ratio(p)} | {c.get('status')} | "
                f"{'yes' if c.get('qualified') else 'no'} | {_md_escape(reasons)} | "
                f"`{triage_line(p)}` |"
            )
    return out


INFERENCE_SAMPLER = "nautilus:mass_total[1]"  # the one result type the table shows
WALLTIME_FILTERS = setup_browser.FILTERS
WALLTIME_HEAD = (
    "Dataset type",
    "Model",
    "Instrument",
    "Setup",
    "Hardware class",
    "Lens light",
    "Profiling runtime",
    "Sampler",
    "Seed",
    "Cores",
    "Wall",
    "Likelihood evals",
    "Implied time",
)
WALLTIME_NUMERIC = {
    "Profiling runtime",
    "Seed",
    "Cores",
    "Wall",
    "Likelihood evals",
    "Implied time",
}
INSIGHT_POINTER = "PyAutoFit inference benchmarking is collected on the PyAutoInsight board."
INSIGHT_POINTER_MD = (
    f"PyAutoFit inference benchmarking is collected on the [PyAutoInsight board]({INSIGHT_URL})."
)


def inference_rows(s: Snapshot) -> list[dict]:
    """The full-fit runs the Inference Timings table shows (one sampler stage only)."""
    rows = [r for r in records(s) if r.get("sampler") == INFERENCE_SAMPLER]
    return sorted(
        rows,
        key=lambda r: (
            *setup_browser.row_order(r),
            r.get("seed") if isinstance(r.get("seed"), int) else -1,
            str(r.get("id")),
        ),
    )


def sampler_label(record) -> str:
    return str(record.get("sampler") or "").split(":", 1)[0]


def profiling_pages(views) -> dict[str, str]:
    """``{profiling record id: instance}`` for every captured profiling detail page."""
    return {
        rid: s.instance.instance
        for s in views
        if not is_walltime(s)
        for rid in setup_browser.page_ids(s)
    }


def _size_title(record) -> str:
    return (
        f"inference {_cell(record.get('source_pixels'))} px vs profiling "
        f"{_cell(record.get('profiling_source_pixels'))} px"
    )


def _profiling_cell(record, pages: dict[str, str]) -> str:
    """The producer-joined profiling per-call time, linking to that setup's detail page."""
    value = record.get("profiling_per_call_s")
    shown = setup_browser.fixed(value)
    if shown is None:
        reason = record.get("profiling_unmatched_reason") or "no profiling record matched"
        return f"<td class='num'><span class='muted' title='{_e(reason)}'>—</span></td>"
    rid = record.get("profiling_record_id")
    tip = f"{value} s · {record.get('profiling_per_call_source') or 'source not declared'}"
    if rid in pages:
        href = setup_browser.detail_href("setup", pages[rid], rid)
        out = (
            f"<a class='profiling-link' data-detail-link href='{_e(href)}' "
            f"title='{_e(tip)} · open the profiling setup'><b>{shown}</b></a>"
        )
    else:
        out = (
            f"<b title='{_e(tip)}'>{shown}</b> <span class='muted' "
            f"title='{_e(rid)}'>not in captured catalogue</span>"
        )
    return f"<td class='num'>{out}</td>"


INFERENCE_HIDEABLE = (
    ("lens_light", setup_browser.lens_light),
    ("sampler", lambda r: sampler_label(r)),
    ("cores", lambda r: _cell(r.get("cores"))),
)
_WALLTIME_KEYS = {"Lens light": "lens_light", "Sampler": "sampler", "Cores": "cores"}


def _walltime_cells(r, pages, constants=None) -> str:
    constants = constants or {}
    likelihood = r.get("likelihood") or {}
    text = lambda v: f"<td>{_e(_cell(v))}</td>"  # noqa: E731
    count = lambda v: f"<td class='num'>{_e(_cell(v))}</td>"  # noqa: E731
    wall = setup_browser.fixed(r.get("wall_s"), 1)
    return (
        text(likelihood.get("dataset_type"))
        + text(likelihood.get("variant"))
        + text(r.get("instrument"))
        + f"<td><code>{_e(setup_browser.setup_label(r.get('setup_id')))}</code></td>"
        + text(r.get("host_class"))
        + setup_browser.col_td("lens_light", setup_browser.lens_light(r), constants)
        + _profiling_cell(r, pages)
        + setup_browser.col_td("sampler", sampler_label(r), constants)
        + count(r.get("seed"))
        + setup_browser.col_td("cores", _cell(r.get("cores")), constants, "num")
        + (
            f"<td class='num'><b title='{_e(r.get('wall_s'))} s'>{wall}</b></td>"
            if wall
            else "<td class='num'>—</td>"
        )
        + count(r.get("likelihood_evals"))
        + setup_browser.time_cell(
            r.get("implied_s_per_eval"), "wall s ÷ likelihood evals (producer)", "not recorded"
        )
    )


def walltime_markdown(s: Snapshot, pages: dict[str, str] | None = None) -> list[str]:
    pages = pages or {}
    name = s.instance.repo
    rows = inference_rows(s)
    out = [
        f"<details><summary>{html.escape(name)} — inference timings</summary>",
        "",
        f"{len(rows)} result{'' if len(rows) == 1 else 's'}.",
        "",
    ]
    table = []
    bold = lambda v, dp=5: (  # noqa: E731
        f"**{setup_browser.fixed(v, dp)}**" if setup_browser.fixed(v, dp) else "—"
    )
    for r in rows:
        likelihood = r.get("likelihood") or {}
        rid = r.get("profiling_record_id")
        prof = bold(r.get("profiling_per_call_s"))
        if prof != "—" and rid in pages:
            prof = f"[{prof}]({PAGES_URL}{setup_browser.detail_href('setup', pages[rid], rid)})"
        cells = [
            likelihood.get("dataset_type"),
            likelihood.get("variant"),
            r.get("instrument"),
            f"`{setup_browser.setup_label(r.get('setup_id'))}`",
            r.get("host_class"),
            setup_browser.lens_light(r),
            prof,
            sampler_label(r),
            r.get("seed"),
            r.get("cores"),
            bold(r.get("wall_s"), 1),
            r.get("likelihood_evals"),
            bold(r.get("implied_s_per_eval")),
        ]
        table.append([_md_escape(_cell(c)) for c in cells])
    head = [
        (_WALLTIME_KEYS.get(t), t, "r" if t in WALLTIME_NUMERIC else "l") for t in WALLTIME_HEAD
    ]
    constants = setup_browser.constant_columns(rows, INFERENCE_HIDEABLE)
    return out + setup_browser.md_table(head, table, constants) + ["", "</details>", ""]


def walltime_html(s: Snapshot, pages: dict[str, str] | None = None) -> str:
    pages = pages or {}
    key = s.instance.instance
    rows = inference_rows(s)
    filters = setup_browser.selectors(
        key,
        WALLTIME_FILTERS,
        lambda k: sorted({str(_walltime_fields(r)[k]) for r in rows}),
        with_class=False,
    )
    constants = setup_browser.constant_columns(rows, INFERENCE_HIDEABLE)
    head = "".join(
        setup_browser.col_th(
            _WALLTIME_KEYS[t], t, constants, "num" if t in WALLTIME_NUMERIC else ""
        )
        if t in _WALLTIME_KEYS
        else setup_browser.th(t, "num" if t in WALLTIME_NUMERIC else "")
        for t in WALLTIME_HEAD
    )
    body = "".join(
        f'<tr data-record="{_e(r.get("id"))}"'
        + "".join(f' data-{k.replace("_", "-")}="{_e(v)}"' for k, v in _walltime_fields(r).items())
        + ">"
        + _walltime_cells(r, pages, constants)
        + setup_browser.open_link("run", key, r.get("id"), "Open this run's details")
        + "</tr>"
        for r in rows
    )
    return (
        f'<section class="setup-browser lifecycle-browser walltime-validation" '
        f'data-setup-browser="{_e(key)}" data-lifecycle data-walltime="{_e(key)}" '
        f'aria-label="{_e(s.instance.repo)} inference timings">'
        + filters
        + setup_browser.tally(len(rows), history=False)
        + setup_browser.caption_html(constants)
        + f"<div class='tablewrap'><table class='lifecycle-table'><thead><tr>{head}"
        "<th class='open'><span class='visually-hidden'>Details</span></th></tr></thead>"
        f"<tbody>{body}</tbody></table></div>"
        f'<p class="empty" data-id="no-rows"{" hidden" if rows else ""}>'
        "No run matches this selection.</p></section>"
    )


def _walltime_fields(record) -> dict:
    likelihood = record.get("likelihood") or {}
    return {
        "dataset_type": likelihood.get("dataset_type"),
        "variant": likelihood.get("variant"),
        "instrument": record.get("instrument"),
        "host_class": record.get("host_class"),
    }


def run_pages(s: Snapshot, pages: dict[str, str], back: str, project: str) -> str:
    """One hidden detail page per Inference Timings row: every producer field, verbatim."""
    key = s.instance.instance
    out = []
    for r in inference_rows(s):
        title = (
            setup_browser.detail_title(project, r)
            + f" / {sampler_label(r)} {r.get('stage') or r.get('sampler')} / seed {r.get('seed')}"
        )
        headline = (
            setup_browser._headline(
                "Wall time",
                _e(f"{setup_browser.fixed(r.get('wall_s'), 1)} s")
                if setup_browser.fixed(r.get("wall_s"), 1)
                else "not recorded",
            )
            + setup_browser._headline(
                "Likelihood evaluations", _e(_cell(r.get("likelihood_evals")))
            )
            + setup_browser._headline(
                "Implied s/eval",
                setup_browser._seconds(r.get("implied_s_per_eval")),
                "wall s ÷ likelihood evals, as the producer declares it",
            )
            + setup_browser._headline(
                "Profiling runtime",
                _profiling_cell(r, pages)[len("<td class='num'>") : -len("</td>")],
                r.get("profiling_unmatched_reason") or (r.get("profiling_status") or ""),
            )
            + setup_browser._headline(
                "Source pixels",
                _e(_size_title(r)),
                {True: "sizes match", False: "sizes differ", None: "size match not recorded"}.get(
                    r.get("size_match"), ""
                ),
            )
            + setup_browser._headline("Cores", _e(_cell(r.get("cores"))))
        )
        fields = "".join(
            f"<dt>{_e(k)}</dt><dd><code>{_e(json.dumps(v) if not isinstance(v, str) else v)}</code></dd>"
            for k, v in r.items()
        )
        evidence = r.get("evidence_path")
        link = (
            f'<li><a href="{_e(s.instance.blob_url(s.commit, evidence))}">stages evidence</a> '
            f"<code>{_e(evidence)}</code></li>"
            if evidence
            else "<li>No evidence path recorded.</li>"
        )
        out.append(
            f'<article class="detail-page" data-view="run" data-instance="{_e(key)}" '
            f'data-record="{_e(r.get("id"))}" data-title="{_e(title)}" hidden>'
            f'<a class="back-link" data-detail-link data-back href="{_e(back)}">← Inference Timings</a>'
            f"<h2>{_e(title)}</h2>"
            '<section class="headline-metrics" aria-label="Headline timings">'
            f'<dl class="headline-list">{headline}</dl></section>'
            '<details class="metric-panel" data-axis="fields" open><summary>Every recorded field'
            f'</summary><dl class="config">{fields}</dl></details>'
            '<details class="metric-panel" data-axis="evidence" open><summary>Evidence</summary>'
            f'<ul class="evidence-list">{link}</ul></details></article>'
        )
    return "".join(out)


def _cell(value) -> str:
    return "—" if value is None else str(value)


def _md_snapshot(snapshot: Snapshot, now: str, pages: dict[str, str] | None = None) -> list[str]:
    out = []
    if snapshot.failed or snapshot.cached:
        out += [f"**{snapshot.instance.instance}: {integrity(snapshot)}**", ""]
    if is_walltime(snapshot):
        out += walltime_markdown(snapshot, pages)
    elif (snapshot.doc or {}).get("version") in (2, 3):
        out += setup_browser.markdown(snapshot)
        out += script_timings.markdown(snapshot)
    return out + [
        "<details><summary>Capture, qualification and legacy diagnostics</summary>",
        "",
        *_md_detail(snapshot, now),
        "</details>",
        "",
    ]


def render_markdown(views, now: str | None = None, campaign_data: dict | None = None) -> str:
    now = now or _utc_now()
    if any(is_catalogue(s.doc) for s in views):
        out = [
            "# PyAutoPulse — profiling dashboard",
            "",
            campaigns.markdown(campaign_data if campaign_data is not None else campaigns.load()),
            f"[Interactive board]({PAGES_URL})",
            "",
        ]
        profiling = by_project(s for s in views if not is_walltime(s))
        inference = by_project(s for s in views if is_walltime(s))
        evidence_views = [s for snaps in profiling.values() for s in snaps if gradients.rows(s.doc)]
        notes = gradients.load_notes() if evidence_views else []
        if evidence_views:
            out += [f"## {gradients.GLANCE_TITLE}", ""]
            out += gradients.glance_markdown(evidence_views, notes)
        out += ["## Profiling Timings", ""]
        for label, snaps in profiling.items():
            if snaps:
                out += [f"### {label}", ""]
                for snapshot in snaps:
                    out += _md_snapshot(snapshot, now)
        if evidence_views:
            out += [f"## {properties.TITLE}", ""]
            out += properties.section_markdown(evidence_views)
            out += [f"## {gradients.TITLE}", ""]
            out += gradients.section_markdown(evidence_views, notes)
        out += ["## Inference Timings", ""]
        for label, snaps in inference.items():
            if label == "PyAutoFit" and not snaps:
                out += [f"### {label}", "", INSIGHT_POINTER_MD, ""]
            elif snaps:
                out += [f"### {label}", ""]
                for snapshot in snaps:
                    out += _md_snapshot(snapshot, now, profiling_pages(views))
        out += ["", setup_browser.extra_information_markdown(), decisions.markdown()]
        return "\n".join(out).rstrip("\n") + "\n"
    out = [
        "# PyAutoPulse — profiling dashboard",
        "",
        "<!-- Generated by `bin/pyauto-pulse board` from registry.yaml, receipts/ and "
        "snapshots/. Do not edit by hand. -->",
        "",
        campaigns.markdown(campaign_data if campaign_data is not None else campaigns.load()),
        "## Profiling Timings",
        "",
        LEDE,
        f"Live page: [{PAGES_URL}]({PAGES_URL}).",
        "",
        "| Where | Count |",
        "|-------|------:|",
        *[f"| [{label}](#projects) | {n} |" for label, n in counts(views)],
        "",
        "## Projects",
        "",
        "| Project | Scope | Evidence | Last fetch | Coverage | Integrity | Freshness "
        "| Qualification | Links |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for s in views:
        inst = s.instance
        scope = (s.doc or {}).get("scope") or "—"
        out.append(
            f"| [{inst.instance}](#{inst.instance}) ({inst.repo}) | {scope} | {evidence(s)} | "
            f"{last_fetch(s)} | {coverage(s)} | {integrity(s)} | {freshness(s, now)} | "
            f"{qualification(s)} | [dashboard]({inst.dashboard_url}) · "
            f"[repo]({inst.github_url}) · [receipt]({receipt_url(s)}) |"
        )
    out += ["", NOTIONS]
    for s in views:
        out += _md_detail(s, now)
    out += ["", setup_browser.extra_information_markdown(), decisions.markdown()]
    return "\n".join(out).rstrip("\n") + "\n"


# ----------------------------------------------------------------- html ---

CSS = """
.controls{margin:1.2rem 0}.prompt-action{display:flex;flex-wrap:wrap;gap:.5rem .8rem;align-items:center;margin:.7rem 0}.prompt-action details{flex-basis:100%}.prompt-action details:not([open]){flex-basis:auto}.prompt-action summary{cursor:pointer;font-size:.8rem;color:var(--muted)}
.prompt-action textarea{width:100%;display:block;margin:.5rem 0;padding:.7rem;font:inherit;font-size:.85rem;color:var(--fg);background:var(--btn);border:1px solid var(--line);border-radius:8px;resize:vertical}.review-meta{font-size:.75rem;color:var(--muted)}
.campaign-table table{width:100%;table-layout:fixed}.campaign-table th:first-child{width:66%}.campaign-table th:nth-child(2){width:21%}.campaign-table th:last-child{width:13%}.campaign-table td{vertical-align:top;padding:.7rem .45rem}.campaign-table strong{font-weight:600}.campaign-detail{margin:.2rem 0 0}.campaign-detail summary{cursor:pointer;font-size:.8rem;padding:.15rem 0}.campaign-detail h3{font-size:.9rem}.campaign-task{border-top:1px solid var(--line);padding:.6rem 0}.campaign-task h4,.campaign-task p{margin:.3rem 0}.campaign-task h4{font-size:.85rem}.campaign-task p{font-size:.8rem}.link-icons{display:flex;gap:.3rem;flex-wrap:wrap}.icon-link{display:inline-flex;justify-content:center;align-items:center;width:2rem;min-height:2rem;border:1px solid var(--line);border-radius:6px;text-decoration:none}.capture-details{margin:1.5rem 0}.capture-details summary{cursor:pointer}.tablewrap{overflow-x:auto}.project-group{margin:.6rem 0;border:1px solid var(--line);border-radius:10px;padding:0 .85rem}.project-group>summary{cursor:pointer;font-weight:650;padding:.7rem 0;font-size:1.02rem}.project-group[open]>summary{border-bottom:1px solid var(--line);margin-bottom:.6rem}.project-body{min-width:0;padding-bottom:.6rem}.notions{font-size:.85rem}.script-timings{margin-top:1.4rem}.script-timings td{vertical-align:top}.script-timings ol{margin:.3rem 0;padding-left:1.2rem;font-size:.8rem}.warn{color:var(--warn)}.bad{color:var(--bad)}.ok{color:var(--ok)}
@media(max-width:34rem){.campaign-table th:first-child{width:57%}.campaign-table th:nth-child(2){width:26%}.campaign-table th:last-child{width:17%}.campaign-table td{padding:.55rem .3rem}.campaign-table .pill{font-size:.65rem;overflow-wrap:anywhere;white-space:normal;text-overflow:clip}.campaign-table{font-size:.8rem}}
"""

JS = """
document.querySelectorAll('button[data-field]').forEach(function(button){
  button.addEventListener('click',async function(){
    var field=document.getElementById(button.dataset.field), status=document.getElementById('copy-status');
    try{if(navigator.clipboard&&window.isSecureContext){await navigator.clipboard.writeText(field.value)}
    else{field.closest('details').open=true;field.focus();field.select();if(!document.execCommand('copy'))throw Error('copy unavailable')}
    status.textContent='Copied';}
    catch(error){field.closest('details').open=true;field.focus();field.select();status.textContent='Select and copy the prompt above.'}
  });
});
document.querySelectorAll('[data-open]').forEach(function(link){link.addEventListener('click',function(){var target=document.getElementById(link.dataset.open);target.open=true;target.querySelector('summary').focus();});});
document.querySelectorAll('button[data-copy]').forEach(function(button){button.addEventListener('click',async function(){
  try{await navigator.clipboard.writeText(button.dataset.copy);button.textContent='Copied';}
  catch(error){var field=document.createElement('textarea');field.value=button.dataset.copy;button.after(field);field.focus();field.select();}
});});
function openCampaign(){var id=location.hash.slice(1);if(id.startsWith('campaign-')){var target=document.getElementById(id);if(target)target.open=true;}}
window.addEventListener('hashchange',openCampaign);openCampaign();
"""


def _e(value) -> str:
    return html.escape(str(value), quote=True)


def _integrity_class(s: Snapshot) -> str:
    if not s.failed:
        return "ok" if s.source == "remote" else "warn"
    return "warn" if s.cached else "bad"


def _html_notions(s: Snapshot, now: str | None = None) -> str:
    ev = (s.doc or {}).get("evidence_updated_at")
    live = f"<span class='muted' data-age-from='{_e(ev)}'></span>" if ev else ""
    return (
        "<div class='notions'>"
        f"<div><b>Integrity</b><span class='{_integrity_class(s)}'>{_e(integrity(s))}</span></div>"
        f"<div><b>Freshness</b>{_e(freshness(s, now))} (evidence {_e(evidence(s))}){live}</div>"
        f"<div><b>Qualification</b>{_e(qualification(s))}</div>"
        + (f"<div><b>Lifecycle</b>{_e(lifecycle(s))}</div>" if lifecycle(s) else "")
        + "</div>"
    )


def _html_detail(s: Snapshot, now: str | None = None) -> str:
    inst = s.instance
    parts = [f"<h2 id='{_e(inst.instance)}'>{_e(inst.instance)} · {_e(inst.repo)}</h2>"]
    if s.source == "local":
        parts.append(
            f"<p class='warn'>Local read of <code>{_e(Path(s.checkout or '?').name)}</code> at "
            f"<code>{_e(_short(s.commit))}</code> "
            f"({'dirty' if s.dirty else 'clean' if s.dirty is False else 'state unknown'}): "
            "not a published capture; no receipt written.</p>"
        )
    if s.cached:
        parts.append(
            f"<p class='warn'><b>Cached:</b> last good capture at "
            f"<code>{_e(_short(s.commit))}</code>, fetched {_e(s.fetched_at)}, evidence "
            f"{_e(evidence(s))}. Latest fetch ({_e(s.attempt_at)}) was <b>{_e(s.outcome)}</b>: "
            f"{_e('; '.join(s.errors) or 'no error recorded')}.</p>"
        )
    elif s.failed:
        parts.append(
            f"<p class='bad'><b>{_e(s.outcome)}:</b> {_e('; '.join(s.errors) or 'no error')}</p>"
        )
    if not s.doc:
        return "".join(parts)
    doc = s.doc
    pol = doc.get("comparison_policy") or {}
    parts.append(
        f"<p class='lede'>Project <code>{_e(doc.get('project'))}</code>, scope "
        f"<code>{_e(doc.get('scope'))}</code>, read from <a href='{_e(inst.github_url)}'>"
        f"{_e(inst.github)}</a> <code>{_e(inst.summary_path)}</code> at "
        f"<a href='{_e(inst.tree_url(s.commit))}'><code>{_e(_short(s.commit))}</code></a>; "
        f"producer revision <code>{_e(_short(doc.get('producer_revision')))}</code>; generated "
        f"{_e(doc.get('generated_at'))}; policy <code>{_e(pol.get('id'))}</code>. "
        f"<a href='{_e(inst.dashboard_url)}'>Project dashboard</a> · "
        f"<a href='{_e(receipt_url(s))}'>receipt</a>.</p>"
    )
    parts.append(_html_notions(s, now))
    if not records(s):
        parts.append(
            "<p class='warn'><b>No measurements.</b> A valid, empty feed — not "
            "“all measurements passed”.</p>"
        )
    lims = doc.get("limitations") or []
    parts.append("<h3>Limitations (the producer's own)</h3><ul>")
    parts += [f"<li>{_e(x)}</li>" for x in lims] or ["<li>none declared</li>"]
    parts.append("</ul>")
    excluded = (doc.get("coverage") or {}).get("excluded") or []
    if excluded:
        parts.append("<h3>Excluded by the producer</h3><ul>")
        for x in excluded:
            ev = x.get("evidence") or {}
            parts.append(
                f"<li><code>{_e(x.get('id'))}</code>: {_e(x.get('reason'))} "
                f"(<a href='{_e(inst.blob_url(s.commit, ev.get('path')))}'>evidence</a>)</li>"
            )
        parts.append("</ul>")
    for group, items in _grouped(s).items():
        title = (
            "Refused by the reader (never combined)"
            if group == "refused"
            else f"Comparisons on {group}"
        )
        rows = []
        for p in items:
            c = p.comparison
            ends = []
            for end in ("baseline", "candidate"):
                label, url = _endpoint(s, p, end)
                ends.append(f"<a href='{_e(url)}'>{_e(label)}</a>" if url else _e(label))
            reasons = "; ".join(list(c.get("reasons") or []) + p.refused) or "—"
            line = triage_line(p)
            rows.append(
                f"<tr><td><code>{_e(p.key)}</code></td><td>{_e(c.get('policy'))}</td>"
                f"<td>{_e(c.get('axis'))} · {_e(c.get('metric'))}</td><td>{' → '.join(ends)}</td>"
                f"<td class='num'>{_e(_ratio(p))}</td><td>{_e(c.get('status'))}</td>"
                f"<td>{'yes' if c.get('qualified') else 'no'}</td><td>{_e(reasons)}</td>"
                f"<td><button type='button' data-copy='{_e(line)}' "
                f"title='Copy the manual handoff'>{_e(line)}</button></td></tr>"
            )
        parts.append(
            f"<h3>{_e(title)}</h3><div class='tablewrap'><table><thead><tr><th>Comparison</th>"
            "<th>Policy</th><th>Axis · metric</th><th>Baseline → candidate</th>"
            "<th>Ratio (producer)</th><th>Status</th><th>Qualified</th><th>Reasons</th>"
            f"<th>Triage</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>"
        )
    return "".join(parts)


def _captured_at(views):
    """Oldest successful observation of displayed inputs; failed or missing inputs stay unknown.

    Capture time is separate from producer evidence and content-only state.updated.
    """
    if not views or any(v.outcome != "ok" or not v.refreshed_at for v in views):
        return None
    times = [summary_mod.parse_utc(v.refreshed_at) for v in views]
    return min(times) if all(times) else None


def _group(kind: str, label: str, body: str) -> str:
    return (
        f'<details class="project-group" id="{kind}-{project_slug(label)}" '
        f'data-project="{_e(label)}"><summary>{_e(label)}</summary>'
        f'<div class="project-body">{body}</div></details>'
    )


def _warning(snapshot: Snapshot) -> str:
    if snapshot.failed or snapshot.cached:
        return (
            f'<p class="warn">{_e(snapshot.instance.instance)}: {_e(integrity(snapshot))}. '
            "Displayed evidence retains its captured source.</p>"
        )
    return ""


def _profiling_html(snapshot: Snapshot) -> str:
    out = _warning(snapshot) + setup_browser.render(snapshot)
    out += script_timings.html_section(snapshot)
    if (snapshot.doc or {}).get("version") not in (2, 3):
        out += (
            f"<p>{_e(snapshot.instance.instance)}: setup catalogue unavailable; use the project "
            "dashboard for original evidence.</p>"
        )
    return out


def _detail_container(pages) -> str:
    """Every per-row detail page, hidden until ``?view=setup|run`` routes one (JS)."""
    return (
        '<div class="detail-pages" id="detail-pages" hidden>'
        '<p class="detail-status" id="detail-route-status" role="status" hidden></p>'
        '<a class="back-link" id="detail-route-back" data-detail-link data-back '
        'href="#profiling-timings" hidden>← Profiling Timings</a>' + "".join(pages) + "</div>"
    )


def _insight_link() -> str:
    return f'<a href="{_e(INSIGHT_URL)}">PyAutoInsight board</a>'


def render_html(views, now: str | None = None, campaign_data: dict | None = None) -> str:
    now = now or _utc_now()
    shared = setup_browser.theme()
    browser_css, browser_js = setup_browser.assets()
    profiling = by_project(s for s in views if not is_walltime(s))
    inference = by_project(s for s in views if is_walltime(s))
    evidence_views = [s for snaps in profiling.values() for s in snaps if gradients.rows(s.doc)]
    notes = gradients.load_notes() if evidence_views else []
    navigation, summaries = [], {}
    sections = []
    if evidence_views:
        sections.append(f'<h2 id="at-a-glance">{gradients.GLANCE_TITLE}</h2>')
        sections.append(gradients.glance_html(evidence_views, notes))
        navigation.append({"href": "#at-a-glance", "label": "Every Likelihood"})
    navigation.append({"href": "#profiling-timings", "label": "Profiling Timings"})
    sections.append('<a id="evidence"></a><h2 id="profiling-timings">Profiling Timings</h2>')
    pages = []
    for label, snaps in profiling.items():
        if snaps:
            sections.append(_group("profiling", label, "".join(map(_profiling_html, snaps))))
            back = f"#profiling-{project_slug(label)}"
            pages += [setup_browser.detail_pages(s, back, label) for s in snaps]
    if not any(profiling.values()):
        sections.append("<p class='muted'>No profiling project is registered.</p>")
    if evidence_views:
        sections.append(f'<h2 id="likelihood-properties">{properties.TITLE}</h2>')
        sections.append(properties.section_html(evidence_views))
        navigation.append({"href": "#likelihood-properties", "label": properties.TITLE})
        summaries["likelihood-properties"] = {"count": properties.badge(evidence_views)}
        sections.append(f'<h2 id="gradients">{gradients.TITLE}</h2>')
        sections.append(gradients.section_html(evidence_views, notes))
        navigation.append({"href": "#gradients", "label": gradients.TITLE})
        summaries["gradients"] = {"count": gradients.badge(evidence_views)}
    sections.append('<h2 id="inference-timings">Inference Timings</h2>')
    for label, snaps in inference.items():
        if label == "PyAutoFit" and not snaps:
            body = f"<p>{_e(INSIGHT_POINTER).replace('PyAutoInsight board', _insight_link())}</p>"
            sections.append(_group("inference", label, body))
        elif snaps:
            linked = profiling_pages(views)
            body = "".join(_warning(s) + walltime_html(s, linked) for s in snaps)
            sections.append(_group("inference", label, body))
            back = f"#inference-{project_slug(label)}"
            pages += [run_pages(s, linked, back, label) for s in snaps]
    content = [_detail_container(pages), *sections]
    return shared.section_layout(
        '<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        "<title>PyAutoPulse dashboard</title>"
        "<!-- Generated by `bin/pyauto-pulse board`. Do not edit by hand. -->"
        f"<style>{shared.css('pulse')}\n{CSS}\n{browser_css}</style></head><body>"
        + shared.hero(
            "pulse",
            "Profiling dashboard",
            navigation=[
                {"href": "#campaigns", "label": "Active campaigns"},
                *navigation,
                {"href": "#inference-timings", "label": "Inference Timings"},
                {"href": "#extra-information", "label": "Extra Information"},
                {"href": "#decision-history", "label": "Decision History"},
            ],
        )
        + "<main>"
        + campaigns.render_html(
            campaign_data if campaign_data is not None else campaigns.load(),
            refreshed_at=_captured_at(views),
            work_links=[
                {"label": "PyAutoPulse", "href": REPO_URL},
                *({"label": v.instance.repo, "href": v.instance.github_url} for v in views),
            ],
        )
        + "".join(content)
        + setup_browser.extra_information_html()
        + decisions.render_html()
        + shared.boards_footer(
            shared.board_links(PAGES_URL.rstrip("/").rsplit("/", 1)[0], "pulse"), "pulse"
        )
        + "</main>"
        + f"<script>{shared.JS}\n{JS}\n{browser_js}</script></body></html>\n",
        summaries,
    )


# ---------------------------------------------------------- badge, state ---


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def headline(views) -> str:
    n = len(views)
    recs = sum(len(records(s)) for s in views)
    cached = sum(1 for s in views if s.cached)
    failed = sum(1 for s in views if s.failed and not s.cached)
    text = f"{n} project{'' if n == 1 else 's'} · {recs} records · {cached} cached"
    if failed:
        text += f" · {failed} failed"
    return text


def _one_line(text: str, limit: int = 300) -> str:
    text = " ".join(str(text).split())
    return text if len(text) <= limit else text[: limit - 1] + "…"


def _instance_items(s: Snapshot, now: str) -> tuple[list, list, list]:
    inst = s.instance
    key = inst.instance
    red, yellow, info = [], [], []
    fetch_action = {
        "id": "fetch",
        "label": "Re-fetch this instance",
        "kind": "command",
        "target": f"bin/pyauto-pulse fetch --instance {key}",
        "safety": "read_only",
    }
    open_action = {
        "id": "open",
        "label": "Open the project dashboard",
        "kind": "link",
        "target": inst.dashboard_url,
        "safety": "read_only",
    }
    if s.failed:
        why = _one_line("; ".join(s.errors) or "no error recorded", 200)
        if s.cached and s.outcome == "unavailable":
            yellow.append(
                {
                    "id": f"pulse:{key}:cached",
                    "severity": "yellow",
                    "state": "stale",
                    "text": _one_line(
                        f"{key}: fetch unavailable; showing cached capture "
                        f"{_short(s.commit)} from {s.fetched_at}"
                    ),
                    "reason": why,
                    "url": receipt_url(s),
                    "prompt": None,
                    "actions": [fetch_action, open_action],
                }
            )
        else:
            tail = f"; showing cached capture {_short(s.commit)}" if s.cached else ""
            red.append(
                {
                    "id": f"pulse:{key}:{s.outcome}",
                    "severity": "red",
                    "state": "failed",
                    "text": _one_line(f"{key}: summary {s.outcome}{tail}"),
                    "reason": why,
                    "url": receipt_url(s),
                    "prompt": None,
                    "actions": [fetch_action, open_action],
                }
            )
    if not s.doc:
        return red, yellow, info
    doc = catalogue.timing_doc(s.doc)
    ev, vu = doc.get("evidence_updated_at"), doc.get("valid_until")
    if vu is not None and summary_mod.parse_utc(now) > summary_mod.parse_utc(vu):
        yellow.append(
            {
                "id": f"pulse:{key}:stale",
                "severity": "yellow",
                "state": "stale",
                "text": f"{key}: evidence stale (valid_until {_date(vu)} passed)",
                "url": inst.dashboard_url,
                "prompt": None,
                "actions": [open_action],
            }
        )
    elif vu is None and ev is not None and (_days(now, ev) or 0) > FRESHNESS_DAYS:
        yellow.append(
            {
                "id": f"pulse:{key}:aged",
                "severity": "yellow",
                "state": "stale",
                "text": (
                    f"{key}: evidence from {_date(ev)} is older than {FRESHNESS_DAYS} d; "
                    "freshness policy unspecified"
                ),
                "url": inst.dashboard_url,
                "prompt": None,
                "actions": [open_action],
            }
        )
    recs = records(s)
    if not recs:
        yellow.append(
            {
                "id": f"pulse:{key}:empty",
                "severity": "yellow",
                "state": "unknown",
                "text": f"{key}: no measurements (a valid, empty feed)",
                "url": inst.dashboard_url,
                "prompt": None,
                "actions": [open_action],
            }
        )
    elif not is_walltime(s):
        unq = len(recs) - summary_mod.qualified_records(doc)
        if unq:
            yellow.append(
                {
                    "id": f"pulse:{key}:unqualified",
                    "severity": "yellow",
                    "state": "unknown",
                    "text": (
                        f"{key}: {unq} of {len(recs)} records unqualified "
                        "(producer provenance flags)"
                    ),
                    "url": inst.dashboard_url,
                    "prompt": None,
                    "actions": [open_action],
                }
            )
    for p in drifted(s):
        c = p.comparison
        line = triage_line(p)
        actions = [
            {
                "id": "triage",
                "label": "Hand off to profiling triage",
                "kind": "prompt",
                "target": line,
                "safety": "scientific_judgement",
            }
        ]
        if p.candidate is not None:
            actions.append(
                {
                    "id": "evidence",
                    "label": "Open the candidate's evidence",
                    "kind": "link",
                    "target": inst.blob_url(s.commit, p.candidate["evidence"]["path"]),
                    "safety": "read_only",
                }
            )
        item = {
            "id": f"pulse:{key}:drift:{p.key}",
            "severity": "yellow" if c.get("qualified") else "info",
            "state": "action_required" if c.get("qualified") else "unknown",
            "text": _one_line(
                f"{key}: {p.key} drifted (producer ratio {c.get('ratio')}, "
                f"{'qualified' if c.get('qualified') else 'unqualified: contextual flag'})"
            ),
            "reason": _one_line(
                f"{c.get('policy')} at {_short(s.commit)}: "
                + ("; ".join(c.get("reasons") or []) or "no reasons given"),
                200,
            ),
            "url": inst.dashboard_url,
            "prompt": line,
            "actions": actions,
            "recommended_action_id": "triage",
        }
        (yellow if c.get("qualified") else info).append(item)
    if s.source == "local":
        info.append(
            {
                "id": f"pulse:{key}:local",
                "severity": "info",
                "text": (
                    f"{key}: rendered from a local checkout {_short(s.commit)} "
                    f"({'dirty' if s.dirty else 'clean' if s.dirty is False else 'state unknown'})"
                ),
                "url": None,
                "prompt": None,
            }
        )
    lims = doc.get("limitations") or []
    info.append(
        {
            "id": f"pulse:{key}:census",
            "severity": "info",
            "text": (
                f"{key}: {len(recs)} records · {len(comparisons(s))} comparisons · "
                f"{len(lims)} limitations · {summary_mod.qualified_records(doc)} qualified"
                + (f" · {lifecycle(s)}" if lifecycle(s) else "")
            ),
            "url": inst.dashboard_url,
            "prompt": None,
        }
    )
    return red, yellow, info


def render_state(views, updated: str | None = None, now: str | None = None) -> dict:
    """The organ-cockpit feed (state.json, contract v1 in PyAutoBrain/board).

    status: red when an instance's latest read is invalid or unsupported, or
    unavailable with no cached capture; yellow when one is cached, stale
    against its own ``valid_until``, older than ``FRESHNESS_DAYS`` without a
    policy, empty, carries unqualified records, or has a qualified drift
    candidate; else green. Info rows (unqualified drift as a contextual flag,
    the census line) never move the status. This summarises the organ's own
    monitoring scope, never release readiness.
    """
    now = now or _utc_now()
    red, yellow, info = [], [], []
    for s in views:
        r, y, i = _instance_items(s, now)
        red, yellow, info = red + r, yellow + y, info + i
    status = "red" if red else "yellow" if yellow else "green"
    return {
        "schema_version": STATE_SCHEMA_VERSION,
        "organ": "pulse",
        "repo": "PyAutoPulse",
        "status": status,
        "headline": headline(views),
        "updated": updated or _utc_now(),
        "pages_url": PAGES_URL,
        "items": red + yellow + info,
    }


def render_badge(views, state: dict | None = None) -> dict:
    """The one-line headline (shields.io endpoint shape) other boards read."""
    state = state or render_state(views, updated="1970-01-01T00:00:00Z")
    color = {"red": "red", "yellow": "yellow", "green": "brightgreen"}[state["status"]]
    return {"schemaVersion": 1, "label": "pulse", "message": state["headline"], "color": color}


# --------------------------------------------------------------- output ---


def _carried_updated(path: Path, state: dict) -> str | None:
    """The committed state.json's ``updated`` when nothing else changed.

    Keeps the render deterministic (a re-render on unchanged inputs changes no
    file, so the nightly refresh commits nothing): ``updated`` moves only when
    the feed's content does.
    """
    try:
        prior = json.loads(path.read_text())
    except (OSError, ValueError):
        return None
    if not isinstance(prior, dict) or not isinstance(prior.get("updated"), str):
        return None
    same = {k: v for k, v in prior.items() if k != "updated"} == {
        k: v for k, v in state.items() if k != "updated"
    }
    return prior["updated"] if same else None


def write(
    views, out_dir: Path = ORGAN_ROOT, updated: str | None = None, now: str | None = None
) -> list[Path]:
    out_dir = Path(out_dir)
    md, page, badge, feed = (
        out_dir / "dashboard.md",
        out_dir / "dashboard.html",
        out_dir / "badge.json",
        out_dir / "state.json",
    )
    md.write_text(render_markdown(views, now))
    page.write_text(render_html(views, now))
    state = render_state(views, updated, now)
    if updated is None:
        state["updated"] = _carried_updated(feed, state) or state["updated"]
    badge.write_text(json.dumps(render_badge(views, state), indent=2) + "\n")
    feed.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n")
    return [md, page, badge, feed]
