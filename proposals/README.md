# Verdict proposals

Agent-drafted verdict proposals waiting for the human's ruling. A proposal is not
a decision: it is never indexed in `decisions.yaml` and never shown in the
Decision History. Format and lifecycle: `decisions/README.md` → "Verdict
decisions (`kind: verdict`) and proposals". `pyauto-pulse check` validates each
`proposals/<id>.md` shape only (title, `Campaign:`, `Proposer:`, `Evidence:` as https
URLs or repo paths, and a nonempty reasoning).

## Propose, then rule

1. **Propose (agent).** When merged results meet a campaign card's `stop:`,
   Adaptation's campaign step worker runs `pyauto-brain adaptation propose`. It
   writes `proposals/<id>.md` in the terms of the card's proposer and sets the
   campaign to `awaiting-ruling` in `campaigns.yaml`. This organ's own code then
   checks the tree: `pulse/campaigns.py` loads the whole `campaigns.yaml`, and
   `pulse/decisions.py` checks the proposal's shape and the decision index. If
   either refuses, both files are put back. Then it opens a proposal PR.
2. **Read (human).** Merging the proposal PR at `/prm` means the human has read
   the proposal. It is not a ruling: the campaign stays at `awaiting-ruling`.
3. **Rule (human).** The human rules in their own words, in chat or on an issue.
   From the human's own session (never a shift worker's),
   `pyauto-brain adaptation rule <step> --ruling "<their words>" --source
   <comment URL | "chat YYYY-MM-DD"> --status <campaign status>` opens a verdict
   PR: `decisions/<id>.md` with `Kind: verdict` and a `## Ruling` section holding
   those words, and the campaign status set to `--status`. A comment URL is
   fetched, and the ruling must appear in that comment word for word. The verdict
   is dated the day the human ruled: the chat's date, or the day the comment was
   posted (`--day` overrides it by at most a day, for time zones; never a future
   date). The proposal file stays here with a `Verdict: decisions/<id>.md` line.
   When the card routes to both boards, the other board gets a plain cross-link
   entry.
4. **Resume.** Merging the verdict PR at `/prm` resumes the campaign.

If the human closes a proposal PR or a verdict PR without merging it,
`pyauto-brain adaptation withdraw <step>` puts the Mind row back: a withdrawn
proposal closes its row, so the campaign can run again; a withdrawn verdict
returns the row to `awaiting-ruling`, so the human can rule again. This board
needs no change, because a closed PR never reached `main`. The human's session
that runs `rule` or `withdraw` applies the Mind change it prints.
