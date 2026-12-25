# PyAutoPulse — reference

The [campaign control room](CHECKIN.md) provides one editable check-in prompt,
active campaigns and Pulse-owned tasks above the detailed profiling evidence.
`campaigns.yaml` is the scheduling ledger; `migration.yaml` records original Mind
prompts and their source commit. Board refreshes never change task status or stamp
a check-in. Run `bin/pyauto-pulse board --offline` after ledger edits.

The registry schema, the `profiling-summary` contracts as this organ reads
them (v1 historical, v2 the live registry pin, v3 the lifecycle catalogue now
supported), the `walltime-validation` v1 evidence axis, and the formats of the receipts, snapshots, board markers and cockpit feed.
Prose boundaries live in [AGENTS.md](AGENTS.md); the design is
[profiling_inference_organs.md](https://github.com/PyAutoLabs/PyAutoBrain/blob/main/docs/research/profiling_inference_organs.md).

## Registry (`registry.yaml`, `schema: 1`)

One row per instance under `instances:`. Unknown fields are refused.

| Field | Required | Meaning |
|---|---|---|
| `instance` | yes | Stable key within the organ, `^[a-z][a-z0-9_-]*$`, unique. |
| `repo` | yes | A PyAutoMind body-map identity (`repos.yaml` key). `path` and `github` are read from the body map at load time and **may not** be written in the row. |
| `summary_path` | yes | Repository-relative path of the producer's summary (no `/`-prefix, `..`, URL). |
| `supported_schema` | yes | `<schema>@<integer version>` the reader expects and implements: `profiling-summary@1`, `@2`, `@3` or `walltime-validation@1`. Any other pin is refused. |
| `dashboard_url` | yes | The project's own human-facing page (`https://`). |
| `library_refs` | no | Body-map identities the project exercises (each must be in the body map). |
| `cortex_project` | no | An existing Cortex key, or `null`. |

Further rules: the same `(repo, summary_path)` may be registered once (disjoint
scopes; no inflated coverage). Every ingest reads branch `main`. A project that
publishes wall-time validation registers it as a second instance row with its
own `summary_path` and `supported_schema: walltime-validation@1`.

Body map resolution order: `--mind PATH` (must hold `repos.yaml`, never a
silent fall-through), `$PYAUTO_MIND`, `$PYAUTO_ROOT/organs/PyAutoMind`,
`$PYAUTO_ROOT/PyAutoMind`, then beside this organ (grouped `organs/` or flat
task-bundle layout). No body map → an error, never a guess.

## `profiling-summary` v1, as read here (historical)

The producer documents the contract
([autolens_profiling `dashboard/README.md`](https://github.com/PyAutoLabs/autolens_profiling/blob/main/dashboard/README.md));
this is what `pulse/summary.py` enforces. Additive fields are ignored. No live
registry row pins v1 today; saved v1 snapshots and fixtures still validate.

**Support.** `(schema, version)` must be one this reader implements
(`profiling-summary` 1, 2 or 3, `walltime-validation` 1) *and* match the
registry row's `supported_schema`; otherwise the outcome is **unsupported** and
nothing else is validated. The envelope, record and comparison rules below are
the v1 shape; v2 and v3 reuse the envelope.

**Envelope** — required: `schema, version, project, scope, generated_at,
evidence_updated_at, producer_revision, comparison_policy, coverage, records,
comparisons, limitations`. A missing field makes the feed **invalid**.

- `project`, `scope`: non-empty strings.
- `generated_at`: ISO-8601 UTC (`Z` or `+00:00`).
- `evidence_updated_at`: ISO-8601 UTC, or `null` with a non-empty
  `evidence_updated_at_reason`.
- `valid_until` (optional): `null` (= freshness policy unspecified) or ISO-8601
  UTC not before `evidence_updated_at`.
- `producer_revision`: 40-hex or `null` — the producer *code* revision, distinct
  from the commit the organ resolved (which the receipt records).
- `comparison_policy`: an object with a non-empty `id`.
- `coverage`: `expected` object; `observed` object of non-negative integers;
  `excluded` list of `{id, reason, evidence: {path}}` with safe paths.
- `limitations`: list of non-empty strings, shown verbatim.

**Records** — each an object with:

- `id`: non-empty, unique in the file (grammar `<series key>@<release reference>`).
- `axis` ∈ `runtime | compile | breakdown | memory`, and `unit` belongs to its axis
  (`s` for the time axes; `B/KB/MB/GB/KiB/MiB/GiB` for memory). A memory unit in a
  seconds series — or the reverse — is refused.
- `measurement`: non-empty object of finite numbers or `null`, at least one non-null
  (`NaN`/`inf`/booleans refused).
- `identity`: object carrying `device`, `backend`, `precision` (values may be
  `null`; absence is an error).
- `provenance`: object with boolean `has_provenance` and `qualified`, a `host`
  key (null if unknown); numeric fields finite. A record with
  `has_provenance: false` is shown and counted **unqualified**, never dropped.
- `evidence.path`: repo-relative (no leading `/`, `..`, `\`, URL); resolved
  against the commit the organ captured.

**Comparisons** — each an object with a unique non-empty `comparison_key`,
`policy` equal to `comparison_policy.id`, `axis` in the axis table, a `metric`,
`status` ∈ `drifted | improved | flat | insufficient`, finite-or-null `ratio`,
boolean `qualified`, `reasons` list of strings, `baseline`/`candidate` a release
reference or `null`.

**Pairing (display rule, not a feed error).** Each comparison's endpoints
resolve to records `<comparison_key>@<baseline>` / `@<candidate>`. A pair is
**refused by the reader** — listed apart with its reason, ratio not shown —
when an endpoint is not among the records, when the records' axes differ from
each other or from the comparison's, or when their hardware identity
(`device`, `backend`, `precision`, `host`) differs. A host is compared only when
both records name one. Accepted pairs are grouped by `device · backend ·
precision`, in producer order (never sorted by ratio).

**Outcomes.** `ok` · `invalid` (not JSON, or contract breaks) · `unsupported`
(schema/version) · `unavailable` (transport: API or raw file unreadable).

## `profiling-summary` v2: setup catalogue

V2 is the live registry pin for both instances (`lens`, `fit`). Registry entries
pin an exact version; supporting a newer version never silently upgrades a row
or reinterprets a saved snapshot of an older one. The full
[synthetic fixture](tests/fixtures/setup_summary_v2.json) is an executable
producer example. Validation is stdlib-only in `pulse/catalogue.py`, through
`pulse.summary.classify`; it never opens evidence files or judges science.

V2 retains the common v1 envelope and receipt fields. It requires `setups`,
`records`, `selections`, `hazards`, and `recommendations` lists (empty is valid).
IDs are non-empty and unique within each list; references resolve within the
same document and project. `comparisons` must be `[]`: this catalogue presents
selected results, not release trends. Keep `comparison_policy.id` explicitly
labelled, e.g. `no-temporal-comparisons`, for common receipt/board compatibility.
The board provides an interactive setup browser over captured v2 evidence. Historical v1 feeds and their comparison rules remain
supported without rewriting measurements, pins, or policy.

### Setups

Each setup has `id`, `label`, `dataset`, `model`, `instrument`,
`configuration_id`, and a non-empty `configuration` object. IDs are semantic,
not script paths. A configuration ID identifies exact scientific settings;
changing solver, regularization, dataset or resolution requires a different
setup. Instrument is a string, or null with `unknowns.instrument` explaining
why (including dataset-independent component profiling).

Configuration fields are named objects with `value` and `unit`; examples are
`source_pixels: {value: 1500, unit: count}` and
`psf_shape: {value: [21, 21], unit: pixel}`. Use `name` for settings such as
solver and `dimensionless` where appropriate. A null value requires `reason`.
Include all scientifically relevant settings, not merely the instrument name;
legacy unknowns must remain unknown rather than inheriting today's defaults.
All nested metadata must be finite JSON; NaN and infinity are refused.

### Measurement records

Each record has:

- `id`, `setup_id`, `run_id`, `axis`, `metric`, `unit`, and `measurement`.
  Axes/units follow the v1 table. `measurement` contains **exactly one** key,
  equal to `metric`, with a finite non-negative value; booleans/null are not
  measurements. Missing cells belong in selections, not zero-valued records.
- `identity`: `device`, `backend`, `precision`, `library_version`, and a
  non-empty `software` mapping of measured package names to versions/revisions.
  Nullable identity fields require corresponding `identity.unknowns` reasons.
  Software captures the measured stack, not the current reader environment.
- `method`: `id`, `statistic`, positive integer `repetitions`, `warmup`,
  `synchronization`, and `cache_state`. Except for `id`, unknowns may be null
  with corresponding `method.unknowns` reasons. Reusing a method ID with a
  different method definition is invalid. Name single-call latency, batch
  throughput, instrumented component cost and compile/cache procedures
  distinctly; method IDs are meaningful producer-owned identifiers.
- `provenance`: boolean `has_provenance` and `qualified`; `host` and
  `measured_at` (UTC timestamp), each nullable with `provenance.unknowns`
  reasons. Qualified evidence requires `has_provenance: true`.
- `validation`: `status` (`accepted`, `unreviewed`, `rejected`) and a non-empty
  `reason`. Accepted records must be qualified; these are producer declarations,
  never an acceptance decision inferred by Pulse.
- `evidence`: repo-relative `path` and optional string/null `fragment`, resolved
  at the captured project commit. Absolute paths, URLs and traversal are refused.

Memory metrics are explicitly `host_peak_rss`, `device_peak_allocated`,
`device_peak_reserved`, or `device_total`; the last is device capacity, **not**
measured application VRAM. Additional memory meanings require an explicit
contract extension. Component timings remain `axis: breakdown`, never runtime.

### Explicit selections and coverage

A selection represents one declared measurement slot, with `id`, `setup_id`,
`axis`, `metric`, `unit`, `method_id`, full `identity`, `host`, `status`,
`record_id`, and a non-empty `reason`. Unknown host uses `unknowns.host`.

For `accepted` or `unreviewed`, `record_id` must resolve, and the setup, axis,
metric, unit, method ID, complete identity (including software revisions), host
and validation status must match the named record. Duplicate slots are refused.
The producer chooses references; Pulse never selects a latest/fastest row.
Other states (`not_measured`, `failed`, `unusable`, `inapplicable`) require
`record_id: null`. Diagnostic artifacts can remain linked from findings;
a failed run is never presented as a zero-cost successful measurement.

`coverage.expected.cells` equals the selection count. `coverage.observed`
contains accurate `setups`, `records`, and `selected` counts. This distinguishes
a declared missing GPU cell from an undeclared cell. The common `excluded`
list retains excluded evidence and reasons. An empty catalogue is no evidence,
not a scientific pass.

### Hazards and recommendations

Both have `id`, `title`, `description`, non-empty `evidence` (objects with safe
`path` and optional `fragment`), and `applies_to`:

- non-empty `setup_ids` referencing exact setups;
- non-empty `library_versions` naming applicable measured versions;
- `constraints` object, plus a non-empty `limitations` string.

Hazards have `status: open | resolved | unknown`. Recommendations additionally
have non-empty `record_ids` and `validation` as above. Supporting records must
belong to the applicable setups and library versions; an accepted recommendation
requires accepted supporting records. Constraints and scientific claims remain
producer-owned: the reader checks structure and reference integrity, not whether
a recommended solver is correct. Consumers must inspect the cited records'
hardware/method and applicability, and must not extrapolate to a different setup
or interpret a per-likelihood measurement as a total-fit prediction.

## `profiling-summary` v3: lifecycle catalogue

V3 is v2's envelope with every record declaring where it sits in the
likelihood lifecycle. The [synthetic fixture](tests/fixtures/setup_summary_v3.json)
is an executable producer example; validation is stdlib-only in
`pulse/catalogue.py`. The producer declares `class` and `status`; Pulse checks
that the declarations are consistent and renders them. It infers no optimal
setup, selects no fastest row and computes no ratio.

**Envelope.** The common v1 envelope (as v2), `comparisons: []`, plus:

- `records`: list (empty is valid; an empty catalogue is no evidence).
- `planned_cells` (optional list): the cells the producer intends to measure,
  each with the key fields below and `class`. Duplicate cells are refused.
- `archive_record_count`: non-negative integer. Archived records are moved out
  of `records[]` by the producer and only counted here.
- `hazards`, `recommendations` (optional): the v2 shape; `applies_to.setup_ids`
  name canonical v3 `setup_id`s present in `records`.
- `coverage.expected.cells` equals the `planned_cells` count;
  `coverage.observed.records` equals the record count, and `current` /
  `superseded`, when present, match the declared statuses.

**Vocabulary** (the validator's enumerations):

| Field | Values |
|---|---|
| `likelihood.dataset_type` | `imaging`, `interferometer`, `datacube`, `point_source_image`, `point_source_source`, `multi_galaxy`, `multi_galaxy_hard`, `group`, `cluster`, `multi_dataset`, `weak` |
| `likelihood.variant` | non-empty string, e.g. `delaunay`, `mge`, `source_plane` |
| `setup.backend` | `numba`, `jax` |
| `setup.device` | `cpu`, `gpu` |
| `setup.operator` | `dense`, `sparse`, `na` |
| `setup.precision` | `fp64`, `mixed` (mixed is expected to be `class: experimental`) |
| `setup.transformer` | `dft`, `nufft`, `wtilde`, `streaming`, `na` |
| `setup.threads` | positive integer or `null` |
| `setup_id` | `<backend>_<device>_<operator>_<precision>`, plus `_<transformer>` when the transformer is not `na`, e.g. `jax_gpu_sparse_fp64_wtilde` |
| `host_class` | `hpc_ral_cpu`, `hpc_a100`, `local_laptop`, `local_gpu` (provenance, never identity) |
| `measurement` | `runtime`, `breakdown`, `gradient`, `compile`, `memory_host`, `memory_device`, `parity`, `walltime_validation`, `script_stages` (see Script timings below), `properties` (see Likelihood properties below) |
| `class` | `optimal`, `secondary`, `experimental` |
| `status` | `current`, `superseded`, `archived` |

**Records.** Each record has `id` (unique), `run_id`, `likelihood
{dataset_type, variant}`, `instrument`, `regime` (the named size bin, e.g.
`standard`), `setup {backend, device, operator, precision, transformer,
threads}` and the matching `setup_id`, `host_class`, `model_variant` (e.g.
`default`, `light_fixed`), `measurement`, `metric`, `unit`, `values`, `class`,
`status`, `superseded_by`, `day_zero`, `figures`, `decision_id`,
`release_pin`, `measured_at`, and v2's `identity`, `method`, `provenance`,
`validation` and `evidence` with the same rules.

- `unit` belongs to the measurement: seconds for the time measurements, a
  memory unit for `memory_host`/`memory_device`, `dimensionless` for `parity`
  and `properties`.
- `values` is a non-empty object of finite, non-negative numbers that contains
  the headline `metric` (a breakdown carries its components beside its total).
  Missing cells are `planned_cells`, never zero-valued records.
- `superseded_by` is `null` unless `status: superseded`, when it names another
  record in the same document.
- `day_zero`, `release_pin`, `decision_id`: string or `null`. `measured_at`:
  ISO-8601 UTC. A non-null `day_zero` (the producer's frozen-baseline tag,
  lifecycle report §3.6) is allowed only on a `current` record
  (autolens_profiling#499; additive, no version bump: no capture before it
  stamped a superseded row).

**Frozen snapshots** (`snapshots/<label>/<instance>.json`, schema
`pulse-frozen-snapshot` v1; `pulse/freeze.py`). `bin/pyauto-pulse freeze
--instance lens --label day_zero --commit <sha>` reads the instance's v3
catalogue at that commit, validates it (decision ids resolved), and keeps the
records the producer stamped `day_zero` (exactly one tag, or the freeze is
refused) with the catalogue's `planned_cells` and a manifest: `commit`, `tag`,
`frozen_at`, `source` (schema, generated_at, producer_revision, sha256 of the
full catalogue, its record count), `counts` (records, cells, by_class,
with_decision), `decision_ids` and `records_sha256`. `--measurement <m>` keeps
only the stamped records of that measurement and writes `measurement` into the
snapshot, which `check` then enforces: `--label day_zero_gradient --measurement
gradient` freezes the phase-6 gradient stamps beside the runtime `day_zero`. A
frozen snapshot is never rewritten: a new baseline is a new label. `pyauto-pulse check` verifies each
offline: the digest still matches its records, every record is `current` on
the tag, and every `decision_id` resolves. Pulse selects nothing: the producer's
stamp decides what is day zero. The rolling `snapshots/<instance>.json` is
unrelated and is overwritten on every good read.
- `figures`: list of `{kind, path, sha256}` with safe repo-relative paths and
  64-hex digests (may be empty).

**Rules.**

- Exactly one `current` record per key (`likelihood`, `instrument`,
  `setup_id`, `host_class`, `model_variant`, `measurement`, `regime`). The
  producer chooses which one under the day-zero rule; a second `current` is
  refused. `regime` joined the key for the producer's declared size variants
  (autolens_profiling#468): a `source_pixels_<n>` row is current beside its
  `standard` row on otherwise equal fields. Two current rows of the same regime
  are still refused. This only relaxes the rule, so every capture valid before
  stays valid: no version bump (the same additive convention as the resources
  fields below).
- A planned cell may declare a `regime` (non-empty string); it is then part of
  that cell's key. A cell without one names the cell on the other key fields
  and is covered by a current record of any regime.
- `class: optimal` requires a `decision_id`. `pyauto-pulse check` and ingest
  resolve every `decision_id` against this organ's `decisions.yaml`
  (the `designation` decisions below); an unresolved id makes the capture
  **invalid**.
- `host_class` `local_laptop` or `local_gpu` is never `current`; such rows may
  be kept as `superseded` provenance. The one exception is `measurement:
  properties`: those records are not timings, so a small machine may hold the
  current one.
- An `archived` record inside `records[]` is refused.

**Resources and projected node throughput** (likelihood-lifecycle phase 2x,
autolens_profiling#463/#465). Two optional, additive record fields; no version
bump. Absent is valid. Present but malformed makes the capture **invalid**.

- `resources`: what one evaluation occupies. `cpus_per_eval` (positive integer
  or `null`), `peak_rss_gb` (finite positive GB or `null`) and `source` (string
  or `null`: `row`, the producer's backfill file, …) are required keys.
  `devices_per_eval` (non-negative integer or `null`), `peak_rss_basis`
  (e.g. `sacct_maxrss`, `job_maxrss`), `cpus_per_eval_basis`, `sacct_job` and
  `peak_rss_note` are optional strings. A `null` `cpus_per_eval` needs a
  `reason`; a `null` `peak_rss_gb` needs a `reason` or `peak_rss_reason`.
- `projected_node_throughput` (runtime records only): `basis: projected`
  (the only accepted value; a projection is never a measurement), `status`
  `projected` or `not_projected`, `per_call_s` (positive or `null`) with its
  `per_call_source`, the `resources` keys echoed, `parallel_efficiency`
  `{value in (0, 1], source[, kind]}` and `not_modelled` (a string or a list of
  strings). `projected` names exactly one host and a `per_call_s`;
  `not_projected` names no host and gives a `reason`.
- A host is `{host, host_class, workers, bound_by, limits, calls_per_s}`.
  `host_class` must equal the record's own: a per-call time is never projected
  onto another machine. `limits` maps `cores`, `memory` and (for a `gpu` setup
  only, and then required) `gpus` to positive integer worker caps; `bound_by`
  names the smallest and equals `workers`; `calls_per_s` is finite and positive.

Pulse checks shape and internal consistency only. It never recomputes a
projection, and the board shows projected values marked **projected** with
their η, its source and the bounding limit (see Board below). The reasoning behind the
numbers, as decision rules for the autolens_assistant, is the knowledge page
[Comparing CPU-parallel and GPU-batched setups](knowledge/cpu_parallel_vs_gpu_batched.md).

**Script timings** (`measurement: script_stages`, autolens_profiling#553). One
run of one workspace script (a simulator, a tutorial) as a user runs it,
stage by stage. Additive: a catalogue without such a record validates and
renders exactly as before; no version bump. These times include imports, file
I/O, JAX compilation, figures and sampling. **They are not a likelihood cost**:
Pulse never joins them to a likelihood record, never shows them in the runtime
table and never compares them with one.

- `likelihood`, `instrument`, `setup`/`setup_id`, `host_class`,
  `model_variant`, `regime`, `class`, `status` and the v2 blocks follow the
  ordinary v3 rules. autolens_profiling writes `likelihood {dataset_type:
  cluster, variant: scripts}` with `instrument` the dataset (`simple`,
  `pandora`), from its results path
  `results/misc/cluster_scripts/<dataset>/<setup_id>/<host_class>/script_stages.json`
  (not a likelihood cell, so outside the mirrored likelihood tree).
- `run`: `cold` (empty caches: the dataset download, the JAX compilation
  cache) or `cached` (caches filled). Required on `script_stages` records and
  refused on every other record. `run` joins the one-current key, so a cold and
  a cached run of one script on one host are both current.
- `metric: wall_s`, `unit: s`. `values` is exactly `{wall_s, stages}`:
  `wall_s` is the script's wall clock (finite, non-negative) and `stages` maps
  each **finished** stage name to its seconds (non-empty).
- `script`: `path` (safe repo-relative path of the script in its workspace),
  `complete` (boolean), `stage_status` (`{stage: complete | stopped_at_cap |
  not_reached | skipped}`, in the script's own order), and optional
  `untimed_gap_s` and `cap_s` (finite non-negative or `null`). `values.stages`
  names exactly the `complete` stages. A complete run has no `stopped_at_cap`
  or `not_reached` stage; an incomplete run names at least one. A stage a time
  cap stopped is never given seconds, so it cannot read as a short stage.

**Evidence rows.** Runtime, gradient, property and failure entries for the same
likelihood on the same instrument belong to one row. Its identity is
`likelihood {dataset_type, variant}` plus `instrument`
(`pulse.catalogue.row_key`). A `setup_id` names only the compute tuple, so it
never identifies a likelihood on its own.

**Likelihood properties, gradient block and failures** (Adaptation phase 2).
All optional and additive: a catalogue without them validates as before, with no
version bump. Pulse checks their shape and consistency. It never judges whether
a likelihood is good, and never recomputes a producer's verdict. Pulse must
accept a new field here before a producer publishes it.

**Likelihood properties** (`measurement: properties`, `unit: dimensionless`).
One record holds a `properties` block of named probes: does the likelihood
repeat, is it finite, is it smooth. The ordinary v3 record rules apply, plus:

- `metric` is `probes_recorded` and `values` is exactly `{probes_recorded: <number
  of probes>}`. There is no overall score: extra fields in the block or a probe
  are refused, and so is the word `score` or `overall` in a record field, probe
  name, probe `metric` or count name.
- `day_zero` is `null`. Property records never enter the runtime table, the
  runtime detail pages, a comparison or a frozen baseline (nor do planned
  `properties` cells). They are left out of every board total and state
  (`pulse.catalogue.timing_doc`); `pyauto-pulse check` counts them separately.
- `points`: list (may be empty) of `{id, description[, values]}`, where `values`
  maps parameter names to finite numbers. `parameterisation`: `{id, description,
  n_parameters}` (`null` with an `unknowns` reason when not known).
- `probes`: non-empty `{name: probe}`. Every probe has:
  - `status`: `passed`, `failed`, `inconclusive`, `unsupported` or
    `not_measured`. Every status except `passed` needs a `reason`.
  - `expectation`: `expected`, `unexpected`, or `null` when not stated. It is
    separate from the status: a failure can be expected.
  - `point`: the id of one of `points`, or `null` for a probe not made at a single
    point, such as draws from the prior.
- A probe that ran (`passed`, `failed`, `inconclusive`) gives `evidence` and may
  give `metric`, `value` (any sign) and `unit` together, `uncertainty`, and
  `counts`. `passed` and `failed` need a `value` or a positive
  `counts.evaluations`. `unsupported` and `not_measured` carry no measurement.
- `counts` needs `evaluations`, `failures` (numerical faults such as NaN) and
  `rejected` (models the likelihood declines). The last two are different things
  and together cannot exceed `evaluations`. Other named counts are allowed. A
  `smoothness` probe may give `directions_smooth`, `directions_jump`,
  `directions_rough` and `directions_flat`: how many tested directions were each.
  A jump is a sudden break in the value; a kink, a narrow spike or scatter is rough.
  They are optional; the board uses them to say what a check found. `nan`, `infinite`,
  `exceptions` and `gradients` are kinds of `failures`; the board shows those above 0.
- `tolerance` (non-negative) and `threshold_id` say what the producer compared
  with. A `null` number needs a reason in the `unknowns` of the same object.

```json
{
  "points": [{"id": "prior_median", "description": "Median of every free prior"}],
  "parameterisation": {"id": "free_parameters", "description": "Physical units", "n_parameters": 8},
  "probes": {
    "repeatability": {
      "status": "passed", "expectation": "expected", "point": "prior_median",
      "metric": "max_abs_difference", "value": 2.0e-10, "unit": "log_likelihood",
      "tolerance": 1.0e-8, "threshold_id": "repeat_v1",
      "evidence": {"path": "results/imaging/mge/hst/properties.json", "fragment": null}
    },
    "finite_over_prior": {
      "status": "failed", "expectation": "unexpected", "point": null,
      "reason": "3 of 256 prior draws returned NaN",
      "counts": {"evaluations": 256, "failures": 3, "rejected": 10},
      "evidence": {"path": "results/imaging/mge/hst/properties.json", "fragment": null}
    },
    "hessian": {
      "status": "not_measured", "expectation": null, "point": "prior_median",
      "reason": "Not in this run"
    }
  }
}
```

**Gradient block** (`gradient`, on `measurement: gradient` records only). The
producer's summary of its gradient witness. A gradient record without the block
is still valid. When present:

- `grad_over_forward` (positive), `grad_over_forward_vmap` (positive or `null`),
  `fd_tolerance` (positive), `fd_max_rel_error` (non-negative or `null`),
  `n_parameters` (positive integer or `null`), `finite` and `hazard` (booleans)
  and `hazard_reasons` (list of strings).
- `fd_status` and `fd_h_h2_status`: `pass`, `fail` or `not_assessed`. `fd_rule`:
  `step_sweep` or `h_h2_richardson`. `fd_sweep_classes`: a list of `agree`,
  `mismatch`, `zero` or `no_plateau`, or `null` under `h_h2_richardson`.
- Consistency: a `step_sweep` pass has every direction in class `agree`; under
  `h_h2_richardson`, `fd_status` equals `fd_h_h2_status`; a non-finite gradient
  passes nothing; `hazard` is true exactly when it has reasons; a `fail` is a
  hazard. Pulse does not check the ratio or the errors behind them.
- `continuity` (optional): `status` and `reason` as for a probe. When it ran it
  also gives `smallest_spacing` (positive), `noise_floor` (non-negative) and
  `directions`, a non-empty list of `{forward_slope, backward_slope, agree}`.
  Each may be `null` with an `unknowns` reason. `passed` means `agree` is true in
  every direction.
- `points` (optional): the result at each point checked; see Gradient points.

```json
{
  "status": "failed",
  "reason": "The slopes on either side of the test point differ in 1 of 2 directions",
  "smallest_spacing": 1.0e-8,
  "noise_floor": 2.0e-10,
  "directions": [
    {"forward_slope": -12.5, "backward_slope": -12.5, "agree": true},
    {"forward_slope": 3.0, "backward_slope": -3.0, "agree": false}
  ]
}
```

**Gradient points** (`points`, optional, inside the gradient block, only under
`step_sweep`). A gradient can be wrong at one special point and right beside it, so
a witness may check more than one. The first entry is the point that the block's
other fields describe; the next is an ordinary point close to it, away from any
special value. A block without `points` was checked at one point, as before.

- `id` (unique in the block) and `description` (where the point is, in plain words).
- `status`: `pass`, `fail` or `not_assessed`. `reason` is needed with
  `not_assessed`, and with a `fail` that lists no classes.
- `finite`: whether the gradient there is a finite number; `null` when it was not
  evaluated, or when the likelihood itself is not finite there. The first point's is
  always a boolean, because it equals the block's `finite`.
- `sweep_classes`: one class per direction, as in `fd_sweep_classes`; `null` when no
  direction was checked.
- `causes`: one entry per direction, `null` where it agrees and otherwise the
  producer's likely cause: `wrong_gradient`, `rough_function`, `high_curvature`,
  `precision_limited` or `insufficient_evidence`. `null` when `sweep_classes` is.
- `continuity` (optional): as above, at this point.
- Consistency: a point passes exactly when its gradient is finite and every
  direction agrees. A `fail` has a non-finite gradient or a direction that does not
  agree, and a non-finite gradient is always a `fail`. A `not_assessed` point lists no
  classes, and a point that lists classes says whether its gradient is finite. With
  `points`, `fd_status` is `pass` only when every point passes, `fail` when any
  fails, and otherwise `not_assessed`. `fd_sweep_classes` (`[]` when the point has
  none), `finite` and, when given, `continuity` equal the first point's.

```json
[
  {
    "id": "prior_medians", "description": "Every parameter at its prior median",
    "status": "fail", "finite": true,
    "sweep_classes": ["mismatch", "mismatch", "mismatch"],
    "causes": ["wrong_gradient", "rough_function", "rough_function"]
  },
  {
    "id": "ordinary", "description": "Every parameter moved by about 1%",
    "status": "pass", "finite": true,
    "sweep_classes": ["agree", "agree", "agree"],
    "causes": [null, null, null]
  }
]
```

**Failures** (`failures`, an optional top-level list). A measurement that was
attempted and gave no usable result, such as one that ran out of memory. The board
shows `runtime`, `gradient` and `properties` failures in Every likelihood at a
glance, and the last two in Gradients and Likelihood Properties ("Failed: out of
memory"). Other measurements are validated but not shown.

- Each entry has the key fields (`likelihood`, `instrument`, `setup_id`,
  `host_class`, `model_variant`, `measurement`, `regime`, plus `run` for
  `script_stages`), `reason` (`out_of_memory`, `timeout`, `error`, `not_finite`
  or `other`), `detail`, `evidence`, and `release_pin` and `measured_at` (`null`
  with an `unknowns` reason when not known). Other fields are refused.
- A failure is not a record. It is not counted in `coverage.observed.records`,
  covers no planned cell and enters no baseline. A planned cell on its key stays
  not measured.
- One failure per key: keep the latest and mention earlier attempts in `detail`.
- A failure and a `current` record on the same key are refused, because that
  record already covers the cell. Put a later failed attempt in the record's
  `limitations`. A `superseded` record on the key is fine.

```json
{
  "likelihood": {"dataset_type": "imaging", "variant": "delaunay"},
  "instrument": "ao",
  "setup_id": "jax_cpu_sparse_fp64",
  "host_class": "hpc_ral_cpu",
  "model_variant": "default",
  "regime": "standard",
  "measurement": "gradient",
  "reason": "out_of_memory",
  "detail": "Killed at 512 GB after 9648 s; also at 64 GB and 192 GB",
  "evidence": {"path": "scripts/misc/campaigns/gradient_p6.py", "fragment": "P6_OOM"},
  "release_pin": "2026.10.25.1",
  "measured_at": null,
  "unknowns": {"measured_at": "The campaign script records only the elapsed time"}
}
```

**Board.** Under **Profiling Timings**, a v3 instance renders a runtime-only
table: one row per `measurement: runtime` record. Filters: Class (All by
default, then Optimal, Secondary, Experimental), Dataset type, Model,
Instrument, Hardware class. Only `current` rows show until History is ticked,
which adds `superseded` rows; archived records appear only as a count. A green
tally (top right, above History) counts the current rows. Columns: Dataset type
| Model | Instrument | Source size | Setup | Hardware class | Lens light |
**Runtime (s)** | **Est. 12 CPU (s)** | Class | ›. Headers are two lines: the
name, then the unit in brackets in italics (no unit: an empty line); the
Markdown board puts the unit after the name. Source size is the record's
`regime` and Lens light its `model_variant`, values verbatim. Setup is the
`setup_id` without its precision token or an `na` operator token
(`jax_gpu_sparse_fp64` → `jax_gpu_sparse`, `jax_cpu_na_fp64` → `jax_cpu`); a
non-fp64 precision is appended to the lens light (`default · mixed`). Rows sort
by dataset type → model → instrument → setup → hardware class → lens light.
**Constant columns:** Source size, Lens light and Class are hidden while every
visible row shares one value, and a caption above the table names the shared
values (`All rows: standard size · default lens light · secondary`); the
script re-evaluates on every filter or History change, so a column returns as
soon as visible rows differ. The server renders the default view the same way
and the Markdown board omits the same columns with the same caption. Filters
and detail pages keep every field.
Runtime is the producer's vmap per-call time
`projected_node_throughput.per_call_s`; Est. 12 CPU is the producer's
`estimated_12_core.value_s` (numba CPU records only, — elsewhere). Both are
rounded to 5 decimal places for display only, with the exact value in the
tooltip; Pulse computes neither. Rows the producer classes `optimal` are bold
(the time cells are not forced bold). A Coverage panel lists optimal
`planned_cells` with no current record. The knowledge pages are linked from
their own top-level "Extra Information" section, just above Decision History
(HTML and Markdown).
Research lookups read `class: optimal` + `status: current` unless asked
otherwise. The v2 eligibility heuristics never apply to a v3 catalogue.

**Script timings section.** After the runtime table, a v3 instance with any
`script_stages` record adds a **Script timings** section (HTML `<section
class="script-timings">`; Markdown a collapsed `<project> — script timings`
block). Its lede says these are end-to-end script times, not a likelihood
cost. One row per current or superseded `script_stages` record, sorted by
script → dataset → run (cold first) → current first → hardware class.
Columns: Script | Dataset | Run | Hardware class | Status | **Script wall time
(s)** | Longest finished stage | Stopped | Stages. The wall time is
`values.wall_s` rounded to 0.1 s (exact value in the tooltip), prefixed `>`
when `script.complete` is false; Longest finished stage names the record's own
largest `values.stages` entry (within that one row; rows are never ranked);
Stopped lists the `stopped_at_cap` / `not_reached` stages or says `complete`;
Stages expands every stage in `stage_status` order with its seconds or its
state, and the untimed gap. Laptop rows appear as `superseded` beside the
current reference-host row of the same key.

**Detail pages.** Each row's › opens that record's detail page on the same
board (`?view=setup&instance=<instance>&record=<record id>`): its runtime values
(including `single_jit_median` / `single_jit_block`), the 12-core estimate,
the breakdown, compile, memory and parity records on the same key
(`likelihood`, `instrument`, `setup_id`, `host_class`, `model_variant`,
`regime`) and the same status — for a superseded row only those tied to the
same run (same `run_id`, or evidence in the same results directory measured
on the same UTC date; never by date proximity), else a "no sibling measurements tied to this run" note — as bars
within each panel (the breakdown panel is the producer's labelled `steps.*`
list; a raw key is folded away only as the unambiguous same-value twin of one
step, the rest sit under a collapsed "All recorded keys"), the producer's node
throughput projection marked **projected** (calls/s, workers and bound; the
η/basis note is not shown), the record's `kind: fit` figure shown inline
(lazy `<img>` from its raw URL at the captured commit; display only, never
copied or judged), class, status, decision, validation, limitations,
configuration, evidence and figure links at the captured commit, and the record's history (every runtime record on
the key). An id that is not in the captured catalogue shows a status line and no
substitute.

## `walltime-validation` v1: full-fit evidence axis

A second evidence axis, produced by autolens_inference and registered as its
own instance row. These are **full-fit** measurements: one sampler run per
record. A per-likelihood `runtime` record is never read as a total-fit
prediction, and a full-fit wall time is never read as a per-likelihood cost.
The [fixture](tests/fixtures/walltime_validation_v1.json) is an executable
example; validation is stdlib-only in `pulse/walltime.py`.

**Envelope** — required: `schema` (`walltime-validation`), `version` (1),
`project` (non-empty), `generated_at` (ISO-8601 UTC), `producer_revision`
(40-hex or `null`), `records`; optional `limitations` (non-empty strings).

**Records** — each with a unique `id` and one record per key (`likelihood
{dataset_type, variant}`, `instrument`, `setup_id`, `host_class`,
`model_variant`, `sampler`, `seed`); a duplicate key is refused. Fields:

- `wall_s`, `implied_ms_per_eval`, `predicted_ms_per_eval`,
  `ratio_measured_over_predicted`, `parallel_efficiency` (relative to the
  1-core row of the same key), `max_log_likelihood`: finite number or `null`.
- `likelihood_evals`, `cores`: non-negative integer or `null`; `seed`:
  non-negative integer.
- `reference_runtime_record_id` (the day-zero `runtime` record compared with),
  `release_pin`, `slurm_job_id`: string or `null`.
- `parity_status` ∈ `match | diverged | not_assessed`.

Additive optional fields (still `@1`; absent is valid, present they are
type-checked): the producer's join of the run to a profiling runtime record —
`implied_s_per_eval` and `profiling_per_call_s` (finite number or `null`);
`profiling_record_id` (the matched `profiling-summary@3` record id),
`profiling_unmatched_reason`, `profiling_per_call_source`, `profiling_status`
(string or `null`); `size_match` (boolean or `null`: whether the run's source
pixels equal the profiling record's size bin); `source_pixels`,
`profiling_source_pixels` (non-negative integer or `null`).

Every derived number is computed and declared by the producer. Pulse renders
the records under **Inference Timings** and computes nothing (see Board); the
instance has no qualification flag, so it raises no "unqualified" item.

## Ingest

1. `GET https://api.github.com/repos/<owner>/<repo>/commits/main` → one 40-hex SHA
   (stdlib `urllib`, 20 s timeout, `User-Agent`, `Authorization: Bearer $GH_TOKEN`
   on API calls only, when set).
2. `GET https://raw.githubusercontent.com/<owner>/<repo>/<sha>/<summary_path>`.
3. Validate; for a `profiling-summary@3` document resolve every `decision_id`
   against `decisions.yaml`; write the receipt; on `ok` also write the snapshot.

`--offline` reads the committed receipt + snapshot and writes nothing. `--from
[INSTANCE=]PATH` reads a local checkout (or the file), reports its `HEAD` and
dirty state (`git status --porcelain`), is labelled "local checkout", and
writes **no** receipt or snapshot.

### Receipt — `receipts/<instance>.json`

```json
{
  "instance": "lens", "repo": "autolens_profiling", "github": "PyAutoLabs/autolens_profiling",
  "branch": "main", "resolved_commit": "<40-hex or null>", "summary_path": "dashboard/summary.json",
  "source": "remote", "fetched_at": "<UTC Z>", "outcome": "ok|invalid|unavailable|unsupported",
  "schema": "profiling-summary", "version": 1, "record_count": 159,
  "errors": [], "cached_from": "<last good snapshot's fetched_at, when outcome != ok; else null>"
}
```

A `profiling-summary@3` receipt also carries `"lifecycle": {"current": N,
"superseded": N, "archived": N}` (the producer's declared counts); receipts of
other schemas keep the shape above.

### Snapshot — `snapshots/<instance>.json`

`{instance, repo, github, summary_path, commit, fetched_at, summary}` — the last
good summary verbatim, with the commit and time it was captured. Written only on
an `ok` read; a failed read leaves it untouched, and the board shows it as
**cached** with its original `commit`, `fetched_at` and the summary's own
`evidence_updated_at`, plus the new receipt's error.

**Carried times.** A receipt or snapshot is rewritten only when something other
than `fetched_at` changes, so `fetched_at` is the time an outcome at a commit
was *first* observed. A nightly refresh against an unchanged project commits
nothing; a new project commit moves both.

## Board

- `dashboard.md` / `dashboard.html`: the project table (Project, Scope,
  Evidence, Last fetch, Coverage, **Integrity**, **Freshness**,
  **Qualification**, Links), then per instance the producer's
  limitations, excluded rows and comparisons by hardware group, each comparison
  linking its two records' evidence at the captured commit and carrying
  `/profiling triage <comparison_key>`. Freshness without a policy is shown as
  "freshness policy unspecified · age N d at fetch <date>" (the HTML adds a live
  "N d today"); a passed `valid_until` reads "stale".
- A v3 instance's status lines add **Lifecycle** (`N current · N superseded ·
  N archived`), and its census item carries the same counts.
- Sections: **Profiling Timings** (`#profiling-timings`; an empty
  `<a id="evidence">` keeps older links landing) and **Inference Timings**
  (`#inference-timings`), each a `<details class="project-group">` per project
  (`#profiling-<project>`, `#inference-<project>`; the label is the registry
  row's first `library_refs` entry, PyAutoFit then PyAutoLens then the rest).
  PyAutoFit's inference group points to the PyAutoInsight board. The v3 table
  and its detail pages are described under the v3 contract above.
- **Every likelihood at a glance** (`#at-a-glance`) and **Gradients**
  (`#gradients`), before and after Profiling Timings; `pulse/gradients.py`. Both
  appear when a v3 instance has a runtime, gradient or property record (or a
  failed run of one); with no gradient record the second says so. One row per
  `pulse.catalogue.row_key` (`pulse/evidence.py`), shared with Likelihood
  Properties. None of the three adds a hidden page.
  - Speed is a current `runtime` record of the `default` variant and `standard`
    regime, from the best class on that device; a tie goes to the set-up whose
    gradient was measured, never to the faster one. A numba CPU speed is
    `estimated_12_core.value_s`. A JAX CPU speed is `per_call_s` with the
    record's `cpus_per_eval`, never divided. Any class but `optimal` is named.
  - Result words follow `fd_status` and `fd_sweep_classes`: a pass is
    **Matches**; else any `mismatch` is **Wrong here**, any `no_plateau` is **Not
    settled**, any `zero` is **Flat steps**; no classes is **Not checked**. When
    CPU and GPU classes differ, the row says so and gives both.
  - "Use a gradient search?" is a fixed translation: Matches → Reasonable to try,
    Wrong here → Not yet, any other result → Not shown to work, no
    record → Unknown.
    Human ruling, 2026-12-22: 'change it to "Not yet" when it isn't smooth'. So when a
    current `smoothness` check of the default likelihood `failed`, on any set-up,
    Reasonable to try becomes Not yet, with "the likelihood is not smooth" beneath; the
    set-up is named if another did not fail. An unclear check changes nothing, nor do
    other answers or the gradient result itself.
  - A record with `points` is as good as its worst point. When only the first point
    fails and every other matches, the result is **Wrong at one point** (likewise Not
    settled, Not smooth, Flat steps or Not finite at one point), with "matches at the
    second point" beneath, and the answer is Not yet, with "it fails at one point"
    beneath. Any other failure keeps its plain word and names the point. A first
    point that matches beside one that was not checked is **Matches at one point**
    and Not shown to work. So Reasonable to try needs every point checked to match.
  - A record that checked fewer points, or could not check one, does not disagree with
    one that did: the row shows the fuller one, and says which device checked the second
    point. If a device tried the second point and could not check it, a match elsewhere
    still reads Not shown to work, with "second point not checked on CPU" beneath.
  - Causes are the producer's, shown as likely: `wrong_gradient` is "wrong gradient",
    `rough_function` "rough likelihood", `high_curvature` "curves too sharply to
    check", `precision_limited` "slope too small to measure" and
    `insufficient_evidence` "cause unclear". The Why column gives them for each point.
  - Superseded gradient records are listed under the table: laptop runs as Laptop
    checks, which the producer never makes current, and the rest as Earlier results.
  - A row's answer uses only its `default` variant at the `standard` size. Other
    records stay in the detailed table, labelled. When the default solver
    replaced theirs (`point_solver_change`), the row reads "Not measured, older
    solver only". `failures` read "Failed: out of memory" and so on.
  - `fd_max_rel_error` is the `h_h2_richardson` error, not the sweep's, so the
    column is headed "older check". Error at each step size is not in the
    contract; the evidence link has it.
- **Likelihood Properties** (`#likelihood-properties`), between Profiling Timings
  and Gradients, and the Stable?, Smooth? and Mock data columns of Every
  likelihood at a glance; `pulse/properties.py`. With no property record the
  section says that nothing has been measured, and has no table.
  - Known probe names: `prior_finite`, `repeatability` and `parameter_limits`
    (Stable?), `smoothness` (Smooth?), `mock_truth` (Mock data), and
    `local_shape` (detailed table only). Any other name is shown as it is under
    "Other checks", in the detailed table only.
  - Result words follow the probe's `status`: `passed` is **Passes**, `failed` is
    **Fails**, `inconclusive` is **Unclear**, `not_measured` is **Not measured** and
    `unsupported` is **Cannot be checked**. At a glance, a pass and a fail read
    Stable / Not stable, Smooth / Not smooth and Agrees / Disagrees. The board
    compares no value with its `tolerance`. It gives the unit of a limit whose
    `threshold_id` it knows (`LIMIT_UNITS`), else the bare limit and its id.
  - Each record is judged on all of a column's checks, and shows its most serious
    status (failed, then inconclusive, not_measured, unsupported, passed) with the
    check it came from. A check the record leaves out counts as not measured, so
    Stable needs all three from one record. The one exception is `parameter_limits`
    with status `unsupported`, which means that no parameter has a finite prior
    limit: Stable? is then judged on the other two, with the line "2 of 2 checks that
    apply", and the check is left out of the unanswered checks. The detailed table
    still says Cannot be checked. A failed `smoothness` probe with
    direction counts reads **Jumps**, else **Rough**, else **Flat**, for the first
    count above 0; an inconclusive one stays Unclear with that finding beneath.
  - With several set-ups, the most serious result is shown and its set-up named.
    One without a result never hides one that has it: it adds a line such as "not
    measured on numba CPU". A stopped run always adds a line.
  - A likelihood with only a property record has a row at a glance and in Likelihood
    Properties, but not in Gradients, whose counts it never changes.
  - `failures` read "faults" and `rejected` reads "declined". `expectation` is shown
    beside the result and never changes it.
  - A row counts as measured only when a check of its default likelihood ran.
  - Every cell names its backend and device, and its class unless `optimal`. Only
    the `default` variant at the `standard` size answers for a row; other records
    stay in the detailed table, labelled.
  - "Compared with last time" sets a current record against the newest
    `superseded` one with the same key and lists each check whose status, `tolerance`
    or `threshold_id` differs.
- **Inference Timings table** (a `walltime-validation` instance): only
  `sampler: nautilus:mass_total[1]` records, Sampler shown as `nautilus`.
  Columns: Dataset type | Model | Instrument | Setup | Hardware class | Lens
  light | **Profiling runtime (s)** | Sampler | Seed | Cores (cores) | **Wall
  (s)** (1 DP) | Likelihood evals (evals) | **Implied time (s / eval)**
  (`implied_s_per_eval`, 5 DP) | ›.
  Profiling runtime is the producer's `profiling_per_call_s` (5 DP) linking to
  `?view=setup&instance=<profiling instance>&record=<profiling_record_id>` when
  that record has a detail page in a captured profiling snapshot (else plain
  text marked "not in captured catalogue"); no match shows — titled with
  `profiling_unmatched_reason`. `size_match` and both source-pixel counts are
  shown on the run page only. The same filters and a results tally sit above
  the table; › opens `?view=run&instance=&record=`, a page with every field of
  the record and its evidence link. Lens light, Sampler and Cores follow the
  same constant-column rule (hidden with a caption while one value spans the
  visible rows); rows sort as above, then by seed. All rounding is display only.
- Detail pages are hidden articles inside `dashboard.html` (Pages publishes one
  page); the board script shows one for `?view=setup|run` and hides the rest.
- Instance marker (what `check` compares to the receipt):
  `<!-- pulse:instance name=<instance> receipt=<resolved commit|none> outcome=<outcome> shown=<snapshot commit|none> -->`.
- `badge.json`: shields endpoint, label `pulse`, message = the state headline.
- `state.json`: the Brain cockpit feed v1 (`PyAutoBrain/board/_state.py`):
  `organ: pulse`, `repo: PyAutoPulse`, `pages_url: https://pyautolabs.github.io/PyAutoPulse/`,
  headline `N project(s) · R records · C cached[ · F failed]`; `updated` moves only
  when the content does.

| Item | Severity |
|---|---|
| latest read `invalid`/`unsupported`, or `unavailable` with no capture | red |
| `unavailable` with a cached capture | yellow |
| `valid_until` passed; or no policy and evidence older than 90 d (presentation only) | yellow |
| valid empty feed ("no measurements") | yellow |
| records the producer marks unqualified | yellow |
| `drifted` comparison, qualified | yellow, with the triage action |
| `drifted` comparison, unqualified (a contextual flag) | info, with the triage action |
| local read; census line | info |

Status: red if any red item, else yellow if any yellow, else green. A drift
item's actions are `{id: triage, kind: prompt, safety: scientific_judgement,
target: "/profiling triage <comparison_key>"}` and a read-only link to the
candidate's evidence at the captured commit.

## Gradient notes (`gradient_notes.yaml`, `schema: 1`)

Hand-written reasons for gradient results. The board infers no cause, so a note
only repeats what its linked record says. `notes` maps a registry instance to a
list of:

- `id`; `likelihood`: `dataset_type` and `variant` (text or a list), and
  optionally `instrument` (text or a list), `device` (`cpu` or `gpu`) and
  `model_variant`. A list of these blocks covers several. A ruling names every
  instrument it covered, so a likelihood added later never inherits it.
- `applies_to_class`: `agree`, `mismatch`, `zero` or `no_plateau`. The note
  applies to a current gradient record only while it has this class, so a new
  measurement drops a note it no longer fits.
- `label` (optional): only `Not smooth`, which replaces "Not settled".
- `note`, `evidence` (https links) and `recorded_on` (a date).
- `cause_known`: `true` only when a linked record establishes the cause for every
  row the note covers, or a human ruling accepts it. The page counts rows under a
  `false` note as not confirmed.
- `second_point` (optional): text or a list of `not_checked`, `matches` and `fails`.
  The note applies only while the record's second point reads so; a record of one
  point is `not_checked`. Without it the note applies to all three.
- `cpu_gpu_gap` (optional): `true` names the note's rows under "CPU and GPU
  disagree".
- `accepted_by_human`: `true` or `false`; `true` also needs `accepted_source`, a
  link to the ruling.

`check` fails on a malformed file. It lists a note that matches no current record
without failing.

## CLI

| Command | Does |
|---|---|
| `check [--offline] [--from …] [--mind PATH]` | body map + registry valid; each instance ingests (online: resolves, fetches, writes the receipt) and validates; each receipt records its snapshot commit; dashboard markers match the receipts; `state.json` meets the Brain contract (validator found at `$PYAUTO_BRAIN`, else beside this organ). Prints `check: OK` / `check: FAIL`. |
| `board [--offline] [--from …] [--mind PATH]` | ingest, then write the four board files. |
| `census [--mind PATH]` | one line per instance from the committed snapshots: records · comparisons · limitations · qualified · integrity · commit. |
| `fetch [--instance K] [--mind PATH]` | ingest + receipt only; exit 1 when a fetch fails. |

## Workflows

- `lint.yml` — ruff, hermetic pytest, `check --offline` (Mind + Brain checked out), lychee.
- `dashboard_refresh.yml` — `repository_dispatch: pulse-refresh`, nightly 03:55 UTC,
  `workflow_dispatch`, push to main on `registry.yaml`/`pulse/**` (commit + push, 3
  attempts, then dispatch `pages_dashboard.yml`), and a no-commit dry run on PRs.
  Main writers share the concurrency group `pulse-main-writers`.
- `pages_dashboard.yml` — publishes `dashboard.html` as `index.html` with `badge.json`
  and `state.json`, after validating the feed with `PyAutoBrain/board/_state.py`.


### Browsing measurement availability

The setup browser lists runtime, breakdown, compilation and memory availability
per model/instrument, then selects one exact evidence run. Runtime evidence is
the deterministic default when available; exact run links open a populated axis
without substituting a different setup. Selecting a device narrows recorded runs,
and a compatible filter persists when changing runs. Counts describe availability,
not scientific comparability or acceptance.

Optional shard `axes` and `axis_devices` metadata supplies the overview. Older
captures fall back to their inline or verified loaded records; device-wide lists
are never treated as an axis/device cross-product. Missing axis summaries remain
explicit and their runs can still be opened. No recorded memory is displayed as
missing evidence, never estimated from another axis.

Optional unbound-finding `discovery.models` entries identify related model
findings; `discovery.shared` identifies shared component/method findings. Both
remain applicability-unverified and separate from exact setup/version bindings.
Findings without discovery metadata remain accessible as uncategorized evidence.
Original evidence links and shard fetches retain the captured commit; local
checkout captures cannot silently fetch remote details.

The browser regression fixture `tests/fixtures/browser_measurements.json` is a
seven-setup subset captured from autolens_profiling commit
`16471e3f6cb7acc1ebe8392af3934821bc254dea`. Its embedded shard bytes and hashes
are unchanged; the catalogue is scoped to those setups for hermetic browser tests.
It includes MGE/rectangular HST runs without reference candidates and without
memory measurements, so empty-memory and useful-runtime behavior are both tested.

Likelihood navigation labels known implementations explicitly as (JAX) or (Numba).
Unspecified implementation variants are omitted from the menu without relabelling
their evidence; existing direct links remain supported. Menu priority is Delaunay,
Rectangular, MGE, KNN, MGE Mass, Sersic, then other families alphabetically.

Sersic retains one plain menu entry when only unclassified latent tools exist;
this does not assign a backend. Known Sersic variants replace that fallback.

## Knowledge pages

`knowledge/` holds reference pages written as decision rules that agents (the
autolens_assistant first) read: the reasoning behind how a number should be
compared, never a human decision. Decisions stay in `decisions/` with their
`decisions.yaml` index. A knowledge page cites the producer's evidence at pinned
commits and is linked from the board where its numbers appear.

## Decision History

`decisions.yaml` indexes human-authored campaign summaries; `decisions/README.md`
defines capture, ownership, record format and supersession. The flat list follows
Results in HTML and Markdown. Both boards can link to one canonical record.
The reader validates IDs, dates, GitHub destinations and owned record metadata;
it never makes a scientific decision. Remote record existence is checked when
publishing the cross-dashboard link, not by offline rendering.

### Designation decisions

An entry with `kind: designation` records the human's choice of setups for one
likelihood, regime and hardware class. Its extra fields are validated only when
the kind is set: `likelihood` (`<dataset_type>/<variant>`), `regime`,
`hardware_class` ∈ `cpu_many_core | gpu_a100 | laptop`, `optimal` (one
canonical `setup_id`), `secondary` (list of distinct canonical `setup_id`s),
`evidence` (non-empty list of record ids), `rule` (one sentence in
dataset-property terms) and `supersedes` (a decision id in the index, or
`null`). `profiling-summary@3` records with `class: optimal` cite these entries
in `decision_id`. The template is in [decisions/README.md](decisions/README.md);
no designation is recorded yet.
