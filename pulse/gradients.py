"""Render "Every likelihood at a glance" and "Gradients" from records already captured.

One row per ``catalogue.row_key`` (a likelihood on one instrument), shared by its runtime, gradient
and property records (``pulse/evidence.py``). The at-a-glance property columns come from
``pulse/properties.py``. Every result word comes from the producer's recorded ``gradient`` classes and
every reason from ``gradient_notes.yaml``, whose notes a human can check against their sources; the
board infers no cause and recomputes no error, ratio or verdict. A note applies only while its
record still has the class it explains.

A record with ``points`` (REFERENCE.md "Gradient points") was checked at more than one point: the
first may be a special one, the second is an ordinary one close to it. Its likely causes are the
producer's own.

The speeds are the ones the Profiling Timings table shows (``setup_browser.runtime_s`` and
``twelve_core_s``). A set-up that is not the producer's ``optimal`` one is always labelled.
"""

from __future__ import annotations

import datetime as dt
import html
import math
import re
from collections import Counter
from dataclasses import dataclass, field
from itertools import groupby
from pathlib import Path

import yaml

from pulse import ORGAN_ROOT, catalogue, properties, setup_browser, summary
from pulse.evidence import (
    DEVICES,
    NOT_MEASURED,
    Row,
    _count,
    _day,
    _device,
    _e,
    _filter_html,
    _grouped,
    _joined,
    _link_html,
    _linked,
    _md,
    _md_link,
    _md_linked,
    _md_measured,
    _md_table,
    _measured_html,
    _places,
    _plain,
    _plural,
    _project_heading,
    _record_order,
    _setup_html,
    _small,
    _text,
    _th,
    _word,
    class_label,
    failure_text,
    gradient_records,
    instrument_name,
    likelihood_name,
    rows,
)

NOTES_FILE = "gradient_notes.yaml"
GLANCE_TITLE = "Every likelihood at a glance"
TITLE = "Gradients"

#: record class → (result word, tone, what the check saw). ``None`` is a record with no class.
WORDS = {
    "agree": ("Matches", "ok", "Agrees in every direction tested."),
    "mismatch": ("Wrong here", "bad", "The check settles on a different value."),
    "zero": ("Flat steps", "warn", "The likelihood does not change over tiny steps."),
    "no_plateau": ("Not settled", "warn", "No range of step sizes gives a steady answer."),
    "not_finite": ("Not finite", "warn", "The gradient is not a finite number."),
    None: ("Not checked", "warn", "This record carries no result for each direction."),
}
USE = {"agree": "Reasonable to try", "mismatch": "Not yet"}
USE_OTHER = "Not shown to work"
USE_NONE = "Unknown"
#: The most serious class first: a record is as good as its worst point.
SERIOUS = ("not_finite", "mismatch", "no_plateau", "zero", None)
#: The producer's likely cause → plain words.
CAUSES = {
    "wrong_gradient": "wrong gradient",
    "rough_function": "rough likelihood",
    "high_curvature": "curves too sharply to check",
    "precision_limited": "slope too small to measure",
    "insufficient_evidence": "cause unclear",
}
#: The class of one direction, in the details of a point.
DIRECTION = {
    "agree": "agrees",
    "mismatch": "different value",
    "zero": "no change",
    "no_plateau": "never settles",
}
ORDINALS = ("first", "second", "third", "fourth")
MATCHES_ONE = "Matches at one point"
SECOND_POINT = ("not_checked", "matches", "fails")
#: The only label a note may add, and the class it may add it to.
NOTE_LABELS = {"Not smooth": "no_plateau"}


FAIL_CAVEAT = (
    "A fail does not always mean a wrong gradient. If the likelihood itself is rough, flat or "
    "noisy, this check cannot settle it."
)
ONE_POINT = "Each gradient was checked at one point in parameter space."
TWO_POINTS = "Each gradient was checked at two points in parameter space."


@dataclass(frozen=True)
class Fix:
    """A gradient fix, the first release with it, and the record of a check against these results."""

    name: str
    url: str
    release: str
    check: str | None = None


#: Add a fix when it ships; ``check`` only links a record that compared it with the results shown.
FIXES = (
    Fix(
        "PyAutoArray#672",
        "https://github.com/PyAutoLabs/PyAutoArray/pull/672",
        "2026.11.4.1",
        "https://github.com/PyAutoLabs/autolens_profiling/blob/"
        "07a9cf2d00631a7c2bd4c95b25349f544fa357ba/wiki/research/"
        "gradient_campaign_impact_border_tie.md",
    ),
    Fix(
        "PyAutoGalaxy#862",
        "https://github.com/PyAutoLabs/PyAutoGalaxy/pull/862",
        "2026.12.16.1",
    ),
)


# --------------------------------------------------------------- notes ---


@dataclass(frozen=True)
class Selector:
    """The likelihoods, and optionally the instruments and set-ups, that a note covers."""

    dataset_types: tuple[str, ...]
    variants: tuple[str, ...]
    instruments: tuple[str, ...] = ()
    device: str | None = None
    model_variant: str | None = None

    def matches(self, record: dict) -> bool:
        likelihood = record.get("likelihood") or {}
        return (
            likelihood.get("dataset_type") in self.dataset_types
            and likelihood.get("variant") in self.variants
            and (not self.instruments or record.get("instrument") in self.instruments)
            and self.device in (None, _device(record))
            and self.model_variant in (None, record.get("model_variant"))
        )


@dataclass(frozen=True)
class Note:
    """One hand-maintained reason, and exactly which records it may explain."""

    id: str
    instance: str
    selectors: tuple[Selector, ...]
    applies_to_class: str
    note: str
    evidence: tuple[str, ...]
    recorded_on: str
    cause_known: bool
    accepted_by_human: bool
    accepted_source: str | None = None
    label: str | None = None
    cpu_gpu_gap: bool = False
    second_point: tuple[str, ...] = SECOND_POINT

    def applies(self, instance: str, record: dict) -> bool:
        return (
            instance == self.instance
            and any(s.matches(record) for s in self.selectors)
            and record_class(record) == self.applies_to_class
            and second_point(record) in self.second_point
        )


_NOTE_REQUIRED = {
    "id", "likelihood", "applies_to_class", "note", "evidence", "recorded_on", "cause_known",
    "accepted_by_human",
}  # fmt: skip
_NOTE_KEYS = _NOTE_REQUIRED | {"label", "accepted_source", "cpu_gpu_gap", "second_point"}
_SELECTOR_KEYS = {"dataset_type", "variant", "instrument", "device", "model_variant"}


def _strings(value, where) -> tuple[str, ...]:
    items = value if isinstance(value, list) else [value]
    if not items or not all(isinstance(v, str) and v.strip() for v in items):
        raise ValueError(f"{where}: must be text or a non-empty list of text")
    return tuple(items)


def _link(value, where) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"https://[^\s<>\"']+", value):
        raise ValueError(f"{where}: must be an https link")
    return value


def _keys(block, required, allowed, where) -> None:
    if not isinstance(block, dict):
        raise ValueError(f"{where}: must be a mapping")
    missing = sorted(required - set(block))
    extra = sorted(str(k) for k in set(block) - allowed)
    if missing or extra:
        raise ValueError(f"{where}: missing {missing}, unknown {extra}")


def _parse_selector(block, where: str) -> Selector:
    _keys(block, {"dataset_type", "variant"}, _SELECTOR_KEYS, where)
    dataset_types = _strings(block["dataset_type"], f"{where}.dataset_type")
    unknown = sorted(set(dataset_types) - catalogue.DATASET_TYPES)
    if unknown:
        raise ValueError(f"{where}.dataset_type: unknown {unknown}")
    if block.get("device") not in (None, *DEVICES):
        raise ValueError(f"{where}.device: must be one of {list(DEVICES)}")
    if "model_variant" in block:
        _strings([block["model_variant"]], f"{where}.model_variant")
    return Selector(
        dataset_types=dataset_types,
        variants=_strings(block["variant"], f"{where}.variant"),
        instruments=(
            _strings(block["instrument"], f"{where}.instrument") if "instrument" in block else ()
        ),
        device=block.get("device"),
        model_variant=block.get("model_variant"),
    )


def _parse_note(instance: str, item, where: str) -> Note:
    _keys(item, _NOTE_REQUIRED, _NOTE_KEYS, where)
    if not isinstance(item["id"], str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]*", item["id"]):
        raise ValueError(f"{where}.id: must be lower-case words joined by hyphens")
    where = f"note {item['id']!r}"
    chosen = item["likelihood"] if isinstance(item["likelihood"], list) else [item["likelihood"]]
    if not chosen:
        raise ValueError(f"{where}.likelihood: must not be empty")
    selectors = tuple(_parse_selector(block, f"{where}.likelihood") for block in chosen)
    if item["applies_to_class"] not in sorted(catalogue.FD_CLASSES):
        raise ValueError(f"{where}.applies_to_class: must be one of {sorted(catalogue.FD_CLASSES)}")
    label = item.get("label")
    if label is not None and (
        not isinstance(label, str) or NOTE_LABELS.get(label) != item["applies_to_class"]
    ):
        raise ValueError(f"{where}.label: only {NOTE_LABELS} (label: class) is allowed")
    if not isinstance(item["note"], str) or not item["note"].strip():
        raise ValueError(f"{where}.note: must be text")
    if not isinstance(item["evidence"], list) or not item["evidence"]:
        raise ValueError(f"{where}.evidence: must be a non-empty list of links")
    try:
        recorded = dt.date.fromisoformat(str(item["recorded_on"])).isoformat()
    except ValueError:
        raise ValueError(f"{where}.recorded_on: must be a date, YYYY-MM-DD") from None
    for key in ("cause_known", "accepted_by_human", "cpu_gpu_gap"):
        if not isinstance(item.get(key, False), bool):
            raise ValueError(f"{where}.{key}: must be true or false")
    second = _strings(item.get("second_point", list(SECOND_POINT)), f"{where}.second_point")
    if set(second) - set(SECOND_POINT):
        raise ValueError(f"{where}.second_point: must be from {list(SECOND_POINT)}")
    accepted = item["accepted_by_human"]
    if accepted != ("accepted_source" in item):
        raise ValueError(f"{where}.accepted_source: needed exactly when accepted_by_human is true")
    return Note(
        id=item["id"],
        instance=instance,
        selectors=selectors,
        applies_to_class=item["applies_to_class"],
        label=label,
        note=" ".join(item["note"].split()),
        evidence=tuple(_link(v, f"{where}.evidence") for v in item["evidence"]),
        recorded_on=recorded,
        cause_known=item["cause_known"],
        cpu_gpu_gap=item.get("cpu_gpu_gap", False),
        second_point=second,
        accepted_by_human=accepted,
        accepted_source=(
            _link(item["accepted_source"], f"{where}.accepted_source") if accepted else None
        ),
    )


def load_notes(root: Path = ORGAN_ROOT) -> list[Note]:
    """Every note in ``gradient_notes.yaml``; ``ValueError`` when the file is malformed.

    No file means no notes: every result then shows its plain word and no reason.
    """
    path = Path(root) / NOTES_FILE
    if not path.is_file():
        return []
    try:
        document = yaml.safe_load(path.read_text())
    except yaml.YAMLError as exc:
        raise ValueError(f"{NOTES_FILE}: not readable as YAML: {exc}") from exc
    try:
        _keys(document, {"schema", "notes"}, {"schema", "notes"}, "file")
        if document["schema"] != 1:
            raise ValueError("schema: must be 1")
        if not isinstance(document["notes"], dict):
            raise ValueError("notes: must map a registry instance to its list of notes")
        notes = []
        for instance, items in document["notes"].items():
            if not isinstance(items, list):
                raise ValueError(f"notes.{instance}: must be a list")
            notes += [
                _parse_note(str(instance), item, f"notes.{instance}[{i}]")
                for i, item in enumerate(items)
            ]
        repeated = sorted(k for k, n in Counter(n.id for n in notes).items() if n > 1)
        if repeated:
            raise ValueError(f"repeated note id(s) {repeated}")
    except ValueError as exc:
        raise ValueError(f"{NOTES_FILE}: {exc}") from exc
    return notes


def unmatched_notes(notes, views) -> list[str]:
    """Ids of the notes that explain no current gradient record in ``views``."""
    found = [(v.instance.instance, r) for v in views for r in gradient_records(v.doc)]
    return [n.id for n in notes if not any(n.applies(key, r) for key, r in found)]


# ---------------------------------------------------------------- rows ---


def _block(record) -> dict:
    block = record.get("gradient")
    return block if isinstance(block, dict) else {}


def _points(record) -> list[dict]:
    """The points a record gives a result for; empty for a record of one point without them."""
    return [p for p in _block(record).get("points") or [] if isinstance(p, dict)]


def _class(finite, status, classes) -> str | None:
    if finite is False:
        return "not_finite"
    if status == "pass":
        return "agree"
    return next((c for c in ("mismatch", "no_plateau", "zero") if c in (classes or [])), None)


def point_classes(record) -> tuple[str | None, ...]:
    """The class at each point, in the producer's order; one entry for a record of one point."""
    block = _block(record)
    return tuple(
        _class(p.get("finite"), p.get("status"), p.get("sweep_classes")) for p in _points(record)
    ) or (_class(block.get("finite"), block.get("fd_status"), block.get("fd_sweep_classes")),)


def record_class(record) -> str | None:
    """One class for a record, from the producer's verdict and its class per direction.

    Any wrong direction makes the record ``mismatch``; a flat direction counts only when no
    direction failed to settle. ``None`` when the producer recorded no class. With several points
    it is the most serious one, and an unchecked point leaves the record unsettled.
    """
    found = point_classes(record)
    return next((c for c in SERIOUS if c in found), "agree")


def second_point(record) -> str:
    """``not_checked``, ``matches`` or ``fails``: every point after the first."""
    later = point_classes(record)[1:]
    if any(c not in ("agree", None) for c in later):
        return "fails"
    return "not_checked" if None in later or not later else "matches"


def only_first_fails(record) -> bool:
    """The gradient fails at the first point and matches at every other one."""
    first = point_classes(record)[0]
    return first not in ("agree", None) and second_point(record) == "matches"


def _ordinal(i: int) -> str:
    return ORDINALS[i] if i < len(ORDINALS) else f"{i + 1}th"


def where(record) -> str:
    """Which points a result holds for: ``matches at the second point``."""
    found = point_classes(record)
    if len(found) == 1:
        return ""
    every = "both points" if len(found) == 2 else f"all {len(found)} points"
    if len(set(found)) == 1:
        return f"at {every}"
    if len(found) > 2:
        return f"matches at {found.count('agree')} of {len(found)} points"
    worst = record_class(record)
    if worst is None:
        first_open = found[0] is None
        return f"{'first' if first_open else 'second'} point not checked"
    at = found.index(worst)
    other, name = found[1 - at], _ordinal(1 - at)
    if other == "agree":
        return "matches at the second point" if at == 0 else "at the second point only"
    if other is None:
        return f"{name} point not checked"
    return f"{WORDS[other][0].removesuffix(' here').lower()} at the {name} point"


def _tally(point) -> Counter:
    return Counter(c for c in point.get("causes") or [] if c)


def likely(record) -> str:
    """The producer's likely causes over every point: ``likely cause: wrong gradient``."""
    found = Counter()
    for point in _points(record):
        found.update(_tally(point))
    known = [CAUSES.get(c, str(c)) for c, _ in found.most_common() if c != "insufficient_evidence"]
    if known:
        return f"likely cause{'' if len(known) == 1 else 's'}: {', '.join(known)}"
    return CAUSES["insufficient_evidence"] if found else ""


def point_text(record) -> str:
    """One sentence or two for each point: what the check saw there, and the likely causes."""
    out = []
    every = _points(record)
    for i, point in enumerate(every):
        name = f"{_ordinal(i).capitalize()} point: " if len(every) > 1 else ""
        classes = point.get("sweep_classes") or []
        kind = point_classes(record)[i]
        if not classes:
            seen = WORDS["not_finite"][2] if kind == "not_finite" else "Not checked."
            seen += f" {str(point.get('reason') or '').strip().rstrip('.')}."
        else:
            seen = f"{classes.count('agree')} of {_plural(len(classes), 'direction')} agree."
            if kind == "not_finite":
                seen = f"{WORDS[kind][2]} {seen}"
        causes = _tally(point)
        if causes:
            told = ", ".join(f"{CAUSES.get(c, c)} ({n})" for c, n in causes.most_common())
            seen += f" Likely cause, by direction: {told}."
        out.append(name + (seen if not name else seen[0].lower() + seen[1:]))
    return " ".join(out)


def directions(record) -> str | None:
    """``2 of 3 directions agree``, counted from the recorded classes."""
    classes = _block(record).get("fd_sweep_classes")
    if not classes or len(_points(record)) > 1:  # the reason then gives each point
        return None
    return f"{classes.count('agree')} of {len(classes)} directions agree"


def notes_for(record, notes, instance: str) -> list[Note]:
    return [n for n in notes if n.applies(instance, record)]


def result(record, notes=(), instance: str = "") -> tuple[str, str]:
    """``(word, tone)`` for one gradient record, with any note's label applied."""
    word, tone, _ = WORDS[record_class(record)]
    label = next((n.label for n in notes_for(record, notes, instance) if n.label), None)
    word = label or word
    if only_first_fails(record):
        return f"{word.removesuffix(' here')} at one point", "warn"
    if record_class(record) is None and "agree" in point_classes(record):
        return MATCHES_ONE, "warn"
    return word, tone


def _agree(row: Row) -> bool:
    """No two records of a row give a different class at a point that both checked."""
    found = [point_classes(r) for r in row.current]
    if len({c[0] for c in found}) > 1:
        return False
    later = [[c[i] for c in found if len(c) > i] for i in range(1, max(map(len, found)))]
    return all(len(set(classes) - {None}) <= 1 for classes in later)


def _settled(row: Row) -> list[dict] | None:
    """The records that answer for a row, or ``None`` when two disagree at a point both checked.

    A record that checked fewer points, or could not check one, says nothing against one that did.
    """
    if not _agree(row):
        return None

    def checked(record) -> int:
        return sum(c is not None for c in point_classes(record))

    fullest = max(row.current, key=lambda r: (checked(r), len(point_classes(r))))
    return [r for r in row.current if point_classes(r) == point_classes(fullest)]


def _devices(records) -> str:
    return " and ".join(sorted({str(_device(r)).upper() for r in records}))


def _unchecked(row: Row) -> list[dict]:
    """The records that tried a later point and could not check it."""
    return [r for r in row.current if None in point_classes(r)[1:]]


def row_result(row: Row, notes=(), instance: str = "") -> tuple[str, str, str]:
    """``(word, tone, detail)`` for a whole row, from its default likelihood's records only."""
    if not row.current:
        return NOT_MEASURED, "muted", row.unmeasured_note() or ""
    chosen = _settled(row)
    if chosen:
        words = {result(r, notes, instance) for r in chosen}
        word = words.pop() if len(words) == 1 else result(chosen[0])
        causes = dict.fromkeys(likely(r) for r in chosen)
        classes = point_classes(chosen[0])
        fewer = {_device(r) for r in row.current} - {_device(r) for r in chosen}
        later = "second point" if len(classes) == 2 else "later points"
        only = ""
        if fewer and any(c is not None for c in classes[1:]):
            only = f"{later} checked on {_devices(chosen)} only"
        # Set-ups that disagree on the cause are told apart in the Gradients table.
        cause = causes.popitem()[0] if len(causes) == 1 else ""
        return *word, "; ".join(t for t in (where(chosen[0]), cause, only) if t)
    by_device: dict[str | None, set] = {}
    for r in row.current:
        by_device.setdefault(_device(r), set()).add(point_classes(r))
    each = dict.fromkeys(
        f"{str(_device(r)).upper()}: {result(r, notes, instance)[0]}" for r in row.current
    )
    word = (
        "CPU and GPU differ" if all(len(c) == 1 for c in by_device.values()) else "Results differ"
    )
    return word, "warn", "; ".join(each)


def use_gradient(row: Row) -> tuple[str, str, str]:
    """``(answer, tone, reason)``: a fixed translation of the row's recorded classes.

    Human ruling, 2026-12-22: 'change it to "Not yet" when it isn't smooth'. It changes only
    "Reasonable to try", and only a failed smoothness check does so. That answer needs every point
    checked to match, and no record that tried a second point and could not check it.
    """
    if not row.current:
        return USE_NONE, "muted", ""
    chosen = _settled(row)
    if not chosen:
        return USE_OTHER, "warn", ""
    if only_first_fails(chosen[0]):
        # A search may pass through the point where it fails, so one match is not enough.
        return USE["mismatch"], "warn", "it fails at one point"
    only = record_class(chosen[0])
    reason = properties.not_smooth(row) if only == "agree" else ""
    if reason:
        only = "mismatch"
    elif only == "agree" and _unchecked(row):
        reason = f"second point not checked on {_devices(_unchecked(row))}"
        return USE_OTHER, "warn", reason
    return USE.get(only, USE_OTHER), WORDS[only][1], reason


def reasons(record, notes, instance: str) -> list[tuple[str, Note | None]]:
    """What is recorded about a result: matching notes, else only what the check itself saw."""
    told = point_text(record)
    found = [(n.note, n) for n in notes_for(record, notes, instance)]
    if told:
        return [*found, (told, None)]
    if found:
        return found
    kind = record_class(record)
    seen = WORDS[kind][2]
    return [(seen if kind == "agree" else f"{seen} No cause is recorded.", None)]


# ------------------------------------------------------------- wording ---


def seconds(value) -> str:
    """A time in the unit that reads best; the exact value goes in the tooltip."""
    if not setup_browser._real(value):
        return "—"
    if value < 1e-4:
        return f"{value * 1e6:.1f} µs"
    ms = value * 1e3
    if ms < 1:
        return f"{ms:.2f} ms"
    if ms < 99.95:
        return f"{ms:.1f} ms"
    if ms < 999.5:
        return f"{ms:.0f} ms"
    return f"{value:.1f} s" if value < 99.95 else f"{value:.0f} s"


def error_text(value) -> str:
    if not setup_browser._real(value):
        return "—"
    return f"{value:.0f}" if value >= 100 else f"{value:.2g}"


def times(value) -> str:
    return f"{value:.1f}×" if setup_browser._real(value) else "—"


def speed_value(record) -> float | None:
    """Est. 12 CPU for numba; the measured time per call for JAX, never divided by cores."""
    if (record.get("setup") or {}).get("backend") == "numba":
        return setup_browser.twelve_core_s(record)
    return setup_browser.runtime_s(record)


def speed_label(record) -> str:
    """``numba``, or ``JAX, 8 cores`` with the core count the record gives."""
    setup = record.get("setup") or {}
    if setup.get("backend") == "numba":
        return "numba"
    if setup.get("device") == "gpu":
        return ""
    cores = (record.get("resources") or {}).get("cpus_per_eval")
    if not isinstance(cores, int):
        return "JAX, cores not recorded"
    return f"JAX, {cores} core{'' if cores == 1 else 's'}"


@dataclass
class Facts:
    """Every number the two sections' prose uses, counted from one capture."""

    rows: list[Row]
    records: list[dict]
    listed: list[dict]
    measured: int
    words: Counter
    record_words: Counter
    optimal: dict[str, tuple[int, int]]
    numba_rows: int
    unlabelled: int
    agreeing: list[str]
    unmeasured: list[str]
    differing: list[str]
    unexplained: int
    releases: Counter
    first: str
    last: str


def facts(doc, notes, instance: str) -> Facts:
    found = [row for row in rows(doc) if row.timed]
    records = [r for row in found for r in row.gradients]
    results = [(row, row_result(row, notes, instance)[0]) for row in found]

    def names(match) -> list[str]:
        return list(dict.fromkeys(likelihood_name(r.likelihood) for r, w in results if match(r, w)))

    def used(row) -> list[Note]:
        return [n for r in row.current for n in notes_for(r, notes, instance)]

    not_all = names(lambda r, w: w != "Matches")
    dates = sorted(_day(r.get("measured_at")) for r in records)
    by_device = {d: [r for r in records if _device(r) == d] for d in DEVICES}
    return Facts(
        rows=found,
        records=records,
        listed=gradient_records(doc, "superseded"),
        measured=sum(bool(r.current) for r in found),
        words=Counter(w for _, w in results),
        record_words=Counter(result(r, notes, instance)[0] for r in records),
        optimal={
            d: (sum(r.get("class") == "optimal" for r in rs), len(rs))
            for d, rs in by_device.items()
        },
        numba_rows=sum(
            (r.speed("cpu") or {}).get("setup", {}).get("backend") == "numba" for r in found
        ),
        unlabelled=sum(
            record_class(r) != "agree"
            and not notes_for(r, notes, instance)
            and not likely(r).startswith("likely")
            for r in records
        ),
        agreeing=[n for n in names(lambda r, w: w == "Matches") if n not in not_all],
        unmeasured=names(lambda r, w: w == NOT_MEASURED),
        differing=_places(
            [
                row
                for row, word in results
                if word == "CPU and GPU differ" or any(n.cpu_gpu_gap for n in used(row))
            ],
            found,
        ),
        unexplained=sum(any(not n.cause_known for n in used(row)) for row in found),
        releases=Counter(str(r.get("release_pin") or "not recorded") for r in records),
        first=dates[0] if dates else "",
        last=dates[-1] if dates else "",
    )


def summary_lines(f: Facts) -> list[str]:
    """The section's opening sentences."""
    passed = f.record_words.get("Matches", 0)
    lines = [f"{passed} of {len(f.records)} gradient records pass the check. {FAIL_CAVEAT}"]
    total = sum(n for n, _ in f.optimal.values())
    text = (
        f"{total} of {len(f.records)} records use the optimal set-up: {f.optimal['gpu'][0]} of "
        f"{f.optimal['gpu'][1]} on GPU and {f.optimal['cpu'][0]} of {f.optimal['cpu'][1]} on CPU. "
        "The rest are labelled."
    )
    if f.numba_rows:
        text += (
            f" For {f.numba_rows} of {len(f.rows)} rows the best CPU set-up is numba, which has no "
            "gradients, so any CPU gradient there comes from a JAX set-up instead."
        )
    return [*lines, text]


def _version(release) -> tuple[int, ...] | None:
    """``2026.11.4.1`` as numbers, so .4 comes before .12; ``None`` for anything else."""
    text = str(release)
    return tuple(map(int, text.split("."))) if re.fullmatch(r"\d+(\.\d+)*", text) else None


def fix_parts(releases: Counter) -> list:
    """What each later fix means for these records; a fix that none of them predates is left out."""
    total = sum(releases.values())
    out = []
    for fix in FIXES:
        count = sum(
            n for r, n in releases.items() if (v := _version(r)) and v < _version(fix.release)
        )
        if not count:
            continue
        some = f"all {total}" if count == total else f"{count} of the {total}"
        out += [" ", (fix.name, fix.url), f" came after {some} and "]
        out += (
            [("was checked", fix.check), ": it changes none of their results."]
            if fix.check
            else ["has not been checked against them."]
        )
    return [" Gradient fixes have landed since these records were measured.", *out] if out else []


def _checked(records) -> list[int]:
    """How many points each record checked; a record without ``points`` checked one."""
    return [sum(p.get("status") != "not_assessed" for p in _points(r)) or 1 for r in records]


def points_line(records, listed=()) -> str:
    """How many points the gradients were checked at, true for any mix of records.

    ``listed`` holds the replaced and laptop records under the table, which are not counted.
    """
    if any(n > 1 for n in _checked(listed)):
        text = points_line(records)
        for verb in (" was checked", " were checked"):
            text = text.replace(verb, f" in the table{verb}")
        return f"{text} Some results listed below the table were checked at more than one."
    found = _checked(records)
    more = sum(n > 1 for n in found)
    if not more:
        return ONE_POINT
    if set(found) == {2}:
        return TWO_POINTS
    many = "two points" if max(found) == 2 else "two or more points"
    if more == len(found):
        return ONE_POINT.replace("one point", many)
    return f"{more} of {len(found)} gradients were checked at {many}, the rest at one."


def use_caveat(records) -> str:
    """What "Use a gradient search?" rests on."""
    more = any(n > 1 for n in _checked(records))
    points = "a few points at most" if more else "one point"
    return (
        f"“Use a gradient search?” follows mechanically from this one check at {points}. "
        "“Reasonable to try” does not prove that a likelihood suits gradient searches. "
        "It becomes “Not yet” when the likelihood failed its smoothness check"
        + (", or when the gradient fails at one of the points." if more else ".")
    )


def cards(f: Facts) -> list[tuple[str, list]]:
    """What agrees, what is unknown and how old it is: a title, then text and ``(text, link)``."""
    unknown = []
    if f.unmeasured:
        unknown.append(f"No gradient for the default likelihood: {'; '.join(f.unmeasured)}.")
    if f.differing:
        unknown.append(f"CPU and GPU disagree: {'; '.join(f.differing)}.")
    if f.unexplained:
        unknown.append(
            f"The cause is not confirmed for {f.unexplained} of {len(f.rows)} rows; the Why "
            "column says which."
        )
    if f.unlabelled:
        unknown.append(
            f"{_plural(f.unlabelled, 'record')} did not pass and "
            f"{'has' if f.unlabelled == 1 else 'have'} no recorded cause."
        )
    unknown.append(points_line(f.records, f.listed))
    releases = ", ".join(f"{n} on release {r}" for r, n in sorted(f.releases.items()))
    later = fix_parts(f.releases) or [" A later release can change a result."]
    return [
        ("Where they agree", [f"{'; '.join(f.agreeing)}." if f.agreeing else "None yet."]),
        ("What is still unknown", [" ".join(unknown)]),
        ("How old is this?", [f"Measured from {f.first} to {f.last}: {releases}.", *later]),
    ]


GLANCE_NOTES = (
    "Speed is the time for one likelihood evaluation, from the optimal set-up where one is "
    "measured. For a numba "
    "set-up, CPU speed is the Est. 12 CPU value from Profiling Timings. A JAX set-up already uses "
    "several cores, so its measured time is shown and not divided.",
    "JAX speeds, on CPU as well as GPU, are per likelihood in a batch. Gradient cost comes from "
    "single calls, so do not multiply the two columns.",
    "Gradient cost is how many times longer the likelihood and its gradient take together than "
    "the same set-up without the gradient.",
)


def glance_notes(captures) -> list[str]:
    """The notes under the table; the property columns say when nothing fills them yet."""
    found = [row for capture in captures for row in capture]
    filled = any(map(properties.measured, found))
    caveat = use_caveat([r for row in found for r in row.gradients])
    last = f"Results from a set-up that is not the optimal one say so. {caveat}"
    return [*GLANCE_NOTES, last, properties.GLANCE_NOTE if filled else properties.GLANCE_EMPTY]


WORD_KEY = (
    ("Matches", "ok", "the gradient agrees with the check in every direction."),
    ("Wrong here", "bad", "the check settles on a different value, at this point."),
    ("Flat steps", "warn", "the likelihood does not move over tiny steps."),
    (
        "Not smooth",
        "warn",
        "the check never settles, and a linked record shows the likelihood is rough.",
    ),
    ("Not settled", "warn", "the check never settles."),
)


def word_key(records) -> list[tuple[str, str, str]]:
    """The meaning of each result word; the ones about one point only when a record says them."""
    out = list(WORD_KEY)
    if any(map(only_first_fails, records)):
        out.append(
            (
                "… at one point",
                "warn",
                "after a word for a failure, such as “Wrong at one point”: the gradient fails at the "
                "first point and matches at an ordinary point close by.",
            )
        )
    if any(result(r)[0] == MATCHES_ONE for r in records):
        out.append((MATCHES_ONE, "warn", "it matches at one point; the other was not checked."))
    return out


ERROR_NOTE = (
    "“Error” is the largest one from an older check that used two large steps. It does not decide "
    "the result, so a gradient that matches can still show a large error."
)


TWO_POINT_LINE = (
    "Where two points were checked, the second is an ordinary one close to the first, away from "
    "any special value such as a perfect circle. A “likely cause” is the project's own reading of "
    "its check, not a proof."
)


def method_lines(records) -> list[str]:
    tolerances = {t for r in records if (t := _block(r).get("fd_tolerance"))}
    more = [TWO_POINT_LINE] if any(len(_points(r)) > 1 for r in records) else []
    limit = ", ".join(f"1 part in {1 / t:,.0f}" for t in sorted(tolerances)) or "the set limit"
    return [
        "The JAX gradient is compared with finite differences: move the model a small step each "
        "way and see how much the likelihood changes. This is done along random directions, over a "
        "range of step sizes, in double precision.",
        *more,
        f"It passes when every direction agrees to within {limit} for several step sizes in a row.",
        "“Likelihood” and “likelihood + gradient” are single calls after the first. The first "
        "call includes compiling. These differ from the speeds in the table above, which come from "
        "batches or numba.",
        "A match is not advice to use a gradient search when the likelihood failed its smoothness "
        "check: the table above then says “Not yet”.",
        "Error at every step size is not in the captured summary. Each record's evidence link "
        "has it.",
    ]


# ---------------------------------------------------------------- html ---


def _speed_html(row: Row, device: str, instance: str) -> str:
    record = row.speed(device)
    if record is None:
        failed = row.failed("runtime", device)
        if failed:
            return "".join(_small(failure_text(f), "warn") for f in failed)
        return '<span class="muted">—</span>'
    value = speed_value(record)
    href = setup_browser.detail_href("setup", instance, record.get("id"))
    return (
        f'<a data-detail-link href="{_e(href)}" title="{_e(value)} s">{_e(seconds(value))}</a>'
        + _small(speed_label(record))
        + _small(class_label(record), "warn")
    )


def _cost_html(row: Row, device: str) -> str:
    found = [r for r in row.current if _device(r) == device]
    failed = row.failed("gradient", device)
    if not found and not failed:
        return '<span class="muted">—</span>'
    return "".join(
        f"<span>{_e(times(_block(r).get('grad_over_forward')))}</span>"
        + _small(class_label(r), "warn")
        for r in found
    ) + "".join(_small(failure_text(f), "warn") for f in failed)


def glance_html(views, notes) -> str:
    """The body of "Every likelihood at a glance" for every capture that has rows."""
    views = [(v, rows(v.doc)) for v in views if rows(v.doc)]
    out = [
        "<p>One row per likelihood and instrument: how fast it is, whether it is well behaved, and "
        "what its gradient does.</p>"
    ]
    head = (
        _th("Instrument")
        + _th("Speed, CPU<br>(est. 12 CPU)", "num")
        + _th("Speed,<br>GPU", "num")
        + properties.glance_head()
        + _th("Gradient<br>cost, CPU", "num")
        + _th("Gradient<br>cost, GPU", "num")
        + _th("Gradient<br>correct?")
        + _th("Use a gradient<br>search?")
    )
    for view, found in views:
        key = view.instance.instance

        def body(row: Row, key=key) -> str:
            word, tone, detail = row_result(row, notes, key)
            use, use_tone, reason = use_gradient(row)
            told = ' class="points"' if any(map(_points, row.current)) else ""
            return (
                f'<tr data-row="{_e(row.key)}"><th scope="row">'
                f"{_e(instrument_name(row.instrument))}</th>"
                + "".join(f'<td class="num">{_speed_html(row, d, key)}</td>' for d in DEVICES)
                + properties.glance_cells(row)
                + "".join(f'<td class="num">{_cost_html(row, d)}</td>' for d in DEVICES)
                + f"<td{told}>{_word(word, tone)}{_small(detail)}</td>"
                f"<td>{_word(use, use_tone)}{_small(reason)}</td></tr>"
            )

        out += [
            _project_heading(view, len(views) > 1),
            _filter_html(found),
            _grouped(found, head, 7 + len(properties.COLUMNS), body, "glance-table"),
        ]
    out.append('<div class="muted evidence-notes">')
    out += [f"<p>{_e(text)}</p>" for text in glance_notes(found for _, found in views)]
    return "".join(out) + "</div>"


def _reason_html(record, notes, instance: str) -> str:
    return " ".join(
        _e(text) + (f' <a href="#gradient-note-{_e(n.id)}">source</a>' if n else "")
        for text, n in reasons(record, notes, instance)
    ) + _points_html(record)


def _points_html(record) -> str:
    """Where each point is, and what its check found in each direction."""
    items = []
    for i, point in enumerate(_points(record)):
        lines = []
        classes, causes = point.get("sweep_classes") or [], point.get("causes") or []
        for kind, cause in zip(classes, causes, strict=False):
            told = f" ({CAUSES.get(cause, cause)})" if cause else ""
            lines.append(DIRECTION.get(kind, str(kind)) + told)
        text = f"Directions: {'; '.join(lines)}. " if lines else ""
        smooth = point.get("continuity") or {}
        if smooth:
            word = properties.status_word(smooth.get("status"))[0].lower()
            why = str(smooth.get("reason") or "").strip().rstrip(".")
            text += f"Slopes on either side: {word}{f' ({why})' if why else ''}."
        items.append(
            f"<li><b>{_e(_ordinal(i).capitalize())} point</b>: "
            f"{_e(str(point.get('description')).rstrip('.'))}. {_e(text)}</li>"
        )
    if not items:
        return ""
    return (
        '<details class="points"><summary>Each point in detail</summary>'
        f"<ul>{''.join(items)}</ul></details>"
    )


def _record_cells(snapshot, r, notes) -> tuple[str, str, str]:
    """``(cells, reason, last cell)``; the caller merges a reason that repeats."""
    key = snapshot.instance.instance
    values = r.get("values") or {}
    block = _block(r)
    forward, gradient = (
        values.get("forward.single_call_s"),
        values.get("value_and_grad.single_call_s"),
    )
    first = values.get("value_and_grad.first_call_s")
    error = block.get("fd_max_rel_error")
    return (
        f"<td>{_setup_html(r)}</td>"
        f'<td class="num" title="{_e(forward)} s">{_e(seconds(forward))}</td>'
        f'<td class="num" title="{_e(gradient)} s">{_e(seconds(gradient))}'
        + (_small(f"first {seconds(first)}") if first is not None else "")
        + f'</td><td class="num">{_e(times(block.get("grad_over_forward")))}</td>'
        f'<td class="num">{_e(error_text(error))}</td>'
        f"<td>{_word(*result(r, notes, key))}{_small(directions(r) or where(r))}</td>",
        _reason_html(r, notes, key),
        f"<td>{_measured_html(snapshot, r)}</td>",
    )


def _failure_cells(snapshot, f) -> tuple[str, str, str]:
    return (
        f"<td>{_setup_html(f)}</td>" + '<td class="num">—</td>' * 4 + f"<td>"
        f"{_word(failure_text(f), 'warn')}</td>",
        _e(f.get("detail")),
        f"<td>{_measured_html(snapshot, f)}</td>",
    )


def _detail_row(snapshot, row: Row, notes) -> str:
    lines = [_record_cells(snapshot, r, notes) for r in row.gradients]
    lines += [
        _failure_cells(snapshot, f) for f in row.failures if f.get("measurement") == "gradient"
    ]
    if not row.current:
        note = row.unmeasured_note()
        why = f"No gradient for the default likelihood{f': {note}' if note else ''}."
        lines.insert(
            0,
            (
                "<td>Default</td>"
                + '<td class="num">—</td>' * 4
                + f"<td>{_word(NOT_MEASURED, 'muted')}</td>",
                _e(why),
                "<td>—</td>",
            ),
        )
    head = f'<th scope="rowgroup" rowspan="{len(lines)}">{_e(instrument_name(row.instrument))}</th>'
    out, i = [], 0
    for reason, same in groupby(lines, key=lambda line: line[1]):
        same = list(same)
        why = f'<td rowspan="{len(same)}">{reason}</td>'
        for j, (cells, _, last) in enumerate(same):
            out.append(f"<tr>{'' if i else head}{cells}{'' if j else why}{last}</tr>")
            i += 1
    return "".join(out)


def _cost_chart(items: list[Row]) -> str:
    """Every recorded cost as a mark, one line per likelihood; the numbers are in the table."""
    groups: dict[tuple[str, str], list[dict]] = {}
    for row in items:
        for r in row.gradients:
            if setup_browser._real(_block(r).get("grad_over_forward")):
                groups.setdefault(row.likelihood, []).append(r)
    if not groups:
        return ""
    top = max(_block(r)["grad_over_forward"] for rs in groups.values() for r in rs)
    step = next((s for s in (1, 2, 5, 10, 20, 50, 100, 1000) if top / s <= 7), None)
    step = step or 10 ** math.ceil(math.log10(top / 7))
    end = step * (int(top // step) + 1)
    height = 34 + 22 * len(groups)

    def x(value) -> float:
        return 250 + value / end * 370

    out = [
        f'<svg class="cost-chart" viewBox="0 0 640 {height}" role="img" aria-label="Gradient cost '
        'by likelihood on CPU and GPU. The table below has every value.">'
    ]
    for tick in range(0, end + 1, step):
        out.append(
            f'<line x1="{x(tick):.1f}" x2="{x(tick):.1f}" y1="4" y2="{height - 24}"/>'
            f'<text x="{x(tick):.1f}" y="{height - 8}" text-anchor="middle">{tick}×</text>'
        )
    for i, (key, records) in enumerate(groups.items()):
        y = 16 + 22 * i
        variants = {str(r.get("model_variant")) for r in records}
        name = likelihood_name(key)
        if "default" not in variants:
            name += f" ({', '.join(sorted(variants))})"
        out.append(f'<text class="name" x="242" y="{y + 4}" text-anchor="end">{_e(name)}</text>')
        for r in records:
            value, device = _block(r)["grad_over_forward"], _device(r)
            tip = f"{instrument_name(r.get('instrument'))}, {str(device).upper()}: {times(value)}"
            shape = (
                f'<circle class="cpu" cx="{x(value):.1f}" cy="{y}" r="4.5">'
                if device == "cpu"
                else f'<rect class="gpu" x="{x(value) - 4:.1f}" y="{y - 4}" width="8" height="8">'
            )
            out.append(f"{shape}<title>{_e(tip)}</title></{shape[1:].split(' ')[0]}>")
    key_marks = (
        '<p class="chart-key"><span><i class="cpu"></i>CPU</span>'
        '<span><i class="gpu"></i>GPU</span><span class="muted">One mark per record.</span></p>'
    )
    return (
        '<div class="evidence-scroll" tabindex="0" role="region" aria-label="Gradient cost chart">'
        + "".join(out)
        + f"</svg></div>{key_marks}"
    )


def cost_line(records) -> str:
    """The recorded range of costs on each device."""
    parts = []
    for device in DEVICES:
        found = [_block(r).get("grad_over_forward") for r in records if _device(r) == device]
        found = [v for v in found if setup_browser._real(v)]
        if found:
            parts.append(f"{times(min(found))} to {times(max(found))} on {device.upper()}")
    return f"Likelihood and gradient together, against the likelihood alone: {', '.join(parts)}."


def _note_scope(note: Note, records, instance: str) -> str:
    """The likelihoods and instruments a note is in use for now."""
    used = [r for r in records if note.applies(instance, r)]
    found: dict[str, dict] = {}
    for r in used:
        name = likelihood_name(setup_browser.likelihood_key(r))
        found.setdefault(name, {})[instrument_name(r.get("instrument"))] = None
    parts = ["; ".join(f"{name} ({', '.join(where)})" for name, where in found.items())]
    parts += [f"{d.upper()} only" for d in DEVICES if all(s.device == d for s in note.selectors)]
    variants = {s.model_variant for s in note.selectors} - {None}
    parts += [f"{v} variant" for v in sorted(variants)]
    return " · ".join(parts)


def _used_notes(notes, records, instance: str) -> list[Note]:
    return [n for n in notes if any(n.applies(instance, r) for r in records)]


def _notes_html(notes, records, instance: str) -> str:
    notes = _used_notes(notes, records, instance)
    if not notes:
        return ""
    items = []
    for n in notes:
        links = ", ".join(
            f'<a href="{_e(url)}">source {i}</a>' for i, url in enumerate(n.evidence, 1)
        )
        ruling = (
            f' Accepted as expected behaviour (<a href="{_e(n.accepted_source)}">ruling</a>).'
            if n.accepted_by_human
            else ""
        )
        items.append(
            f'<li id="gradient-note-{_e(n.id)}">{_e(n.note)}{ruling}'
            f'<span class="sub muted">Applies to: {_e(_note_scope(n, records, instance))}. '
            f"Recorded {_e(n.recorded_on)}: {links}.</span></li>"
        )
    return (
        "<h3>Recorded reasons</h3><p>These are written by hand from the linked records. One is "
        "dropped as soon as the result it explains changes.</p>"
        f'<ul class="gradient-notes">{"".join(items)}</ul>'
    )


LAPTOP = "Laptop checks"
LAPTOP_NOTE = "Run on a laptop. They stand beside the records above and never replace them."


def _history(doc) -> list[tuple[str, str, list[dict]]]:
    """``(title, note, records)`` for replaced records and for laptop runs, each when present."""
    old = sorted(
        gradient_records(doc, "superseded"), key=lambda r: (catalogue.row_key(r), _record_order(r))
    )
    local = [r for r in old if r.get("host_class") in summary.LOCAL_HOST_CLASSES]
    earlier = [r for r in old if r not in local]
    return [
        entry
        for entry in (
            ("Earlier results", "Replaced by a newer record above.", earlier),
            (LAPTOP, LAPTOP_NOTE, local),
        )
        if entry[2]
    ]


def _history_html(snapshot, notes) -> str:
    """Superseded gradient records, only when the capture has some."""
    out = []
    for title, note, old in _history(snapshot.doc):
        items = "".join(
            f"<li>{_e(_history_line(r, notes, snapshot.instance.instance))} "
            f"{_link_html(snapshot, r.get('evidence'))}{_points_html(r)}</li>"
            for r in old
        )
        out.append(f'<h3>{title}</h3><p>{note}</p><ul class="gradient-history">{items}</ul>')
    return "".join(out)


def _history_line(record, notes, instance: str) -> str:
    seen = point_text(record)
    return (
        f"{likelihood_name(setup_browser.likelihood_key(record))}, "
        f"{instrument_name(record.get('instrument'))}, {str(_device(record)).upper()}: "
        f"{result(record, notes, instance)[0]}, "
        f"{times(_block(record).get('grad_over_forward'))}, {_day(record.get('measured_at'))}"
        + (f". {seen}" if seen else "")
    )


def section_html(views, notes) -> str:
    """The body of the "Gradients" section."""
    views = [v for v in views if rows(v.doc)]
    out = []
    for view in views:
        out.append(_project_heading(view, len(views) > 1))
        f = facts(view.doc, notes, view.instance.instance)
        shown = [*f.records, *f.listed]
        failed = any(x.get("measurement") == "gradient" for row in f.rows for x in row.failures)
        if not f.records:
            out.append("<p>No gradient has been measured yet.</p>")
            if not failed:
                continue
        if f.records:
            out += [f"<p>{_e(line)}</p>" for line in summary_lines(f)]
            out.append(
                f"<p>By row: {_e(_count(f.words))}. {f.measured} of {len(f.rows)} rows have a "
                "gradient for the default likelihood.</p>"
            )
            out.append('<div class="gradient-cards">')
            out += [f"<div><h3>{_e(t)}</h3><p>{_linked(b)}</p></div>" for t, b in cards(f)]
            out.append("</div><h3>What the results mean</h3><ul>")
            out += [f"<li>{_word(w, tone)}: {_e(text)}</li>" for w, tone, text in word_key(shown)]
            out.append("</ul><h3>How much longer does the gradient take?</h3>")
            out += [f"<p>{_e(cost_line(f.records))}</p>", _cost_chart(f.rows)]
        head = (
            _th("Instrument")
            + _th("Set-up")
            + _th("Likelihood", "num")
            + _th("Likelihood<br>+ gradient", "num")
            + _th("Cost", "num")
            + _th("Error<br>(older check)", "num")
            + _th("Result")
            + _th("Why")
            + _th("Measured")
        )
        out += [
            f"<h3>Every record</h3><p>{_e(ERROR_NOTE)}</p>",
            _filter_html(f.rows),
            _grouped(
                f.rows, head, 9, lambda row, v=view: _detail_row(v, row, notes), "gradient-table"
            ),
            _notes_html(notes, f.records, view.instance.instance),
            _history_html(view, notes),
            "<h3>How this is measured</h3><ul>",
            *(f"<li>{_e(line)}</li>" for line in method_lines(shown)),
            "</ul>",
        ]
    return "".join(out)


def badge(views) -> str | None:
    """``39 of 40 measured``, summed over the captures that have rows."""
    found = [row for v in views for row in rows(v.doc) if row.timed]
    if not any(r.gradients for r in found):
        return None
    return f"{sum(bool(r.current) for r in found)} of {len(found)} measured"


# ------------------------------------------------------------ markdown ---


def _md_speed(row: Row, device: str) -> str:
    record = row.speed(device)
    if record is None:
        return "; ".join(failure_text(f) for f in row.failed("runtime", device))
    return _joined(seconds(speed_value(record)), speed_label(record), class_label(record))


def _md_cost(row: Row, device: str) -> str:
    return "; ".join(
        [
            _joined(times(_block(r).get("grad_over_forward")), class_label(r))
            for r in row.current
            if _device(r) == device
        ]
        + [failure_text(f) for f in row.failed("gradient", device)]
    )


def glance_markdown(views, notes) -> list[str]:
    """The Markdown twin of :func:`glance_html`."""
    views = [(v, rows(v.doc)) for v in views if rows(v.doc)]
    out = []
    for view, found in views:
        key = view.instance.instance
        if len(views) > 1:
            out += [f"### {_md(view.instance.repo)}", ""]
        body = []
        for row in found:
            word, _, detail = row_result(row, notes, key)
            use, _, reason = use_gradient(row)
            body.append(
                [
                    _text(likelihood_name(row.likelihood)),
                    _text(instrument_name(row.instrument)),
                    *(_md_speed(row, d) for d in DEVICES),
                    *properties.glance_markdown_cells(row),
                    *(_md_cost(row, d) for d in DEVICES),
                    f"{word} ({detail})" if detail else word,
                    f"{use} ({reason})" if reason else use,
                ]
            )
        head = (
            "Likelihood", "Instrument", "Speed, CPU (est. 12 CPU)", "Speed, GPU",
            *(c.title for c in properties.COLUMNS),
            "Gradient cost, CPU", "Gradient cost, GPU", "Gradient correct?",
            "Use a gradient search?",
        )  # fmt: skip
        out += _md_table(head, body, (2, 3, 7, 8))
    for text in glance_notes(found for _, found in views):
        out += [text, ""]
    return out


def _md_record(snapshot, row: Row, r, notes) -> list[str]:
    key = snapshot.instance.instance
    values = r.get("values") or {}
    error = _block(r).get("fd_max_rel_error")
    variant = r.get("model_variant")
    return [
        likelihood_name(row.likelihood),
        instrument_name(row.instrument),
        _joined(
            setup_browser.setup_label(r.get("setup_id")),
            class_label(r),
            "" if variant == "default" else f"{variant} variant",
            "" if r.get("regime") == "standard" else f"source size {r.get('regime')}",
        ),
        seconds(values.get("forward.single_call_s")),
        seconds(values.get("value_and_grad.single_call_s")),
        times(_block(r).get("grad_over_forward")),
        error_text(error),
        _joined(result(r, notes, key)[0], directions(r) or where(r)),
        _plain(" ".join(text for text, _ in reasons(r, notes, key))),
        _md_measured(snapshot, r),
    ]


def section_markdown(views, notes) -> list[str]:
    """The Markdown twin of :func:`section_html`."""
    views = [v for v in views if rows(v.doc)]
    out = []
    for view in views:
        key = view.instance.instance
        f = facts(view.doc, notes, key)
        shown = [*f.records, *f.listed]
        failures = [
            (row, x) for row in f.rows for x in row.failures if x.get("measurement") == "gradient"
        ]
        if len(views) > 1:
            out += [f"### {_md(view.instance.repo)}", ""]
        if not f.records:
            out += ["No gradient has been measured yet.", ""]
            if not failures:
                continue
        if f.records:
            for line in summary_lines(f):
                out += [line, ""]
            out += [
                f"By row: {_count(f.words)}. {f.measured} of {len(f.rows)} rows have a gradient "
                "for the default likelihood.",
                "",
                *(f"- **{t}** {_md_linked(b)}" for t, b in cards(f)),
                "",
                *(f"- **{w}**: {text}" for w, _, text in word_key(shown)),
                "",
                cost_line(f.records),
                "",
            ]
        body = [_md_record(view, row, r, notes) for row in f.rows for r in row.gradients]
        body += [
            [
                likelihood_name(row.likelihood),
                instrument_name(row.instrument),
                setup_browser.setup_label(x.get("setup_id")),
                *[""] * 4,
                failure_text(x),
                x.get("detail"),
                _md_measured(view, x),
            ]
            for row, x in failures
        ]
        head = (
            "Likelihood", "Instrument", "Set-up", "Likelihood time", "Likelihood + gradient",
            "Cost", "Error (older check)", "Result", "Why", "Measured",
        )  # fmt: skip
        out += [ERROR_NOTE, "", "<details><summary>Every gradient record</summary>", ""]
        out += [*_md_table(head, body, (3, 4, 5, 6)), "</details>", ""]
        used = _used_notes(notes, f.records, key)
        if used:
            out += ["Recorded reasons:", ""]
            for n in used:
                ruling = (
                    f" Accepted as expected behaviour ([ruling]({n.accepted_source}))."
                    if n.accepted_by_human
                    else ""
                )
                links = ", ".join(f"[source {i}]({u})" for i, u in enumerate(n.evidence, 1))
                out.append(
                    f"- {_md(_plain(n.note))}{ruling} Applies to: {_md(_note_scope(n, f.records, key))}. "
                    f"Recorded {n.recorded_on}: {links}."
                )
            out.append("")
        for title, note, old in _history(view.doc):
            out += [f"{title}. {note}", ""]
            for r in old:
                link = _md_link(view, r.get("evidence"))
                out.append(f"- {_md(_plain(_history_line(r, notes, key)))} {link}".rstrip())
            out.append("")
        out += [*(f"- {line}" for line in method_lines(shown)), ""]
    return out
