"""Render "Likelihood Properties" and its three at-a-glance columns from captured records.

Every result word is a fixed translation of the producer's probe ``status`` and every reason is the
producer's own text. The board compares no value with its limit and gives no overall score.

A column that covers several checks shows the most serious status and names the check it came from.
A set-up that is not the producer's ``optimal`` one is always labelled.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from pulse import catalogue, setup_browser
from pulse.evidence import (
    DEVICES,
    NOT_MEASURED,
    Row,
    _count,
    _day,
    _device,
    _e,
    _entries,
    _filter_html,
    _grouped,
    _headline,
    _joined,
    _link_html,
    _md,
    _md_measured,
    _md_table,
    _measured_html,
    _places,
    _plural,
    _project_heading,
    _setup_html,
    _small,
    _text,
    _th,
    _word,
    class_label,
    failure_text,
    instrument_name,
    likelihood_name,
    rows,
)

TITLE = "Likelihood Properties"

#: probe status → (result word, tone, what it means), the most serious first.
STATUSES = {
    "failed": ("Fails", "bad", "the check ran and the likelihood did not pass it."),
    "inconclusive": ("Unclear", "warn", "the check ran and could not settle the question."),
    "not_measured": (NOT_MEASURED, "muted", "the check has not been run."),
    "unsupported": (
        "Cannot be checked",
        "off",
        "the check cannot be made for this likelihood or set-up.",
    ),
    "passed": ("Passes", "ok", "the check ran and the likelihood passed it."),
}
RAN = ("failed", "inconclusive", "passed")


@dataclass(frozen=True)
class Check:
    """A probe name this page knows: its table heading, its name in a sentence and its method.

    ``method`` is the only place the page's "How this is measured" text is written.
    """

    title: str
    name: str
    method: str


#: Any other probe name is shown as it is, under "Other checks".
CHECKS = {
    "prior_finite": Check(
        "Returns a<br>value?",
        "returns a value",
        "models are drawn at random from the prior. Faults and declined models are counted "
        "separately.",
    ),
    "repeatability": Check(
        "Same answer<br>twice?",
        "same answer twice",
        "the same model is evaluated again, alone and in a batch.",
    ),
    "parameter_limits": Check(
        "At parameter<br>limits",
        "parameter limits",
        "each parameter is moved to the edges of its allowed range.",
    ),
    "smoothness": Check(
        "Smooth?", "smooth", "the model is moved in many tiny steps, looking for sudden changes."
    ),
    "mock_truth": Check(
        "Mock data",
        "mock data",
        "the likelihood is evaluated at the true model of simulated data with different noise. "
        "This cannot show that a full fit would be right.",
    ),
    "local_shape": Check(
        "Local<br>shape",
        "local shape",
        "how sharply the likelihood falls away from one point, and which parameters trade off.",
    ),
}


@dataclass(frozen=True)
class Column:
    """An at-a-glance column: the checks behind it and its words for a pass and a fail."""

    title: str
    checks: tuple[str, ...]
    passed: str
    failed: str

    def word(self, status: str) -> tuple[str, str]:
        word, tone = status_word(status)
        return {"passed": self.passed, "failed": self.failed}.get(status, word), tone


COLUMNS = (
    Column(
        "Stable?", ("prior_finite", "repeatability", "parameter_limits"), "Stable", "Not stable"
    ),
    Column("Smooth?", ("smoothness",), "Smooth", "Not smooth"),
    Column("Mock data", ("mock_truth",), "Agrees", "Disagrees"),
)
GLANCE_NOTE = (
    "“Stable?” joins three checks: returns a value, same answer twice, and parameter limits. It "
    "shows the most serious result and names the check. These columns are explained under "
    "Likelihood Properties."
)
GLANCE_EMPTY = "“Stable?”, “Smooth?” and “Mock data” have not been measured for any likelihood yet."
NOTHING = "Nothing has been measured yet."
METHOD = "How this is measured"
METHOD_EMPTY = "How it will be measured"
NO_COMPARISON = "No comparison yet: no check has been repeated with the same set-up."
#: Optional counts of a smoothness probe, the most serious first → (at-a-glance word, "… in 1 of 3
#: directions", the detail table's word). ``directions_smooth`` is the remaining one.
FINDINGS = {
    "directions_jump": ("Jumps", "jumps seen", "with jumps"),
    "directions_rough": ("Rough", "rough", "rough"),
    "directions_flat": ("Flat", "flat", "flat"),
}
DIRECTIONS = {"directions_smooth": "smooth", **{k: v[2] for k, v in FINDINGS.items()}}
FINDING_KEY = (
    "“Jumps”, “Rough” and “Flat” say what a smoothness check that failed found: sudden steps, "
    "noise at every step, or no change at all. The most serious one is shown. “Not smooth” means "
    "the producer did not say which."
)
COUNT_KEY = (
    "“Faults” are numerical errors, such as a result that is not a number. “Declined” models are "
    "ones the likelihood rules out on purpose. A declined model is not a fault."
)
EXPECTED_KEY = (
    "“Expected” and “unexpected” are the producer's own labels, kept apart from the result: a "
    "check can fail as expected. No label means the producer gave none."
)
CAVEAT = (
    "A check at one point says nothing about other points, and a result for one backend says "
    "nothing about another."
)


# ------------------------------------------------------------ results ---


def status_word(status) -> tuple[str, str]:
    """``(word, tone)``; a status this page does not know is shown as it is."""
    return STATUSES[status][:2] if status in STATUSES else (str(status), "warn")


def _rank(status) -> int:
    order = list(STATUSES)
    return order.index(status) if status in order else 0


def _block(record) -> dict:
    block = record.get("properties")
    return block if isinstance(block, dict) else {}


def probes(record) -> dict[str, dict]:
    found = _block(record).get("probes")
    return found if isinstance(found, dict) else {}


def backend(record) -> str:
    """``JAX GPU`` or ``numba CPU``."""
    name = str((record.get("setup") or {}).get("backend") or "backend not recorded")
    device = str(_device(record) or "device not recorded")
    return f"{'JAX' if name == 'jax' else name} {device.upper() if device in DEVICES else device}"


def _directions(probe) -> dict[str, int]:
    """The direction counts that are usable: a missing or odd one is left out."""
    counts = probe.get("counts")
    counts = counts if isinstance(counts, dict) else {}
    return {
        k: counts[k]
        for k in DIRECTIONS
        if isinstance(counts.get(k), int) and not isinstance(counts[k], bool) and counts[k] >= 0
    }


def finding(name: str, probe) -> str | None:
    """The most serious direction count of a smoothness probe that failed or is unclear."""
    if name != "smoothness" or probe.get("status") not in ("failed", "inconclusive"):
        return None
    counts = _directions(probe)
    return next((k for k in FINDINGS if counts.get(k)), None)


def _share(probe, key: str) -> str:
    """``1 of 3 directions``; the total only when all four counts are there."""
    counts = _directions(probe)
    if len(counts) == len(DIRECTIONS):
        return f"{counts[key]} of {_plural(sum(counts.values()), 'direction')}"
    return _plural(counts[key], "direction")


def glance(row: Row, column: Column) -> tuple[str, str, list[tuple[str, str]]]:
    """``(word, tone, details)`` for one at-a-glance cell, from the default likelihood's records.

    A check that no record holds counts as not measured, so a column never reads as a pass on part
    of its checks. ``details`` are ``(text, tone)`` lines.
    """
    records = row.checked
    if not records:
        failed = [f for f in row.failures if f.get("measurement") == "properties" and _headline(f)]
        lines = [(failure_text(f), "warn") for f in failed]
        note = row.unchecked_note()
        return NOT_MEASURED, "muted", [*([(note, "muted")] if note else []), *lines]
    held = [
        (name, r, probes(r)[name]) for name in column.checks for r in records if name in probes(r)
    ]
    held += [
        (name, None, {"status": "not_measured"})
        for name in column.checks
        if not any(name in probes(r) for r in records)
    ]
    worst = min((p.get("status") for _, _, p in held), key=_rank)
    shown = [(name, r, p) for name, r, p in held if p.get("status") == worst]
    word, tone = column.word(worst)
    lines = []
    seen = next((k for k in FINDINGS if any(finding(n, p) == k for n, _, p in shown)), None)
    if seen:
        shown = [(n, r, p) for n, r, p in shown if finding(n, p) == seen]
        failed = worst == "failed"
        word = FINDINGS[seen][0] if failed else word
        verb = "fails" if failed else FINDINGS[seen][1]
        lines += [(f"{verb} in {_share(p, seen)}", "muted") for _, _, p in shown]
    labels: dict[str, dict] = {}
    for name, _, p in shown:
        found = labels.setdefault(name, {})
        if worst in ("failed", "inconclusive") or p.get("expectation") == "unexpected":
            found[p.get("expectation")] = None
    mixed = len(column.checks) > 1 and len(shown) < len(held)
    lines += [
        (_joined(CHECKS[name].name if mixed else "", *(str(v) for v in found if v)), "muted")
        for name, found in labels.items()
    ]
    if mixed:
        passed = sum(
            all(p.get("status") == "passed" for n, _, p in held if n == name)
            for name in column.checks
        )
        lines.append((f"{passed} of {len(column.checks)} checks pass", "muted"))
    for r in {id(r): r for _, r, _ in shown if r is not None}.values():
        lines.append((backend(r), "muted"))
        lines.append((class_label(r), "warn"))
    return word, tone, [line for line in dict.fromkeys(lines) if line[0]]


# ------------------------------------------------------------ wording ---


def _number(value) -> str:
    if not setup_browser._real(value):
        return "not known"
    return f"{value:,.0f}" if 1000 <= abs(value) < 1e6 else f"{value:.3g}"


def _why_null(block, key) -> str:
    reason = (block.get("unknowns") or {}).get(key)
    return f" ({reason})" if block.get(key) is None and reason else ""


def _words(value) -> str:
    return str(value).replace("_", " ")


def measured_lines(probe) -> list[str]:
    """What a probe recorded, in the producer's own numbers: value, limit and counts."""
    out = []
    if "value" in probe:
        text = (
            f"{_words(probe.get('metric'))}: {_number(probe['value'])}{_why_null(probe, 'value')}"
        )
        if "uncertainty" in probe:
            text += f" ± {_number(probe['uncertainty'])}{_why_null(probe, 'uncertainty')}"
        unit = probe.get("unit")
        out.append(text + ("" if unit in (None, "dimensionless") else f" {_words(unit)}"))
    limit = probe.get("threshold_id")
    if "tolerance" in probe:
        text = f"limit {_number(probe['tolerance'])}{_why_null(probe, 'tolerance')}"
        out.append(text + (f", {limit}" if limit else ""))
    elif limit:
        out.append(f"limit {limit}")
    counts = probe.get("counts")
    if isinstance(counts, dict):
        faults, declined, total = (
            _number(counts.get(k)) + _why_null(counts, k)
            for k in ("failures", "rejected", "evaluations")
        )
        out.append(f"{faults} faults, {declined} declined, of {total}")
        found = _directions(probe)
        if found:
            out.append("directions: " + ", ".join(f"{n} {DIRECTIONS[k]}" for k, n in found.items()))
        shown = {"failures", "rejected", "evaluations", "unknowns", *found}
        out += [f"{_words(k)}: {_number(v)}" for k, v in counts.items() if k not in shown]
    return out


def _other(record) -> dict[str, dict]:
    return {k: p for k, p in probes(record).items() if k not in CHECKS}


def check_name(name: str) -> str:
    """A known check in a sentence; any other name as the producer wrote it."""
    return CHECKS[name].name if name in CHECKS else str(name)


def _title(name: str) -> str:
    return CHECKS[name].name.capitalize() if name in CHECKS else str(name)


def tested_at(record) -> str:
    """The descriptions of the points its probes used."""
    used = {p.get("point") for p in probes(record).values()}
    found = [
        str(p.get("description")) for p in _block(record).get("points") or [] if p["id"] in used
    ]
    return "; ".join(dict.fromkeys(found))


def parameters(record) -> str:
    """``8 parameters: Physical units``."""
    block = _block(record).get("parameterisation")
    if not isinstance(block, dict):
        return ""
    count = block.get("n_parameters")
    size = _plural(count, "parameter") if count else "parameters not counted"
    return f"{size}{_why_null(block, 'n_parameters')}: {block.get('description')}"


def _why_lines(record) -> list[tuple[str, str]]:
    """``(label, text)``: each check's reason, the producer's limitations, then what was tested."""
    out = [
        (check_name(name), str(p["reason"]))
        for name, p in probes(record).items()
        if p.get("reason")
    ]
    out += [("limitation", str(text)) for text in record.get("limitations") or []]
    out += [("tested at", text) for text in [tested_at(record)] if text]
    return [*out, *(("model", text) for text in [parameters(record)] if text)]


# ------------------------------------------------------------ history ---


def _run_key(record) -> tuple:
    return (
        catalogue.row_key(record),
        *(record.get(k) for k in ("setup_id", "host_class", "model_variant", "regime")),
    )


@dataclass(frozen=True)
class Change:
    """One check whose recorded result or limit differs from the run it replaced."""

    record: dict
    before: dict
    text: str


def _outcome(name: str, probe) -> str:
    """``Fails``, or ``Fails (jumps)`` when the producer says what it found."""
    word, seen = status_word(probe.get("status"))[0], finding(name, probe)
    return f"{word} ({FINDINGS[seen][0].lower()})" if seen else word


def changes(doc) -> tuple[int, list[Change]]:
    """How many current records replace an earlier one on the same set-up, and what differs."""
    if not setup_browser.lifecycle(doc):
        return 0, []
    earlier: dict[tuple, dict] = {}
    for old in sorted(
        _entries(doc, "properties", "superseded"), key=lambda r: str(r.get("measured_at") or "")
    ):
        earlier[_run_key(old)] = old
    compared, found = 0, []
    for record in (r for row in rows(doc) for r in row.properties):
        old = earlier.get(_run_key(record))
        if old is None:
            continue
        compared += 1
        now, then = probes(record), probes(old)
        where = (
            f"{likelihood_name(setup_browser.likelihood_key(record))}, "
            f"{instrument_name(str(record.get('instrument')))}, {backend(record)}"
        )
        for name in dict.fromkeys([*now, *then]):
            a, b = (
                _outcome(name, side[name]) if name in side else "Not in the record"
                for side in (then, now)
            )
            limits = [
                (side.get(name, {}).get("tolerance"), side.get(name, {}).get("threshold_id"))
                for side in (then, now)
            ]
            if a == b and limits[0] == limits[1]:
                continue
            text = f"{where}, {check_name(name)}: " + (
                f"{a}, now {b}." if a != b else f"still {b}."
            )
            if limits[0] != limits[1] and name in now and name in then:
                text += " The limit also changed." if a != b else " The limit changed."
            found.append(Change(record, old, text))
    return compared, found


def comparison_text(doc) -> str:
    compared, found = changes(doc)
    if not compared:
        return NO_COMPARISON
    text = f"{_plural(compared, 'record')} can be compared with an earlier run. "
    if not found:
        return text + "No result changed."
    return text + f"{_plural(len(found), 'difference')}, listed below the table."


# ------------------------------------------------------------ summary ---


@dataclass
class Facts:
    """Every number the section's prose uses, counted from one capture."""

    rows: list[Row]
    records: list[dict]
    failures: list[tuple[Row, dict]]
    checked: int
    columns: list[tuple[str, Counter]]
    statuses: Counter
    optimal: int
    backends: Counter


def facts(doc) -> Facts:
    found = rows(doc)
    records = [r for row in found for r in row.properties]
    return Facts(
        rows=found,
        records=records,
        failures=[
            (row, f) for row in found for f in row.failures if f.get("measurement") == "properties"
        ],
        checked=sum(bool(row.checked) for row in found),
        columns=[(c.title, Counter(glance(row, c)[0] for row in found)) for c in COLUMNS],
        statuses=Counter(str(p.get("status")) for r in records for p in probes(r).values()),
        optimal=sum(r.get("class") == "optimal" for r in records),
        backends=Counter(backend(r) for r in records),
    )


INTRO = (
    "Does each likelihood always return a value, give the same answer twice, change smoothly and "
    "agree with mock data?"
)


def summary_lines(f: Facts) -> list[str]:
    """The section's opening sentences, once something is measured."""
    return [
        f"{INTRO} {f.checked} of {len(f.rows)} rows have been checked for the default likelihood.",
        " ".join(f"“{title}” {_count(words)}." for title, words in f.columns),
        f"{f.optimal} of {_plural(len(f.records), 'record')} "
        f"{'uses' if f.optimal == 1 else 'use'} the optimal set-up; the rest are labelled. "
        f"Records by backend: {_count(f.backends)}.",
    ]


def _sentence(text) -> str:
    return f"{str(text).rstrip('. ')}."


def _some(items: list[str], most: int = 3) -> str:
    left = len(items) - most
    return "; ".join(items[:most]) + (f"; and {left} more" if left > 0 else "")


def findings(f: Facts) -> list[str]:
    """What the newest day of records says that is not a pass, most serious first."""
    days = {id(r): _day(r.get("measured_at")) for r in f.records}
    dated = [d for d in days.values() if d != "no date"]
    day = max(dated, default="no date")
    groups: dict[tuple, list[Row]] = {}
    for row in f.rows:
        for r in row.properties:
            if days[id(r)] != day:
                continue
            for name, p in probes(r).items():
                if p.get("status") in ("failed", "inconclusive"):
                    key = (p.get("status"), name, p.get("expectation"), str(p.get("reason")))
                    groups.setdefault(key, []).append(row)
    lead = f"Measured on {day}: " if dated else "Date not recorded: "
    if not groups:
        return [f"{lead}every check that ran passes."]
    chosen = sorted(
        groups.items(), key=lambda item: (_rank(item[0][0]), item[0][2] != "unexpected")
    )
    out = []
    for (status, name, label, reason), where in chosen[:3]:
        where = list({row.key: row for row in where}.values())
        verb = "fails" if status == "failed" else "is unclear"
        out.append(
            f"“{_title(name)}” {verb}{f' ({label})' if label else ''} for "
            f"{_some(_places(where, f.rows))}. {_sentence(reason)}"
        )
    if len(chosen) > 3:
        out.append(f"{_plural(len(chosen) - 3, 'more finding')} in the table.")
    return [lead + out[0], *out[1:]]


def unknown_text(f: Facts) -> str:
    out = []
    missing = _places([row for row in f.rows if not row.checked], f.rows)
    if missing:
        out.append(f"No record for the default likelihood: {_some(missing)}.")
    for status, text in (
        ("inconclusive", "unclear"),
        ("not_measured", "not measured"),
        ("unsupported", "cannot be made"),
    ):
        if f.statuses[status]:
            verb = "" if status == "unsupported" else ("is " if f.statuses[status] == 1 else "are ")
            out.append(f"{_plural(f.statuses[status], 'check')} {verb}{text}.")
    return " ".join([*out, CAVEAT])


def cards(doc, f: Facts) -> list[tuple[str, list[str]]]:
    """A title, then its paragraphs."""
    return [
        ("Latest findings", findings(f)),
        ("What is still unknown", [unknown_text(f)]),
        ("Compared with last time", [comparison_text(doc)]),
    ]


def empty_lines(f: Facts) -> list[str]:
    """What the section says before the first record arrives."""
    return [
        f"{NOTHING} None of the {len(f.rows)} rows has a property record, so there is no finding, "
        "and nothing to compare with last time.",
        f"What is still unknown: everything these checks ask. {INTRO}",
    ]


# --------------------------------------------------------------- html ---


def _lines_html(lines) -> str:
    return "".join(_small(text, tone) for text, tone in lines)


def glance_head() -> str:
    return "".join(_th(c.title.replace(" ", "<br>")) for c in COLUMNS)


def glance_cells(row: Row) -> str:
    out = []
    for column in COLUMNS:
        word, tone, lines = glance(row, column)
        out.append(f'<td class="property">{_result_html(word, tone)}{_lines_html(lines)}</td>')
    return "".join(out)


def _result_html(word: str, tone: str) -> str:
    """The shared result word; one that cannot be checked is set apart from one not measured."""
    return f'<i class="muted">{_e(word)}</i>' if tone == "off" else _word(word, tone)


def _probe_html(snapshot, record, probe) -> str:
    label = probe.get("expectation")
    evidence = probe.get("evidence") or {}
    own = evidence if evidence.get("path") != (record.get("evidence") or {}).get("path") else {}
    link = _link_html(snapshot, own)
    return (
        _result_html(*status_word(probe.get("status")))
        + (_small(str(label), "muted nowrap") if label else "")
        + "".join(map(_small, measured_lines(probe)))
        + (f'<span class="sub">{link}</span>' if link else "")
    )


def _record_row(snapshot, record, others: bool) -> str:
    found = probes(record)
    cells = [f"<td>{_setup_html(record)}{_small(str(record.get('host_class')))}</td>"]
    cells += [
        f"<td>{_probe_html(snapshot, record, found[name] if name in found else ABSENT)}</td>"
        for name in CHECKS
    ]
    if others:
        cells.append(
            "<td>"
            + "".join(
                f"<div><code>{_e(name)}</code><br>{_probe_html(snapshot, record, p)}</div>"
                for name, p in _other(record).items()
            )
            + "</td>"
        )
    why = "".join(f"<p><b>{_e(k)}:</b> {_e(text)}</p>" for k, text in _why_lines(record))
    return "".join(cells) + f"<td>{why}</td><td>{_measured_html(snapshot, record)}</td>"


#: A known check the record does not mention.
ABSENT = {"status": "not_measured"}


def _detail_row(snapshot, row: Row, others: bool) -> str:
    span = len(CHECKS) + others
    lines = [_record_row(snapshot, r, others) for r in row.properties]
    lines += [
        f'<td>{_setup_html(f)}</td><td colspan="{span}">{_word(failure_text(f), "warn")}</td>'
        f"<td>{_e(f.get('detail'))}</td><td>{_measured_html(snapshot, f)}</td>"
        for f in row.failures
        if f.get("measurement") == "properties"
    ]
    if not row.checked:
        lines.insert(
            0,
            f'<td>Default</td><td colspan="{span}">{_word(NOT_MEASURED, "muted")}</td>'
            f"<td>{_e(row.unchecked_note() or '')}</td><td>—</td>",
        )
    head = f'<th scope="rowgroup" rowspan="{len(lines)}">{_e(instrument_name(row.instrument))}</th>'
    return "".join(f"<tr>{'' if i else head}{line}</tr>" for i, line in enumerate(lines))


def _history_html(snapshot) -> str:
    found = changes(snapshot.doc)[1]
    if not found:
        return ""
    items = "".join(
        f"<li>{_e(c.text)} {_link_html(snapshot, c.before.get('evidence'), 'earlier evidence')}</li>"
        for c in found
    )
    return f"<h3>What changed since last time</h3><ul>{items}</ul>"


def _method_html(title: str) -> str:
    items = "".join(
        f"<li><b>{_e(c.name.capitalize())}:</b> {_e(c.method)}</li>" for c in CHECKS.values()
    )
    return f"<h3>{title}</h3><ul>{items}</ul>"


def section_html(views) -> str:
    """The body of the "Likelihood Properties" section."""
    views = [v for v in views if rows(v.doc)]
    out = []
    for view in views:
        out.append(_project_heading(view, len(views) > 1))
        f = facts(view.doc)
        if not f.records:
            out += [f"<p>{_e(line)}</p>" for line in empty_lines(f)]
        else:
            out += [f"<p>{_e(line)}</p>" for line in summary_lines(f)]
            out.append('<div class="gradient-cards">')
            out += [
                f"<div><h3>{_e(title)}</h3>{''.join(f'<p>{_e(text)}</p>' for text in body)}</div>"
                for title, body in cards(view.doc, f)
            ]
            out.append("</div><h3>What the results mean</h3><ul>")
            out += [
                f"<li>{_result_html(word, tone)}: {_e(text)}</li>"
                for word, tone, text in STATUSES.values()
            ]
            out.append(
                f"<li>{_e(FINDING_KEY)}</li><li>{_e(COUNT_KEY)}</li><li>{_e(EXPECTED_KEY)}</li></ul>"
            )
        if f.records or f.failures:
            others = any(_other(r) for r in f.records)
            head = (
                _th("Instrument")
                + _th("Set-up")
                + "".join(_th(c.title) for c in CHECKS.values())
                + (_th("Other<br>checks") if others else "")
                + _th("Why, and what<br>was tested")
                + _th("Measured")
            )
            out += [
                "<h3>Every record</h3>",
                _filter_html(f.rows),
                _grouped(
                    f.rows,
                    head,
                    len(CHECKS) + 4 + others,
                    lambda row, v=view, o=others: _detail_row(v, row, o),
                    "property-table",
                ),
                _history_html(view),
            ]
        out.append(_method_html(METHOD if f.records else METHOD_EMPTY))
    return "".join(out)


def badge(views) -> str | None:
    """``26 of 40 measured``, summed over the captures that have rows."""
    found = [row for v in views for row in rows(v.doc)]
    if not any(r.properties for r in found):
        return None
    return f"{sum(bool(r.checked) for r in found)} of {len(found)} measured"


# ----------------------------------------------------------- markdown ---


def glance_markdown_cells(row: Row) -> list[str]:
    out = []
    for column in COLUMNS:
        word, _, lines = glance(row, column)
        detail = ", ".join(text for text, _ in lines)
        out.append(_text(f"{word} ({detail})" if detail else word))
    return out


def _md_probe(probe) -> str:
    word = status_word(probe.get("status"))[0]
    label = probe.get("expectation")
    return _text("; ".join([word, *([str(label)] if label else []), *measured_lines(probe)]))


def _md_setup(entry) -> str:
    variant, regime = entry.get("model_variant"), entry.get("regime")
    return _text(
        _joined(
            setup_browser.setup_label(entry.get("setup_id")),
            class_label(entry) if "class" in entry else "",
            "" if variant == "default" else f"{variant} variant",
            "" if regime == "standard" else f"source size {regime}",
            str(entry.get("host_class") or ""),
        )
    )


def _md_record(snapshot, row: Row, record) -> list[str]:
    found = probes(record)
    return [
        _text(likelihood_name(row.likelihood)),
        _text(instrument_name(row.instrument)),
        _md_setup(record),
        *(_md_probe(found.get(name, ABSENT)) for name in CHECKS),
        "; ".join(f"{_text(name)}: {_md_probe(p)}" for name, p in _other(record).items()),
        _text(" ".join(f"{k}: {_sentence(text)}" for k, text in _why_lines(record))),
        _md_measured(snapshot, record),
    ]


def section_markdown(views) -> list[str]:
    """The Markdown twin of :func:`section_html`."""
    views = [v for v in views if rows(v.doc)]
    out = []
    for view in views:
        if len(views) > 1:
            out += [f"### {_md(view.instance.repo)}", ""]
        f = facts(view.doc)
        lines = summary_lines(f) if f.records else empty_lines(f)
        for line in lines:
            out += [_md(_text(line)), ""]
        if f.records:
            out += [f"- **{t}** {_md(_text(' '.join(b)))}" for t, b in cards(view.doc, f)]
            out += ["", *(f"- **{word}**: {text}" for word, _, text in STATUSES.values())]
            out += [f"- {FINDING_KEY}", f"- {COUNT_KEY}", f"- {EXPECTED_KEY}", ""]
        if f.records or f.failures:
            head = (
                "Likelihood",
                "Instrument",
                "Set-up",
                *(c.name.capitalize() for c in CHECKS.values()),
                "Other checks",
                "Why, and what was tested",
                "Measured",
            )
            body = [_md_record(view, row, r) for row in f.rows for r in row.properties]
            body += [
                [
                    _text(likelihood_name(row.likelihood)),
                    _text(instrument_name(row.instrument)),
                    _md_setup(x),
                    failure_text(x),
                    *[""] * len(CHECKS),
                    _text(x.get("detail")),
                    _md_measured(view, x),
                ]
                for row, x in f.failures
            ]
            out += ["<details><summary>Every property record</summary>", ""]
            out += [*_md_table(head, body), "</details>", ""]
        found = changes(view.doc)[1]
        if found:
            out += ["What changed since last time:", ""]
            out += [*(f"- {_md(_text(c.text))}" for c in found), ""]
        out += [f"{METHOD if f.records else METHOD_EMPTY}:", ""]
        out += [*(f"- **{c.name.capitalize()}**: {c.method}" for c in CHECKS.values()), ""]
    return out
