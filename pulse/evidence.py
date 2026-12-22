"""The rows, names and table pieces shared by the evidence sections.

"Every likelihood at a glance", Gradients (``gradients.py``) and Likelihood Properties
(``properties.py``) all show one :class:`Row` per ``catalogue.row_key``, so their tables line up.
"""

from __future__ import annotations

import html
import re
from collections import Counter
from dataclasses import dataclass, field
from urllib.parse import quote

from pulse import catalogue, setup_browser

DEVICES = ("cpu", "gpu")
_CLASS_RANK = {"optimal": 0, "secondary": 1, "experimental": 2}
NOT_MEASURED = "Not measured"
FAILURE_WORDS = {
    "out_of_memory": "out of memory",
    "timeout": "ran out of time",
    "error": "stopped with an error",
    "not_finite": "no finite value",
    "other": "no usable result",
}
# Plain names for the producer's keys; an unknown key falls back to the board's own title.
FAMILIES = {
    "imaging": "Imaging",
    "interferometer": "Interferometer",
    "datacube": "Datacube",
    "multi_dataset": "Several datasets",
    "multi_galaxy": "Several galaxies",
    "multi_galaxy_hard": "Many galaxies (hard)",
    "group": "Group",
    "point_source_source": "Point source",
    "point_source_image": "Point source",
    "cluster": "Cluster",
    "weak": "Weak lensing",
}
VARIANTS = {
    "mge": "Gaussian light (MGE)",
    "rectangular": "rectangular pixels",
    "delaunay": "Delaunay pixels",
    "delaunay_nn": "Delaunay pixels, natural neighbour",
    "source_plane": "source plane",
    "image_plane": "image plane",
    "isothermal": "isothermal",
}
INSTRUMENTS = {
    "ao": "Adaptive optics",
    "euclid": "Euclid",
    "hst": "Hubble",
    "jwst": "JWST",
    "sma": "SMA",
    "alma": "ALMA",
    "alma_high": "ALMA high resolution",
    "jvla": "JVLA",
    "simple": "Simulated",
}


def _entries(doc, measurement, status) -> list[dict]:
    return [
        r
        for r in (doc or {}).get("records") or []
        if isinstance(r, dict) and r.get("measurement") == measurement and r.get("status") == status
    ]


def gradient_records(doc, status: str = "current") -> list[dict]:
    """The v3 gradient records with ``status`` (v1 and v2 documents have none)."""
    return _entries(doc, "gradient", status) if setup_browser.lifecycle(doc) else []


def _device(entry) -> str | None:
    """``cpu`` or ``gpu``, from the setup block or (a failure has none) the setup id."""
    setup = entry.get("setup")
    if isinstance(setup, dict) and setup.get("device"):
        return setup["device"]
    return next((t for t in str(entry.get("setup_id")).split("_") if t in DEVICES), None)


def failure_text(failure) -> str:
    return f"Failed: {FAILURE_WORDS.get(failure.get('reason'), 'no usable result')}"


def _headline(entry) -> bool:
    """The likelihood as it is used by default, at the standard source size."""
    return entry.get("model_variant") == "default" and entry.get("regime") == "standard"


@dataclass
class Row:
    """One likelihood on one instrument, with every speed, gradient and property record it has."""

    key: str
    likelihood: tuple[str, str]
    instrument: str
    runtime: list[dict] = field(default_factory=list)
    gradients: list[dict] = field(default_factory=list)
    failures: list[dict] = field(default_factory=list)
    properties: list[dict] = field(default_factory=list)

    @property
    def current(self) -> list[dict]:
        """The gradient records of the default likelihood (the ones the row's answer uses)."""
        return [r for r in self.gradients if _headline(r)]

    @property
    def checked(self) -> list[dict]:
        """The property records of the default likelihood."""
        return [r for r in self.properties if _headline(r)]

    @property
    def timed(self) -> bool:
        """Whether it has a speed or a gradient, or a failed run of one: a Gradients row."""
        other = any(f.get("measurement") != "properties" for f in self.failures)
        return bool(self.runtime or self.gradients or other)

    def failed(self, measurement: str, device: str) -> list[dict]:
        return [
            f
            for f in self.failures
            if f.get("measurement") == measurement and _headline(f) and _device(f) == device
        ]

    def speed(self, device: str) -> dict | None:
        """The current runtime record of the best class on ``device``.

        A tie between set-ups of one class goes to the one whose gradient was measured, then to
        the set-up id: the board never picks by speed.
        """
        found = [r for r in self.runtime if _headline(r) and _device(r) == device]
        measured = {(r.get("setup_id"), r.get("host_class")) for r in self.current}
        return min(
            found,
            key=lambda r: (
                _CLASS_RANK.get(r.get("class"), 3),
                (r.get("setup_id"), r.get("host_class")) not in measured,
                str(r.get("setup_id")),
                str(r.get("host_class")),
            ),
            default=None,
        )

    def unmeasured_note(self) -> str | None:
        """Why a row with gradient records has none for the default likelihood."""
        return self._other_only(self.gradients)

    def unchecked_note(self) -> str | None:
        """The same for its property records."""
        return self._other_only(self.properties)

    def _other_only(self, records) -> str | None:
        if not records or any(map(_headline, records)):
            return None
        variants = {str(r.get("model_variant")) for r in records}
        replaced = {old for r in self.runtime for old in _replaced_solvers(r)}
        if variants <= replaced:
            return "older solver only"
        if variants == {"default"}:
            return "another source size only"
        return f"{', '.join(sorted(variants))} variant only"


def _replaced_solvers(record) -> list[str]:
    """Solvers the producer says this ``default`` record's solver replaced."""
    if record.get("model_variant") != "default":
        return []
    found = (setup_browser._SOLVER_CHANGE.match(str(n)) for n in record.get("limitations") or [])
    return [m[1] for m in found if m]


def _place(options, value) -> int:
    keys = list(options)
    return keys.index(value) if value in keys else len(keys)


def rows(doc) -> list[Row]:
    """One :class:`Row` per likelihood and instrument with a current record or a failed run."""
    if not setup_browser.lifecycle(doc):
        return []
    found: dict[str, Row] = {}

    def row(entry) -> Row:
        key = catalogue.row_key(entry)
        if key not in found:
            found[key] = Row(key, setup_browser.likelihood_key(entry), str(entry.get("instrument")))
        return found[key]

    for record in _entries(doc, "runtime", "current"):
        row(record).runtime.append(record)
    for record in gradient_records(doc):
        row(record).gradients.append(record)
    for record in _entries(doc, "properties", "current"):
        row(record).properties.append(record)
    for failure in doc.get("failures") or []:
        if failure.get("measurement") in ("runtime", "gradient", "properties"):
            row(failure).failures.append(failure)
    for item in found.values():
        item.gradients.sort(key=_record_order)
        item.properties.sort(key=_record_order)
    return sorted(
        found.values(),
        key=lambda r: (
            _place(FAMILIES, r.likelihood[0]),
            r.likelihood[0],
            r.likelihood[1],
            _place(INSTRUMENTS, r.instrument),
            r.instrument,
        ),
    )


def _record_order(record) -> tuple:
    return (
        not _headline(record),
        _place(DEVICES, _device(record)),
        str(record.get("model_variant")),
        str(record.get("regime")),
        str(record.get("setup_id")),
        str(record.get("id")),
    )


def family_title(dataset_type: str) -> str:
    return FAMILIES.get(dataset_type) or setup_browser.likelihood_title((dataset_type,))


def likelihood_name(key: tuple[str, str]) -> str:
    if key[0] in FAMILIES and key[1] in VARIANTS:
        return f"{FAMILIES[key[0]]}, {VARIANTS[key[1]]}"
    return setup_browser.likelihood_title(key)


def instrument_name(instrument: str) -> str:
    return INSTRUMENTS.get(instrument, instrument)


def class_label(record) -> str:
    """Empty for the optimal set-up; any other class is named."""
    kind = record.get("class")
    return "" if kind == "optimal" else str(kind or "class not recorded")


def _plural(count: int, noun: str) -> str:
    return f"{count} {noun}{'' if count == 1 else 's'}"


def _count(counts: Counter) -> str:
    return ", ".join(f"{word} {n}" for word, n in counts.most_common())


def _day(stamp) -> str:
    return str(stamp or "")[:10] or "no date"


def _places(chosen: list[Row], every: list[Row]) -> list[str]:
    """Rows as text by likelihood; instruments are named only when some of them are left out."""
    out = []
    for key in dict.fromkeys(r.likelihood for r in chosen):
        names = [instrument_name(r.instrument) for r in chosen if r.likelihood == key]
        whole = len(names) == sum(r.likelihood == key for r in every)
        out.append(likelihood_name(key) + ("" if whole else f" ({', '.join(names)})"))
    return out


def _e(value) -> str:
    return html.escape(str(value), quote=True)


def _linked(parts) -> str:
    return "".join(
        _e(p) if isinstance(p, str) else f'<a href="{_e(p[1])}">{_e(p[0])}</a>' for p in parts
    )


def _word(word: str, tone: str) -> str:
    return (
        f'<b class="{tone}">{_e(word)}</b>'
        if tone != "muted"
        else f'<span class="muted">{_e(word)}</span>'
    )


def _small(text: str, tone: str = "muted") -> str:
    return f'<span class="sub {tone}">{_e(text)}</span>' if text else ""


def _evidence_url(snapshot, evidence) -> str:
    """The evidence at the captured commit, its path quoted so that no character can end a link."""
    path = (evidence or {}).get("path")
    return snapshot.instance.blob_url(snapshot.commit, quote(str(path))) if path else ""


def _link_html(snapshot, evidence, text="evidence") -> str:
    url = _evidence_url(snapshot, evidence)
    return f'<a href="{_e(url)}">{_e(text)}</a>' if url else ""


def _grouped(items: list[Row], head: str, columns: int, body, cls: str) -> str:
    """One ``<tbody>`` per likelihood, headed by its name, so a filter can hide whole groups."""
    out = [f'<div class="evidence-scroll" tabindex="0" role="region" aria-label="{_e(cls)}">']
    out.append(f'<table class="evidence-table {_e(cls)}"><thead><tr>{head}</tr></thead>')
    previous = None
    for row in items:
        if row.likelihood != previous:
            out.append("</tbody>" if previous else "")
            out.append(
                f'<tbody data-family="{_e(row.likelihood[0])}"><tr class="evidence-group">'
                f'<th colspan="{columns}" scope="rowgroup"><span>'
                f"{_e(likelihood_name(row.likelihood))}</span></th></tr>"
            )
            previous = row.likelihood
        out.append(body(row))
    out.append("</tbody></table></div>")
    return "".join(out)


def _filter_html(items: list[Row]) -> str:
    families: dict[str, list[str]] = {}
    for key in dict.fromkeys(r.likelihood[0] for r in items):
        families.setdefault(family_title(key), []).append(key)
    options = "".join(
        f'<option value="{_e(" ".join(keys))}">{_e(name)}</option>'
        for name, keys in families.items()
    )
    return (
        '<p class="evidence-filter"><label>Show <select data-family-filter>'
        f'<option value="">all likelihoods</option>{options}</select></label>'
        '<span class="muted">Swipe or scroll a wide table sideways.</span></p>'
    )


def _th(text: str, cls: str = "") -> str:
    return f'<th scope="col"{f" class={cls!r}" if cls else ""}>{text}</th>'


def _project_heading(snapshot, many: bool) -> str:
    return f"<h3>{_e(snapshot.instance.repo)}</h3>" if many else ""


def _setup_html(entry) -> str:
    device = str(_device(entry) or "device not recorded").upper()
    used = entry.get("resources") or {}
    parts = [_plural(used["cpus_per_eval"], "core")] if used.get("cpus_per_eval") else []
    if used.get("peak_rss_gb") and _device(entry) == "cpu":
        parts.append(f"{used['peak_rss_gb']:.3g} GB")
    variant = entry.get("model_variant")
    regime = entry.get("regime")
    return (
        f"<b>{_e(device)}</b> <code>{_e(setup_browser.setup_label(entry.get('setup_id')))}</code>"
        + _small("" if "class" not in entry else class_label(entry), "warn")
        + _small("" if variant == "default" else f"{variant} variant, not the default", "warn")
        + _small("" if regime == "standard" else f"source size: {regime}", "warn")
        + (_small(", ".join(parts)) if device == "CPU" else "")
    )


def _measured_html(snapshot, entry) -> str:
    return (
        f'<span class="nowrap">{_e(_day(entry.get("measured_at")))}</span>'
        + _small(str(entry.get("release_pin") or "release not recorded"))
        + _link_html(snapshot, entry.get("evidence"))
    )


def _md(value) -> str:
    text = re.sub(r"[\r\n\v\f\x1c-\x1e\x85\u2028\u2029]", " ", str(value))
    return html.escape(text, quote=False).replace("|", "\\|")


def _md_linked(parts) -> str:
    return "".join(_md(p) if isinstance(p, str) else f"[{_md(p[0])}]({p[1]})" for p in parts)


def _plain(text: str) -> str:
    """Hand-written text with its square brackets escaped, so Markdown makes no link of it."""
    return re.sub(r"([\[\]])", r"\\\1", text)


def _text(value) -> str:
    """Producer text that Markdown cannot read as a link, code or an escaped cell edge."""
    out = str(value)
    for mark in "\\`[]":
        out = out.replace(mark, f"\\{mark}")
    return out


def _md_table(head, body, numeric=()) -> list[str]:
    return [
        "| " + " | ".join(head) + " |",
        "|" + "|".join("---:" if i in numeric else "---" for i in range(len(head))) + "|",
        *("| " + " | ".join(_md(c) if c else "—" for c in line) + " |" for line in body),
        "",
    ]


def _joined(*parts) -> str:
    return ", ".join(p for p in parts if p)


def _md_link(snapshot, evidence, text="evidence") -> str:
    url = _evidence_url(snapshot, evidence)
    return f"[{_text(text)}]({url})" if url else ""


def _md_measured(snapshot, entry) -> str:
    text = _joined(_day(entry.get("measured_at")), str(entry.get("release_pin") or ""))
    return _md_link(snapshot, entry.get("evidence"), text) or _text(text)
