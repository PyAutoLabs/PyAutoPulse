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
  routes: [pulse, cortex]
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


def test_real_card_on_measurement_tools():
    data = campaigns.load()
    found = {k: v for k, v in campaigns.cards(data).items() if v}
    assert {"numba_num_threads_pin_and_delaunay_nn_remeasure"} <= set(found)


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
