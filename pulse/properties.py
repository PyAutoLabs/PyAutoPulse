"""Render "Likelihood Properties" and its three at-a-glance columns from captured records.

Every result word is a fixed translation of the producer's probe ``status`` and every reason is the
producer's own text. The board compares no value with its limit and gives no overall score.

A column that covers several checks shows the most serious status and names the check it came from.
A set-up that is not the producer's ``optimal`` one is always labelled.
"""

from __future__ import annotations

import math
from collections import Counter
from dataclasses import dataclass

from pulse import catalogue, setup_browser
from pulse.evidence import (
    DEVICES,
    FAILURE_WORDS,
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
    _md_link,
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
#: Statuses of a check that gave no result.
NOT_RUN = ("not_measured", "unsupported")
#: A known check the record does not mention.
ABSENT = {"status": "not_measured"}


@dataclass(frozen=True)
class Check:
    """A probe name this page knows: its table heading, its name in a sentence and its method.

    ``method`` is the only place the page's "How this is measured" text is written.
    """

    title: str
    name: str
    method: str
    #: What the check can miss, as a second paragraph.
    misses: str = ""


#: What every check shares, shown before the list of methods.
METHOD_RULE = (
    "A numerical failure fails a check, unless its entry says otherwise. Models the likelihood "
    "declines are counted separately and are never failures. On JAX, a model that NumPy declines "
    "to build counts as declined, and an exception from the likelihood itself is always a failure. "
    "If every model is declined, the check is unclear. A check that needs a limit is unclear until "
    "a human agrees that limit for that kind of likelihood."
)
#: Any other probe name is shown as it is, under "Other checks".
CHECKS = {
    "prior_finite": Check(
        "Returns a<br>value?",
        "returns a value",
        "256 models drawn from the prior. It passes if none gives a numerical failure, so it needs "
        "no limit. On JAX it also counts the models that NumPy declines to build but JAX gives a "
        "finite value.",
    ),
    "repeatability": Check(
        "Same answer<br>twice?",
        "same answer twice",
        "30 evaluations, or 24 when nothing is compiled (numba). Each of six models is repeated "
        "by a second call, a fresh compile, a batch and a reversed batch; numba uses a second "
        "call, another order and the reverse order. It fails if one way gives a value and another "
        "gives none, so a batch or compile that fails counts as a failure. A model that fails "
        "every way does not fail this check if others give values. It reports the largest change "
        "in log-likelihood. An exact repeat passes; any other change is compared with an agreed "
        "limit.",
    ),
    "parameter_limits": Check(
        "At parameter<br>limits",
        "parameter limits",
        "one parameter at a time, at each finite prior limit and just inside it. It passes if none "
        "gives a numerical failure. It cannot be checked when no parameter has a finite limit, as "
        "when every prior is Gaussian. “Stable?” is then judged on the other two checks.",
    ),
    "smoothness": Check(
        "Smooth?",
        "smooth",
        "246 evaluations: 41 points along each of three directions, in a wide and a narrow "
        "window. Up to three irregular places in a slice are sampled 5, 25 and 125 times more "
        "finely, at most 489 more evaluations per slice. An irregularity that remains at all "
        "three is a jump, kink, spike or roughness, and fails; one that is not settled is "
        "unclear. A direction with no change in either window is flat, and fails. If only the "
        "narrow slice shows no change above rounding, it is ignored when the wide slice changes "
        "around the point but predicts too little to see, and flat when that predicts clearly "
        "more. Otherwise it is unclear, as when the wide slice is level there too.",
        "Smooth means smooth at the spacing tested: steps of 0.001 and 0.00001 along the "
        "direction, in the units of the parameters. Narrower structure can be missed. An "
        "irregularity below 0.1% of the change in log-likelihood along the slice counts as "
        "smooth, so a jump must be about 0.2% of that change to be seen, and more on a slope. A "
        "larger irregularity is still unclear if it is below 0.000001 in log-likelihood, and so "
        "are some sharp dips and cusps.",
    ),
    "mock_truth": Check(
        "Mock data",
        "mock data",
        "32 mocks of the true model, with the noise of the dataset being fitted. It compares the "
        "mean chi-squared at that model with its expected value. The difference, the bias, is "
        "compared with 3 standard errors. It also reports a bias it would find in about 9 runs of "
        "10 with many degrees of freedom, but in as few as half with 6, and fewer below. It can "
        "show a problem; it cannot show that a full fit is calibrated.",
    ),
    "local_shape": Check(
        "Local<br>shape",
        "local shape",
        "two gradients per parameter, at the test point. It gives the ratio of the strongest to "
        "the weakest curvature, in units of the prior widths, and the least constrained parameter. "
        "Reported only: no limit is set, so it never passes, and it fails only if a gradient "
        "fails. It needs two or more parameters and a smooth JAX likelihood.",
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
    "shows the most serious result and names the check. Where no parameter has a prior limit to "
    "test, it joins the other two. These columns are explained under "
    "Likelihood Properties."
)
GLANCE_EMPTY = "“Stable?”, “Smooth?” and “Mock data” have not been measured for any likelihood yet."
NO_LIMITS = "no prior limits to test"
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
    "A smoothness check that failed says what it found, the most serious first. “Jumps”: the value "
    "breaks suddenly. “Rough”: a kink, a narrow spike or scatter. “Flat”: the value does not "
    "change. “Not smooth” means the producer did not say which."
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


def ran(record) -> bool:
    """Whether any probe of the record gave a result, so that the row counts as measured."""
    return any(p.get("status") not in NOT_RUN for p in probes(record).values())


def measured(row: Row) -> bool:
    return any(map(ran, row.checked))


def backend(entry) -> str:
    """``JAX GPU`` or ``numba CPU``; a failed run has no setup block, so its set-up id says."""
    name = (entry.get("setup") or {}).get("backend")
    name = name or next(
        (t for t in str(entry.get("setup_id")).split("_") if t in ("jax", "numba")), None
    )
    name = str(name or "backend not recorded")
    device = str(_device(entry) or "device not recorded")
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


def setup_name(entry) -> str:
    """``numba CPU, secondary``; the optimal class is not named, and a failed run has none."""
    return _joined(backend(entry), class_label(entry) if "class" in entry else "")


def _name_among(entry, taken) -> str:
    """The set-up's name, with its set-up id and host when another one has the same name."""
    name = setup_name(entry)
    if name in taken:
        label = setup_browser.setup_label(entry.get("setup_id"))
        name += f" ({_joined(label, str(entry.get('host_class')))})"
    return name


def not_smooth(row: Row) -> str:
    """Why a gradient search is not advised: a failed smoothness check of the default likelihood.

    Empty without one; an unclear check is no verdict. One failed set-up is enough, because
    smoothness belongs to the likelihood. It is named when another set-up did not fail.
    """
    told = [(probes(r).get("smoothness", ABSENT).get("status"), r) for r in row.checked]
    failed = [r for status, r in told if status == "failed"]
    others = [r for status, r in told if status not in ("failed", *NOT_RUN)]
    if not failed:
        return ""
    names = dict.fromkeys(_name_among(r, set(map(setup_name, others))) for r in failed)
    return "the likelihood is not smooth" + (f" on {' and '.join(names)}" if others else "")


def _setup_line(record) -> tuple[str, str]:
    return setup_name(record), "warn" if class_label(record) else "muted"


def stopped_text(failure) -> str:
    return f"{failure_text(failure)} on {backend(failure)}"


def _skipped(name: str, probe) -> bool:
    """Parameter limits that cannot be checked: no parameter has one. No other check is skipped."""
    return name == "parameter_limits" and probe.get("status") == "unsupported"


def _held(record, column: Column) -> dict[str, dict]:
    """Every check of the column that applies, as this one record has it."""
    held = {name: probes(record).get(name, ABSENT) for name in column.checks}
    return {name: p for name, p in held.items() if not _skipped(name, p)}


def _own_lines(record, column: Column, worst: str) -> list[tuple[str, str]]:
    """What one record says about the column, before its set-up."""
    held = _held(record, column)
    shown = {name: p for name, p in held.items() if p.get("status") == worst}
    skipped = len(held) < len(column.checks)
    named = len(shown) < len(held) or (skipped and worst not in ("passed", *NOT_RUN))
    lines = []
    for name, p in shown.items():
        seen, label = finding(name, p), p.get("expectation")
        if seen:
            verb = "fails" if worst == "failed" else FINDINGS[seen][1]
            lines.append(f"{verb} in {_share(p, seen)}")
        told = worst in ("failed", "inconclusive") or label == "unexpected"
        lines.append(
            _joined(
                CHECKS[name].name if named else "",
                str(label) if label and told else "",
            )
        )
    passed = sum(p.get("status") == "passed" for p in held.values())
    if skipped and (named or worst == "passed"):
        verb = "" if worst == "passed" else " pass"
        lines += [f"{passed} of {len(held)} checks that apply{verb}", NO_LIMITS]
    elif len(shown) < len(held):
        lines.append(f"{passed} of {len(held)} checks pass")
    return [(line, "muted") for line in dict.fromkeys(lines) if line]


def glance(row: Row, column: Column) -> tuple[str, str, list[tuple[str, str]]]:
    """``(word, tone, details)`` for one at-a-glance cell, from the default likelihood's records.

    Each record is judged on all of the column's checks that apply, and one it leaves out is not
    measured, so a pass is never pieced together from several set-ups. The most serious result is
    then shown. A set-up without a result never hides one that has it; it gets a line of its own,
    as does every run that stopped. ``details`` are ``(text, tone)`` lines.
    """
    stopped = [
        (stopped_text(f), "warn")
        for f in row.failures
        if f.get("measurement") == "properties" and _headline(f)
    ]
    if not row.checked:
        note = row.unchecked_note()
        lines = [(note, "muted")] if note else []
        return NOT_MEASURED, "muted", [*lines, *dict.fromkeys(stopped)]
    judged = [
        (min((p.get("status") for p in _held(r, column).values()), key=_rank), r)
        for r in row.checked
    ]
    results = [status for status, _ in judged if status not in NOT_RUN]
    worst = min(results or [status for status, _ in judged], key=_rank)
    shown = [r for status, r in judged if status == worst]
    word, tone = column.word(worst)
    seen = {id(r): {finding(n, p) for n, p in _held(r, column).items()} for r in shown}
    found = next((k for k in FINDINGS if any(k in kinds for kinds in seen.values())), None)
    if found:
        shown = [r for r in shown if found in seen[id(r)]]
        word = FINDINGS[found][0] if worst == "failed" else word
    # Set-ups that say the same share one block of lines.
    blocks: dict[tuple, list] = {}
    for r in shown:
        blocks.setdefault(tuple(_own_lines(r, column, worst)), []).append(r)
    empty = [(status, r) for status, r in judged if status in NOT_RUN and status != worst]
    names = {setup_name(r) for r in shown}
    lines = []
    for own, records in blocks.items():
        # With several set-ups listed, say which of them have no limits.
        others = [r for r in (*shown, *(r for _, r in empty)) if all(r is not x for x in records)]
        where = ""
        if others or len({setup_name(r) for r in records}) > 1:
            taken = {setup_name(r) for r in others}
            told = dict.fromkeys(_name_among(r, taken) for r in records)
            where = f" on {' and '.join(told)}"
        lines += [(text + where if text == NO_LIMITS else text, tone) for text, tone in own]
        lines += dict.fromkeys(map(_setup_line, records))
    for status, r in empty:
        line = (f"{status_word(status)[0].lower()} on {_name_among(r, names)}", "muted")
        lines += [] if line in lines else [line]
    return word, tone, [*lines, *dict.fromkeys(stopped)]


# ------------------------------------------------------------ wording ---


def _number(value, digits: int = 4) -> str:
    """A measured number to ``digits`` significant figures, never losing a whole-number digit."""
    if not setup_browser._real(value):
        return "not known"
    if value == 0:
        return "0"
    if not 1e-4 <= abs(value) < 1e6:
        return f"{value:.{digits}g}"
    places = max(0, digits - 1 - math.floor(math.log10(abs(value))))
    text = f"{value:,.{places}f}"
    return text.rstrip("0").rstrip(".") if places else text


def _pair(value, limit) -> tuple[str, str]:
    """A value and its limit, with enough figures that two different numbers never look equal."""
    for digits in range(4, 18):
        a, b = _number(value, digits), _number(limit, digits)
        if a != b or value == limit or not setup_browser._real(value):
            break
    return a, b


def _whole(value) -> str:
    """A count, with every digit."""
    whole = isinstance(value, int) and not isinstance(value, bool)
    return f"{value:,}" if whole else _number(value)


def _verb(count, verb: str) -> str:
    """``1 record uses``, ``2 records use``."""
    return f"{verb}s" if count == 1 else verb


def _why_null(block, key) -> str:
    reason = (block.get("unknowns") or {}).get(key)
    return f" ({reason})" if block.get(key) is None and reason else ""


def _words(value) -> str:
    return str(value).replace("_", " ")


#: Counts whose own name does not say what they are; any other is shown under its name.
COUNT_WORDS = {"declined_but_finite": "declined by NumPy but finite on JAX"}
#: The kinds of numerical failure a producer may count, for one and for more. Zeros are not shown.
FAULT_WORDS = {
    "nan": ("not a number", "not a number"),
    "infinite": ("infinite", "infinite"),
    "exceptions": ("exception", "exceptions"),
    "gradients": ("bad gradient", "bad gradients"),
}
#: The unit of each known limit. The record holds none, and it can differ from the value's unit.
LIMIT_UNITS = {
    "repeat_abs_v1": "in log-likelihood",
    "irregularity_v1": "of the slice's range",
    "rounding_floor_v1": "rounding units",
    "mock_bias_se_v1": "standard errors",
    "hessian_asymmetry_v1": "of the largest Hessian entry",
}


def _limit_text(probe, tolerance: str) -> str:
    """The limit with its unit when its id is known, else as recorded with its id."""
    limit = probe.get("threshold_id")
    if "tolerance" not in probe:
        return f"limit {limit}" if limit else ""
    text = f"limit {tolerance}{_why_null(probe, 'tolerance')}"
    if limit in LIMIT_UNITS and probe["tolerance"] is not None:
        return f"{text} {LIMIT_UNITS[limit]}"
    return text + (f", {limit}" if limit else "")


def measured_lines(probe) -> list[str]:
    """What a probe recorded, in the producer's own numbers: value, limit and counts."""
    out = []
    value, tolerance = _pair(probe.get("value"), probe.get("tolerance"))
    if "value" in probe:
        text = f"{_words(probe.get('metric'))}: {value}{_why_null(probe, 'value')}"
        if "uncertainty" in probe:
            text += f" ± {_number(probe['uncertainty'])}{_why_null(probe, 'uncertainty')}"
        unit = probe.get("unit")
        out.append(text + ("" if unit in (None, "dimensionless") else f" {_words(unit)}"))
    out += [text for text in [_limit_text(probe, tolerance)] if text]
    counts = probe.get("counts")
    if isinstance(counts, dict):
        faults, declined, total = (
            _whole(counts.get(k)) + _why_null(counts, k)
            for k in ("failures", "rejected", "evaluations")
        )
        out.append(
            f"{faults} fault{'' if counts.get('failures') == 1 else 's'}, {declined} declined, of {total}"
        )
        found = _directions(probe)
        if found:
            out.append(
                "directions: " + ", ".join(f"{n:,} {DIRECTIONS[k]}" for k, n in found.items())
            )
        kinds = {k: counts[k] for k in FAULT_WORDS if counts.get(k)}
        if kinds:
            named = (f"{_whole(n)} {FAULT_WORDS[k][n != 1]}" for k, n in kinds.items())
            out.append(f"faults: {', '.join(named)}")
        shown = {"failures", "rejected", "evaluations", "unknowns", *found}
        shown |= {k for k in FAULT_WORDS if counts.get(k) is not None}
        out += [
            f"{COUNT_WORDS.get(k, _words(k))}: {_whole(v)}"
            for k, v in counts.items()
            if k not in shown
        ]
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
            f"{instrument_name(str(record.get('instrument')))}, {setup_name(record)}"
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
    #: Records whose parameter limits cannot be checked, left out of ``statuses``.
    skipped: int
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
        checked=sum(map(measured, found)),
        columns=[(c.title, Counter(glance(row, c)[0] for row in found)) for c in COLUMNS],
        statuses=Counter(
            str(p.get("status"))
            for r in records
            for p in (
                *(p for name, p in probes(r).items() if not _skipped(name, p)),
                *[ABSENT] * len(CHECKS.keys() - probes(r).keys()),
            )
        ),
        skipped=sum(_skipped(name, p) for r in records for name, p in probes(r).items()),
        optimal=sum(r.get("class") == "optimal" for r in records),
        backends=Counter(backend(r) for r in records),
    )


INTRO = (
    "Does each likelihood always return a value, give the same answer twice, change smoothly and "
    "agree with mock data?"
)


def summary_lines(f: Facts) -> list[str]:
    """The section's opening sentences, once something is measured."""
    total = len(f.records)
    rest = "" if f.optimal == total else "; any other is labelled"
    return [
        f"{INTRO} {f.checked} of {len(f.rows)} rows have been checked for the default likelihood.",
        " ".join(f"“{title}” {_count(words)}." for title, words in f.columns),
        f"{f.optimal} of {_plural(total, 'record')} "
        f"{_verb(1 if 1 in (f.optimal, total) else 2, 'use')} the optimal set-up{rest}. "
        f"Records by backend: {_count(f.backends)}.",
    ]


def _sentence(text) -> str:
    return f"{str(text).rstrip('. ')}."


def _some(items: list[str], most: int = 3) -> str:
    left = len(items) - most
    return "; ".join(items[:most]) + (f"; and {left} more" if left > 0 else "")


def _likelihood_setup(record) -> str:
    """The set-up, and the variant and source size when they are not the default ones."""
    variant, regime = record.get("model_variant"), record.get("regime")
    return _joined(
        setup_name(record),
        "" if variant == "default" else f"{variant} variant",
        "" if regime == "standard" else f"source size {regime}",
    )


def findings(f: Facts) -> list[str]:
    """What the newest day with a result says that is not a pass, most serious first."""
    days = {id(r): _day(r.get("measured_at")) for r in f.records if ran(r)}
    if not days:
        return ["No check ran. The table says why."]
    dated = [d for d in days.values() if d != "no date"]
    day = max(dated, default="no date")
    groups: dict[tuple, list[Row]] = {}
    for row in f.rows:
        for r in row.properties:
            if days.get(id(r)) != day:
                continue
            for name, p in probes(r).items():
                status, label = p.get("status"), p.get("expectation")
                if status not in ("passed", *NOT_RUN):
                    key = (status, name, label, str(p.get("reason")), _likelihood_setup(r))
                    groups.setdefault(key, []).append(row)
    lead = f"Measured on {day}: " if dated else "Date not recorded: "
    if not groups:
        return [f"{lead}every check that ran passes."]
    chosen = sorted(
        groups.items(), key=lambda item: (_rank(item[0][0]), item[0][2] != "unexpected")
    )
    out = []
    for (status, name, label, reason, setup), where in chosen[:3]:
        where = list({row.key: row for row in where}.values())
        verb = "fails" if status == "failed" else "is unclear"
        out.append(
            f"“{_title(name)}” {verb}{f' ({label})' if label else ''} on {setup}, for "
            f"{_some(_places(where, f.rows))}. {_sentence(reason)}"
        )
    if len(chosen) > 3:
        out.append(f"{_plural(len(chosen) - 3, 'more finding')} in the table.")
    return [lead + out[0], *out[1:]]


def unknown_text(f: Facts) -> str:
    out = []
    missing = _places([row for row in f.rows if not measured(row)], f.rows)
    if missing:
        out.append(f"No result for the default likelihood: {_some(missing)}.")
    if f.failures:
        runs = [
            f"{likelihood_name(row.likelihood)}, {instrument_name(row.instrument)} "
            f"({FAILURE_WORDS.get(x.get('reason'), 'no usable result')} on {_likelihood_setup(x)})"
            for row, x in f.failures
        ]
        out.append(f"{_plural(len(runs), 'run')} stopped without a result: {_some(runs)}.")
    counts = [
        f"{status_word(status)[0].lower()} {f.statuses[status]:,}"
        for status in ("inconclusive", *NOT_RUN)
        if f.statuses[status]
    ]
    if counts:
        out.append(f"Checks without an answer, counted in each record: {', '.join(counts)}.")
    if counts and f.skipped:
        out.append(
            f"Parameter limits are not counted for {_plural(f.skipped, 'record')} with {NO_LIMITS}."
        )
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


def _own_evidence(record, probe) -> dict:
    """A probe's evidence when it is not the file its record already links."""
    evidence = probe.get("evidence") or {}
    same = evidence.get("path") == (record.get("evidence") or {}).get("path")
    return {} if same else evidence


def _probe_html(snapshot, record, probe) -> str:
    label = probe.get("expectation")
    link = _link_html(snapshot, _own_evidence(record, probe))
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
        f"<li><b>{_e(c.name.capitalize())}:</b> {_e(c.method)}"
        + (f"<br>{_e(c.misses)}" if c.misses else "")
        + "</li>"
        for c in CHECKS.values()
    )
    return f"<h3>{title}</h3><p>{_e(METHOD_RULE)}</p><ul>{items}</ul>"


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
    return f"{sum(map(measured, found))} of {len(found)} measured"


# ----------------------------------------------------------- markdown ---


def glance_markdown_cells(row: Row) -> list[str]:
    out = []
    for column in COLUMNS:
        word, _, lines = glance(row, column)
        detail = ", ".join(text for text, _ in lines)
        out.append(_text(f"{word} ({detail})" if detail else word))
    return out


def _md_probe(snapshot, record, probe) -> str:
    word = status_word(probe.get("status"))[0]
    label = probe.get("expectation")
    text = _text("; ".join([word, *([str(label)] if label else []), *measured_lines(probe)]))
    link = _md_link(snapshot, _own_evidence(record, probe))
    return f"{text}; {link}" if link else text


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
        *(_md_probe(snapshot, record, found.get(name, ABSENT)) for name in CHECKS),
        "; ".join(
            f"{_text(name)}: {_md_probe(snapshot, record, p)}" for name, p in _other(record).items()
        ),
        _text(" ".join(f"{k}: {_sentence(text)}" for k, text in _why_lines(record))),
        _md_measured(snapshot, record),
    ]


def _md_rows(snapshot, row: Row) -> list[list[str]]:
    """The Markdown twin of :func:`_detail_row`."""
    names = [_text(likelihood_name(row.likelihood)), _text(instrument_name(row.instrument))]
    blank = [""] * len(CHECKS)
    lines = []
    if not row.checked:
        lines.append(
            [*names, "Default", NOT_MEASURED, *blank, _text(row.unchecked_note() or ""), ""]
        )
    lines += [_md_record(snapshot, row, r) for r in row.properties]
    return lines + [
        [
            *names,
            _md_setup(x),
            failure_text(x),
            *blank,
            _text(x.get("detail")),
            _md_measured(snapshot, x),
        ]
        for x in row.failures
        if x.get("measurement") == "properties"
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
            body = [line for row in f.rows for line in _md_rows(view, row)]
            out += ["<details><summary>Every property record</summary>", ""]
            out += [*_md_table(head, body), "</details>", ""]
        found = changes(view.doc)[1]
        if found:
            out += ["What changed since last time:", ""]
            for c in found:
                link = _md_link(view, c.before.get("evidence"), "earlier evidence")
                out.append(f"- {_md(_text(c.text))} {link}".rstrip())
            out.append("")
        out += [f"{METHOD if f.records else METHOD_EMPTY}: {METHOD_RULE}", ""]
        out += [
            *(
                f"- **{c.name.capitalize()}**: {c.method}"
                + (f"\n\n  {c.misses}" if c.misses else "")
                for c in CHECKS.values()
            ),
            "",
        ]
    return out
