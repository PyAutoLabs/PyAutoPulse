"""Phase 15a witness: campaign cards, parked statuses, proposals and ``kind: verdict``."""

import copy

import pytest
import yaml

from pulse import ORGAN_ROOT, campaigns, card, decisions

CARD = """```yaml
card:
  hypothesis: Setup A is at least 20% faster than setup B on the same cell.
  protocol: Compare warm medians at one commit; 20% threshold frozen before results.
  stop: One measured pair, or the human parks the task.
  compute: {packets: 1, partition: ral, cpu-hours: 8, gpu-hours: 0}
  proposer: profiling-conductor
  routes: [pulse, insight]
```

# Task
"""


def ledger(root, status="active", body=CARD):
    data = {
        "version": 1,
        "campaigns": [
            {"id": "camp", "title": "Camp", "status": status, "updated": "2026-12-20", "next": "n"}
        ],
        "tasks": [
            {
                "id": "task",
                "campaign": "camp",
                "title": "Task",
                "status": "ready",
                "updated": "2026-12-20",
                "next": "n",
                "path": "tasks/task.md",
            }
        ],
    }
    (root / "tasks").mkdir(exist_ok=True)
    (root / "tasks/task.md").write_text(body)
    (root / "campaigns.yaml").write_text(yaml.safe_dump(data))
    return data


RETIRED = "numba_num_threads_pin_and_delaunay_nn_remeasure"


def test_the_laptop_cards_fit_one_short_step():
    data = campaigns.load()
    found = campaigns.cards(data)
    tasks = [t for t in data["tasks"] if t["campaign"] == "laptop-checks"]
    assert tasks
    for task in tasks:
        block = found[task["id"]]
        assert block["compute"]["partition"] == "none" and block["routes"] == ["pulse"]
        assert block["limits"]["wall-minutes"] <= 30 and block["limits"]["threads"] <= 8
        assert all(word in block["protocol"] for word in ("Yes if", "No if", "Unclear"))


def test_a_retired_task_keeps_its_card_as_history_and_offers_none():
    data = campaigns.load()
    [task] = [t for t in data["tasks"] if t["id"] == RETIRED]
    path = ORGAN_ROOT / task["path"]
    assert task["status"] == "superseded" and card.read(path)
    assert campaigns.cards(data)[RETIRED] is None
    assert path.read_text().startswith("> **Superseded 2026-12-23**")


@pytest.mark.parametrize("status", sorted(campaigns.CLOSED))
def test_a_closed_task_offers_no_card(tmp_path, status):
    ledger(tmp_path)
    data = campaigns.load(tmp_path)
    data["tasks"][0]["status"] = status
    assert campaigns.cards(data, tmp_path) == {"task": None}


def test_fixture_card_passes(tmp_path):
    data = campaigns.load(ledger(tmp_path) and tmp_path)
    got = campaigns.cards(data, tmp_path)["task"]
    assert got["compute"]["partition"] == "ral" and got["proposer"] == "profiling-conductor"


def test_task_without_card_is_listed_not_refused(tmp_path):
    data = campaigns.load(ledger(tmp_path, body="# Task\n\nNo card.\n") and tmp_path)
    assert campaigns.cards(data, tmp_path) == {"task": None}


@pytest.mark.parametrize(
    "mutation",
    [
        lambda c: c.pop("protocol"),
        lambda c: c["compute"].update(partition="ral,gpu"),
        lambda c: c.update(proposer="adaptation"),
        lambda c: c.update(routes=[]),
        lambda c: c.update(routes=["pulse", "slack"]),
        lambda c: c["compute"].update(packets=-1),
        lambda c: c["compute"].pop("gpu-hours"),
        lambda c: c.update(hypothesis=""),
        lambda c: c.update(extra="typo"),
        lambda c: c["compute"].update(partition=["gpu"]),
        lambda c: c["compute"].update(partition={}),
        lambda c: c.update(proposer={}),
        lambda c: c.update(proposer=["x"]),
        lambda c: c.update(routes=[["pulse"]]),
        lambda c: c.update(routes=[{"a": 1}]),
        lambda c: c.update(hypothesis=["a"]),
        lambda c: c["compute"].update(packets=[1]),
        lambda c: c["compute"].update({"cpu-hours": {}}),
    ],
)
def test_malformed_card_is_refused(tmp_path, mutation):
    good = yaml.safe_load(CARD.split("```yaml\n")[1].split("```")[0])["card"]
    bad = copy.deepcopy(good)
    mutation(bad)
    body = "```yaml\n" + yaml.safe_dump({"card": bad}) + "```\n\n# Task\n"
    ledger(tmp_path, body=body)
    with pytest.raises(campaigns.CampaignError):
        campaigns.load(tmp_path)


def test_card_with_mixed_type_keys_is_refused_not_crashed():
    good = yaml.safe_load(CARD.split("```yaml\n")[1].split("```")[0])["card"]
    with pytest.raises(card.CardError, match="unknown field"):
        card.validate({**good, 1: "x", "y": 2})


LOCAL = {
    "compute": {"packets": 0, "partition": "none", "cpu-hours": 0, "gpu-hours": 0},
    "limits": {"wall-minutes": 20, "memory-gb": 8, "threads": 4},
    "runs": {"enough": 10, "why": "Ten runs separate 95% from 60% success."},
}
REVIEW = {
    "kind": "review",
    "compute": LOCAL["compute"],
    "depends-on": ["https://github.com/a/b/blob/c/results.json#L3-L9", "b/results/x.json"],
}


def _load(tmp_path, **fields):
    """The card in ``CARD`` with ``fields`` put over it, read from a board."""
    good = yaml.safe_load(CARD.split("```yaml\n")[1].split("```")[0])["card"]
    body = "```yaml\n" + yaml.safe_dump({"card": {**good, **fields}}) + "```\n\n# Task\n"
    data = campaigns.load(ledger(tmp_path, body=body) and tmp_path)
    return campaigns.cards(data, tmp_path)["task"]


@pytest.mark.parametrize(
    "fields",
    [
        LOCAL,
        {
            **LOCAL,
            "kind": "experiment",
            "limits": {**LOCAL["limits"], "evaluations": 50000, "compile-minutes": 3},
            "dataset": "gaussian_x1",
            "small-version-of": {"task": "larger", "differs": "20 components, not 40."},
            "depends-on": REVIEW["depends-on"],
        },
        REVIEW,
        {**REVIEW, "limits": LOCAL["limits"]},
        {"limits": LOCAL["limits"], "dataset": "gaussian_x1"},
        {"compute": {**LOCAL["compute"], "partition": "ral"}},
    ],
)
def test_small_and_review_cards_pass_unchanged(tmp_path, fields):
    got = _load(tmp_path, **fields)
    assert {k: got[k] for k in fields} == fields


@pytest.mark.parametrize(
    "fields, why",
    [
        ({"compute": LOCAL["compute"]}, "lacks limits, runs"),
        ({**LOCAL, "compute": {**LOCAL["compute"], "packets": 1}}, "needs 0 packets"),
        ({**LOCAL, "compute": {**LOCAL["compute"], "partition": None}}, "partition"),
        ({**LOCAL, "kind": "pilot"}, "kind"),
        ({**LOCAL, "limits": {"wall-minutes": 20}}, "limits must have"),
        ({**LOCAL, "limits": {**LOCAL["limits"], "gpus": 1}}, "limits must have"),
        ({**LOCAL, "limits": {**LOCAL["limits"], "wall-minutes": float("nan")}}, "wall-minutes"),
        ({**LOCAL, "limits": {**LOCAL["limits"], "memory-gb": float("inf")}}, "memory-gb"),
        ({**LOCAL, "limits": {**LOCAL["limits"], "threads": True}}, "threads"),
        ({**LOCAL, "limits": {**LOCAL["limits"], "evaluations": 10**400}}, "evaluations"),
        ({**LOCAL, "limits": {**LOCAL["limits"], "compile-minutes": 21}}, "compile-minutes"),
        ({**LOCAL, "runs": {"enough": 10}}, "runs"),
        ({**LOCAL, "runs": {"enough": 0, "why": "x"}}, "runs enough"),
        ({**LOCAL, "runs": {"enough": 1, "why": " "}}, "runs why"),
        ({**LOCAL, "dataset": ""}, "dataset"),
        ({**LOCAL, "small-version-of": {"task": "larger"}}, "small-version-of"),
        ({**LOCAL, "small-version-of": {"task": 3, "differs": "x"}}, "small-version-of"),
        ({**LOCAL, "depends-on": []}, "depends-on"),
        ({**LOCAL, "depends-on": ["a/b", "a/b"]}, "depends-on"),
        ({**LOCAL, "depends-on": ["a/../b"]}, "depends-on"),
        ({**LOCAL, "depends-on": ["https://x.org/<a>"]}, "depends-on"),
        ({**REVIEW, "compute": {**LOCAL["compute"], "partition": "ral"}}, "partition none"),
        ({"kind": "review", "compute": LOCAL["compute"]}, "must have depends-on"),
        ({**REVIEW, "runs": LOCAL["runs"]}, "must not have runs"),
    ],
)
def test_malformed_small_or_review_card_is_refused(tmp_path, fields, why):
    with pytest.raises(campaigns.CampaignError, match=why):
        _load(tmp_path, **fields)


@pytest.mark.parametrize("line", ["dataset: " + "9" * 5000, "dataset: 2026-13-45"])
def test_unparseable_value_is_a_card_error(tmp_path, line):
    with pytest.raises(campaigns.CampaignError, match="not YAML"):
        campaigns.load(
            ledger(tmp_path, body=CARD.replace("card:\n", f"card:\n  {line}\n")) and tmp_path
        )


def test_task_file_that_is_not_utf8_is_refused(tmp_path):
    ledger(tmp_path)
    (tmp_path / "tasks/task.md").write_bytes(CARD.encode() + b"caf\xe9\n")
    with pytest.raises(campaigns.CampaignError, match="not UTF-8"):
        campaigns.load(tmp_path)


def test_every_real_card_is_still_valid():
    found = [card.read(path) for path in sorted((ORGAN_ROOT / "tasks").glob("*.md"))]
    assert any(found)


def test_card_missing_protocol_names_the_field(tmp_path):
    ledger(tmp_path, body=CARD.replace("  protocol:", "  # protocol:"))
    with pytest.raises(campaigns.CampaignError, match="protocol"):
        campaigns.load(tmp_path)


def test_card_block_after_heading_is_not_a_card():
    assert card._block("# Task\n\n```yaml\ncard: {}\n```\n") is None


def _row(text, start, end):
    """The slice of ``text`` from ``start`` up to the next ``end`` after it."""
    i = text.index(start)
    return text[i : text.index(end, i)]


@pytest.mark.parametrize("status", ["awaiting-compute-go", "awaiting-ruling"])
def test_parked_statuses_accepted_and_shown(tmp_path, status):
    data = campaigns.load(ledger(tmp_path, status=status) and tmp_path)
    assert status in campaigns.STATUSES - campaigns.CLOSED
    data["campaigns"].append(dict(data["campaigns"][0], id="live", title="Live", status="active"))
    parked = set(campaigns.PARKED)
    md = campaigns.markdown(data)
    assert f"<details><summary>Camp — {status}</summary>" in md
    assert "<details><summary>Live — active</summary>" in md
    page = campaigns.render_html(data)
    camp = _row(page, "<strong>Camp</strong>", "</tr>")
    live = _row(page, "<strong>Live</strong>", "</tr>")
    assert f'<span class="pill">{status}</span>' in camp
    assert '<span class="pill">active</span>' in live
    assert not any(p in live for p in parked)


def verdict_setup(root, ruling="Ruled: keep setup A.\n"):
    ledger(root)
    entry = {
        "id": "camp-a-faster",
        "title": "Setup A is faster",
        "date": "2026-12-21",
        "url": "https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/camp-a-faster.md",
        "kind": "verdict",
        "campaign": "camp",
    }
    (root / "decisions.yaml").write_text(yaml.safe_dump({"decisions": [entry]}))
    (root / "decisions").mkdir(exist_ok=True)
    (root / "decisions/camp-a-faster.md").write_text(
        "# Setup A is faster\n\nDate: 2026-12-21\nKind: verdict\nDecision maker: human\n"
        'Decision source: chat 2026-12-21: "yes, A wins"\n\n## Ruling\n'
        + ruling
        + "\n## Evidence\nlinks\n"
    )
    return entry


def test_unindexed_proposal_accepted(tmp_path):
    ledger(tmp_path)
    (tmp_path / "decisions.yaml").write_text(yaml.safe_dump({"decisions": []}))
    (tmp_path / "proposals").mkdir()
    (tmp_path / "proposals/README.md").write_text("# Proposals\n")
    (tmp_path / "proposals/camp-a-faster.md").write_text(
        "# Setup A looks faster\n\nCampaign: camp\nProposer: profiling-conductor\n"
        "Evidence: https://github.com/PyAutoLabs/x/blob/abc/results.json, "
        "results/camp/summary.json#L3-L9\n\n"
        "A is faster on every cell at one commit; the threshold held.\n"
    )
    assert decisions.load(tmp_path) == []
    assert [p["id"] for p in decisions.proposals(tmp_path)] == ["camp-a-faster"]


@pytest.mark.parametrize(
    "text",
    [
        "Setup A looks faster\nCampaign: camp\nProposer: profiling-conductor\nEvidence: x\n",
        "# T\nCampaign: nope\nProposer: profiling-conductor\nEvidence: x\n",
        "# T\nCampaign: camp\nProposer: adaptation\nEvidence: x\n",
        "# T\nCampaign: camp\nProposer: profiling-conductor\n",
        "# T\nCampaign: camp\nProposer: profiling-conductor\nEvidence: x\n\nReason.\n",
        "# T\nCampaign: camp\nProposer: profiling-conductor\nEvidence: ftp://a/b\n\nReason.\n",
        "# T\nCampaign: camp\nProposer: profiling-conductor\nEvidence: https:///a/b\n\nReason.\n",
        "# T\nCampaign: camp\nProposer: profiling-conductor\nEvidence: a/../b\n\nReason.\n",
        "# T\nCampaign: camp\nProposer: profiling-conductor\nEvidence: https://github.com/a/b\n",
        "# T\nCampaign: camp\nProposer: profiling-conductor\nEvidence: https://github.com/a/b\n"
        "Verdict: decisions/x.md\n\n",
    ],
)
def test_malformed_proposal_refused(tmp_path, text):
    ledger(tmp_path)
    (tmp_path / "proposals").mkdir()
    (tmp_path / "proposals/p.md").write_text(text)
    with pytest.raises(ValueError):
        decisions.proposals(tmp_path)


def test_verdict_linking_the_other_organ_is_refused(tmp_path):
    entry = verdict_setup(tmp_path)
    entry["url"] = entry["url"].replace("PyAutoPulse", "PyAutoInsight")
    (tmp_path / "decisions.yaml").write_text(yaml.safe_dump({"decisions": [entry]}))
    with pytest.raises(ValueError, match="cross-link to the other organ"):
        decisions.load(tmp_path)


def test_plain_cross_link_to_the_other_organ_accepted(tmp_path):
    entry = verdict_setup(tmp_path)
    entry["url"] = entry["url"].replace("PyAutoPulse", "PyAutoInsight")
    entry.pop("kind")
    entry.pop("campaign")
    (tmp_path / "decisions.yaml").write_text(yaml.safe_dump({"decisions": [entry]}))
    (row,) = decisions.load(tmp_path)
    assert "kind" not in row


def test_ruled_verdict_accepted(tmp_path):
    verdict_setup(tmp_path)
    (row,) = decisions.load(tmp_path)
    assert row["kind"] == "verdict" and row["campaign"] == "camp"


def test_verdict_without_ruling_refused(tmp_path):
    verdict_setup(tmp_path, ruling="")
    with pytest.raises(ValueError, match="Ruling"):
        decisions.load(tmp_path)


@pytest.mark.parametrize(
    "edit",
    [
        lambda s: s.replace("Kind: verdict\n", ""),
        lambda s: s.replace('Decision source: chat 2026-12-21: "yes, A wins"', "Decision source:"),
    ],
)
def test_verdict_record_without_kind_or_source_refused(tmp_path, edit):
    verdict_setup(tmp_path)
    page = tmp_path / "decisions/camp-a-faster.md"
    page.write_text(edit(page.read_text()))
    with pytest.raises(ValueError, match="Verdict"):
        decisions.load(tmp_path)


@pytest.mark.parametrize(
    "change", [{"campaign": "unknown"}, {"campaign": None}, {"kind": "opinion"}]
)
def test_verdict_index_entry_shape(tmp_path, change):
    entry = verdict_setup(tmp_path)
    entry.update(change)
    if entry["campaign"] is None:
        entry.pop("campaign")
    (tmp_path / "decisions.yaml").write_text(yaml.safe_dump({"decisions": [entry]}))
    with pytest.raises(ValueError):
        decisions.load(tmp_path)


def test_real_ledger_still_valid():
    assert ORGAN_ROOT.is_dir()
    decisions.load()
    decisions.proposals()
