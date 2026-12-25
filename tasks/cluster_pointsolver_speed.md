Migrated-from: https://github.com/PyAutoLabs/PyAutoMind/blob/f21898e042be67afd86cc9c512879b3ad1c9ca9a/draft/research/autolens_profiling/cluster_pointsolver_speed.md
Migrated-at: 2026-10-03

The original task below is retained verbatim. Current scheduling state lives in `campaigns.yaml`; historical `Status` and paths below are provenance, not a second queue. Resolve old Mind paths through `migration.yaml`.

## Check-in 2026-10-04

- VERIFIED: wiki `cluster_pointsolver.md` unchanged since `a5e5d77` (2026-09-27); it still points at the removed Mind draft path (now this file).
- VERIFIED: Mind epics.md now links this file as the cluster epic ledger; no new task issued since the human expansion of 2026-10-01; no open issue/PR or Mind claim.
- Next: pick one bounded phase: observable-overflow invalid-result policy + CI witness (autolens_workspace_test), or a representative-data baseline cell.


## Check-in 2026-10-13

- Campaign review: No campaign wiki/results change or new matching implementation claim found. Representative cluster baseline and observable-overflow policy remain unstarted. Choose one bounded phase; inherited single-source results do not qualify a representative cluster baseline.
- Task next step: Unissued, no claim. Pick one bounded phase per Mind epics.md: observable-overflow invalid-result policy + CI witness, or a representative-data baseline cell.
- Evidence: [project main reviewed at 4db4d988](https://github.com/PyAutoLabs/autolens_profiling/blob/4db4d988e520a82219152743748c3188d485a4ba/wiki/campaigns/measurement_tools.md), [Mind claims at 35281b1d](https://github.com/PyAutoLabs/PyAutoMind/blob/35281b1d/active.md), [full dated review](../checkins/2026-10-13.md). Review date does not refresh measurement dates.
- Availability: project `hpc/sync jobs` returned an empty current queue; `hpc/sync status` timed out after 25 seconds during the output preview. Historical job outcomes, unpulled results and RAL cleanup contents are unverified; no collection or compute was performed.


## Evening check-in — 2026-10-13

Reviewed at 2026-10-13T17:51:40Z. Unissued, no claim. Pick one bounded phase per Mind epics.md: observable-overflow invalid-result policy + CI witness, or a representative-data baseline cell.

[Full campaign/task review](../checkins/2026-10-13-evening.md) records verified
GitHub sources and limits. Current RAL queue was empty; the transfer preview timed
out, so historical jobs and unpulled results remain unverified. Review time does
not refresh measurements or authorize compute. Historical task text is retained.

## Check-in 2026-10-23

- VERIFIED: phase 1 (cluster-scale robust PointSolver settings) MERGED: [autolens_profiling#436](https://github.com/PyAutoLabs/autolens_profiling/issues/436) → [#438](https://github.com/PyAutoLabs/autolens_profiling/pull/438) (`c8c9abb3`, 2026-10-22). Record: [complete/2026/10/cluster-pointsolver-robust-settings.md](https://github.com/PyAutoLabs/PyAutoMind/blob/main/complete/2026/10/cluster-pointsolver-robust-settings.md); ledger: [results/notes/cluster_pointsolver_campaign.md at c8c9abb3](https://github.com/PyAutoLabs/autolens_profiling/blob/c8c9abb30b51698343a15adb767f80c9d4640273/results/notes/cluster_pointsolver_campaign.md).
- Human decision DEFERRED 2026-10-22: the default initial scale stays 1.0″. See the Knowledge block below.
- VERIFIED (RAL `sacct` + log read 2026-10-23): the A2744 pilot leg, job 412573 (`cluster_pointsolver_pilot`, profiling `b39f7ab2`, CPU fp64, `ral`), is **FAILED** after 03:33:07 with MaxRSS 85.5 GB. It completed 16 diagnostic rows. Row 17 (`tight_s1_p0.001`) and the two capacity controls died on LLVM `Cannot allocate memory` / `Failed to materialize symbols`. No JSON, PNG or memory trace was written.
- A2744 ordering (synthetic prior-median model, 7 sources, 3 judged draws, 69 oracle roots): production 1.0″ misses 2/69 (both stress), 0.5″ misses 3, 0.7″ misses 5, 2.0″ misses 8. Truth-bbox extents miss 9–11. This is the opposite ordering to `simple`, so the initial-scale ranking is dataset-dependent.
- RSS attribution (owed follow-up, now done): RSS climbs 8.3 → 39.4 GB over 16 rows while live JAX arrays stay ~0 MB. The growth is retained compiled executables (one 191-component multi-plane solver JIT per row, kept for interleaved timing) plus per-row compile transients (peak 22 → 81.5 GB). The harness must release executables between rows, or run one row per process, before any A2744 full sweep. No resubmission is authorized.
- Next bounded task: the starting-grid / close-member-image Mind draft ([cluster_pointsolver_starting_grid_close_member_image.md](https://github.com/PyAutoLabs/PyAutoMind/blob/main/draft/research/autolens_profiling/cluster_pointsolver_starting_grid_close_member_image.md)) via start_dev. One task, no bulk queue.
- Phase 2 (workspace_test CI witnesses) still has nothing accepted to distil. The old `point_solver_profiling_cells` coverage reconciles onto phase 1's harness (`scripts/cluster/image_plane/robust_settings_sweep.py`) when the next profiling cell is issued; no duplicate cell.
- Follow-up [#439](https://github.com/PyAutoLabs/autolens_profiling/issues/439) → [#440](https://github.com/PyAutoLabs/autolens_profiling/pull/440) MERGED (`03d36c81`, 2026-10-23). Record: [complete/2026/10/cluster-pointsolver-starting-grid.md](https://github.com/PyAutoLabs/PyAutoMind/blob/main/complete/2026/10/cluster-pointsolver-starting-grid.md). The Knowledge block below is refreshed from the ledger appendix at `03d36c81`.
- Human decision TAKEN 2026-10-23 (chat): keep the 1.0″ starting grid, plus the validation check as mitigation. See the Decision section below.
- Next bounded task: spurious-core candidates (`draft/feature/autolens/point_solver_spurious_core_candidates.md`, start_dev in progress), then the workspace validation check.
- Review date does not refresh measurement dates. This check-in authorizes no compute, default change or merge. [Full dated check-in](../checkins/2026-10-23.md).
- Spurious-core candidates ISSUED and SHIPPED 2026-10-23: [PyAutoLens#799](https://github.com/PyAutoLabs/PyAutoLens/issues/799) → [PyAutoLens#800](https://github.com/PyAutoLabs/PyAutoLens/pull/800) (OPEN, `pending-release`, awaiting human `/prm`). It adds `residual_threshold`, which rejects candidates with |β(θ̂) − β| > k · `pixel_scale_precision`. **Human decision 2026-10-23: on by default at k = 10** (the problem is common on cluster models; `None` disables it).
  - Mechanism: the host is a near-critical saddle at the `r_core = 0` members, so the core points have |μ| 0.1–0.3 and the magnification filter cannot remove them.
  - Evidence (laptop CPU fp64, diagnostic): true candidates reach at most 3.58× the precision (viz), 2.21× (`simple`) and 1.075× (1c/1d near-cusp); the core points are at least 38.5×. At k = 10 all 4 viz core points are removed and nothing else changes in 238 cases, and the 1c/1d rows are bit-identical.
  - The rejected rule, a triangle-area consistency check, drops true near-cusp candidates.
  - Not tested: A2744. At precision 0.01 the cut (0.1″) is above the 0.04″ residuals.
  - Default-on checks against the branch: 952 library tests pass; workspace smoke passes (autolens 41 + 2 notebooks, workspace_test 37, euclid 9, HowToLens 50); 6 real-solve workspace_test point-source scripts pass. The filter costs one extra trace of the padded candidates per solve.
  - Side issues filed: [PyAutoGalaxy#658](https://github.com/PyAutoLabs/PyAutoGalaxy/issues/658) (`MassSheet` fails under JAX); [autolens_profiling#445](https://github.com/PyAutoLabs/autolens_profiling/issues/445) (the stale auto-simulated `dataset/cluster/simple` is never regenerated).
- Next: the workspace validation-check draft, then a workspace_test CI witness for the default-on `residual_threshold` (phase 2). One task at a time.

## Knowledge (2026-10-22): phase 1, cluster-scale robust PointSolver settings

**Sources.** [autolens_profiling#436](https://github.com/PyAutoLabs/autolens_profiling/issues/436);
ledger `results/notes/cluster_pointsolver_campaign.md`; sweep JSON
`results/breakdown/cluster/robust_settings_sweep_simple_hpc_ral_cpu_fp64.json` (RAL job 412572,
Xeon 8490H, CPU fp64, profiling `b39f7ab2`, PyAutoLens `c90eceb0`).

**Ground truth.** The oracle is independent of the triangle solver. It samples the multi-plane
lens-equation residual densely, Newton-polishes each basin and certifies roots below 1e-10″
residual and 1e-6″ stability. It is calibrated to 2.84e-8″ on the 1a closed-form quad and the
1c/1d near-cusp fixture.

**Result (`simple`, 13 components, 3 planes, 2 sources, 101 draws).** No setting is admissible.
Production-extent rows cover 306/306 prior roots and miss 2–6 of 300 stress roots. Every miss
is a close high-|μ| pair, 0.33–0.76″ apart, on stress draws 53, 73 and 81 (one pair straddles
the radial critical curve). Initial scale 0.5″/0.7″ misses 2 at 0.78×/0.75× the control's
speed. The production 1.0″ misses 5 (5.29 ms per warmed two-source solve) and 2.0″ misses 6
(1.30×). Precision 0.01 vs 0.001, `MAX_CONTAINING_SIZE` 20/40/60 and backend
(NumPy/JIT/vmap) do not change coverage. The uncapped containing count reaches at most 7, so
there is no overflow at cap 20. Eager JAX is unusable (projected row wall over cap). Truth-bbox
extents miss 49–63 stress roots because the images move with the model. Peak RSS 4.3 GB.

**Verdict.** DEFERRED (human, 2026-10-22). The 2-miss, ~0.77×-speed 0.5″/0.7″ start vs the
5-miss 1.0″ production control is re-decided after the starting-grid draft and the A2744 pull.
No default was changed; 0.5″ is the working answer if the choice is forced earlier.

**Follow-up (#439, 2026-10-23).** A2744 pilot job 412573 pulled: FAILED after 16 diagnostic
rows on LLVM `Cannot allocate memory` (RSS 8.3 → 39.4 GB, live arrays ~0: retained executables
+ compile transients; harness fix `--release-executables`). On that synthetic 3-draw A2744 model
1.0″ misses fewest (2/69), the opposite of `simple`. On the autolens_visualization cluster model
the workspace 1.0″ grid loses `point_0`'s central image 0.39″ from `main_1`'s core, and so does
every scale down to 0.3″; only 0.2″ finds it, and 0.2″ still misses 3/108 roots. Finer is not
monotonically safer, and no single-separation rule holds ("scale ≲ sep/1.06" contradicted).
Recommendation: keep 1.0″ and add a validation check (observed image without a solved
counterpart → local fine re-solve; drop high-residual candidates). Laptop rows, diagnostic timings.

**Open.** The human's deferred decision (both inputs now in hand); the two Mind drafts
(workspace validation check; spurious candidates at `r_core = 0` member cores). The human's
Pulse profiling programme may revisit this goal.

## Decision 2026-10-23 (human)

**Keep the 1.0″ starting grid as the production default.** The human took this decision in chat on
2026-10-23, closing the phase-1 decision DEFERRED on 2026-10-22. Canonical record:
[decisions/cluster-pointsolver-starting-grid.md](../decisions/cluster-pointsolver-starting-grid.md).

Evidence (profiling ledger [at `03d36c81`](https://github.com/PyAutoLabs/autolens_profiling/blob/03d36c810b2a4f7d31342d9a75f46cd7fe10f43a/results/notes/cluster_pointsolver_campaign.md)):

- Phase 1 `simple` sweep (RAL job 412572, Xeon 8490H, CPU fp64): 0.5″/0.7″ miss 2 and 1.0″ misses 5
  of 300 stress roots ([#438](https://github.com/PyAutoLabs/autolens_profiling/pull/438); Mind
  [cluster-pointsolver-robust-settings.md](https://github.com/PyAutoLabs/PyAutoMind/blob/main/complete/2026/10/cluster-pointsolver-robust-settings.md)).
- A2744 pilot (RAL job 412573, pulled 2026-10-23, FAILED after 16 rows): 1.0″ misses fewest, 2/69.
- Starting-grid follow-up ([#439](https://github.com/PyAutoLabs/autolens_profiling/issues/439) →
  [#440](https://github.com/PyAutoLabs/autolens_profiling/pull/440), merged `03d36c81`; Mind
  [cluster-pointsolver-starting-grid.md](https://github.com/PyAutoLabs/PyAutoMind/blob/main/complete/2026/10/cluster-pointsolver-starting-grid.md)): the workspace
  1.0″ grid loses the viz model's central image 0.39″ from `main_1`, but so do 0.7–0.3″; only 0.2″
  finds it and still misses 3/108. Finer is not monotonically safer, no separation rule holds, and
  the solver returns spurious candidates on `r_core = 0` member cores.

Mitigation adopted: the validation check (Mind draft
`draft/feature/autolens_workspace/cluster_point_solver_validation_check.md`, unissued). Next: the
spurious-core candidates library task (`draft/feature/autolens/point_solver_spurious_core_candidates.md`,
start_dev in progress). This record changes no library or workspace default.


## Check-in 2026-11-06

- Status: active.
- spurious-core shipped (PyAutoLens#800, default residual_threshold 10.0, 2026-10-23) plus the point-solver guide (PyAutoLens#801, autolens_workspace#600/#601, HowToLens#101). Next bounded task: the workspace validation check (Mind draft draft/feature/autolens_workspace/cluster_point_solver_validation_check.md, not started).
- [Full dated review](../checkins/2026-11-06.md). Review time doesn't refresh measurement dates, and the check-in authorizes no compute, default change, release or merge.

## Knowledge (2026-12-23): certified solver run times with local refinement, CPU and A100

**Sources.** [PyAutoLens#969](https://github.com/PyAutoLabs/PyAutoLens/issues/969) (closed; tables, conditions and
limits in its comments), Mind record `complete/2026/12/certified-solve-speed.md`. RAL jobs 425138, 425139 (A100 80 GB)
and 425143 (12 CPUs, shared node), 2026-12-22, fp64, library mains with
[PyAutoLens#966](https://github.com/PyAutoLabs/PyAutoLens/pull/966) (`refine_levels=16`). Diagnostic timings, not
profiling rows: they are not in `autolens_profiling` and do not qualify a baseline.

| Image-plane likelihood | A100, one model | A100, best batch, per model | 12 CPUs | 1 CPU |
|---|---|---|---|---|
| Pandora, 7 families | 8.7 ms | 2.6 ms (64) | 0.25 s | 0.52 s |
| MACS J0416, 8 families | 19 ms | 12.6 ms (16) | 1.05 s | 2.8 s |
| MACS J0416, 88 families | 0.118 s | 0.116 s (2) | 7.6 s | not run |

- **Refinement** adds 17-23 % per single-model call on the A100 and 6-16 % on 12 CPUs, and clears every flag at the
  published models. No unflagged family changed or became flagged.
- **Where a CPU call goes.** The solver alone takes 0.135 s of Pandora's 0.247 s, 0.77 s of MACS 8's 1.05 s, and
  essentially all of MACS 88's 7.6 s.
- **Compile time** is outside the solver (3-7 s alone, 152-281 s for the full MACS 88 likelihood). That fix is a
  library task: [PyAutoLens#972](https://github.com/PyAutoLabs/PyAutoLens/issues/972).

**Human rulings.** 2026-12-23: no cheaper solver settings while sampling; further speed-ups of the certified solver
belong to this campaign. 2026-12-12, still standing: no warm starts from the previous model's images, no hybrid local
searches, no Lenstool-style local search (it misses images). Any speed-up keeps every flag honest: an unproven solve
stays flagged.

**Candidates (untested hypotheses, one bounded phase at a time).**
1. Profile the certified solve at 88 families by stage (search, finish, refinement) on the A100 and CPU. Batching two
   models gave no gain there, so find what limits it before changing anything.
2. Measure node throughput with one core per model. If one-core times scaled perfectly over 236 cores, a CPU node would
   roughly match one A100 on Pandora and MACS 8; the scaling is not measured.
3. Re-time all three cases once PyAutoLens#972 merges, since it may also shorten the part of a call outside the solver.

**Not measured.** The calls a real fit needs, sampler overhead, models far from the published ones (batches were 1 %
prior draws), and a one-core MACS 88 call.

## Knowledge (2026-12-04): certified point solver research (point_solver_robust)

**Sources.** All evidence is in autolens_profiling at
[`b2edc8e6`](https://github.com/PyAutoLabs/autolens_profiling/tree/b2edc8e6) (merged by
[autolens_profiling#543](https://github.com/PyAutoLabs/autolens_profiling/pull/543), issue #542). Below, `R/` is
`results/cluster/image_plane/point_solver/` and `S/` is `scripts/cluster/image_plane/point_solver/` at that commit.
Start at `R/README.md` (what is where, how to reproduce, what is not committed); library commit per result in
`R/REVISIONS.md` (PyAutoGalaxy 5a2968f7, bf4d9552, 14c0f8ea and later, 67fcc7fc for the final run); campaign ledger
`wiki/campaigns/cluster/image_plane/point_solver_robust_ledger.md`. Research ran 2026-11-28 to 2026-12-03 on the
laptop CPU (fp64) and RAL (`ral` CPU partition; one A100 for timing). Origin: Mind draft
`draft/research/autolens_profiling/cluster_point_solver_optimal_setup.md` and autolens_workspace#704. Library port:
`al.CertifiedPointSolver`, [PyAutoLens#909](https://github.com/PyAutoLabs/PyAutoLens/issues/909) (open).

**Ground truth.** Three references, each independent of the solver in a different way:
- the lattice oracle (`scripts/cluster/image_plane/_oracle.py`, dense lattice plus Newton; `S/truth*.py`), and in the
  final run the same oracle on the library tracer (`R/truth/libtruth_67fcc7fc/`);
- the uncapped NumPy certified solver at 0.001″ (`S/prototype/solver_certified.py`). It shares the NFW bound tables
  with the JAX solver, so it is not independent on NFW sets;
- planted images: choose the image, compute its source, check the solver returns it. This shares only the
  deflection code.

Matching is one-to-one (Hungarian, 0.01″; 0.001″ against NumPy). Only images with |mu| > 0.1 inside the field box
count. Source positions are frozen to committed files (`R/truth/`, `R/truth/sources/`). A loader raises if a
regenerated position moves by more than 1e-6″: a moved library once shifted open-fold sources by 1e-8″ to 2e-7″,
and the loader silently dropped 167 problems. `S/check_witness.py` loads all 40 sets and checks this.

**Why the triangle solver loses images.** It keeps a triangle only if the source lies inside the straight-edged
triangle through its three traced corners. That is exact only where the lens map is linear across the triangle,
which fails beside a small member galaxy. An image 0.39″ from a member of the 13-profile visualization cluster is
lost at step 0 on the 1.0″ and 0.5″ grids. Padding (`neighbor_degree`) never recovers a dropped triangle. Loss is
not monotonic in grid scale. The JAX path also truncates each step to the first 20 kept triangles by index
(`MAX_CONTAINING_SIZE`) with no flag.

**Result: baseline losses** (`R/validation_summary.md`, `R/baseline_table.txt`). Library triangle solver at
production scale (1.0″ clusters, 0.2″ galaxies): 72 of 697 images lost on the five tuning sets (galaxy, galaxy +
subhalo, `simple`, the 13-profile cluster, Pandora). On 13 unseen sets it loses 562 of 4,129. At fine scale (0.25″ /
0.05″) it still loses 252 of 4,129. External codes (`R/external/SUMMARY.md`): Lenstool, glafic2 and lenstronomy
lose images on the cluster sets at every setting tried, except glafic on dPIE-only sets. On real A2744: Lenstool
19/330 at nombre 301, glafic 3/330 at 1.0/6, lenstronomy 5/97 at 0.25″. The losses fall with the grid.

**Result: the certified algorithm.** Branch and bound from a coarse lattice that covers the field box. A cell is
discarded only when a bound on the deflection field proves the source cannot map into it. Each final cell must be
proven to hold exactly one image (a Krawczyk ball test around the Newton point), proven empty, or proven faint
(|mu| < 0.1 throughout). Otherwise it raises a flag: `unresolved`, `overflow` (more kept cells than static slots),
or `refused` (an unsupported model). Scope: one massive lens plane (any number of source redshifts behind it),
fp64, and the seven profile classes the cluster workspace uses:
- isothermal sphere and ellipsoid;
- external shear;
- spherical and elliptical dPIE, with and without a core;
- spherical NFW (five classes);
- elliptical NFW with q ≥ 0.2.

Only the sphere and shear bounds are closed form. The others are tabulated sampled maxima with 1 to 2 % safety
factors: tested hard, not proved. Final frozen setting `K128_s0.01_ck_sr4_mf0.1_p5_pc_kc_fc_co_slR7_rp4-4-6-20`:
- 2″ starting lattice on clusters, cells refined to 0.01″;
- a member-centre test that proves cells beside zero-core centres empty;
- proven-faint cells dropped;
- slot rule R7: 128 slots, or 512 above 45 elliptical dPIEs;
- polar Newton repair about zero-core centres.

Fallback for a flagged solve: `K256_s0.0025_…` (slots doubled, stop scale / 4).

**Result: the final run** (`ral1`, PyAutoGalaxy 67fcc7fc, RAL arrays 419804 and 419932; `R/ral1/SUMMARY.md`).
- Coverage: 40 sets, 6,514 problems, every set in full.
- Oracle and NumPy: oracle lost 0, silent 0, spurious 0. Against NumPy (2,705 problems: every flagged, every
  acted-on, plus random) lost 0, extra 0.
- Flags: 335 flagged before the fallback, 30 of them the refused two-plane set; 120 still flagged after it.
- Planted images: lost only in flagged solves, silent 0 everywhere.
- Against the new library-tracer oracle (16 sets, 4,701 images): two roots differ by 1–2e-6″ on one model. The
  cause is the prototype's ellipticity clip at |ell_comps| 1e-5 (the library has none), a model-definition
  difference.
- Every count is identical to phases 7 and 8, set by set.

Two independent adversarial reviews (`R/review/review_jax_phase4.md`, `R/review2_summary.md`):
- The first found two silent-loss defects the test sets had missed (the lattice did not cover the field box; no
  parameter-domain check). Both were fixed in phase 5 and validated: 4,723 in-field images, 0 lost; 12,000 edge
  plants, 0 lost.
- The second produced no silent loss. Its one real finding, the elliptical NFW kernel-error allowance 1.2× too small
  on the compiled path, was fixed (factor 64 → 512) and re-validated with 0 differences. That allowance is measured,
  not proved, and depends on the compiler.

`jax.grad` of an image position matches finite differences to relative 1e-10 (implicit-function step).

**Result: cost.** All figures are per source, one source / all of a case's sources, fp64, against the library
`PointSolver` at its production scale.

A100, ral1 job 419806 (`R/ral1/timing_a100/timing_phase8.json`), forward only, 5 warm-ups and the median of 20 calls:

| case | certified (ms) | library (ms) | certified compile | library compile |
|---|---|---|---|---|
| galaxy, 60 sources | 2.6 / 0.07 | 1.6 / 0.03 | 10 s | 7 s |
| 13-profile cluster | 3.7 / 2.0 | 7.4 / 3.5 | 18 s | 21–24 s |
| Pandora, 191 profiles | 4.7 / 0.92 | 3.9 / 0.67 | 18 s | 250 s |
| elliptical cluster | 5.5 / 2.8 | 9.6 / 4.8 | 24 s | 32–38 s |
| SMACS-like, 47 ell. dPIE | 3.1 / 1.9 | 28 / 14 | 8 s | 206–227 s |
| A2744, 192 ell. dPIE | 4.8 / 3.2 | 121 / 64 | 8 s | 1,433–1,750 s |
| NFW cluster, 46 profiles | 6.3 / 3.8 | 35 / 17 | 32–34 s | 290–324 s |
| NFW A2744, 192 profiles | 6.1 / 5.8 | 118 / 59 | 28–174 s | 1,485–1,647 s |

On a GPU the certified solver costs 3 to 6 ms per source whatever the cluster's size. It is 2 to 25× faster than
the library on clusters, whose cost grows with the number of profiles. The library is 1.2 to 2.5× faster on a
galaxy and on Pandora.

Laptop CPU, phase 8 (`R/phase8_summary.md`, load 1.6 to 2.0), the certified solver is slower on every case:
- galaxy: 16 to 21×;
- small and mid-size clusters: 4 to 7×;
- the 192-profile models: 1.3 to 2.3×.

The library takes 200 to 760 s to compile the three largest models on the CPU; the certified solver takes 5 to 26 s.
A JAX persistent compile cache cuts a fresh process's compile from 661 s to 170 s on the NFW cluster set
(`R/ral1/cache/`). The external-code timing pilot is not quotable. The one-node RAL CPU timing of all codes
(job 419805) had not run at this commit.

**Tried and failed (do not repeat).**
- **Tolerant keep rules from traced samples alone.** Pandora needs f ≈ 0.43, kept triangles rise 5–9 → 27–209, and
  without a Newton finish there are hundreds of spurious and duplicate images. Any sample-only curvature estimate
  shares the blind spot it is meant to fix.
- **More padding.** `neighbor_degree` 2 and 3 recover none of the misses.
- **Finer triangle grids.** They still lose 252 of 4,129, at 15 to 150× the step-0 evaluations.
- **Seed heuristics** (lattice seeds, or rings round profile centres, plus Newton). Tuned on the tuning sets, then
  lost 12 % and 5–10 % on unseen sets (`R/seed_family_summary.md`).
- **Curvature bounded at the nearest distance** instead of a monotone envelope over r ≥ d. It fails on cored
  profiles: 180 violations in 3,600 triangles.
- **Stopping refinement at 0.1″ or 0.03″.** It loses subhalo images.
- **Accepting a converged Newton cell without a uniqueness proof.** It lost an image silently to a neighbour root
  0.009″ away; every JAX result before 2026-11-29 00:49 is void.
- **Ignoring unresolved cells beside zero-core centres** on a |mu| ~ r/b heuristic. It missed real losses; only the
  plain flag is safe.
- **More slots to clear unresolved flags.** 1,024 slots cleared 0 of 118; two more refinement levels is the fallback
  that works.
- **The member-centre test on every cell.** It costs 40 to 80× on a galaxy; run it on kept cells with a radial
  pre-test.
- **The library tracer as the JAX solver's deflection backend.** It did not compile on Pandora in 15 minutes (189k
  jaxpr equations against 4k for stacked parameters).
- **A static slot count as a proxy for the slot need.** R7 sends heavy few-member models to 128 slots (extra flags,
  never a loss) and realistic catalogues to 512 where 256 would do. What decides it is the heaviest few members.

**Verdict.** No library or workspace default has changed at this commit.

Recommended cluster default for the PyAutoLens II paper (human's milestone 1): the certified solver at the frozen
setting, with repair on. In modelling, re-solve a flagged model once with the fallback, outside the vmapped
likelihood: under `vmap` both branches run, at 3.2× the cost. If it is still flagged, use the images and count it;
expect 2 to 6 % of cluster models flagged before the fallback. Treat a refused model as a failed likelihood
evaluation.

At galaxy scale the triangle solver stays the default, with the certified solver as the check.

The human agreed on 2026-11-30 that one algorithm serves both tiers:
- the certified tier treats a flag as "not certified" and escalates;
- the default tier returns the images and reports the flag.

**Open.**
- **Multi-plane and many-source-redshift solving.** Deferred by the human until after milestone 1, and explicitly
  owed. Mass in a second plane is refused (30 of 30). The bound needs first-derivative bounds for every earlier
  plane. A full cluster of 60 to 90 sources under `vmap` is untested.
- **The NFW centre is the weak point.** Only a C0 bound holds on the cell holding the logarithmic cusp, so sources
  near the centre's own source position flag. This is rare on clusters with a BCG and occurs at galaxy scale. A
  bright image within ~1e-4″ of an NFW centre can be lost in a flagged solve (2 planted cases). An NFW-centre
  proven-faint class is costed at about a day.
- **The galaxy-scale cost of the member-centre test.** An angular restriction of the ellipsoid curve to the cell is
  the untried candidate.
- **Profiles with no bound:** power law, Gaussian, MGE and others.
- **The bounds are sampled maxima,** not proofs. Two independent attacks have failed to break them.
- **For the port** (PyAutoLens#909):
  - screen Newton points at NFW centres (review 2, R1);
  - re-measure the kernel-error allowance on the library's compile path (`S/test_nfw_kernel_compiled.py`);
  - choose one refusal behaviour for q < 0.2;
  - follow the library, with no lower ellipticity clip.
- **Library, not used by the solver:** elliptical NFW `convergence_2d_from` and `shear_yx_2d_from` are frozen within
  1e-6 r_s of the centre (up to 50 % wrong at 1e-12 r_s). Filed as Mind
  `draft/bug/autogalaxy/nfw_convergence_shear_centre_clip.md`.
- **The one-node CPU timing against the external codes** (RAL job 419805) is to follow as an autolens_profiling PR.

## Acceptance criteria for a point-solver speed-up (2026-12-04)

A change that touches the point solver (a new solver, a new setting, a cheaper bound, a new backend, a new profile
family) is accepted only if it meets all of these. Paths are as in the Knowledge block above.

1. **Truth.** Score against the lattice oracle (`scripts/cluster/image_plane/_oracle.py`, truth in `R/truth/`) and
   the uncapped NumPy certified solver, plus planted images wherever the NumPy reference shares the bounds under
   test. Never score against the triangle solver at a finer grid. Settle disagreements between references one by
   one with a dense local search (`S/adjudicate_validation.py`). Compute magnification with an exact Jacobian
   beside singular centres: the oracle's finite-difference Jacobian is wrong there.
2. **Completeness.** Count images with |mu| > 0.1 inside the field lost, after one-to-one matching. Pass: 0 lost on
   the 40 sets in full (6,514 problems; `python S/ral1_run.py val <set>` for each set). This includes 0 lost against
   NumPy on every flagged and acted-on problem plus a seeded random sample.
3. **No silent loss.** 0 images lost in solves that raised no flag, on the sets and in planted checks. A solve that
   may be incomplete must flag. Report the flag rate per set and the fallback clear rate. The rates to beat are
   335 of 6,514 flagged before the fallback and 120 after (`R/ral1/SUMMARY.md`); a higher rate is a regression to
   justify.
4. **No spurious or duplicate images.** 0 of each. Every returned image maps to its source within 1e-8″. No images
   for sources just outside fold and cusp caustics (the `open_fold` sets).
5. **Frozen validation.** Choose settings, static sizes included, on the five tuning sets only. Write them down,
   then run them unchanged on every other set. A setting chosen or changed after seeing other results is
   re-validated on fresh draws with new seeds.
6. **Property tests.** 0 exact-model violations in `S/test_bounds_jax.py`, `S/test_cut_jax.py`,
   `S/test_faint_jax.py`, `S/test_elliptical.py`, `S/test_nfw_elliptical.py`, `S/test_nfw_elliptical_jac.py` and
   `S/test_review_fixes.py`. Re-run them whenever a bound, the member-centre test or the faint class changes. A new
   bound needs its own property test first. A measured allowance (the kernel-error term) is re-measured on the
   compile path actually used (`S/test_nfw_kernel_compiled.py`).
7. **Independent review.** A new bound, profile family or discard rule gets an adversarial review by a model that
   has not seen the author's reasoning, before it becomes a default. The first review found two silent-loss defects
   that 4,700 test images had not.
8. **Cost as a vector.** Report:
   - static cost (slots, evaluations);
   - compile time;
   - warm time per source for one source and for all sources;
   - on the galaxy, the 13-profile cluster, Pandora and at least one 192-profile model;
   - with the library solver timed as a control in the same block (`S/time_phase8.py`; `S/ral1_run.py timing` on
     the A100).

   The numbers to beat are the A100 and phase 8 tables above. A speed-up on one case that slows another is reported
   as both.
9. **Gradients.** `jax.grad` of image positions matches central finite differences (relative 1e-10 today).
10. **Scope stated.** State lens planes, profile families, precision (fp64 only so far), field box and what is
    refused. "0 lost in N images" is not "cannot lose".
11. **Provenance.** Record the PyAutoGalaxy, PyAutoArray and PyAutoLens revisions. Freeze source positions to the
    committed files, where a mismatch above 1e-6″ must raise. Report the number of problems actually loaded per set
    (`S/check_witness.py`).

## Measurement contract additions (2026-12-04)

These extend the "Measurement contract" list in the original task below (kept verbatim there).


- The correctness gate for anything that touches the point solver is "Acceptance criteria for a point-solver
  speed-up (2026-12-04)" above. A speed claim that does not pass it is diagnostic only.
- Truth for image completeness is the lattice oracle cross-checked by the uncapped certified solver and planted
  images, never the triangle solver at a finer grid.
- Point-solver timings are quoted only from one block that also times the library solver as a control, with the
  machine load recorded. Figures from different blocks, machines or loads are not compared; GPU and one-core CPU
  figures are never set side by side as a speed-up.

---

# Cluster PointSolver — robustness, analysis settings and performance

Type: research
Target: autolens_profiling
Repos:
- autolens_profiling
- autolens_workspace_test
- PyAutoLens
- PyAutoArray
- PyAutoGalaxy
Themes:
- cluster
- point-source
- profiling
- jax
Difficulty: large
Autonomy: supervised
Priority: normal
Status: formalised
Consequence: judge
Review-minutes: 20
Unattended: ready
Epic: cluster-pointsolver-speed
Filed: 2026-09-26
Parent-record: complete/2026/09/point-source-cpu-p3.md

## Status and ownership — approved 2026-10-01

Canonical planning ledger for epic `cluster-pointsolver-speed` (identifier
retained; display title broadened). `autolens_profiling` is the execution/evidence
home for both “make autolens fast” and “which settings make the analysis robust”.
This expands the unstarted cluster speed campaign; it does not restart completed
single-source work. The profiling repo's `wiki/campaigns/cluster_pointsolver.md`
is the earlier speed-only survey, to be reconciled when the first campaign task
starts; this Mind contract governs the newly approved scope in the meantime.

Transferred from Source & Cluster arc:
- `draft/bug/autolens/point_solver_error_bisect_health.md`: remaining phase-1
  overflow, accuracy/identity and regression obligations, historical-bisect
  limitation disposition. Completed 1a–1d records remain in their original arc.
- `draft/research/autolens_profiling/point_solver_profiling_cells.md`: old phase-2
  coverage gaps, reconciled with current profiling taxonomy and the already
  completed single-source campaign before any issue is filed.
- Forward ShapeSolver rehabilitation/retirement and its finite-source convergence
  tests from arc phase 6. Primary pixel-based area magnification stays in the arc.

No task in this programme is issued by this transfer. Issue ONE bounded task at
a time as its predecessor nears shipping; not the umbrella and not a bulk queue.

## Working contract

1. **Robustness/settings evidence belongs in autolens_profiling.** Measure initial
   grid scale, extent, target precision, capacity, backend/dtype and applicable
   source/redshift regimes against independent numerical references. Publish the
   supported settings and their tested domain, unresolved outcomes, cost and
   provenance together. Shared library repairs remain general, not cluster-only.
2. **Numerical integration guarantees belong in autolens_workspace_test.** Distil
   every accepted repair/settings claim into bounded reproducible regressions:
   positions, per-image coverage, overflow, unresolved multiplicity, eager/JIT/vmap
   and registered-tracer/gradient behavior where affected. Name and wire a CI lane:
   cheap deterministic witnesses in required PR smoke; expensive coverage in the
   scheduled/release suite. A standalone opt-in diagnostic with no CI consumer is
   not completion of this regression obligation. Existing 1c/1d cells remain
   historical evidence in workspace_test; do not move or duplicate them wholesale.
3. **Performance measurement can begin before all repairs finish.** Label failing
   cases diagnostic/invalid and retain their timings, but exclude them from
   accepted speed-up and robust-settings claims. Matching the old likelihood is
   insufficient: require independent accuracy/coverage, no silent truncation and
   relevant derivative/batch checks before accepting an optimisation. Record
   compile, first-call and warmed costs separately on pinned hardware.
4. **Finite acceptance target.** Specify supported workloads/tolerances first;
   detect overflow, establish per-image accuracy/coverage, expose unresolved cases,
   and verify backend behavior. Do not use “trusted everywhere” as an unbounded
   exit condition or silently change scientific tolerances to win speed.
5. **Handoffs.** Profiling evidence → bounded library repair → CI regression →
   settings recommendation. Downstream Source & Cluster tasks depend on the
   concrete capability they use, not completion of this whole programme.

## Next task selection and workstreams

Next production candidate: observable containment-overflow contract under eager,
JIT and vmap, including caller invalid-result behavior and CI witnesses. Recheck
claims and approve the API design through start_dev before issuing it. The earlier
streaming #600 Array claim has closed; that is not a standing conflict waiver.
Representative cluster data and baseline profiling below can be scoped without
waiting for every accuracy question; failing configurations remain labelled.

Accuracy/identity work uses 1c/1d's counterexamples: three non-converged false
accepts from the local correction screen; adding convergence loses closest-cusp
coverage. Investigate safeguarded refinement/nonlinear error control, not another
unqualified distance/residual rule. Forward ShapeSolver work requires its own
bounded current-code audit, backend dispatch, per-image area/convergence evidence
and CI tests, or an explicit retirement decision. Preserve the old phase-6
requirement to compare any promoted forward implementation with independent
simulated area truth/pixel-based results; it no longer blocks the primary API.

Completed evidence: `complete/2026/09/point-solver-error-audit.md`,
`complete/2026/09/point-solver-padding-backend.md`,
`complete/2026/10/point-solver-duplicate-policy.md`,
`complete/2026/10/point-solver-image-accuracy.md`.

## User-approved expansion (verbatim)

Ok  I agreem autolens_profiling is evolving into "make autolens fast" but also "these are the settings I need to ensure the analysis is robust" so this work is also more and more belonging there, albeit we need numerical integration tests in autolens_workspace_test which ensure this all makes it way into CI. Update accordingly and then wrap up

## User request (verbatim)

Lets push through all work on single source, working in autolens_profiling/scritps/point_source, we will do cluster use case as as eparate epic so maybe move this as part of an intake that will do that whole thing starting from working out the data and likelihood_breakdown.

## Profiling workstream — cluster data and a released-code baseline

No lever is ranked until this exists. Deliverables:

1. **Work out the cluster data.** Pick one or more representative cluster datasets and justify them
   against real cluster modelling in `@autolens_workspace` (`scripts/cluster/`). For each, record:
   - the number of sources and source planes / redshifts;
   - the number of multiple images per source;
   - the lens model components (BCG, cluster-scale halo(s), member galaxies — profile types and
     counts, e.g. dPIE / NFW);
   - the solver grid (extent, `pixel_scale_precision`) production cluster fits actually use.

   The current profiling case (`dataset/cluster/simple`, gitignored and auto-simulated: 13 mass
   components, 3 planes, 2 sources) is a starting point, not a verdict.
2. **Audit and refresh `@autolens_profiling` `scripts/cluster/likelihood_breakdown/`.**
   `image_plane.py` and `source_plane.py` both exist; check them against the point-source
   instrument (`scripts/point_source/likelihood_breakdown/` plus the shared
   `scripts/misc/likelihood_breakdown/{timing,provenance,_profile_cli}.py`). Then bring them to the
   campaign measurement contract:
   - fused production likelihood control;
   - separated compile vs first vs warmed timings;
   - interleaved medians + CI;
   - `source_revisions`, thread environment, XLA memory and FLOPs recorded;
   - a per-step / per-component split (step 0 vs refinement, deflections vs bookkeeping, per
     source).
   - **Precision caveat:** the current cell runs `pixel_scale_precision=0.01` (to keep compile at
     minutes), not production `0.001`. Measure both, or justify the choice explicitly.
3. **Baseline on released code** (2026.9.26.1 or later, which carries point-source p2 + p3) on a
   pinned RAL CPU node (Xeon 8490H, `--nodelist`; check `sinfo` first), with an A100 row. Update
   the README dashboards. Record the per-step wall-time split, which then ranks phase 2+.

## Carried evidence (from point-source p1–p3; records `complete/2026/09/point-source-cpu-p{1,2,3}.md`, ledger `autolens_profiling/results/notes/point_source_cpu_campaign.md`)

- **Two-source cluster solved likelihood, per phase:**
  - p1 RAL baseline (Xeon 8490H): fused plain 128.05 ms, fused solved 134.52 ms, per-source solves
    110 / 115 ms. Per-source solves exceed the fused call, a fusion-boundary effect.
  - p2 vertex-dedup removal (RAL job 350582, EPYC 7763): 155.22 → 78.32 ms (1.98×). The control is
    +15–20 % from the host alone, so pin the node.
  - p3 static step-0 lattice (RAL job 350636, Xeon 8490H pinned): 47.36 → 9.085 ms (5.21×); 3.9–4.5×
    with constant folding on.
  - FLOPs: 184.2M → 139.4M → 39.5M.
  - XLA temp memory: 91.6 → 22.6 MB (A100 42.1 → 6.35 MB).
- **Lattice:** the 200×200 @ 0.7″ cluster step-0 lattice now deflects **46 516 of 276 507** unique
  vertices.
- **Where the cost is now (FLOP estimate, not measured):** deflections of the 13-component lens
  dominate every cluster step. Step 0 is ≈ 51 % of cluster FLOPs.
- **Lever: dPIE/NFW deflection cost.** This is likely a PyAutoGalaxy phase, separately scoped.
  `@autolens_profiling` `scripts/lens/deflections/` is **NumPy-only** and has **no dPIE spec**, so a
  JAX deflection cell with dPIE/NFW specs is a prerequisite for measuring it.
- **Lever: grid-extent guidance.** Stronger at cluster scale, where it acts on the ≈ 51 % step-0
  share plus containment. It needs image-completeness evidence across a prior, with each extent
  reported as its own configuration and never substituted into a speed row.
- **Unmeasured control:** direct deflections on the full 276 507-point cluster input. The old
  "cluster solve is at its deflection bound" claim was extrapolated, not measured.
- **Single-source phase 4a** (solver-config sweep: initial scale × precision,
  `MAX_CONTAINING_SIZE`, extent) may produce methods or findings reusable here. Read its ledger
  section before planning phase 2.

## Measurement contract

This inherits the point-source campaign contract (phase-4 prompt, "Campaign contract (2026-09-19)"):
- exact revisions recorded;
- interleaved A/B on identical hardware with distinct function objects + `jax.clear_caches()`;
- a fused production control;
- a correctness gate before any speed claim: bit-identical likelihood, solved positions,
  multi-source / multiplane coverage, JVP / vmap parity;
- negative results recorded;
- one bounded phase per issue and PR.

## Later performance candidates (re-rank after the baseline)

2. Deflection-cost lever (JAX dPIE/NFW deflection cell first; PyAutoGalaxy change separately scoped).
3. Cluster grid-extent guidance with completeness evidence.
4. Whatever the phase-1 split exposes (per-source batching, multiplane bookkeeping, capacity).
