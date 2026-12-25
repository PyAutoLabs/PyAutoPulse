"""The campaign card: a fenced ``card:`` block at the top of a campaign task file.

Adaptation (the experiment orchestrator) reads the card to brief a campaign. This module
checks the card's shape only: required fields present, enumerated values from their sets.
It never judges whether a hypothesis, protocol or stop rule is good; that is the human's
and the proposer's business.

The card is the task file's first fenced ```` ```yaml ```` block, placed before its first
``#`` heading, with ``card`` as its only top-level key::

    ```yaml
    card:
      hypothesis: <one sentence that a result can falsify>
      protocol: <how a result is judged; thresholds frozen before results>
      stop: <when the campaign ends either way>
      compute: {packets: 2, partition: ral, cpu-hours: 40, gpu-hours: 0}
      proposer: profiling-conductor
      routes: [pulse, insight]
    ```

A task file without one simply has no card: it is reported, never picked.

A small experiment that runs on the laptop uses ``partition: none``, with no packets and
no hours, and must say what it may use and how many runs settle the question::

    ```yaml
    card:
      kind: experiment                    # the default; or review
      hypothesis: ...
      protocol: ...
      stop: ...
      compute: {packets: 0, partition: none, cpu-hours: 0, gpu-hours: 0}
      limits: {wall-minutes: 20, memory-gb: 8, threads: 4, evaluations: 50000, compile-minutes: 3}
      runs: {enough: 10, why: <why this many runs settle it>}
      dataset: <what it runs on>
      small-version-of: {task: <the larger task's id>, differs: <how this one is smaller>}
      depends-on: [<https URL or repo path>]
      proposer: ...
      routes: ...
    ```

``limits`` describes the run on the laptop, never a RAL job; ``evaluations`` and
``compile-minutes`` are optional in it. ``kind: review`` reads existing results and runs
nothing: it must have ``partition: none`` and ``depends-on``, and must not have ``runs`` or
``small-version-of``. A card with ``partition: ral`` or ``gpu`` may use any of these fields
and needs none.

PyAutoPulse and PyAutoInsight keep this file byte-identical, and PyAutoBrain's
``agents/physiology/process_adaptation.py`` mirrors it: change all three together.
"""

from __future__ import annotations

import re
from pathlib import Path

import yaml

TEXT_FIELDS = ("hypothesis", "protocol", "stop")
FIELDS = {*TEXT_FIELDS, "compute", "proposer", "routes"}
#: May be absent. A card that has one must give it a value of the right shape.
OPTIONAL_FIELDS = {"kind", "limits", "runs", "dataset", "small-version-of", "depends-on"}
COMPUTE_FIELDS = {"packets", "partition", "cpu-hours", "gpu-hours"}
PARTITIONS = {"ral", "gpu", "none"}
KINDS = {"experiment", "review"}
LIMITS_REQUIRED = {"wall-minutes", "memory-gb", "threads"}
LIMITS_FIELDS = {*LIMITS_REQUIRED, "evaluations", "compile-minutes"}
PROPOSERS = {"profiling-conductor", "samplers-faculty", "protocol"}
#: Not the Cortex: Adaptation is for software, and the Cortex records science.
ROUTES = {"pulse", "insight", "memory"}

#: The largest number a new field may hold: refuses inf and absurd integers.
MAX_NUMBER = 1e12
#: The longest link the experiment record can hold.
MAX_LINK = 300

_FENCE = re.compile(r"^```(?:yaml|yml)\s*$")
#: An https URL or a repo path (at least one ``/``, optionally with a line anchor).
_LINK = re.compile(r"https://[\w.-]+/\S*|[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.@-]+)+(?:#L\d+(?:-L\d+)?)?")
#: A ``..`` segment, or a character that could end the HTML or Markdown a link is shown in.
_UNSAFE_LINK = re.compile(r"""(?:^|[/?#])\.\.(?:[/?#]|$)|[<>"'()\[\]`\\]""")


class CardError(ValueError):
    """A campaign card is present but malformed."""


def _block(text: str) -> str | None:
    """The first fenced YAML block before the first heading, or None."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("# "):
            return None
        if _FENCE.match(line):
            for j in range(i + 1, len(lines)):
                if lines[j].strip() == "```":
                    return "\n".join(lines[i + 1 : j])
            raise CardError("unclosed fenced block")
    return None


def _number(value) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and value >= 0


def _text(value) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _within(value, low) -> bool:
    """A finite number from ``low`` to ``MAX_NUMBER``."""
    return _number(value) and low <= value <= MAX_NUMBER


def _count(value) -> bool:
    return isinstance(value, int) and _within(value, 1)


def _link(value) -> bool:
    return (
        isinstance(value, str)
        and len(value) <= MAX_LINK
        and value.isprintable()
        and _LINK.fullmatch(value) is not None
        and _UNSAFE_LINK.search(value) is None
    )


def _optional(card: dict) -> None:
    """Check the shape of the optional fields the card has."""
    kind = card.get("kind", "experiment")
    if not isinstance(kind, str) or kind not in KINDS:
        raise CardError(f"card kind must be one of {sorted(KINDS)}")
    if "limits" in card:
        limits = card["limits"]
        if not isinstance(limits, dict) or not LIMITS_REQUIRED <= set(limits) <= LIMITS_FIELDS:
            raise CardError(
                f"card limits must have {', '.join(sorted(LIMITS_REQUIRED))} and may add only "
                f"{', '.join(sorted(LIMITS_FIELDS - LIMITS_REQUIRED))}"
            )
        for field in ("wall-minutes", "memory-gb"):
            if not _within(limits[field], 0) or limits[field] == 0:
                raise CardError(f"card limits {field} must be a number > 0")
        for field in ("threads", "evaluations"):
            if field in limits and not _count(limits[field]):
                raise CardError(f"card limits {field} must be a whole number >= 1")
        if "compile-minutes" in limits and not (
            _within(limits["compile-minutes"], 0)
            and limits["compile-minutes"] <= limits["wall-minutes"]
        ):
            raise CardError("card limits compile-minutes must be a number from 0 to wall-minutes")
    if "runs" in card:
        runs = card["runs"]
        if not isinstance(runs, dict) or set(runs) != {"enough", "why"}:
            raise CardError("card runs must have exactly enough, why")
        if not _count(runs["enough"]):
            raise CardError("card runs enough must be a whole number >= 1")
        if not _text(runs["why"]):
            raise CardError("card runs why must be nonempty text")
    if "dataset" in card and not _text(card["dataset"]):
        raise CardError("card dataset must be nonempty text")
    if "small-version-of" in card:
        larger = card["small-version-of"]
        if not isinstance(larger, dict) or set(larger) != {"task", "differs"}:
            raise CardError("card small-version-of must have exactly differs, task")
        if not _text(larger["task"]) or not _text(larger["differs"]):
            raise CardError("card small-version-of task and differs must be nonempty text")
    if "depends-on" in card:
        links = card["depends-on"]
        if (
            not isinstance(links, list)
            or not links
            or not all(_link(link) for link in links)
            or len(set(links)) != len(links)
        ):
            raise CardError(
                "card depends-on must be a nonempty list of distinct https URLs or repo paths"
            )


def _together(card: dict) -> None:
    """Check the rules that join ``kind`` and ``compute`` to the other fields."""
    compute = card["compute"]
    local = compute["partition"] == "none"
    if local and any(compute[field] != 0 for field in ("packets", "cpu-hours", "gpu-hours")):
        raise CardError("card compute partition none needs 0 packets, cpu-hours and gpu-hours")
    if card.get("kind") == "review":
        if not local:
            raise CardError("a review card must have compute partition none")
        if "depends-on" not in card:
            raise CardError("a review card must have depends-on")
        extra = sorted({"runs", "small-version-of"} & set(card))
        if extra:
            raise CardError(f"a review card must not have {', '.join(extra)}")
    elif local:
        missing = sorted({"limits", "runs"} - set(card))
        if missing:
            raise CardError(f"an experiment with compute partition none lacks {', '.join(missing)}")


def validate(card) -> dict:
    """Check one card mapping's shape; return it unchanged or raise ``CardError``."""
    if not isinstance(card, dict):
        raise CardError("card must be a mapping")
    missing = sorted(FIELDS - set(card))
    if missing:
        raise CardError(f"card lacks {', '.join(missing)}")
    # A key that is not text is named by its type: a huge integer has no str().
    extra = sorted(
        key if isinstance(key, str) else type(key).__name__
        for key in set(card) - FIELDS - OPTIONAL_FIELDS
    )
    if extra:
        raise CardError(f"card has unknown field(s) {', '.join(extra)}")
    for field in TEXT_FIELDS:
        if not _text(card[field]):
            raise CardError(f"card {field} must be nonempty text")
    compute = card["compute"]
    if not isinstance(compute, dict) or set(compute) != COMPUTE_FIELDS:
        raise CardError(f"card compute must have exactly {', '.join(sorted(COMPUTE_FIELDS))}")
    packets = compute["packets"]
    if not isinstance(packets, int) or isinstance(packets, bool) or packets < 0:
        raise CardError("card compute packets must be a whole number >= 0")
    if not isinstance(compute["partition"], str) or compute["partition"] not in PARTITIONS:
        raise CardError(f"card compute partition must be one of {sorted(PARTITIONS)}")
    for field in ("cpu-hours", "gpu-hours"):
        if not _number(compute[field]):
            raise CardError(f"card compute {field} must be a number >= 0")
    if not isinstance(card["proposer"], str) or card["proposer"] not in PROPOSERS:
        raise CardError(f"card proposer must be one of {sorted(PROPOSERS)}")
    routes = card["routes"]
    if (
        not isinstance(routes, list)
        or not routes
        or not all(isinstance(route, str) for route in routes)
        or len(set(routes)) != len(routes)
        or not set(routes) <= ROUTES
    ):
        raise CardError(f"card routes must be a nonempty list of distinct {sorted(ROUTES)}")
    _optional(card)
    _together(card)
    return card


def read(path: Path) -> dict | None:
    """The validated card of one task file, or None when the file has no card."""
    try:
        text = Path(path).read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise CardError("task file is not UTF-8") from exc
    block = _block(text)
    if block is None:
        return None
    try:
        data = yaml.safe_load(block)
    except Exception as exc:  # PyYAML also lets ValueError, RecursionError and others through
        raise CardError(f"fenced block is not YAML: {exc}") from exc
    if not (isinstance(data, dict) and "card" in data):
        return None
    if set(data) != {"card"}:
        raise CardError("the card block must hold only the card: key")
    return validate(data["card"])
