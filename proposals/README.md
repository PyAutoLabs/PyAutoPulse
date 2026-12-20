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
   writes `proposals/<id>.md` in the terms of the card's proposer, sets the
   campaign to `awaiting-ruling` in `campaigns.yaml`, checks both with this
   organ's validator and opens a proposal PR.
2. **Read (human).** Merging the proposal PR at `/prm` means the human has read
   the proposal. It is not a ruling: the campaign stays at `awaiting-ruling`.
3. **Rule (human).** The human rules in their own words, in chat or on an issue.
   `pyauto-brain adaptation rule <step> --ruling "<their words>" --source
   <comment URL | "chat YYYY-MM-DD">` opens a verdict PR: `decisions/<id>.md` with
   `Kind: verdict` and a `## Ruling` section holding those words, indexed on the
   day the human ruled, and the campaign status set from the ruling. The proposal
   file stays here with a `Verdict: decisions/<id>.md` line. When the card routes
   to both boards, the other board gets a plain cross-link entry.
4. **Resume.** Merging the verdict PR at `/prm` resumes the campaign.
