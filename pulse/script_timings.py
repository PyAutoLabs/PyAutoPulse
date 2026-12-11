"""Render the "Script timings" section of a v3 capture: workspace scripts, stage by stage.

A ``script_stages`` record is one run of one workspace script (a simulator, a tutorial) as a
user runs it: imports, downloads, I/O, JAX compilation, figures and sampling, all in one wall
clock. It is never a likelihood cost, so this section sits apart from the runtime table, uses
its own wording and is never joined to a likelihood record. The board shows the producer's
seconds verbatim (rounded for display), its own stage order and its stopped stages as stopped;
it sums, ranks and extrapolates nothing.
"""

from __future__ import annotations

import html

from pulse import setup_browser

TITLE = "Script timings"
LEDE = (
    "End-to-end wall-clock time of the workspace scripts a user runs, split into each "
    "script's own stages. Every time includes imports, file I/O, JAX compilation, figures and "
    "sampling, so it is not a likelihood cost and is never compared with the runtime table. "
    "Cold runs start with empty caches (download, JAX compilation cache); cached runs reuse "
    "them. A stage stopped by the producer's time cap is shown as stopped, never as a "
    "measured time."
)
STATE_LABELS = {
    "complete": "",
    "stopped_at_cap": "stopped at the cap",
    "not_reached": "not reached",
    "skipped": "skipped",
}


def rows(doc) -> list[dict]:
    """The ``script_stages`` records to show: current first, then superseded."""
    found = [
        r
        for r in (doc or {}).get("records") or []
        if isinstance(r, dict)
        and r.get("measurement") == "script_stages"
        and r.get("status") in ("current", "superseded")
    ]
    order = {"cold": 0, "cached": 1}
    return sorted(
        found,
        key=lambda r: (
            str(_script(r).get("path")),
            str(r.get("instrument")),
            order.get(r.get("run"), 2),
            r.get("status") != "current",
            str(r.get("host_class")),
            str(r.get("id")),
        ),
    )


def _script(record) -> dict:
    block = record.get("script")
    return block if isinstance(block, dict) else {}


def _values(record) -> dict:
    values = record.get("values")
    return values if isinstance(values, dict) else {}


def _stages(record) -> list[tuple[str, float | None, str]]:
    """``(name, seconds or None, state)`` in the producer's stage order."""
    seconds = _values(record).get("stages")
    seconds = seconds if isinstance(seconds, dict) else {}
    status = _script(record).get("stage_status")
    status = status if isinstance(status, dict) else {}
    names = list(status) + [n for n in seconds if n not in status]
    return [(n, seconds.get(n), str(status.get(n, "complete"))) for n in names]


def wall(record) -> str:
    """The headline wall time; a run the cap stopped reads as a lower bound."""
    shown = setup_browser.fixed(_values(record).get("wall_s"), 1)
    if shown is None:
        return "—"
    return shown if _script(record).get("complete") is not False else f"> {shown}"


def largest(record) -> str:
    """The longest finished stage, named by the producer (display only, no ranking across rows)."""
    done = [
        (seconds, name)
        for name, seconds, state in _stages(record)
        if state == "complete" and isinstance(seconds, int | float)
    ]
    if not done:
        return "—"
    seconds, name = max(done)
    return f"{name} ({setup_browser.fixed(seconds, 1)} s)"


def stopped(record) -> str:
    """Where the run stopped, or ``complete``."""
    out = [
        f"{name}: {STATE_LABELS[state]}"
        for name, _seconds, state in _stages(record)
        if state in ("stopped_at_cap", "not_reached")
    ]
    return "; ".join(out) if out else "complete"


def _e(value) -> str:
    return html.escape(str(value), quote=True)


def _stage_list(record) -> str:
    items = []
    for name, seconds, state in _stages(record):
        shown = setup_browser.fixed(seconds, 2)
        label = STATE_LABELS.get(state, state)
        value = f"{shown} s" if shown is not None and state == "complete" else label or "—"
        items.append(f"<li><code>{_e(name)}</code> <span class='num'>{_e(value)}</span></li>")
    gap = _script(record).get("untimed_gap_s")
    if isinstance(gap, int | float):
        items.append(f"<li class='muted'>untimed gap {_e(setup_browser.fixed(gap, 2))} s</li>")
    return "<ol class='script-stages'>" + "".join(items) + "</ol>"


def html_section(snapshot) -> str:
    """The section for one capture, or ``""`` when it carries no script_stages record."""
    found = rows(snapshot.doc)
    if not found:
        return ""
    body = []
    for r in found:
        script = _script(r)
        ev = (r.get("evidence") or {}).get("path")
        link = (
            f"<a href='{_e(snapshot.instance.blob_url(snapshot.commit, ev))}'>evidence</a>"
            if ev
            else "—"
        )
        body.append(
            f'<tr data-record="{_e(r.get("id"))}" data-status="{_e(r.get("status"))}">'
            f"<td><code>{_e(script.get('path'))}</code></td>"
            f"<td>{_e(r.get('instrument'))}</td><td>{_e(r.get('run'))}</td>"
            f"<td>{_e(r.get('host_class'))}</td><td>{_e(r.get('status'))}</td>"
            f"<td class='num'><b title='{_e(_values(r).get('wall_s'))} s'>{_e(wall(r))}</b></td>"
            f"<td>{_e(largest(r))}</td><td>{_e(stopped(r))}</td>"
            f"<td><details><summary>stages</summary>{_stage_list(r)}</details> {link}</td></tr>"
        )
    return (
        f'<section class="script-timings" data-script-timings="{_e(snapshot.instance.instance)}" '
        f'aria-label="{_e(snapshot.instance.repo)} script timings">'
        f"<h3>{TITLE}</h3><p class='muted'>{_e(LEDE)}</p>"
        "<div class='tablewrap'><table><thead><tr><th>Script</th><th>Dataset</th><th>Run</th>"
        "<th>Hardware class</th><th>Status</th><th class='num'>Script wall time (s)</th>"
        "<th>Longest finished stage</th><th>Stopped</th><th>Stages</th></tr></thead>"
        f"<tbody>{''.join(body)}</tbody></table></div></section>"
    )


def markdown(snapshot) -> list[str]:
    """The Markdown twin of :func:`html_section`."""
    found = rows(snapshot.doc)
    if not found:
        return []
    esc = lambda v: html.escape(str(v)).replace("|", "\\|")  # noqa: E731
    lines = [
        f"<details><summary>{esc(snapshot.instance.repo.removesuffix('_profiling'))} — "
        f"{TITLE.lower()}</summary>",
        "",
        LEDE,
        "",
        "| Script | Dataset | Run | Hardware class | Status | Script wall time (s) "
        "| Longest finished stage | Stopped |",
        "|---|---|---|---|---|---:|---|---|",
    ]
    for r in found:
        lines.append(
            "| "
            + " | ".join(
                [
                    f"`{esc(_script(r).get('path'))}`",
                    esc(r.get("instrument")),
                    esc(r.get("run")),
                    esc(r.get("host_class")),
                    esc(r.get("status")),
                    f"**{esc(wall(r))}**",
                    esc(largest(r)),
                    esc(stopped(r)),
                ]
            )
            + " |"
        )
    return lines + ["", "</details>", ""]
