# Verdict proposals

Agent-drafted verdict proposals waiting for the human's ruling. A proposal is not
a decision: it is never indexed in `decisions.yaml` and never shown in the
Decision History. Format and lifecycle: `decisions/README.md` → "Verdict
decisions (`kind: verdict`) and proposals". `pyauto-pulse check` validates each
`proposals/<id>.md` shape only (title, `Campaign:`, `Proposer:`, `Evidence:` as https
URLs or repo paths, and a nonempty reasoning).
