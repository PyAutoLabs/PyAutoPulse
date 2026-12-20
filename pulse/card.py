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
      routes: [pulse, cortex]
    ```

A task file without one simply has no card: it is reported, never picked.
"""

from __future__ import annotations

import re
from pathlib import Path

import yaml

TEXT_FIELDS = ("hypothesis", "protocol", "stop")
FIELDS = {*TEXT_FIELDS, "compute", "proposer", "routes"}
COMPUTE_FIELDS = {"packets", "partition", "cpu-hours", "gpu-hours"}
PARTITIONS = {"ral", "gpu"}
PROPOSERS = {"profiling-conductor", "samplers-faculty", "protocol"}
ROUTES = {"pulse", "insight", "cortex", "memory"}

_FENCE = re.compile(r"^```(?:yaml|yml)\s*$")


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


def validate(card) -> dict:
    """Check one card mapping's shape; return it unchanged or raise ``CardError``."""
    if not isinstance(card, dict):
        raise CardError("card must be a mapping")
    missing = sorted(FIELDS - set(card))
    if missing:
        raise CardError(f"card lacks {', '.join(missing)}")
    extra = sorted(map(str, set(card) - FIELDS))
    if extra:
        raise CardError(f"card has unknown field(s) {', '.join(extra)}")
    for field in TEXT_FIELDS:
        if not isinstance(card[field], str) or not card[field].strip():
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
    return card


def read(path: Path) -> dict | None:
    """The validated card of one task file, or None when the file has no card."""
    block = _block(Path(path).read_text())
    if block is None:
        return None
    try:
        data = yaml.safe_load(block)
    except yaml.YAMLError as exc:
        raise CardError(f"fenced block is not YAML: {exc}") from exc
    if not (isinstance(data, dict) and "card" in data):
        return None
    if set(data) != {"card"}:
        raise CardError("the card block must hold only the card: key")
    return validate(data["card"])
