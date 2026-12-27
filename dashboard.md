# PyAutoPulse — profiling dashboard

<!-- pulse-campaigns:536f0199746214228a882d1141bd4ab7f7a58de9687f2ca215ba4187de190c13 -->
## Profiling Check In

<details><summary>Full check-in prompt</summary>

```text
Use PyAutoPulse as the home for profiling work in this ongoing chat. Read PyAutoPulse/AGENTS.md and CHECKIN.md, then the campaign ledger, relevant tasks and registered project evidence. Use Brain’s profiling conductor for profiling analysis and planning, and project-owned drivers for execution.

When I give no particular direction, review every open campaign and task for changes since the last check-in: measurements, jobs, PRs, releases, blockers and recorded next steps. Give me a concise campaign-by-campaign summary and a proposed priority order. Distinguish verified updates from stale, missing or unavailable evidence.

When I name a campaign, measurement, slowdown or idea, make that the main focus. Help me understand a timing result, investigate a regression, compare compatible measurements, identify missing evidence, design an experiment or develop a new campaign. Bring in related work where it affects the question; do not repeat the full campaign review on every follow-up.

Make comparisons explicit about hardware, software versions, datasets, model configuration, precision and measurement method. Keep compilation and execution costs separate. Identify incompatible or incomplete comparisons rather than presenting them as evidence of improvement or regression.

Discuss proposed experiments with me, explaining what each would establish and the resources it needs. Help turn agreed direction into concrete campaign tasks. Keep profiling intent and pending domain work in Pulse, execution and measurements in the project repositories, and bounded implementation work in Mind.

Update the Pulse ledger with verified facts and dated source links, regenerate the board and persist changes through the repository workflow. Keep review dates separate from measurement freshness. Do not infer campaign completion or scientific acceptance from a successful job or a faster timing alone.

Carry clearly authorized work through the appropriate procedure, retaining decisions and approvals already given in this conversation. Launch compute or change defaults, baselines or campaign direction only when authorized; a general check-in does not authorize those actions.

After taking action, report what changed, what the evidence supports and what remains unresolved. Continue subsequent profiling work in this chat and stop at the session deliverable without scheduling background follow-up.
```

</details>

Last check-in: 2026-11-06T10:11:00Z (review date, not measurement freshness).

Parked statuses: awaiting-compute-go waits for the human's /go on its RAL packet. awaiting-ruling waits for the human's ruling on a proposed verdict.

## Active campaigns

<details><summary>Point-source image plane · A100 — parked</summary>

Reviewed 2026-11-06. Parked as research, human decision 2026-10-17 (chat) (&quot;just research to file&quot;). Reference measurement autolens_profiling#434 (issue #427 closed) merged 2026-10-17 (human /prm): job 412519 euclid-ral-gpu-2 exclusive A100, jax 0.10.2, fp64, 2026.10.17.1 private clone: single call 0.934 ms (pre-#768 0.910), vmap-256 0.0125 ms (0.0120), compile 6.54 s; forward gradient finite 16/16, equal to reverse to 1.6e-11; logL bit-exact; +2.7% not attributed (different node/date). A100 per-step breakdown rows unusable. Phase-2 inference fit measurement dropped; no baseline admitted. Records: https://github.com/PyAutoLabs/PyAutoMind/blob/main/complete/2026/10/point-source-image-gpu-admission.md. Check-in 2026-11-06: unchanged; no new A100 point-source measurement (the lifecycle 2c rows #480 are the day-zero point-source cells).

[Campaign evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/4db4d988e520a82219152743748c3188d485a4ba/wiki/campaigns/point_source_gpu_breakdown.md)

### Active tasks

- [Point-source A100 speed-up campaign: profile and optimize with the shared breakdown](https://github.com/PyAutoLabs/PyAutoPulse/blob/main/tasks/point_source_image_plane_gpu_breakdown.md) — parked: Parked, human decision 2026-10-17 (chat). Reference A100 measurement autolens_profiling#434 (merged 2026-10-17 (human /prm), issue #427 closed, job 412519): 0.934 ms single call, 0.0125 ms at vmap-256, forward gradient fixed; phase-2 inference fit measurement dropped. Records: https://github.com/PyAutoLabs/PyAutoMind/blob/main/complete/2026/10/point-source-image-gpu-admission.md. Check-in 2026-11-06: unchanged (no autolens_profiling PR/issue, Mind record or measurement touching it since the last review).

</details>

<details><summary>Cluster PointSolver robustness and performance — active</summary>

Reviewed 2026-12-23. Update 2026-12-23: certified solver timed with local refinement (PyAutoLens#969, closed): A100 2.6 ms per model on Pandora, 0.12 s per call on MACS J0416 at 88 families. Compile time is a library task (PyAutoLens#972). Next bounded phase: profile the 88-family solve by stage, after #972 merges. Update 2026-12-09: the certified point solver has landed (autolens_profiling#545 cluster and point image-plane cells; PyAutoLens#909 CertifiedPointSolver, closed 2026-12-06), recommended for clusters while the triangle solver stays the galaxy-scale default. Remaining work: multi-plane solving. Earlier: Human decision 2026-10-23 (chat): keep the 1.0″ starting grid as the production default (decision record cluster-pointsolver-starting-grid; closes the phase-1 deferral). Inputs: phase-1 simple sweep (#438), A2744 pilot job 412573 (1.0″ misses fewest, 2/69), starting-grid follow-up autolens_profiling#439 → #440 merged 03d36c81 (no fixed scale finds every image; no separation rule). Mitigation: the workspace validation check. Next bounded task: spurious-core candidates library task (start_dev in progress), then the validation check. No default changed. Check-in 2026-11-06: spurious-core library task SHIPPED: PyAutoLens#800 merged 2026-10-23 (residual_threshold, default 10.0 by human decision) plus guide PyAutoLens#801 / autolens_workspace#600/#601 / HowToLens#101. Remaining bounded task: the workspace validation check, filed as Mind draft draft/feature/autolens_workspace/cluster_point_solver_validation_check.md (not started). Lifecycle 2e cluster rows (#490) are the day-zero cluster cells. No default changed.

[Campaign evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/03d36c810b2a4f7d31342d9a75f46cd7fe10f43a/results/notes/cluster_pointsolver_campaign.md)

### Active tasks

- [Cluster PointSolver — robustness, analysis settings and performance](https://github.com/PyAutoLabs/PyAutoPulse/blob/main/tasks/cluster_pointsolver_speed.md) — active: Knowledge block 2026-12-23: run times on CPU and A100, human rulings and three candidates. Next: re-time after PyAutoLens#972 merges, then profile the MACS 88 solve by stage. Earlier: Certified point solver research recorded 2026-12-04 (Knowledge block, acceptance criteria; evidence autolens_profiling b2edc8e6, #543). Next: al.CertifiedPointSolver port (PyAutoLens#909), then switch the cluster workspace scripts; RAL CPU timing (job 419805) as an autolens_profiling follow-up. Earlier: Decision taken 2026-10-23 (human): keep 1.0″ + validation check; #439/#440 merged (03d36c81). Next: spurious-core candidates library task (start_dev in progress), then the workspace validation check. Check-in 2026-11-06: spurious-core shipped (PyAutoLens#800, default residual_threshold 10.0, 2026-10-23) plus the point-solver guide (PyAutoLens#801, autolens_workspace#600/#601, HowToLens#101). Next bounded task: the workspace validation check (Mind draft draft/feature/autolens_workspace/cluster_point_solver_validation_check.md, not started).

</details>

<details><summary>Joint multi-exposure and multi-wavelength likelihoods — awaiting-compute-go</summary>

Reviewed 2026-12-26. Two likelihoods which solve several datasets together: multi_dataset/delaunay_joint (four Euclid exposures, one source) and multi_dataset/delaunay_joint_colour (HST F814W and F160W, with and without colour regularization). No reference timing exists. Four draft RAL submits (28 legs, two CPU arrays and two A100 jobs) wait for the human&#x27;s go on each packet. CPU pilots on a cloud machine, not reference timings, numba on one thread: 1.42 s per call for the four exposures; two wavelengths 8.49 s with colour regularization and 2.21 s without. Next: run the packets, commit the rows, then propose the designations.

[Campaign evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/main/results/misc/likelihood_breakdown/multi_dataset_joint_cloud_cpu_2026_12_26/README.md)

### Active tasks


</details>

<details><summary>Interferometer likelihood and streaming — parked</summary>

Reviewed 2026-11-06. Evening 2026-10-17: human decision 2026-10-17 (chat): interferometer CPU work is exhaustive and closed; curvature preload parked (&quot;we will come back to it soon&quot;); GPU levers &quot;file wiki research but not make source code changes for now&quot;, so no library prompt for JAX FFT pruning. Parked at knowledge-complete. All merged 2026-10-17 (human /prm), pending release for the library PRs: L2 symmetric direct_conv PyAutoArray#636 (issue #635 closed, pending-release; real Aris RAL 1.49×/1.53×/1.58× at 1,459/2,577/5,746 vertices, logL to round-off; decision record direct-conv-symmetric-gate) + record autolens_profiling#425; A100 FFT levers #433 (issue #429 closed) (pruned FFT 1.08×/1.18×/1.41× whole likelihood at alma/alma_high/jvla; pixel-scale coarsening fails the 0.5-nat bar); streaming 1e8 CPU/A100 + memo after-measurement #435 (issues #368, #426 closed). Route-constant refit (RAL FFT/full direct_conv 0.68 vs 0.89 predicted) deferred. Merged in order #636, #425, #432, #431, #433, #434, #435. Records: https://github.com/PyAutoLabs/PyAutoMind/blob/main/complete/2026/10/direct-conv-symmetric.md, https://github.com/PyAutoLabs/PyAutoMind/blob/main/complete/2026/10/ral-route-constants-fft-levers.md, https://github.com/PyAutoLabs/PyAutoMind/blob/main/complete/2026/10/interferometer-streaming-memo-after.md. Check-in 2026-11-06: still parked. Aris large-mask follow-ups shipped 2026-10-24: the &gt;=16-worker Nautilus SIGSEGV was numba first-imported inside forked workers; fixed by PyAutoFit#1715 (likelihood warm-up in the parent before forking), with PyAutoArray#655 (finufft CPU NUFFT backend) on its own merits. That warm-up later exposed the GNU OpenMP fork kill of numba prange kernels, fixed by PyAutoArray#677 (2026-11-05, pending release). Lifecycle 2b standard-size rows (#483) and quiet reruns (#494) are the current interferometer cells.

[Campaign evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/fd29902bd09f/wiki/campaigns/interferometer_likelihood.md)

### Active tasks

- [Interferometer fixed-mapper searches: reuse the W~ curvature matrix across likelihood calls via `preloads.curvature_matrix`](https://github.com/PyAutoLabs/PyAutoPulse/blob/main/tasks/interferometer_fixed_mapper_curvature_preload.md) — parked: Parked, human decision 2026-10-17 (chat): interferometer CPU work closed; &quot;we will come back to it soon&quot;. Phase-1 Mind draft unstarted. Check-in 2026-11-06: unchanged (no autolens_profiling PR/issue, Mind record or measurement touching it since the last review).
- [Interferometer W~ curvature matrix is FFT-bound on the mask extent: pruned padded FFT and real-space pixel scale on the A100](https://github.com/PyAutoLabs/PyAutoPulse/blob/main/tasks/interferometer_w_tilde_fft_size_levers.md) — parked: A100 research autolens_profiling#433 merged 2026-10-17 (human /prm) (issue #429 closed; job 412515): pruned padded FFT 1.08×/1.18×/1.41× whole likelihood at alma/alma_high/jvla, F exact to 1.7e-15; pixel-scale coarsening shifts log evidence by +1,310 to +2,757 nats (fails). No library prompt, human decision 2026-10-17 (chat). Parked. Records: https://github.com/PyAutoLabs/PyAutoMind/blob/main/complete/2026/10/ral-route-constants-fft-levers.md. Check-in 2026-11-06: unchanged (no autolens_profiling PR/issue, Mind record or measurement touching it since the last review).

</details>

<details><summary>Production imaging and likelihood breakdown — active</summary>

Reviewed 2026-11-06. Production over-sampling phase 1 merged 2026-10-17 (human /prm): autolens_profiling#431 (issue #430 closed, CPU smoke 8/8): --over-sampling {flat1,production} on the 4 JAX Delaunay/DelaunayNN cells, euclid/hst presets. Findings: HST flat-1 adapt_split pin fails on unmodified main (29155.000 vs 29140.296); numba cells&#x27; production threshold never reaches sub 4 for HST; rectangular JAX cells uncovered. Phase 2 (A100 production re-measure) needs-decision (human decision 2026-10-17 (chat): undecided). DelaunayNN imaging moved to the parked delaunay-nn-cpu campaign. Post-certified, quick-update plotting and other tasks unchanged. Records: https://github.com/PyAutoLabs/PyAutoMind/blob/main/complete/2026/10/imaging-production-over-sampling.md. Human decision 2026-10-17 (chat): hold off on phase 2 (A100 production over-sampling re-measure); not authorized, revisit when production imaging needs a cost picture. Check-in 2026-11-06: phase 2 over-sampling still held (human). Lifecycle 2a standard-size imaging rows (#457-#461, #467, #470) stamped day_zero 2026.10.25.1 (#500) are now the imaging baseline; post-certified and quick-update tasks unchanged.

[Campaign evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/4db4d988e520a82219152743748c3188d485a4ba/wiki/campaigns/post_certified_breakdown.md)

### Active tasks

- [Profile imaging pixelizations at production over-sampling](https://github.com/PyAutoLabs/PyAutoPulse/blob/main/tasks/imaging_production_over_sampling.md) — parked: Phase 1 merged 2026-10-17 (human /prm): autolens_profiling#431 (issue #430 closed, CPU smoke 8/8). Phase 2 A100 production re-measure needs-decision (human decision 2026-10-17 (chat): undecided); requires compute authorization (#431 now merged). Findings: HST flat-1 adapt_split pin fails on main; numba HST threshold never reaches sub 4; rectangular JAX cells uncovered. Records: https://github.com/PyAutoLabs/PyAutoMind/blob/main/complete/2026/10/imaging-production-over-sampling.md. Human decision 2026-10-17 (chat): phase 2 A100 re-measure held; task stays parked at phase 1 shipped (#431). Check-in 2026-11-06: unchanged (no autolens_profiling PR/issue, Mind record or measurement touching it since the last review).
- [Assess remaining likelihood bottlenecks after certified solver integration on CPU and GPUs](https://github.com/PyAutoLabs/PyAutoPulse/blob/main/tasks/post_certified_solver_likelihood_breakdown.md) — needs-slicing: Blocked-by is stale: resolved 2026-09-27 (PyAutoArray#567 in 2026.9.26.1). Unissued; scope one bounded phase from the full task contract. Check-in 2026-11-06: unchanged (no autolens_profiling PR/issue, Mind record or measurement touching it since the last review).

</details>

<details><summary>DelaunayNN (Sibson) mesh at Delaunay cost on the numba/NumPy CPU path — parked</summary>

Reviewed 2026-11-06. Created parked, human decision 2026-10-17 (chat): &quot;file in research to come back to in the future&quot;. PyAutoArray#637 (issue #629 closed) merged 2026-10-17 (human /prm), pending-release: RAL compute-10-4 exclusive 1 thread A-B-B-A ×2, 1,030 vertices / 15,380 px: NN sub4 0.569→0.392 s (2.20× Delaunay, was 3.00×), sub2 0.235→0.189 s (1.75×); logL bit-identical; fixes the size-0 Sibson NaN case. ~1.5× target not met; remaining cost is Sibson (~0.16 s) + wider curvature rows. Target and two hazards recorded as future work, not filed. Records: https://github.com/PyAutoLabs/PyAutoMind/blob/main/complete/2026/10/delaunaynn-wide-row-overhead.md. Check-in 2026-11-06: PyAutoArray#677 (merged 2026-11-05, pending release, not in 2026.11.5.1) makes Nautilus workers run a serial Sibson build, and autolens_profiling#519/#520 (merged 2026-11-05) time the DelaunayNN numba cells on that worker route. Mind draft draft/bug/autoarray/sibson_serial_kernel_loses_allocation_hoisting.md: the serial kernel is about 1.25x prange@1, because numba hoists scratch allocations only under parallel=True. That is the cost every worker now pays. Stays parked.

[Campaign evidence](https://github.com/PyAutoLabs/PyAutoArray/pull/637)

### Active tasks

- [DelaunayNN (Sibson) imaging likelihood at close to Delaunay cost on the numba/NumPy CPU path](https://github.com/PyAutoLabs/PyAutoPulse/blob/main/tasks/delaunay_nn_cpu_imaging.md) — parked: Parked, human decision 2026-10-17 (chat). PyAutoArray#637 merged 2026-10-17 (human /prm) (issue #629 closed, pending-release): sub4 2.20× Delaunay (was 3.00×), sub2 1.75×; logL bit-identical. Future (unfiled): ~1.5× target; hazards sub_slim_indexes_for_pix_index padding and Sibson rows with mid-row gaps. Records: https://github.com/PyAutoLabs/PyAutoMind/blob/main/complete/2026/10/delaunaynn-wide-row-overhead.md. Check-in 2026-11-06: PyAutoArray#677 (pending release) runs a serial Sibson build in Nautilus workers; autolens_profiling#519/#520 time the DelaunayNN cells on that route; the serial kernel is about 1.25x prange@1 (Mind draft draft/bug/autoarray/sibson_serial_kernel_loses_allocation_hoisting.md). Still parked.

</details>

<details><summary>Measurement reliability and profiling tools — active</summary>

Reviewed 2026-11-06. Timing audit #410–#412 and raw HST/MGE pilot producer #416 merged; implementation issues #362/#415 closed. No fresh production measurements or scientific acceptance. C1/C11 repeat counts, C5 estimator policy, memo interpretation, fresh runtime repeats and other tools remain pending. #418 and #417 open. Evening 2026-10-17 merge-order note: Six open autolens_profiling PRs (#425, #431, #432, #433, #434, #435) all regenerate the shared catalogue/dashboard: each merge after the first needs a rebase + re-render; suggested order #425, #432, #431, #433, #434, #435. #425 after PyAutoArray#636. Check-in 2026-11-06: the numba thread pin landed differently than filed. autolens_profiling#519/#520 (human decision) pin only the DelaunayNN cells to the Nautilus worker route, instead of THREAD_ENV_VARS. The re-measure is Mind draft draft/feature/autolens_profiling/delaunay_nn_numba_optimal_remeasure_after_677.md, gated on the release carrying #677. Lifecycle phase 6 (#506-#518) measured forward vs value_and_grad plus FD on every cell, overlapping gradient_cost_probe (human decision whether it is superseded). Other tasks unchanged and unissued.

[Campaign evidence](https://github.com/PyAutoLabs/autolens_profiling/pull/416)

### Active tasks

- [MGE likelihood_breakdown steps are cumulative and `linear_gaussians` is reported as 0](https://github.com/PyAutoLabs/PyAutoPulse/blob/main/tasks/mge_likelihood_breakdown_steps_are_cumulative_an.md) — ready: Unchanged and unissued (no GitHub refs, 2026-10-04). Select one bounded step when measurement-tools is prioritised. Check-in 2026-11-06: unchanged (no autolens_profiling PR/issue, Mind record or measurement touching it since the last review).
- [jax_profiling/gradient/imaging/pixelization.py: 3.2% of its pin move is unattributed](https://github.com/PyAutoLabs/PyAutoPulse/blob/main/tasks/gradient_pixelization_pin_residual_drift.md) — ready: Unchanged and unissued (PyAutoArray#490 merged 2026-08-26). Select one bounded step when prioritised. Check-in 2026-11-06: unchanged (no autolens_profiling PR/issue, Mind record or measurement touching it since the last review).
- [Pair JAX/XLA env vars with measured compile and run times, per backend](https://github.com/PyAutoLabs/PyAutoPulse/blob/main/tasks/pair_jax_xla_env_vars_with_measured.md) — ready: Unchanged and unissued. Context: the jax-version policy is now released (2026.10.7.1 libraries require Nerves with the JAX deadlock exclusions). Select one bounded step when prioritised. Check-in 2026-11-06: unchanged (no autolens_profiling PR/issue, Mind record or measurement touching it since the last review).
- [How much can batching speed up each GPU likelihood?](https://github.com/PyAutoLabs/PyAutoPulse/blob/main/tasks/gpu_batch_gain_pilot.md) — ready: Let the rectangular runtime cell time a list of batch sizes, through a Mind prompt. Then one A100 job of up to 1 GPU hour, which needs the human&#x27;s go.

</details>

<details><summary>Small checks on the laptop — active</summary>

Reviewed 2026-12-25. Made active by the human in chat 2026-12-25 for one cloud session, which ran only mge_gradient_wrong_only_at_circle. Its results (autolens_profiling PR #583) wait for the human to merge. Two experiments remain, and both need the laptop.

[Campaign evidence](https://github.com/PyAutoLabs/PyAutoPulse/issues/121)

### Active tasks

- [Is the Gaussian-light gradient wrong only at a perfect circle?](https://github.com/PyAutoLabs/PyAutoPulse/blob/main/tasks/mge_gradient_wrong_only_at_circle.md) — ready: Run 2026-12-25 on a cloud machine; do not run it again. autolens_profiling PR #583 waits for the human. After it merges, judge it under the frozen protocol.
- [Do the first two property results hold on a GPU?](https://github.com/PyAutoLabs/PyAutoPulse/blob/main/tasks/properties_same_on_gpu.md) — ready: Run both likelihoods on the laptop GPU. About 5 minutes.
- [Did PyAutoArray#757 remove the serial Sibson penalty on the laptop?](https://github.com/PyAutoLabs/PyAutoPulse/blob/main/tasks/sibson_serial_kernel_after_757.md) — ready: One witness run on the laptop. About 5 minutes.

</details>

[Interactive board](https://pyautolabs.github.io/PyAutoPulse/)

## Every likelihood at a glance

| Likelihood | Instrument | Speed, CPU (est. 12 CPU) | Speed, GPU | Stable? | Smooth? | Mock data | Gradient cost, CPU | Gradient cost, GPU | Gradient correct? | Use a gradient search? |
|---|---|---:|---:|---|---|---|---:|---:|---|---|
| Imaging, Delaunay pixels | Adaptive optics | 1.4 s, numba | 348 ms | Not measured | Not measured | Not measured | — | 1.9× | Not smooth | Not shown to work |
| Imaging, Delaunay pixels | Euclid | 137 ms, numba | 14.5 ms | Not measured | Not measured | Not measured | 2.1×, secondary | 1.4× | Not smooth | Not shown to work |
| Imaging, Delaunay pixels | Hubble | 159 ms, numba | 34.2 ms | Not measured | Not measured | Not measured | 2.3×, secondary | 1.6× | Not smooth | Not shown to work |
| Imaging, Delaunay pixels | JWST | 291 ms, numba | 69.7 ms | Not measured | Not measured | Not measured | 2.5×, secondary | 1.6× | Not smooth | Not shown to work |
| Imaging, Delaunay pixels, natural neighbour | Hubble | 216 ms, numba | 41.7 ms | Not measured | Not measured | Not measured | 4.1×, secondary | 2.0× | Not smooth | Not shown to work |
| Imaging, Gaussian light (MGE) | Adaptive optics | 512 ms, JAX, 8 cores | 18.8 ms | Not measured | Not measured | Not measured | 3.6× | 2.4× | Wrong here | Not yet |
| Imaging, Gaussian light (MGE) | Euclid | 7.1 ms, JAX, 8 cores | 0.20 ms | Not measured | Not measured | Not measured | 3.0× | 2.2× | Wrong here | Not yet |
| Imaging, Gaussian light (MGE) | Hubble | 16.3 ms, JAX, 8 cores | 0.39 ms | Not measured | Not measured | Not measured | 3.4× | 2.6× | Wrong here | Not yet |
| Imaging, Gaussian light (MGE) | JWST | 50.5 ms, JAX, 8 cores | 0.92 ms | Not measured | Not measured | Not measured | 3.6× | 2.3× | Wrong here | Not yet |
| Imaging, rectangular pixels | Adaptive optics | 1.7 s, numba | 317 ms | Not measured | Not measured | Not measured | 2.7×, secondary | 1.9× | Not smooth | Not shown to work |
| Imaging, rectangular pixels | Euclid | 47.1 ms, numba | 7.7 ms | Not measured | Not measured | Not measured | 2.8×, secondary | 1.6× | Not smooth | Not shown to work |
| Imaging, rectangular pixels | Hubble | 116 ms, numba | 24.7 ms | Not measured | Not measured | Not measured | 2.9×, secondary | 1.8× | Not smooth | Not shown to work |
| Imaging, rectangular pixels | JWST | 281 ms, numba | 60.7 ms | Not measured | Not measured | Not measured | 3.1×, secondary | 1.8× | Not smooth | Not shown to work |
| Interferometer, Delaunay pixels | SMA | 46.6 ms, numba | 11.4 ms | Not measured | Not measured | Not measured | 2.2×, secondary | 1.3× | Not smooth | Not shown to work |
| Interferometer, Delaunay pixels | ALMA | 127 ms, numba | 20.8 ms | Not measured | Not measured | Not measured | 2.3×, secondary | 1.6× | Not smooth | Not shown to work |
| Interferometer, Delaunay pixels | ALMA high resolution | 1.6 s, numba | 63.7 ms | Not measured | Not measured | Not measured | 2.3×, secondary | 1.9× | Not smooth | Not shown to work |
| Interferometer, Delaunay pixels | JVLA | 10.6 s, numba | 465 ms | Not measured | Not measured | Not measured | 2.1×, secondary | 2.1× | Not smooth | Not shown to work |
| Interferometer, Gaussian light (MGE) | SMA | 83.3 ms, JAX, 8 cores | 0.60 ms | Not measured | Not measured | Not measured | 2.1× | 1.5× | Wrong here | Not yet |
| Interferometer, rectangular pixels | SMA | 38.5 ms, numba | 6.7 ms | Not measured | Not measured | Not measured | 2.2×, secondary | 1.5× | Not settled | Not shown to work |
| Interferometer, rectangular pixels | ALMA | 148 ms, numba | 49.0 ms | Not measured | Not measured | Not measured | 2.4×, secondary | 1.7× | Not settled | Not shown to work |
| Interferometer, rectangular pixels | ALMA high resolution | 1.5 s, numba | 81.1 ms | Not measured | Not measured | Not measured | 2.5×, secondary | 2.1× | Not settled | Not shown to work |
| Interferometer, rectangular pixels | JVLA | 10.2 s, numba | 456 ms | Not measured | Not measured | Not measured | 2.1×, secondary | 2.2× | Not settled | Not shown to work |
| Datacube, Delaunay pixels | SMA | 1.4 s, numba | 1.2 s, secondary | Not measured | Not measured | Not measured | 1.3×, secondary | 1.2×, secondary | Not smooth | Not shown to work |
| Datacube, Delaunay pixels | ALMA | 1.6 s, numba | 1.3 s, secondary | Not measured | Not measured | Not measured | 1.3×, secondary | 1.2×, secondary | Not smooth | Not shown to work |
| Datacube, Delaunay pixels | ALMA high resolution | 2.9 s, numba | 1.4 s, secondary | Not measured | Not measured | Not measured | 1.5×, secondary | 1.2×, secondary | Not smooth | Not shown to work |
| Several datasets, Delaunay pixels | Hubble | 475 ms, numba | 176 ms | Not measured | Not measured | Not measured | 2.3×, secondary | 1.5× | Not smooth | Not shown to work |
| Several galaxies, Delaunay pixels | Hubble | 142 ms, numba | 30.5 ms | Not measured | Not measured | Not measured | 2.3×, secondary | 1.5× | Not smooth | Not shown to work |
| Several galaxies, Gaussian light (MGE) | Hubble | 26.6 ms, JAX, 8 cores | 0.58 ms | Not measured | Not measured | Not measured | 4.2× | 2.8× | Matches | Reasonable to try |
| Several galaxies, rectangular pixels | Hubble | 183 ms, numba | 21.8 ms | Not measured | Not measured | Not measured | 2.7×, secondary | 1.7× | Not smooth | Not shown to work |
| Many galaxies (hard), Delaunay pixels | Hubble | — | 29.6 ms, experimental | Not measured | Not measured | Not measured | — | 1.7×, experimental | Not smooth | Not shown to work |
| Many galaxies (hard), Gaussian light (MGE) | Hubble | 31.6 ms, JAX, 8 cores, experimental | 1.1 ms, experimental | Not measured | Not measured | Not measured | 3.3×, experimental | 3.1×, experimental | Matches | Reasonable to try |
| Many galaxies (hard), rectangular pixels | Hubble | — | 22.7 ms, experimental | Not measured | Not measured | Not measured | — | 1.7×, experimental | Not smooth | Not shown to work |
| Group, Delaunay pixels | Euclid | 134 ms, numba | 36.6 ms | Not measured | Not measured | Not measured | 2.3×, secondary | 1.6× | CPU and GPU differ (CPU: Wrong here; GPU: Not smooth) | Not shown to work |
| Group, Gaussian light (MGE) | Euclid | 37.4 ms, JAX, 8 cores | 0.83 ms | Not measured | Not measured | Not measured | 3.7× | 2.7× | Matches | Reasonable to try |
| Group, rectangular pixels | Euclid | 150 ms, numba | 29.8 ms | Not measured | Not measured | Not measured | 2.8×, secondary | 1.7× | Not smooth | Not shown to work |
| Point source, source plane | Simulated | 64.9 µs, JAX, 8 cores | 0.12 ms | Stable (2 of 2 checks that apply, no prior limits to test, JAX CPU, secondary) | Rough (fails in 2 of 3 directions, JAX CPU, secondary) | Unclear (JAX CPU, secondary) | 3.6× | 2.0× | Matches | Not yet (the likelihood is not smooth) |
| Point source, image plane | Simulated | 0.95 ms, JAX, 8 cores | 0.40 ms | Not measured | Not measured | Not measured | 2.1× | 1.6× | Flat steps | Not shown to work |
| Cluster, image plane | Simulated | 22.7 ms, JAX, 8 cores | 0.51 ms | Not measured | Not measured | Not measured | — | — | Not measured (older solver only) | Unknown |
| Cluster, source plane | Simulated | 0.25 ms, JAX, 8 cores | 52.9 µs | Not measured | Not measured | Not measured | 11.6× | 3.0× | Matches | Reasonable to try |
| Weak lensing, isothermal | Simulated | 40.4 µs, JAX, 8 cores | 8.9 µs | Stable (2 of 2 checks that apply, no prior limits to test, JAX CPU, secondary) | Smooth (JAX CPU, secondary) | Agrees (JAX CPU, secondary) | 4.8× | 1.9× | Matches | Reasonable to try |

Speed is the time for one likelihood evaluation, from the optimal set-up where one is measured. For a numba set-up, CPU speed is the Est. 12 CPU value from Profiling Timings. A JAX set-up already uses several cores, so its measured time is shown and not divided.

JAX speeds, on CPU as well as GPU, are per likelihood in a batch. Gradient cost comes from single calls, so do not multiply the two columns.

Gradient cost is how many times longer the likelihood and its gradient take together than the same set-up without the gradient.

Results from a set-up that is not the optimal one say so. “Use a gradient search?” follows mechanically from this one check at one point. “Reasonable to try” does not prove that a likelihood suits gradient searches. It becomes “Not yet” when the likelihood failed its smoothness check.

“Stable?” joins three checks: returns a value, same answer twice, and parameter limits. It shows the most serious result and names the check. Where no parameter has a prior limit to test, it joins the other two. These columns are explained under Likelihood Properties.

## Profiling Timings

### PyAutoFit

**fit: cached · latest fetch unavailable**

<details><summary>autofit — choose a setup</summary>

[Interactive setup browser](https://pyautolabs.github.io/autofit_profiling/)

<details><summary>analytic_gaussian</summary>

- **conjugate hierarchical gaussian**: unspecified
- **correlated_gaussian**: unspecified

</details>

<details><summary>gaussian_1d_ep</summary>

- **gaussian, centre shared across datasets**: unspecified

</details>

<details><summary>gaussian_x1</summary>

- **gaussian**: unspecified

</details>

</details>

<details><summary>Capture, qualification and legacy diagnostics</summary>


## fit

<!-- pulse:instance name=fit receipt=a6b2159925154e0f29916e13697115fef1ac65ed outcome=unavailable shown=a6b2159925154e0f29916e13697115fef1ac65ed -->

**Cached:** showing the last good capture (commit `a6b21599`, fetched 2026-12-21T20:07:58Z, evidence 2026-11-10). The latest fetch (2026-12-27T11:35:50Z) was **unavailable**: GET https://raw.githubusercontent.com/PyAutoLabs/autofit_profiling/a6b2159925154e0f29916e13697115fef1ac65ed/dashboard/catalogue.json: HTTP Error 503: Backend.max_conn reached.
Project `autofit_profiling`, scope `pyautofit-profiling`, read from [PyAutoLabs/autofit_profiling](https://github.com/PyAutoLabs/autofit_profiling) `dashboard/catalogue.json` at [`a6b21599`](https://github.com/PyAutoLabs/autofit_profiling/tree/a6b2159925154e0f29916e13697115fef1ac65ed); producer revision `—`; generated 2026-11-10T12:16:33.016502+00:00; comparison policy `no-temporal-comparisons`. [Project dashboard](https://pyautolabs.github.io/autofit_profiling/) · [receipt](https://github.com/PyAutoLabs/PyAutoPulse/blob/main/receipts/fit.json).

- **Integrity:** cached · latest fetch unavailable
- **Freshness:** freshness policy unspecified · age 41 d at fetch 2026-12-21 (evidence 2026-11-10)
- **Qualification:** 157/157 records · 0/0 comparisons qualified

### fit / limitations

- Laptop CPU only, pinned to one host (DESKTOP-H143S82, WSL2) so Pulse's same-host rule pairs every record; the epic's release-sweep pin (euclid-ral-gpu-2, an A100 node) does not fit CPU Dynesty runs. Cross-machine reproduction on RAL is a later campaign.
- Wall times vary up to ±40 % between sessions on this host, so breakdown shares are the comparable quantity, not seconds; the EP / graphical / parity rows are single fresh-process fits (repetitions 1).
- Component times are exclusive monkey-patched wall-clock intervals; 'other' is wall minus the instrumented total, not a measured phase.
- The EP / graphical rows carry a producer-side reproduction note against the committed autofit_workspace_developer baselines (runtime-drift-2x-1ms, in each row's `reference`); it is not a Pulse comparison, because those baselines recorded no host and no record pair exists.
- The N30 EP and graphical rows reproduce the committed sanity FAIL; their wall and memory are real measurements of a fit whose parameter recovery fails, not of a correct fit.
- Every record is unreviewed: the producer declares measurements, the Brain's profiling conductor judges them; nothing here is a verdict.
- No temporal comparisons: one baseline per setup.
</details>

### PyAutoLens

<details><summary>autolens — current runtime setups</summary>

[Interactive setup browser](https://pyautolabs.github.io/autolens_profiling/)

148 current results.

| Instrument | Source size | Setup | Hardware class | Lens light | Runtime (s) | Est. 12 CPU (s) | Class |
|---|---|---|---|---|---:|---:|---|
| **Cluster, Image plane** |  |  |  |  |  |  |  |
| simple | standard | `jax_cpu` | hpc_ral_cpu | certified | **0.02273** | — | optimal |
| simple | standard | `jax_cpu` | hpc_ral_cpu | triangle | **0.00615** | — | optimal |
| simple | standard | `jax_gpu` | hpc_a100 | certified | **0.00051** | — | optimal |
| simple | standard | `jax_gpu` | hpc_a100 | triangle | **0.00020** | — | optimal |
| **Cluster, Source plane** |  |  |  |  |  |  |  |
| simple | standard | `jax_cpu` | hpc_a100 | default | **0.00029** | — | experimental |
| simple | standard | `jax_cpu` | hpc_ral_cpu | default | **0.00025** | — | optimal |
| simple | standard | `jax_gpu` | hpc_a100 | default | **0.00005** | — | optimal |
| **Datacube, Delaunay** |  |  |  |  |  |  |  |
| alma | standard | `jax_cpu_sparse_wtilde` | hpc_ral_cpu | default | **14.29435** | — | secondary |
| alma | standard | `jax_gpu_sparse_wtilde` | hpc_a100 | default | **1.25160** | — | secondary |
| alma | standard | `numba_cpu_sparse_wtilde` | hpc_ral_cpu | default | **9.35570** | **1.55928** | optimal |
| alma_high | standard | `jax_cpu_sparse_wtilde` | hpc_ral_cpu | default | **22.05096** | — | secondary |
| alma_high | standard | `jax_gpu_sparse_wtilde` | hpc_a100 | default | **1.43666** | — | secondary |
| alma_high | standard | `numba_cpu_sparse_wtilde` | hpc_ral_cpu | default | **17.64321** | **2.94054** | optimal |
| sma | standard | `jax_cpu_dense_nufft` | hpc_ral_cpu | default | **22.90377** | — | experimental |
| sma | standard | `jax_cpu_sparse_wtilde` | hpc_ral_cpu | default | **12.90693** | — | secondary |
| sma | standard | `jax_gpu_dense_nufft` | hpc_a100 | default | **1.18548** | — | secondary |
| sma | standard | `jax_gpu_sparse_wtilde` | hpc_a100 | default | **1.15442** | — | secondary |
| sma | standard | `numba_cpu_sparse_wtilde` | hpc_ral_cpu | default | **8.44413** | **1.40735** | optimal |
| **Group, Delaunay** |  |  |  |  |  |  |  |
| euclid | standard | `jax_cpu_sparse` | hpc_a100 | default | **3.83232** | — | experimental |
| euclid | standard | `jax_cpu_sparse` | hpc_ral_cpu | default | **6.05431** | — | secondary |
| euclid | standard | `jax_gpu_dense` | hpc_a100 | default | **0.03656** | — | optimal |
| euclid | standard | `jax_gpu_sparse` | hpc_a100 | default | **0.05559** | — | secondary |
| euclid | standard | `numba_cpu_sparse` | hpc_ral_cpu | default | **0.80373** | **0.13395** | optimal |
| **Group, MGE** |  |  |  |  |  |  |  |
| euclid | standard | `jax_cpu_dense` | hpc_ral_cpu | default | **0.03737** | — | optimal |
| euclid | standard | `jax_gpu_dense` | hpc_a100 | default | **0.00083** | — | optimal |
| **Group, Rectangular** |  |  |  |  |  |  |  |
| euclid | standard | `jax_cpu_sparse` | hpc_a100 | default | **3.23359** | — | experimental |
| euclid | standard | `jax_cpu_sparse` | hpc_ral_cpu | default | **5.92017** | — | secondary |
| euclid | standard | `jax_gpu_dense` | hpc_a100 | default | **0.02983** | — | optimal |
| euclid | standard | `jax_gpu_sparse` | hpc_a100 | default | **0.05066** | — | secondary |
| euclid | standard | `numba_cpu_sparse` | hpc_ral_cpu | default | **0.89958** | **0.14993** | optimal |
| **Imaging, Delaunay** |  |  |  |  |  |  |  |
| ao | standard | `jax_cpu_sparse` | hpc_a100 | default | **56.56584** | — | experimental |
| ao | standard | `jax_cpu_sparse` | hpc_ral_cpu | default | **81.31091** | — | secondary |
| ao | standard | `jax_gpu_dense` | hpc_a100 | default | **0.34787** | — | optimal |
| ao | standard | `jax_gpu_sparse` | hpc_a100 | default | **0.82149** | — | secondary |
| ao | standard | `numba_cpu_sparse` | hpc_ral_cpu | default | **8.67130** | **1.44522** | optimal |
| euclid | standard | `jax_cpu_sparse` | hpc_a100 | default | **1.14835** | — | experimental |
| euclid | standard | `jax_cpu_sparse` | hpc_ral_cpu | default | **1.24691** | — | secondary |
| euclid | standard | `jax_gpu_dense` | hpc_a100 | default | **0.01450** | — | optimal |
| euclid | standard | `jax_gpu_sparse` | hpc_a100 | default | **0.01796** | — | secondary |
| euclid | standard | `numba_cpu_sparse` | hpc_ral_cpu | default | **0.81997** | **0.13666** | optimal |
| hst | standard | `jax_cpu_sparse` | hpc_a100 | default | **2.47782** | — | experimental |
| hst | standard | `jax_cpu_sparse` | hpc_ral_cpu | default | **2.99106** | — | secondary |
| hst | standard | `jax_gpu_dense` | hpc_a100 | default | **0.03419** | — | optimal |
| hst | standard | `jax_gpu_sparse` | hpc_a100 | default | **0.04716** | — | secondary |
| hst | standard | `numba_cpu_sparse` | hpc_ral_cpu | default | **0.95168** | **0.15861** | optimal |
| jwst | standard | `jax_cpu_sparse` | hpc_a100 | default | **5.08536** | — | experimental |
| jwst | standard | `jax_cpu_sparse` | hpc_ral_cpu | default | **6.56182** | — | secondary |
| jwst | standard | `jax_gpu_dense` | hpc_a100 | default | **0.06970** | — | optimal |
| jwst | standard | `jax_gpu_sparse` | hpc_a100 | default | **0.10760** | — | secondary |
| jwst | standard | `numba_cpu_sparse` | hpc_ral_cpu | default | **1.74460** | **0.29077** | optimal |
| **Imaging, Delaunay NN** |  |  |  |  |  |  |  |
| hst | standard | `jax_cpu_sparse` | hpc_a100 | default | **5.87672** | — | experimental |
| hst | standard | `jax_cpu_sparse` | hpc_ral_cpu | default | **7.24895** | — | secondary |
| hst | standard | `jax_gpu_dense` | hpc_a100 | default | **0.04174** | — | optimal |
| hst | standard | `jax_gpu_sparse` | hpc_a100 | default | **1.14899** | — | secondary |
| hst | standard | `numba_cpu_sparse` | hpc_ral_cpu | default | **1.29480** | **0.21580** | optimal |
| **Imaging, MGE** |  |  |  |  |  |  |  |
| ao | standard | `jax_cpu_dense` | hpc_ral_cpu | default | **0.51180** | — | optimal |
| ao | standard | `jax_gpu_dense` | hpc_a100 | default | **0.01878** | — | optimal |
| euclid | standard | `jax_cpu_dense` | hpc_ral_cpu | default | **0.00707** | — | optimal |
| euclid | standard | `jax_gpu_dense` | hpc_a100 | default | **0.00020** | — | optimal |
| hst | standard | `jax_cpu_dense` | hpc_ral_cpu | default | **0.01629** | — | optimal |
| hst | standard | `jax_gpu_dense` | hpc_a100 | default | **0.00039** | — | optimal |
| jwst | standard | `jax_cpu_dense` | hpc_ral_cpu | default | **0.05055** | — | optimal |
| jwst | standard | `jax_gpu_dense` | hpc_a100 | default | **0.00092** | — | optimal |
| **Imaging, Rectangular** |  |  |  |  |  |  |  |
| ao | standard | `jax_cpu_sparse` | hpc_a100 | default | **50.70251** | — | experimental |
| ao | standard | `jax_cpu_sparse` | hpc_ral_cpu | default | **76.81754** | — | secondary |
| ao | standard | `jax_gpu_dense` | hpc_a100 | default | **0.31711** | — | optimal |
| ao | standard | `jax_gpu_sparse` | hpc_a100 | default | **0.93699** | — | secondary |
| ao | standard | `numba_cpu_sparse` | hpc_ral_cpu | default | **9.98218** | **1.66370** | optimal |
| euclid | standard | `jax_cpu_sparse` | hpc_a100 | default | **0.82523** | — | experimental |
| euclid | standard | `jax_cpu_sparse` | hpc_ral_cpu | default | **0.91061** | — | secondary |
| euclid | standard | `jax_gpu_dense` | hpc_a100 | default | **0.00768** | — | optimal |
| euclid | standard | `jax_gpu_sparse` | hpc_a100 | default | **0.01293** | — | secondary |
| euclid | standard | `numba_cpu_sparse` | hpc_ral_cpu | default | **0.28250** | **0.04708** | optimal |
| hst | source_pixels_784 | `jax_cpu_sparse` | hpc_a100 | default | **1.15558** | — | experimental |
| hst | standard | `jax_cpu_sparse` | hpc_a100 | default | **1.93196** | — | experimental |
| hst | standard | `jax_cpu_sparse` | hpc_ral_cpu | default | **2.96301** | — | secondary |
| hst | source_pixels_784 | `jax_gpu_dense` | hpc_a100 | default | **0.01328** | — | secondary |
| hst | standard | `jax_gpu_dense` | hpc_a100 | default | **0.02468** | — | optimal |
| hst | source_pixels_784 | `jax_gpu_sparse` | hpc_a100 | default | **0.02924** | — | secondary |
| hst | standard | `jax_gpu_sparse` | hpc_a100 | default | **0.04052** | — | secondary |
| hst | source_pixels_784 | `numba_cpu_sparse` | hpc_ral_cpu | default | **0.56651** | **0.09442** | secondary |
| hst | standard | `numba_cpu_sparse` | hpc_ral_cpu | default | **0.69674** | **0.11612** | optimal |
| jwst | standard | `jax_cpu_sparse` | hpc_a100 | default | **4.19764** | — | experimental |
| jwst | standard | `jax_cpu_sparse` | hpc_ral_cpu | default | **5.75356** | — | secondary |
| jwst | standard | `jax_gpu_dense` | hpc_a100 | default | **0.06071** | — | optimal |
| jwst | standard | `jax_gpu_sparse` | hpc_a100 | default | **0.10733** | — | secondary |
| jwst | standard | `numba_cpu_sparse` | hpc_ral_cpu | default | **1.68807** | **0.28135** | optimal |
| **Interferometer, Delaunay** |  |  |  |  |  |  |  |
| alma | standard | `jax_cpu_sparse_wtilde` | hpc_ral_cpu | default | **2.12071** | — | secondary |
| alma | standard | `jax_gpu_sparse_wtilde` | hpc_a100 | default | **0.02083** | — | optimal |
| alma | standard | `numba_cpu_sparse_wtilde` | hpc_ral_cpu | default | **0.76495** | **0.12749** | optimal |
| alma_high | standard | `jax_cpu_sparse_wtilde` | hpc_ral_cpu | default | **7.60144** | — | secondary |
| alma_high | standard | `jax_gpu_sparse_wtilde` | hpc_a100 | default | **0.06371** | — | optimal |
| alma_high | standard | `numba_cpu_sparse_wtilde` | hpc_ral_cpu | default | **9.32869** | **1.55478** | optimal |
| jvla | standard | `jax_cpu_sparse_wtilde` | hpc_ral_cpu | default | **51.43514** | — | secondary |
| jvla | standard | `jax_gpu_sparse_wtilde` | hpc_a100 | default | **0.46518** | — | optimal |
| jvla | standard | `numba_cpu_sparse_wtilde` | hpc_ral_cpu | default | **63.79915** | **10.63319** | optimal |
| sma | standard | `jax_cpu_dense_nufft` | hpc_ral_cpu | default | **5.82222** | — | experimental |
| sma | standard | `jax_cpu_sparse_wtilde` | hpc_ral_cpu | default | **0.78458** | — | secondary |
| sma | standard | `jax_gpu_dense_nufft` | hpc_a100 | default | **0.05735** | — | secondary |
| sma | standard | `jax_gpu_sparse_wtilde` | hpc_a100 | default | **0.01136** | — | optimal |
| sma | standard | `numba_cpu_sparse_wtilde` | hpc_ral_cpu | default | **0.27934** | **0.04656** | optimal |
| **Interferometer, MGE** |  |  |  |  |  |  |  |
| sma | standard | `jax_cpu_dense_nufft` | hpc_ral_cpu | default | **0.08329** | — | optimal |
| sma | standard | `jax_gpu_dense_nufft` | hpc_a100 | default | **0.00060** | — | optimal |
| **Interferometer, Rectangular** |  |  |  |  |  |  |  |
| alma | standard | `jax_cpu_sparse_wtilde` | hpc_ral_cpu | default | **1.92896** | — | secondary |
| alma | standard | `jax_gpu_sparse_wtilde` | hpc_a100 | default | **0.04897** | — | optimal |
| alma | standard | `numba_cpu_sparse_wtilde` | hpc_ral_cpu | default | **0.88877** | **0.14813** | optimal |
| alma_high | standard | `jax_cpu_sparse_wtilde` | hpc_ral_cpu | default | **7.42959** | — | secondary |
| alma_high | standard | `jax_gpu_sparse_wtilde` | hpc_a100 | default | **0.08106** | — | optimal |
| alma_high | standard | `numba_cpu_sparse_wtilde` | hpc_ral_cpu | default | **8.91904** | **1.48651** | optimal |
| jvla | standard | `jax_cpu_sparse_wtilde` | hpc_ral_cpu | default | **48.48120** | — | secondary |
| jvla | standard | `jax_gpu_sparse_wtilde` | hpc_a100 | default | **0.45628** | — | optimal |
| jvla | standard | `numba_cpu_sparse_wtilde` | hpc_ral_cpu | default | **61.43605** | **10.23934** | optimal |
| sma | standard | `jax_cpu_dense_nufft` | hpc_ral_cpu | default | **5.38033** | — | experimental |
| sma | standard | `jax_cpu_sparse_wtilde` | hpc_ral_cpu | default | **0.64392** | — | secondary |
| sma | standard | `jax_gpu_dense_nufft` | hpc_a100 | default | **0.05198** | — | secondary |
| sma | standard | `jax_gpu_sparse_wtilde` | hpc_a100 | default | **0.00675** | — | optimal |
| sma | standard | `numba_cpu_sparse_wtilde` | hpc_ral_cpu | default | **0.23086** | **0.03848** | optimal |
| **Multi dataset, Delaunay** |  |  |  |  |  |  |  |
| hst | standard | `jax_cpu_sparse` | hpc_a100 | default | **4.87350** | — | experimental |
| hst | standard | `jax_cpu_sparse` | hpc_ral_cpu | default | **6.21428** | — | secondary |
| hst | standard | `jax_gpu_dense` | hpc_a100 | default | **0.17631** | — | optimal |
| hst | standard | `jax_gpu_sparse` | hpc_a100 | default | **0.20415** | — | secondary |
| hst | standard | `numba_cpu_sparse` | hpc_ral_cpu | default | **2.85239** | **0.47540** | optimal |
| **Multi galaxy, Delaunay** |  |  |  |  |  |  |  |
| hst | standard | `jax_cpu_sparse` | hpc_a100 | default | **2.96473** | — | experimental |
| hst | standard | `jax_cpu_sparse` | hpc_ral_cpu | default | **3.72110** | — | secondary |
| hst | standard | `jax_gpu_dense` | hpc_a100 | default | **0.03050** | — | optimal |
| hst | standard | `jax_gpu_sparse` | hpc_a100 | default | **0.04525** | — | secondary |
| hst | standard | `numba_cpu_sparse` | hpc_ral_cpu | default | **0.85033** | **0.14172** | optimal |
| **Multi galaxy, MGE** |  |  |  |  |  |  |  |
| hst | standard | `jax_cpu_dense` | hpc_ral_cpu | default | **0.02658** | — | optimal |
| hst | standard | `jax_gpu_dense` | hpc_a100 | default | **0.00058** | — | optimal |
| **Multi galaxy, Rectangular** |  |  |  |  |  |  |  |
| hst | standard | `jax_cpu_sparse` | hpc_a100 | default | **2.49780** | — | experimental |
| hst | standard | `jax_cpu_sparse` | hpc_ral_cpu | default | **3.85938** | — | secondary |
| hst | standard | `jax_gpu_dense` | hpc_a100 | default | **0.02184** | — | optimal |
| hst | standard | `jax_gpu_sparse` | hpc_a100 | default | **0.03811** | — | secondary |
| hst | standard | `numba_cpu_sparse` | hpc_ral_cpu | default | **1.09857** | **0.18309** | optimal |
| **Multi galaxy hard, Delaunay** |  |  |  |  |  |  |  |
| hst | standard | `jax_gpu_dense` | hpc_a100 | default | **0.02960** | — | experimental |
| **Multi galaxy hard, MGE** |  |  |  |  |  |  |  |
| hst | standard | `jax_cpu_dense` | hpc_ral_cpu | default | **0.03157** | — | experimental |
| hst | standard | `jax_gpu_dense` | hpc_a100 | default | **0.00113** | — | experimental |
| **Multi galaxy hard, Rectangular** |  |  |  |  |  |  |  |
| hst | standard | `jax_gpu_dense` | hpc_a100 | default | **0.02272** | — | experimental |
| **Point source image, Image plane** |  |  |  |  |  |  |  |
| simple | standard | `jax_cpu` | hpc_ral_cpu | certified | **0.01633** | — | optimal |
| simple | standard | `jax_cpu` | hpc_ral_cpu | default | **0.00095** | — | optimal |
| simple | standard | `jax_gpu` | hpc_a100 | certified | **0.00008** | — | optimal |
| simple | standard | `jax_gpu` | hpc_a100 | default | **0.00040** | — | optimal |
| **Point source source, Source plane** |  |  |  |  |  |  |  |
| simple | standard | `jax_cpu` | hpc_a100 | default | **0.00010** | — | experimental |
| simple | standard | `jax_cpu` | hpc_ral_cpu | default | **0.00006** | — | optimal |
| simple | standard | `jax_gpu` | hpc_a100 | default | **0.00012** | — | optimal |
| **Weak, Isothermal** |  |  |  |  |  |  |  |
| simple | standard | `jax_cpu_dense` | hpc_a100 | default | **0.00006** | — | experimental |
| simple | standard | `jax_cpu_dense` | hpc_ral_cpu | default | **0.00004** | — | optimal |
| simple | standard | `jax_gpu_dense` | hpc_a100 | default | **0.00001** | — | optimal |

Coverage: 10 optimal cell(s) not measured.

- multi_dataset/delaunay_joint · euclid · jax_gpu_dense_fp64 · hpc_a100 · default · runtime
- multi_dataset/delaunay_joint · euclid · jax_gpu_dense_fp64 · hpc_a100 · default · breakdown
- multi_dataset/delaunay_joint · euclid · numba_cpu_sparse_fp64 · hpc_ral_cpu · default · runtime
- multi_dataset/delaunay_joint · euclid · numba_cpu_sparse_fp64 · hpc_ral_cpu · default · breakdown
- multi_dataset/delaunay_joint_colour · hst_f160w · jax_gpu_dense_fp64 · hpc_a100 · default · runtime
- multi_dataset/delaunay_joint_colour · hst_f160w · jax_gpu_dense_fp64 · hpc_a100 · default · breakdown
- multi_dataset/delaunay_joint_colour · hst_f160w · jax_gpu_dense_fp64 · hpc_a100 · independent_bands · runtime
- multi_dataset/delaunay_joint_colour · hst_f160w · numba_cpu_sparse_fp64 · hpc_ral_cpu · default · runtime
- multi_dataset/delaunay_joint_colour · hst_f160w · numba_cpu_sparse_fp64 · hpc_ral_cpu · default · breakdown
- multi_dataset/delaunay_joint_colour · hst_f160w · numba_cpu_sparse_fp64 · hpc_ral_cpu · independent_bands · runtime

</details>

<details><summary>autolens — script timings</summary>

End-to-end wall-clock time of the workspace scripts a user runs, split into each script's own stages. Every time includes imports, file I/O, JAX compilation, figures and sampling, so it is not a likelihood cost and is never compared with the runtime table. Cold runs start with empty caches (download, JAX compilation cache); cached runs reuse them. A stage stopped by the producer's time cap is shown as stopped, never as a measured time.

| Script | Dataset | Run | Hardware class | Status | Script wall time (s) | Longest finished stage | Stopped |
|---|---|---|---|---|---:|---|---|
| `scripts/cluster/simulator.py` | simple | cold | hpc_ral_cpu | current | **43.1** | figures (18.7 s) | complete |
| `scripts/cluster/simulator.py` | simple | cold | local_laptop | superseded | **55.1** | figures (25.9 s) | complete |
| `scripts/cluster/simulator.py` | simple | cached | hpc_ral_cpu | current | **38.4** | figures (18.7 s) | complete |
| `scripts/cluster/simulator.py` | simple | cached | local_laptop | superseded | **52.9** | figures (27.4 s) | complete |
| `scripts/cluster/start_here.py` | pandora | cached | hpc_ral_cpu | current | **&gt; 1835.3** | fit (1004.9 s) | result_figures: stopped at the cap |
| `scripts/cluster/start_here.py` | pandora | cached | local_laptop | superseded | **&gt; 1846.4** | model_figure (38.0 s) | fit: stopped at the cap; result_figures: not reached |

</details>

<details><summary>Capture, qualification and legacy diagnostics</summary>


## lens

<!-- pulse:instance name=lens receipt=41062636a7f86e45863852fab2446f669bca6989 outcome=ok shown=41062636a7f86e45863852fab2446f669bca6989 -->

Project `autolens_profiling`, scope `likelihood-lifecycle`, read from [PyAutoLabs/autolens_profiling](https://github.com/PyAutoLabs/autolens_profiling) `dashboard/catalogue.json` at [`41062636`](https://github.com/PyAutoLabs/autolens_profiling/tree/41062636a7f86e45863852fab2446f669bca6989); producer revision `c791be2b`; generated 2026-12-27T10:49:19Z; comparison policy `no-temporal-comparisons`. [Project dashboard](https://pyautolabs.github.io/autolens_profiling/) · [receipt](https://github.com/PyAutoLabs/PyAutoPulse/blob/main/receipts/lens.json).

- **Integrity:** ok
- **Freshness:** freshness policy unspecified · evidence time unknown (evidence unknown (No common measurement wall-clock across legacy evidence; inspect each record's measured_at.))
- **Qualification:** 0/1681 records · 0/0 comparisons qualified
- **Lifecycle:** 724 current · 957 superseded · 103 archived (producer-declared)

### lens / limitations

- Phase-0 labels (autolens_profiling#442): nothing was re-measured. A current record is the canonical cell row on a reference host class for a planned baseline cell.
- Day zero (catalogue/day_zero.json, autolens_profiling#499; lifecycle report section 3.6): a current record carries day_zero 2026.10.25.1 when its class is optimal or secondary, its regime is standard, it is on a reference host (hpc_ral_cpu, hpc_a100), its release_pin is the tag, and its cell has a current parity match and a fit figure; a passing cell is stamped whole. A phase-6 gradient record never decides a cell but carries its stamp when it is measured on the tag and its finite-difference check passed (human ruling 2026-11-01, #506). Experimental rows, size variants and rows off the tag are not stamped. PyAutoPulse freezes the stamped records as its day_zero snapshot.
- Classes come from the PyAutoPulse designation records (decisions.yaml kind: designation, mirrored in catalogue/pulse_designations.json; autolens_profiling#497): the designated optimal setup on its likelihood x standard regime x hardware class (hpc_ral_cpu = cpu_many_core, hpc_a100 = gpu_a100) is class optimal with that decision_id, a named secondary is class secondary with it, and any other setup on a designated key is experimental. Rows on local_* hosts or in a non-standard regime (source_pixels_<n>) inherit the role as class secondary with an 'undesignated_regime_or_host' limitation and no decision_id. The held datacube/delaunay hpc_a100 group (catalogue/designation_holds.json) keeps its provisional label: class secondary with 'provisional_optimal: true' (or provisional_secondary), and its planned_cells carry the provisional class. A hold marked unmeasured plans the cells of a likelihood which has no rows yet.
- Standard source-pixel counts are Delaunay 1250 and rectangular 1225 (35x35). No committed row is at the standard size; current pixelized rows carry a size_fallback limitation.
- Records whose key has no current row (laptop-only, experiment-only, or outside the planned cells) are not rendered; coverage.excluded counts them per key. Every row stays in the companion v2 setup catalogue (dashboard/catalogue/setups.json).
- Historical recommendations and hazard findings name v2 setups and stay in the companion catalogue until they are re-bound to v3 setup_ids.
- Parity records (measurement parity) transcribe a cell's parity.json witness: metric abs_delta_log_likelihood = \|log L - reference log L\| beside its tolerance, the signed values and the witness status in the record's parity block. A not_assessed witness has no value and yields no record; parity_witnesses lists every witness file.
- resources (cpus_per_eval, peak_rss_gb) comes from the row's own resources block, or for rows measured before it existed from catalogue/peak_rss_backfill.json (sacct MaxRSS: per leg for RAL array tasks, a job-level upper bound for multi-leg A100 jobs).
- projected_node_throughput on runtime records is basis projected, not measured, and only onto the declared host (catalogue/reference_hosts.json) whose host_class the row was measured on (other host classes: not_projected): workers = min(cores / cpus_per_eval, memory / peak_rss_gb), and one per GPU on a GPU host, times the declared parallel efficiency 1.0 (an upper bound, unmeasured; phase 4 measures it), over the per-call time (numba warm iid median, JAX vmap per-call). The sampler's batch ceiling (Nautilus n_batch) is not modelled.
- estimated_12_core on numba CPU runtime records (setup_id numba_cpu*) is basis estimate, not measured: value_s = the per-call time (numba warm iid median) / 6, the human's estimate of one call at 12 cores (ruling 2026-10-26). Nothing ran at 12 cores.
- Carried-forward pins (catalogue/release_revisions.json carry_forward): a record measured on a declared 'from' tag in a declared domain publishes the 'to' tag as release_pin without a rerun; measured_release_pin and its library SHAs stay as provenance and identity.software.release_pin_basis starts 'carried_forward' (2026.10.23.1 -> 2026.10.25.1, imaging only, human ruling 2026-10-26).
- Properties records (measurement properties, autolens_profiling#570) hold named checks of one likelihood from its properties.json witness, with no grade of the whole. They are not timings, never carry day_zero, and may be current on a local_* host. Each describes the backend its setup names: a numba result says nothing about the JAX likelihood. A check whose tolerance no human has agreed for that likelihood reads inconclusive.

### lens / excluded by the producer

- `no-current/fa262c42d1c1fa9abab8`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/alma/jax_gpu_dense_fp64_nufft/hpc_a100/breakdown.json))
- `no-current/b74ff954389bac73c0a8`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/alma/jax_gpu_sparse_fp64_wtilde/hpc_a100/breakdown.json))
- `no-current/a34872fd7c903ef8d000`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/alma/jax_gpu_dense_fp64_nufft/hpc_a100/breakdown.json))
- `no-current/36547b1b316c2dab4c2e`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/alma/jax_gpu_sparse_fp64_wtilde/hpc_a100/breakdown.json))
- `no-current/478b9b5c5f35f7b0fb61`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/alma/jax_gpu_dense_fp64_nufft/hpc_a100/breakdown.json))
- `no-current/6a76add1c536baf31685`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/alma/jax_gpu_sparse_fp64_wtilde/hpc_a100/breakdown.json))
- `no-current/5376e5d1b8f00b4f6e78`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/alma_high/jax_gpu_dense_fp64_nufft/hpc_a100/breakdown.json))
- `no-current/5c24ba04fa0343afbbec`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/alma_high/jax_gpu_dense_mixed_nufft/hpc_a100/breakdown.json))
- `no-current/7cb5611f3c6175283d2e`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/alma_high/jax_gpu_sparse_fp64_wtilde/hpc_a100/breakdown.json))
- `no-current/3de4a78aab8eac55ba0c`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/alma_high/jax_gpu_dense_fp64_nufft/hpc_a100/breakdown.json))
- `no-current/aa4597cf89f849903cf6`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/alma_high/jax_gpu_dense_mixed_nufft/hpc_a100/breakdown.json))
- `no-current/670498455c76cf8f0df5`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/alma_high/jax_gpu_sparse_fp64_wtilde/hpc_a100/breakdown.json))
- `no-current/fa4ba3f437dae2a5b2a5`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/alma_high/jax_gpu_dense_fp64_nufft/hpc_a100/breakdown.json))
- `no-current/39a4c0dd138cbe5b5e98`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/alma_high/jax_gpu_dense_mixed_nufft/hpc_a100/breakdown.json))
- `no-current/65407474fe2e4ef8b628`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/alma_high/jax_gpu_sparse_fp64_wtilde/hpc_a100/breakdown.json))
- `no-current/c60302d2a01d3deae2c7`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/jvla/jax_gpu_dense_fp64_nufft/hpc_a100/breakdown.json))
- `no-current/3e6c652ca2b5e13e724c`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/jvla/jax_gpu_dense_mixed_nufft/hpc_a100/breakdown.json))
- `no-current/a5055066b8551ef44ef6`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/jvla/jax_gpu_sparse_fp64_wtilde/hpc_a100/breakdown.json))
- `no-current/9aa64cf8a3e905866534`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/jvla/jax_gpu_dense_fp64_nufft/hpc_a100/breakdown.json))
- `no-current/4827c875cd4829835031`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/jvla/jax_gpu_dense_mixed_nufft/hpc_a100/breakdown.json))
- `no-current/ce1a16ae9f3a8641deff`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/jvla/jax_gpu_sparse_fp64_wtilde/hpc_a100/breakdown.json))
- `no-current/d78d2cce21403da69323`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/jvla/jax_gpu_dense_fp64_nufft/hpc_a100/breakdown.json))
- `no-current/c942faee01a635763191`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/jvla/jax_gpu_dense_mixed_nufft/hpc_a100/breakdown.json))
- `no-current/43e54c157c12c0d8bf9a`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/jvla/jax_gpu_sparse_fp64_wtilde/hpc_a100/breakdown.json))
- `no-current/4a0a7126ca43990f501e`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/delaunay/sdp81/jax_gpu_sparse_fp64_wtilde/hpc_a100/breakdown.json))
- `no-current/a4ea3fd3c1790e259fb3`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/delaunay/sdp81/jax_gpu_sparse_fp64_wtilde/hpc_a100/breakdown.json))
- `no-current/2f4258e5f9ae9da1d510`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/delaunay/sdp81/jax_gpu_sparse_fp64_wtilde/hpc_a100/breakdown.json))
- `no-current/40faeb7b8e8abca042bc`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/sdp81/jax_gpu_dense_fp64_nufft/hpc_a100/breakdown.json))
- `no-current/c5c6c00e28116c0255e7`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/sdp81/jax_gpu_sparse_fp64_wtilde/hpc_a100/breakdown.json))
- `no-current/4ef0be66369e1a15ce8b`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/sdp81/jax_gpu_dense_fp64_nufft/hpc_a100/breakdown.json))
- `no-current/e8b56a1e92c9133ebcd0`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/sdp81/jax_gpu_sparse_fp64_wtilde/hpc_a100/breakdown.json))
- `no-current/de3e1a4c6f03fcab2e97`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/sdp81/jax_gpu_dense_fp64_nufft/hpc_a100/breakdown.json))
- `no-current/3a0362eb1742ac250c1d`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/sdp81/jax_gpu_sparse_fp64_wtilde/hpc_a100/breakdown.json))
- `no-current/37f546d43937aba98b62`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/rectangular/sdp81/jax_gpu_sparse_fp64_wtilde/hpc_a100/breakdown.json))
- `no-current/e2c8effc98834ffad93d`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/rectangular/sdp81/jax_gpu_sparse_fp64_wtilde/hpc_a100/breakdown.json))
- `no-current/caf9037151cb3dcba4c3`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/rectangular/sdp81/jax_gpu_sparse_fp64_wtilde/hpc_a100/breakdown.json))
- `no-current/30074e4c94cb3b07f776`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/delaunay/sdp81/numba_cpu_sparse_fp64_wtilde/hpc_ral_cpu/breakdown.json))
- `no-current/7f37c2de31224c053e38`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/delaunay/sdp81/numba_cpu_sparse_fp64_wtilde/hpc_ral_cpu/breakdown.json))
- `no-current/7f880a624b1fc3d8ad2e`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/delaunay/sdp81/numba_cpu_sparse_fp64_wtilde/hpc_ral_cpu/breakdown.json))
- `no-current/7cabce54a4d710b37313`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/rectangular/sdp81/numba_cpu_sparse_fp64_wtilde/hpc_ral_cpu/breakdown.json))
- `no-current/0522961f290c51012998`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/rectangular/sdp81/numba_cpu_sparse_fp64_wtilde/hpc_ral_cpu/breakdown.json))
- `no-current/7cff33aa7f2488078c8c`: No current record on this key: likelihood x instrument is not a planned baseline cell. Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/rectangular/sdp81/numba_cpu_sparse_fp64_wtilde/hpc_ral_cpu/breakdown.json))
- `no-current/abcb15986b8ebabbefbb`: No current record on this key: scan/experiment/history rows only (never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/cluster/image_plane/simple/jax_cpu_na_fp64/hpc_ral_cpu/experiments/robust_settings_sweep/breakdown.json))
- `no-current/b351c674fdc3e083bf5a`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay/euclid/jax_gpu_dense_fp64/local_gpu/light_fixed/experiments/library_n1250/breakdown.json))
- `no-current/e3d35b23d1be0342b7d8`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay/euclid/jax_gpu_dense_mixed/local_gpu/light_fixed/experiments/library_n1250/breakdown.json))
- `no-current/64ae10651fe338e809e7`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay/euclid/jax_gpu_dense_fp64/local_gpu/light_fixed/experiments/library_n1250/breakdown.json))
- `no-current/e5dce29a60b6062d02a2`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay/euclid/jax_gpu_dense_mixed/local_gpu/light_fixed/experiments/library_n1250/breakdown.json))
- `no-current/43ed3d6b081673ee6f1e`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/rectangular/euclid/jax_gpu_dense_fp64/local_gpu/light_fixed/experiments/library_n1225/breakdown.json))
- `no-current/e9aacc78f8268011feff`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/rectangular/euclid/jax_gpu_dense_fp64/local_gpu/light_fixed/experiments/library_n1225/breakdown.json))
- `no-current/f1b963e99a30d4ee7a7f`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay/hst/jax_gpu_dense_mixed/local_gpu/light_fixed/experiments/library/breakdown.json))
- `no-current/054577b909c4a27c55da`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay/hst/jax_gpu_dense_mixed/local_gpu/light_fixed/experiments/library/breakdown.json))
- `no-current/f4a1f86043bfaf914092`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay_nn/hst/jax_gpu_dense_mixed/local_gpu/light_fixed/experiments/library/breakdown.json))
- `no-current/52fa22cdedf5dfe3d27e`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay_nn/hst/jax_gpu_dense_mixed/local_gpu/light_fixed/experiments/library/breakdown.json))
- `no-current/747901abe91e8cf66ba8`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/rectangular/hst/jax_gpu_dense_mixed/local_gpu/light_fixed/experiments/library/breakdown.json))
- `no-current/d58f51a179f973738a84`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/rectangular/hst/jax_gpu_dense_mixed/local_gpu/light_fixed/experiments/library/breakdown.json))
- `no-current/2823c0a983875776d0c0`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/alma/jax_cpu_dense_fp64_nufft/local_laptop/breakdown.json))
- `no-current/5f07d914f57a89946273`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/alma/jax_cpu_sparse_fp64_wtilde/local_laptop/breakdown.json))
- `no-current/16692cb897cd5313ba95`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/alma/jax_cpu_dense_fp64_nufft/local_laptop/breakdown.json))
- `no-current/311338dc332372387f08`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/alma/jax_cpu_sparse_fp64_wtilde/local_laptop/breakdown.json))
- `no-current/906dfe7b1c15e4742268`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/alma/jax_cpu_dense_fp64_nufft/local_laptop/breakdown.json))
- `no-current/02d2602e1b2022f6a6ee`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/alma/jax_cpu_sparse_fp64_wtilde/local_laptop/breakdown.json))
- `no-current/d9a1484262b944bbd9b4`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/alma_high/jax_cpu_dense_fp64_nufft/local_laptop/breakdown.json))
- `no-current/7373af4cacf924e8bc7a`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/alma_high/jax_cpu_dense_fp64_nufft/local_laptop/breakdown.json))
- `no-current/d9b55b76942e62a2996b`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/alma_high/jax_cpu_dense_fp64_nufft/local_laptop/breakdown.json))
- `no-current/6082b6baacd171b4426e`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/mge/ao/jax_cpu_dense_mixed/local_laptop/runtime.json))
- `no-current/25bcd73dc6490a64f366`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay/euclid/jax_cpu_dense_fp64/local_laptop/light_fixed/experiments/library_n1250_t8/breakdown.json))
- `no-current/efc004dfc5ee3c5418c6`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay/euclid/jax_cpu_dense_fp64/local_laptop/light_fixed/experiments/library_n1250_t8/breakdown.json))
- `no-current/abae43b4c2f50a24076a`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay/hst/jax_cpu_dense_fp64/local_laptop/light_fixed/experiments/library_n1250_t8/breakdown.json))
- `no-current/781d0695c9cd126bf3d2`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay/hst/jax_cpu_dense_fp64/local_laptop/light_fixed/experiments/library_n1250_t8/breakdown.json))
- `no-current/9cd77dc68e0000751852`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay/hst/jax_cpu_dense_fp64/local_laptop/runtime.json))
- `no-current/caa47b87284e5968862d`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay/hst/jax_cpu_dense_mixed/local_laptop/runtime.json))
- `no-current/49470034cab63b4b64c0`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay/hst/jax_cpu_sparse_mixed/local_laptop/runtime.json))
- `no-current/130c816e748e9500ff11`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay_nn/hst/jax_cpu_dense_fp64/local_laptop/light_fixed/experiments/library_t1/breakdown.json))
- `no-current/79df5eb9720a1775ebbe`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay_nn/hst/jax_cpu_dense_fp64/local_laptop/light_fixed/experiments/library_t1/breakdown.json))
- `no-current/f6980fd6171c49ab85c7`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/mge/hst/jax_cpu_dense_mixed/local_laptop/runtime.json))
- `no-current/d6184dffa97755cec6de`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/mge/hst/jax_cpu_sparse_fp64/local_laptop/runtime.json))
- `no-current/c4d3bb181b106195d8c6`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/mge/hst/jax_cpu_sparse_mixed/local_laptop/runtime.json))
- `no-current/b1e6e94aae18196e10b5`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/rectangular/hst/jax_cpu_dense_fp64/local_laptop/light_fixed/experiments/library_t1/breakdown.json))
- `no-current/93db90031f651a2865fe`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/rectangular/hst/jax_cpu_dense_fp64/local_laptop/light_fixed/experiments/library_t1/breakdown.json))
- `no-current/13c6c796790c86544384`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/rectangular/hst/jax_cpu_dense_fp64/local_laptop/runtime.json))
- `no-current/e0d6cd05441853b74ee3`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/rectangular/hst/jax_cpu_dense_mixed/local_laptop/runtime.json))
- `no-current/7a155fa11f8a3bf438e4`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/rectangular/hst/jax_cpu_sparse_mixed/local_laptop/runtime.json))
- `no-current/65d04b6539e893e55d2a`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/rectangular/hst/numba_cpu_sparse_fp64/local_laptop/mge_mass/runtime.json))
- `no-current/d676a7001e8404f308fc`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay/jwst/jax_cpu_dense_fp64/local_laptop/runtime.json))
- `no-current/fbabe5af862d5d57ecea`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay/jwst/jax_cpu_dense_mixed/local_laptop/runtime.json))
- `no-current/5b0b37f1b0c54124b299`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay/jwst/jax_cpu_sparse_mixed/local_laptop/runtime.json))
- `no-current/a1a8c9eec7c377ffd263`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/mge/jwst/jax_cpu_dense_mixed/local_laptop/runtime.json))
- `no-current/a2a4d4d44f876d1c5764`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/mge/jwst/jax_cpu_sparse_fp64/local_laptop/runtime.json))
- `no-current/4099e543a398efa65e92`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/mge/jwst/jax_cpu_sparse_mixed/local_laptop/runtime.json))
- `no-current/fd1c32a4d7217577a927`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/rectangular/jwst/jax_cpu_dense_fp64/local_laptop/runtime.json))
- `no-current/fbd87b11ddc0a91f381c`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/rectangular/jwst/jax_cpu_dense_mixed/local_laptop/runtime.json))
- `no-current/8a2e3526022376745424`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/rectangular/jwst/jax_cpu_sparse_mixed/local_laptop/runtime.json))
- `no-current/650ca80c04cb07ef3e2d`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/cluster/image_plane/macs_j0416/jax_cpu_na_fp64/local_laptop/certified_fallback/runtime.json))
- `no-current/240ea716003580db31b0`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/cluster/image_plane/macs_j0416/jax_cpu_na_fp64/local_laptop/certified_fallback/runtime.json))
- `no-current/75f80a8556de7f7a438f`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/cluster/source_plane/macs_j0416/jax_cpu_na_fp64/local_laptop/runtime.json))
- `no-current/b2788fcaefaffdcd8e5d`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/cluster/source_plane/macs_j0416/jax_cpu_na_fp64/local_laptop/parity.json))
- `no-current/28b18da8949bbd87f25d`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/cluster/source_plane/macs_j0416/jax_cpu_na_fp64/local_laptop/runtime.json))
- `no-current/e4e5b56cfcdb85b9f53c`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/cluster/image_plane/pandora/jax_cpu_na_fp64/local_laptop/certified_fallback/runtime.json))
- `no-current/af21853f9112dbf5150d`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/cluster/image_plane/pandora/jax_cpu_na_fp64/local_laptop/runtime.json))
- `no-current/18c1b38bd733ccac18dd`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/cluster/image_plane/pandora/jax_cpu_na_fp64/local_laptop/certified_fallback/parity.json))
- `no-current/75f7b166986e010ef275`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/cluster/image_plane/pandora/jax_cpu_na_fp64/local_laptop/certified_fallback/runtime.json))
- `no-current/bcee7f8a90ed17222c22`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/cluster/image_plane/pandora/jax_cpu_na_fp64/local_laptop/runtime.json))
- `no-current/7b497848b562591f279a`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/misc/cluster_scripts/pandora/jax_cpu_na_fp64/local_laptop/script_stages.json))
- `no-current/7ced06d80e652b1b0b76`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/cluster/source_plane/pandora/jax_cpu_na_fp64/local_laptop/runtime.json))
- `no-current/931a94d37fd10d50c96c`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/cluster/source_plane/pandora/jax_cpu_na_fp64/local_laptop/parity.json))
- `no-current/e5f2da7b679e8b88969c`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/cluster/source_plane/pandora/jax_cpu_na_fp64/local_laptop/runtime.json))
- `no-current/ec7e82386103a411c769`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/cluster/image_plane/simple/jax_cpu_na_fp64/local_laptop/certified_fallback/runtime.json))
- `no-current/ed3ff7c29ae68ce4ad38`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/cluster/image_plane/simple/jax_cpu_na_fp64/local_laptop/experiments/robust_settings_sweep_draws53_73_81/breakdown.json))
- `no-current/1bb1e895d4a94842457d`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/cluster/image_plane/simple/jax_cpu_na_fp64/local_laptop/certified_fallback/parity.json))
- `no-current/b13114b5e0099d16fb1d`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/cluster/image_plane/simple/jax_cpu_na_fp64/local_laptop/certified_fallback/runtime.json))
- `no-current/a4c00d29b360c75d4519`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/sma/jax_cpu_sparse_fp64_wtilde/local_laptop/breakdown.json))
- `no-current/0ffc1db48feb05c81f95`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/sma/jax_cpu_sparse_fp64_wtilde/local_laptop/breakdown.json))
- `no-current/764f45baac5e3ebbfa7a`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/sma/jax_cpu_sparse_fp64_wtilde/local_laptop/breakdown.json))
- `no-current/2f7c6acd428a359eecaa`: No current record on this key: laptop/local-GPU rows only (R7: never current). Kept in the companion v2 catalogue. ([evidence](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/sma/jax_cpu_dense_mixed_nufft/local_laptop/runtime.json))
</details>

## Likelihood Properties

Does each likelihood always return a value, give the same answer twice, change smoothly and agree with mock data? 2 of 40 rows have been checked for the default likelihood.

“Stable?” Not measured 38, Stable 2. “Smooth?” Not measured 38, Rough 1, Smooth 1. “Mock data” Not measured 38, Unclear 1, Agrees 1.

0 of 2 records use the optimal set-up; any other is labelled. Records by backend: JAX CPU 2.

- **Latest findings** Measured on 2026-12-23: “Smooth” fails on JAX CPU, secondary, for Point source, source plane. Of 6 slices at the sampled scale: spike in 2 (a kink or spike counts as a rough direction). 326 extra evaluations around irregular places. Not seen: structure narrower than the spacing (0.001 and 1e-05), or below 0.001 of a slice's range (a jump must be about 0.002 of it, and more on a slope). “Mock data” is unclear on JAX CPU, secondary, for Point source, source plane. Mean chi-squared is +0.0148 from the expected 6 (as a fraction), +/- 0.072; scatter 0.408 +/- 0.037. A bias of 0.31 would be found in about 9 runs of 10 with many degrees of freedom, as few as half at 6, fewer below. Not agreed for this likelihood: mock_bias_se_v1 = 3 (only for weak). At the proposed values it would pass. “Local shape” is unclear on JAX CPU, secondary, for Weak lensing, isothermal. Condition number 141; least constrained: galaxies.lens.mass.centre.centre_1; Hessian asymmetry 7.6e-12 (hessian_asymmetry_v1 = 0.001). Reported only: no limit is set, so it neither passes nor fails.
- **What is still unknown** No result for the default likelihood: Imaging, Delaunay pixels; Imaging, Delaunay pixels, natural neighbour; Imaging, Gaussian light (MGE); and 18 more. Checks without an answer, counted in each record: unclear 2, cannot be checked 1. Parameter limits are not counted for 2 records with no prior limits to test. A check at one point says nothing about other points, and a result for one backend says nothing about another.
- **Compared with last time** No comparison yet: no check has been repeated with the same set-up.

- **Fails**: the check ran and the likelihood did not pass it.
- **Unclear**: the check ran and could not settle the question.
- **Not measured**: the check has not been run.
- **Cannot be checked**: the check cannot be made for this likelihood or set-up.
- **Passes**: the check ran and the likelihood passed it.
- A smoothness check that failed says what it found, the most serious first. “Jumps”: the value breaks suddenly. “Rough”: a kink, a narrow spike or scatter. “Flat”: the value does not change. “Not smooth” means the producer did not say which.
- “Faults” are numerical errors, such as a result that is not a number. “Declined” models are ones the likelihood rules out on purpose. A declined model is not a fault.
- “Expected” and “unexpected” are the producer's own labels, kept apart from the result: a check can fail as expected. No label means the producer gave none.

<details><summary>Every property record</summary>

| Likelihood | Instrument | Set-up | Returns a value | Same answer twice | Parameter limits | Smooth | Mock data | Local shape | Other checks | Why, and what was tested | Measured |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Imaging, Delaunay pixels | Adaptive optics | Default | Not measured | — | — | — | — | — | — | — | — |
| Imaging, Delaunay pixels | Euclid | Default | Not measured | — | — | — | — | — | — | — | — |
| Imaging, Delaunay pixels | Hubble | Default | Not measured | — | — | — | — | — | — | — | — |
| Imaging, Delaunay pixels | JWST | Default | Not measured | — | — | — | — | — | — | — | — |
| Imaging, Delaunay pixels, natural neighbour | Hubble | Default | Not measured | — | — | — | — | — | — | — | — |
| Imaging, Gaussian light (MGE) | Adaptive optics | Default | Not measured | — | — | — | — | — | — | — | — |
| Imaging, Gaussian light (MGE) | Euclid | Default | Not measured | — | — | — | — | — | — | — | — |
| Imaging, Gaussian light (MGE) | Hubble | Default | Not measured | — | — | — | — | — | — | — | — |
| Imaging, Gaussian light (MGE) | JWST | Default | Not measured | — | — | — | — | — | — | — | — |
| Imaging, rectangular pixels | Adaptive optics | Default | Not measured | — | — | — | — | — | — | — | — |
| Imaging, rectangular pixels | Euclid | Default | Not measured | — | — | — | — | — | — | — | — |
| Imaging, rectangular pixels | Hubble | Default | Not measured | — | — | — | — | — | — | — | — |
| Imaging, rectangular pixels | JWST | Default | Not measured | — | — | — | — | — | — | — | — |
| Interferometer, Delaunay pixels | SMA | Default | Not measured | — | — | — | — | — | — | — | — |
| Interferometer, Delaunay pixels | ALMA | Default | Not measured | — | — | — | — | — | — | — | — |
| Interferometer, Delaunay pixels | ALMA high resolution | Default | Not measured | — | — | — | — | — | — | — | — |
| Interferometer, Delaunay pixels | JVLA | Default | Not measured | — | — | — | — | — | — | — | — |
| Interferometer, Gaussian light (MGE) | SMA | Default | Not measured | — | — | — | — | — | — | — | — |
| Interferometer, rectangular pixels | SMA | Default | Not measured | — | — | — | — | — | — | — | — |
| Interferometer, rectangular pixels | ALMA | Default | Not measured | — | — | — | — | — | — | — | — |
| Interferometer, rectangular pixels | ALMA high resolution | Default | Not measured | — | — | — | — | — | — | — | — |
| Interferometer, rectangular pixels | JVLA | Default | Not measured | — | — | — | — | — | — | — | — |
| Datacube, Delaunay pixels | SMA | Default | Not measured | — | — | — | — | — | — | — | — |
| Datacube, Delaunay pixels | ALMA | Default | Not measured | — | — | — | — | — | — | — | — |
| Datacube, Delaunay pixels | ALMA high resolution | Default | Not measured | — | — | — | — | — | — | — | — |
| Several datasets, Delaunay pixels | Hubble | Default | Not measured | — | — | — | — | — | — | — | — |
| Several galaxies, Delaunay pixels | Hubble | Default | Not measured | — | — | — | — | — | — | — | — |
| Several galaxies, Gaussian light (MGE) | Hubble | Default | Not measured | — | — | — | — | — | — | — | — |
| Several galaxies, rectangular pixels | Hubble | Default | Not measured | — | — | — | — | — | — | — | — |
| Many galaxies (hard), Delaunay pixels | Hubble | Default | Not measured | — | — | — | — | — | — | — | — |
| Many galaxies (hard), Gaussian light (MGE) | Hubble | Default | Not measured | — | — | — | — | — | — | — | — |
| Many galaxies (hard), rectangular pixels | Hubble | Default | Not measured | — | — | — | — | — | — | — | — |
| Group, Delaunay pixels | Euclid | Default | Not measured | — | — | — | — | — | — | — | — |
| Group, Gaussian light (MGE) | Euclid | Default | Not measured | — | — | — | — | — | — | — | — |
| Group, rectangular pixels | Euclid | Default | Not measured | — | — | — | — | — | — | — | — |
| Point source, source plane | Simulated | jax_cpu, secondary, local_laptop | Passes; failure fraction: 0 ± 0.007392 fraction of the prior; 0 faults, 0 declined, of 256; declined by NumPy but finite on JAX: 0 | Passes; largest change: 0 log likelihood; 0 faults, 0 declined, of 30 | Cannot be checked | Fails; largest irregularity: 0.06567 fraction of the slice's range; limit 0.001 of the slice's range; 0 faults, 0 declined, of 572; directions: 1 smooth, 0 with jumps, 2 rough, 0 flat; extra evaluations: 326 | Unclear; chi squared bias: 0.01477 ± 0.07213 fraction of the expected chi-squared; limit 3 standard errors; 0 faults, 0 declined, of 32 | Cannot be checked | — | local shape: Only for a smooth likelihood; smoothness found: spike. mock data: Mean chi-squared is +0.0148 from the expected 6 (as a fraction), +/- 0.072; scatter 0.408 +/- 0.037. A bias of 0.31 would be found in about 9 runs of 10 with many degrees of freedom, as few as half at 6, fewer below. Not agreed for this likelihood: mock_bias_se_v1 = 3 (only for weak). At the proposed values it would pass. parameter limits: No free parameter has a finite prior limit. returns a value: 256 of 256 evaluations returned a finite value. same answer twice: Largest change 0 in log-likelihood over a second call, a fresh compile, a batch, a reversed batch. smooth: Of 6 slices at the sampled scale: spike in 2 (a kink or spike counts as a rough direction). 326 extra evaluations around irregular places. Not seen: structure narrower than the spacing (0.001 and 1e-05), or below 0.001 of a slice's range (a jump must be about 0.002 of it, and more on a slope). limitation: undesignated_regime_or_host: host local_laptop inherits the optimal role of designation point-source-source-source-plane-standard-cpu-many-core (standard regime, cpu_many_core) without its decision_id. limitation: properties_backend: these checks describe the jax likelihood only. tested at: Median of every free prior, which is the true lens of the simulation. model: 5 parameters: The model's free parameters, in physical units. | [2026-12-23, 2026.8.17.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/point_source_source/source_plane/simple/jax_cpu_na_fp64/local_laptop/properties.json) |
| Point source, image plane | Simulated | Default | Not measured | — | — | — | — | — | — | — | — |
| Cluster, image plane | Simulated | Default | Not measured | — | — | — | — | — | — | — | — |
| Cluster, source plane | Simulated | Default | Not measured | — | — | — | — | — | — | — | — |
| Weak lensing, isothermal | Simulated | jax_cpu_dense, secondary, local_laptop | Passes; failure fraction: 0 ± 0.007392 fraction of the prior; 0 faults, 0 declined, of 256; declined by NumPy but finite on JAX: 0 | Passes; largest change: 2.274e-13 log likelihood; limit 1e-06 in log-likelihood; 0 faults, 0 declined, of 30 | Cannot be checked | Passes; largest irregularity: 3.055e-11 fraction of the slice's range; limit 0.001 of the slice's range; 0 faults, 0 declined, of 246; directions: 3 smooth, 0 with jumps, 0 rough, 0 flat; extra evaluations: 0 | Passes; chi squared bias: -0.006461 ± 0.003931 fraction of the expected chi-squared; limit 3 standard errors; 0 faults, 0 declined, of 32 | Unclear; condition number: 140.8; 0 faults, 0 declined, of 10 | — | local shape: Condition number 141; least constrained: galaxies.lens.mass.centre.centre_1; Hessian asymmetry 7.6e-12 (hessian_asymmetry_v1 = 0.001). Reported only: no limit is set, so it neither passes nor fails. mock data: Mean chi-squared is -0.00646 from the expected 3000 (as a fraction), +/- 0.0039; scatter 0.0222 +/- 0.0026. A bias of 0.017 would be found in about 9 runs of 10 with many degrees of freedom, as few as half at 6, fewer below. parameter limits: No free parameter has a finite prior limit. returns a value: 256 of 256 evaluations returned a finite value. same answer twice: Largest change 2.27e-13 in log-likelihood over a second call, a fresh compile, a batch, a reversed batch. smooth: Of 6 slices at the sampled scale: all smooth. Not seen: structure narrower than the spacing (0.001 and 1e-05), or below 0.001 of a slice's range (a jump must be about 0.002 of it, and more on a slope). limitation: undesignated_regime_or_host: host local_laptop inherits the optimal role of designation weak-isothermal-standard-cpu-many-core (standard regime, cpu_many_core) without its decision_id. limitation: properties_backend: these checks describe the jax likelihood only. tested at: The true model of the simulated catalogue. model: 5 parameters: The model's free parameters, in physical units. | [2026-12-23, 2026.8.17.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/weak/isothermal/simple/jax_cpu_dense_fp64/local_laptop/properties.json) |

</details>

How this is measured: A numerical failure fails a check, unless its entry says otherwise. Models the likelihood declines are counted separately and are never failures. On JAX, a model that NumPy declines to build counts as declined, and an exception from the likelihood itself is always a failure. If every model is declined, the check is unclear. A check that needs a limit is unclear until a human agrees that limit for that kind of likelihood.

- **Returns a value**: 256 models drawn from the prior. It passes if none gives a numerical failure, so it needs no limit. On JAX it also counts the models that NumPy declines to build but JAX gives a finite value.
- **Same answer twice**: 30 evaluations, or 24 when nothing is compiled (numba). Each of six models is repeated by a second call, a fresh compile, a batch and a reversed batch; numba uses a second call, another order and the reverse order. It fails if one way gives a value and another gives none, so a batch or compile that fails counts as a failure. A model that fails every way does not fail this check if others give values. It reports the largest change in log-likelihood. An exact repeat passes; any other change is compared with an agreed limit.
- **Parameter limits**: one parameter at a time, at each finite prior limit and just inside it. It passes if none gives a numerical failure. It cannot be checked when no parameter has a finite limit, as when every prior is Gaussian. “Stable?” is then judged on the other two checks.
- **Smooth**: 246 evaluations: 41 points along each of three directions, in a wide and a narrow window. Up to three irregular places in a slice are sampled 5, 25 and 125 times more finely, at most 489 more evaluations per slice. An irregularity that remains at all three is a jump, kink, spike or roughness, and fails; one that is not settled is unclear. A direction with no change in either window is flat, and fails. If only the narrow slice shows no change above rounding, it is ignored when the wide slice changes around the point but predicts too little to see, and flat when that predicts clearly more. Otherwise it is unclear, as when the wide slice is level there too.

  Smooth means smooth at the spacing tested: steps of 0.001 and 0.00001 along the direction, in the units of the parameters. Narrower structure can be missed. An irregularity below 0.1% of the change in log-likelihood along the slice counts as smooth, so a jump must be about 0.2% of that change to be seen, and more on a slope. A larger irregularity is still unclear if it is below 0.000001 in log-likelihood, and so are some sharp dips and cusps.
- **Mock data**: 32 mocks of the true model, with the noise of the dataset being fitted. It compares the mean chi-squared at that model with its expected value. The difference, the bias, is compared with 3 standard errors. It also reports a bias it would find in about 9 runs of 10 with many degrees of freedom, but in as few as half with 6, and fewer below. It can show a problem; it cannot show that a full fit is calibrated.
- **Local shape**: two gradients per parameter, at the test point. It gives the ratio of the strongest to the weakest curvature, in units of the prior widths, and the least constrained parameter. Reported only: no limit is set, so it never passes, and it fails only if a gradient fails. It needs two or more parameters and a smooth JAX likelihood.

## Gradients

12 of 77 gradient records pass the check. A fail does not always mean a wrong gradient. If the likelihood itself is rough, flat or noisy, this check cannot settle it.

46 of 77 records use the optimal set-up: 34 of 40 on GPU and 12 of 37 on CPU. The rest are labelled. For 25 of 40 rows the best CPU set-up is numba, which has no gradients, so any CPU gradient there comes from a JAX set-up instead.

By row: Not smooth 22, Matches 6, Wrong here 5, Not settled 4, CPU and GPU differ 1, Flat steps 1, Not measured 1. 39 of 40 rows have a gradient for the default likelihood.

- **Where they agree** Several galaxies, Gaussian light (MGE); Many galaxies (hard), Gaussian light (MGE); Group, Gaussian light (MGE); Point source, source plane; Cluster, source plane; Weak lensing, isothermal.
- **What is still unknown** No gradient for the default likelihood: Cluster, image plane. CPU and GPU disagree: Imaging, Delaunay pixels (JWST); Imaging, Delaunay pixels, natural neighbour; Interferometer, Delaunay pixels (JVLA); Group, Delaunay pixels. The cause is not confirmed for 22 of 40 rows; the Why column says which. Each gradient was checked at one point in parameter space.
- **How old is this?** Measured from 2026-11-01 to 2026-12-04: 73 on release 2026.10.25.1, 4 on release 2026.12.1.1. Gradient fixes have landed since these records were measured. [PyAutoArray#672](https://github.com/PyAutoLabs/PyAutoArray/pull/672) came after 73 of the 77 and [was checked](https://github.com/PyAutoLabs/autolens_profiling/blob/07a9cf2d00631a7c2bd4c95b25349f544fa357ba/wiki/research/gradient_campaign_impact_border_tie.md): it changes none of their results. [PyAutoGalaxy#862](https://github.com/PyAutoLabs/PyAutoGalaxy/pull/862) came after all 77 and has not been checked against them.

- **Matches**: the gradient agrees with the check in every direction.
- **Wrong here**: the check settles on a different value, at this point.
- **Flat steps**: the likelihood does not move over tiny steps.
- **Not smooth**: the check never settles, and a linked record shows the likelihood is rough.
- **Not settled**: the check never settles.

Likelihood and gradient together, against the likelihood alone: 1.3× to 11.6× on CPU, 1.2× to 3.1× on GPU.

“Error” is the largest one from an older check that used two large steps. It does not decide the result, so a gradient that matches can still show a large error.

<details><summary>Every gradient record</summary>

| Likelihood | Instrument | Set-up | Likelihood time | Likelihood + gradient | Cost | Error (older check) | Result | Why | Measured |
|---|---|---|---:|---:|---:|---:|---|---|---|
| Imaging, Delaunay pixels | Adaptive optics | jax_gpu_dense | 345 ms | 646 ms | 1.9× | 1.5 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay/ao/jax_gpu_dense_fp64/hpc_a100/gradient.json) |
| Imaging, Delaunay pixels | Euclid | jax_cpu_sparse, secondary | 1.2 s | 2.4 s | 2.1× | 0.95 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay/euclid/jax_cpu_sparse_fp64/hpc_ral_cpu/gradient.json) |
| Imaging, Delaunay pixels | Euclid | jax_gpu_dense | 41.8 ms | 59.7 ms | 1.4× | 0.95 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay/euclid/jax_gpu_dense_fp64/hpc_a100/gradient.json) |
| Imaging, Delaunay pixels | Hubble | jax_cpu_sparse, secondary | 2.8 s | 6.4 s | 2.3× | 0.1 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay/hst/jax_cpu_sparse_fp64/hpc_ral_cpu/gradient.json) |
| Imaging, Delaunay pixels | Hubble | jax_gpu_dense | 55.3 ms | 86.5 ms | 1.6× | 0.1 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay/hst/jax_gpu_dense_fp64/hpc_a100/gradient.json) |
| Imaging, Delaunay pixels | JWST | jax_cpu_sparse, secondary | 6.3 s | 15.8 s | 2.5× | 146 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. CPU also gives a different gradient from GPU for the same likelihood. The cause is not known. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay/jwst/jax_cpu_sparse_fp64/hpc_ral_cpu/gradient.json) |
| Imaging, Delaunay pixels | JWST | jax_gpu_dense | 82.8 ms | 132 ms | 1.6× | 115 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay/jwst/jax_gpu_dense_fp64/hpc_a100/gradient.json) |
| Imaging, Delaunay pixels, natural neighbour | Hubble | jax_cpu_sparse, secondary | 7.0 s | 28.5 s | 4.1× | 0.64 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. CPU also gives a different gradient from GPU for the same likelihood. The cause is not known. | [2026-11-02, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay_nn/hst/jax_cpu_sparse_fp64/hpc_ral_cpu/gradient.json) |
| Imaging, Delaunay pixels, natural neighbour | Hubble | jax_gpu_dense | 85.5 ms | 169 ms | 2.0× | 0.64 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/delaunay_nn/hst/jax_gpu_dense_fp64/hpc_a100/gradient.json) |
| Imaging, Gaussian light (MGE) | Adaptive optics | jax_cpu_dense | 433 ms | 1.6 s | 3.6× | 0.0048 | Wrong here, 1 of 3 directions agree | The test point is the prior's central value, a perfect circle. That is the cause measured for Hubble. This record checked no other point, so it cannot confirm it here. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/mge/ao/jax_cpu_dense_fp64/hpc_ral_cpu/gradient.json) |
| Imaging, Gaussian light (MGE) | Adaptive optics | jax_gpu_dense | 14.9 ms | 35.6 ms | 2.4× | 0.0048 | Wrong here, 1 of 3 directions agree | The test point is the prior's central value, a perfect circle. That is the cause measured for Hubble. This record checked no other point, so it cannot confirm it here. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/mge/ao/jax_gpu_dense_fp64/hpc_a100/gradient.json) |
| Imaging, Gaussian light (MGE) | Euclid | jax_cpu_dense | 8.5 ms | 25.8 ms | 3.0× | 0.24 | Wrong here, 0 of 3 directions agree | The test point is the prior's central value, a perfect circle. That is the cause measured for Hubble. This record checked no other point, so it cannot confirm it here. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/mge/euclid/jax_cpu_dense_fp64/hpc_ral_cpu/gradient.json) |
| Imaging, Gaussian light (MGE) | Euclid | jax_gpu_dense | 4.9 ms | 11.0 ms | 2.2× | 0.24 | Wrong here, 0 of 3 directions agree | The test point is the prior's central value, a perfect circle. That is the cause measured for Hubble. This record checked no other point, so it cannot confirm it here. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/mge/euclid/jax_gpu_dense_fp64/hpc_a100/gradient.json) |
| Imaging, Gaussian light (MGE) | Hubble | jax_cpu_dense | 19.8 ms | 67.9 ms | 3.4× | 0.0031 | Wrong here, 0 of 3 directions agree | The test point is the prior's central value, a perfect circle, where the gradient is wrong. It agrees once the model is moved slightly off the circle. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/mge/hst/jax_cpu_dense_fp64/hpc_ral_cpu/gradient.json) |
| Imaging, Gaussian light (MGE) | Hubble | jax_gpu_dense | 5.4 ms | 14.0 ms | 2.6× | 0.0031 | Wrong here, 0 of 3 directions agree | The test point is the prior's central value, a perfect circle, where the gradient is wrong. It agrees once the model is moved slightly off the circle. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/mge/hst/jax_gpu_dense_fp64/hpc_a100/gradient.json) |
| Imaging, Gaussian light (MGE) | JWST | jax_cpu_dense | 49.7 ms | 177 ms | 3.6× | 0.0028 | Wrong here, 0 of 3 directions agree | The test point is the prior's central value, a perfect circle. That is the cause measured for Hubble. This record checked no other point, so it cannot confirm it here. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/mge/jwst/jax_cpu_dense_fp64/hpc_ral_cpu/gradient.json) |
| Imaging, Gaussian light (MGE) | JWST | jax_gpu_dense | 6.2 ms | 14.0 ms | 2.3× | 0.0028 | Wrong here, 0 of 3 directions agree | The test point is the prior's central value, a perfect circle. That is the cause measured for Hubble. This record checked no other point, so it cannot confirm it here. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/mge/jwst/jax_gpu_dense_fp64/hpc_a100/gradient.json) |
| Imaging, rectangular pixels | Adaptive optics | jax_cpu_sparse, secondary | 71.4 s | 190 s | 2.7× | 0.56 | Not smooth, 0 of 3 directions agree | The likelihood is rough, and the gradient does not match even at the smallest step: it is 0.6% to 19% off. The cause is not confirmed, and nobody has ruled on whether this is acceptable. | [2026-11-02, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/rectangular/ao/jax_cpu_sparse_fp64/hpc_ral_cpu/gradient.json) |
| Imaging, rectangular pixels | Adaptive optics | jax_gpu_dense | 297 ms | 579 ms | 1.9× | 0.56 | Not smooth, 0 of 3 directions agree | The likelihood is rough, and the gradient does not match even at the smallest step: it is 0.6% to 19% off. The cause is not confirmed, and nobody has ruled on whether this is acceptable. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/rectangular/ao/jax_gpu_dense_fp64/hpc_a100/gradient.json) |
| Imaging, rectangular pixels | Euclid | jax_cpu_sparse, secondary | 862 ms | 2.4 s | 2.8× | 3.6 | Not smooth, 0 of 3 directions agree | The likelihood is rough: the gradient matches only at the very smallest steps. The cause is not confirmed, and nobody has ruled on whether this is acceptable. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/rectangular/euclid/jax_cpu_sparse_fp64/hpc_ral_cpu/gradient.json) |
| Imaging, rectangular pixels | Euclid | jax_gpu_dense | 28.2 ms | 45.2 ms | 1.6× | 3.6 | Not smooth, 0 of 3 directions agree | The likelihood is rough: the gradient matches only at the very smallest steps. The cause is not confirmed, and nobody has ruled on whether this is acceptable. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/rectangular/euclid/jax_gpu_dense_fp64/hpc_a100/gradient.json) |
| Imaging, rectangular pixels | Hubble | jax_cpu_sparse, secondary | 2.4 s | 6.9 s | 2.9× | 6.1 | Not smooth, 0 of 3 directions agree | The likelihood is rough: the gradient matches only at the very smallest steps. The cause is not confirmed, and nobody has ruled on whether this is acceptable. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/rectangular/hst/jax_cpu_sparse_fp64/hpc_ral_cpu/gradient.json) |
| Imaging, rectangular pixels | Hubble | jax_gpu_dense | 38.5 ms | 69.2 ms | 1.8× | 6.1 | Not smooth, 0 of 3 directions agree | The likelihood is rough: the gradient matches only at the very smallest steps. The cause is not confirmed, and nobody has ruled on whether this is acceptable. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/rectangular/hst/jax_gpu_dense_fp64/hpc_a100/gradient.json) |
| Imaging, rectangular pixels | JWST | jax_cpu_sparse, secondary | 5.4 s | 16.8 s | 3.1× | 0.84 | Not smooth, 0 of 3 directions agree | The likelihood is rough, and the gradient does not match even at the smallest step: it is 1.5% to 3% off. The cause is not confirmed, and nobody has ruled on whether this is acceptable. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/rectangular/jwst/jax_cpu_sparse_fp64/hpc_ral_cpu/gradient.json) |
| Imaging, rectangular pixels | JWST | jax_gpu_dense | 63.3 ms | 111 ms | 1.8× | 0.84 | Not smooth, 0 of 3 directions agree | The likelihood is rough, and the gradient does not match even at the smallest step: it is 1.5% to 3% off. The cause is not confirmed, and nobody has ruled on whether this is acceptable. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/imaging/rectangular/jwst/jax_gpu_dense_fp64/hpc_a100/gradient.json) |
| Interferometer, Delaunay pixels | SMA | jax_cpu_sparse_wtilde, secondary | 799 ms | 1.7 s | 2.2× | 27 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. Noise in the likelihood probably adds to this, because the gradient is small here. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/delaunay/sma/jax_cpu_sparse_fp64_wtilde/hpc_ral_cpu/gradient.json) |
| Interferometer, Delaunay pixels | SMA | jax_gpu_sparse_wtilde | 28.0 ms | 37.8 ms | 1.3× | 6.9 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. Noise in the likelihood probably adds to this, because the gradient is small here. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/delaunay/sma/jax_gpu_sparse_fp64_wtilde/hpc_a100/gradient.json) |
| Interferometer, Delaunay pixels | ALMA | jax_cpu_sparse_wtilde, secondary | 2.1 s | 4.9 s | 2.3× | 36 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/delaunay/alma/jax_cpu_sparse_fp64_wtilde/hpc_ral_cpu/gradient.json) |
| Interferometer, Delaunay pixels | ALMA | jax_gpu_sparse_wtilde | 38.5 ms | 61.2 ms | 1.6× | 36 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/delaunay/alma/jax_gpu_sparse_fp64_wtilde/hpc_a100/gradient.json) |
| Interferometer, Delaunay pixels | ALMA high resolution | jax_cpu_sparse_wtilde, secondary | 7.9 s | 18.5 s | 2.3× | 2.6 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/delaunay/alma_high/jax_cpu_sparse_fp64_wtilde/hpc_ral_cpu/gradient.json) |
| Interferometer, Delaunay pixels | ALMA high resolution | jax_gpu_sparse_wtilde | 79.0 ms | 151 ms | 1.9× | 2.6 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/delaunay/alma_high/jax_gpu_sparse_fp64_wtilde/hpc_a100/gradient.json) |
| Interferometer, Delaunay pixels | JVLA | jax_cpu_sparse_wtilde, secondary | 52.7 s | 111 s | 2.1× | 0.53 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. CPU also gives a different gradient from GPU for the same likelihood. The cause is not known. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/delaunay/jvla/jax_cpu_sparse_fp64_wtilde/hpc_ral_cpu/gradient.json) |
| Interferometer, Delaunay pixels | JVLA | jax_gpu_sparse_wtilde | 443 ms | 950 ms | 2.1× | 0.52 | Not smooth, 1 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/delaunay/jvla/jax_gpu_sparse_fp64_wtilde/hpc_a100/gradient.json) |
| Interferometer, Gaussian light (MGE) | SMA | jax_cpu_dense_nufft | 79.9 ms | 165 ms | 2.1× | 0.74 | Wrong here, 0 of 3 directions agree | The test point is the prior's central value, a perfect circle. This is probably the same cause as for Gaussian light imaging, but it has not been confirmed. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/sma/jax_cpu_dense_fp64_nufft/hpc_ral_cpu/gradient.json) |
| Interferometer, Gaussian light (MGE) | SMA | jax_gpu_dense_nufft | 3.3 ms | 4.9 ms | 1.5× | 0.74 | Wrong here, 0 of 3 directions agree | The test point is the prior's central value, a perfect circle. This is probably the same cause as for Gaussian light imaging, but it has not been confirmed. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/mge/sma/jax_gpu_dense_fp64_nufft/hpc_a100/gradient.json) |
| Interferometer, rectangular pixels | SMA | jax_cpu_sparse_wtilde, secondary | 687 ms | 1.5 s | 2.2× | 12 | Not settled, 0 of 3 directions agree | The likelihood is noisy: it changes by about 0.000001 between evaluations, which swamps the small steps this check needs. The source of the noise is not known. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/rectangular/sma/jax_cpu_sparse_fp64_wtilde/hpc_ral_cpu/gradient.json) |
| Interferometer, rectangular pixels | SMA | jax_gpu_sparse_wtilde | 22.7 ms | 33.8 ms | 1.5× | 12 | Not settled, 0 of 3 directions agree | The likelihood is noisy: it changes by about 0.000001 between evaluations, which swamps the small steps this check needs. The source of the noise is not known. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/rectangular/sma/jax_gpu_sparse_fp64_wtilde/hpc_a100/gradient.json) |
| Interferometer, rectangular pixels | ALMA | jax_cpu_sparse_wtilde, secondary | 1.9 s | 4.7 s | 2.4× | 4.3 | Not settled, 0 of 3 directions agree | Noise in the likelihood is the most likely cause, as measured for SMA. It has not been confirmed for this instrument. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/rectangular/alma/jax_cpu_sparse_fp64_wtilde/hpc_ral_cpu/gradient.json) |
| Interferometer, rectangular pixels | ALMA | jax_gpu_sparse_wtilde | 34.0 ms | 57.2 ms | 1.7× | 4.3 | Not settled, 0 of 3 directions agree | Noise in the likelihood is the most likely cause, as measured for SMA. It has not been confirmed for this instrument. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/rectangular/alma/jax_gpu_sparse_fp64_wtilde/hpc_a100/gradient.json) |
| Interferometer, rectangular pixels | ALMA high resolution | jax_cpu_sparse_wtilde, secondary | 7.4 s | 18.4 s | 2.5× | 6.4 | Not settled, 0 of 3 directions agree | Noise in the likelihood is the most likely cause, as measured for SMA. It has not been confirmed for this instrument. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/rectangular/alma_high/jax_cpu_sparse_fp64_wtilde/hpc_ral_cpu/gradient.json) |
| Interferometer, rectangular pixels | ALMA high resolution | jax_gpu_sparse_wtilde | 68.9 ms | 148 ms | 2.1× | 6.4 | Not settled, 0 of 3 directions agree | Noise in the likelihood is the most likely cause, as measured for SMA. It has not been confirmed for this instrument. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/rectangular/alma_high/jax_gpu_sparse_fp64_wtilde/hpc_a100/gradient.json) |
| Interferometer, rectangular pixels | JVLA | jax_cpu_sparse_wtilde, secondary | 52.6 s | 113 s | 2.1× | 8 | Not settled, 0 of 3 directions agree | Noise in the likelihood is the most likely cause, as measured for SMA. It has not been confirmed for this instrument. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/rectangular/jvla/jax_cpu_sparse_fp64_wtilde/hpc_ral_cpu/gradient.json) |
| Interferometer, rectangular pixels | JVLA | jax_gpu_sparse_wtilde | 442 ms | 984 ms | 2.2× | 8 | Not settled, 0 of 3 directions agree | Noise in the likelihood is the most likely cause, as measured for SMA. It has not been confirmed for this instrument. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/interferometer/rectangular/jvla/jax_gpu_sparse_fp64_wtilde/hpc_a100/gradient.json) |
| Datacube, Delaunay pixels | SMA | jax_cpu_sparse_wtilde, secondary | 11.7 s | 14.6 s | 1.3× | 6.8 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. Noise in the likelihood probably adds to this, because the gradient is small here. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/datacube/delaunay/sma/jax_cpu_sparse_fp64_wtilde/hpc_ral_cpu/gradient.json) |
| Datacube, Delaunay pixels | SMA | jax_gpu_sparse_wtilde, secondary | 572 ms | 668 ms | 1.2× | 70 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. Noise in the likelihood probably adds to this, because the gradient is small here. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/datacube/delaunay/sma/jax_gpu_sparse_fp64_wtilde/hpc_a100/gradient.json) |
| Datacube, Delaunay pixels | ALMA | jax_cpu_sparse_wtilde, secondary | 14.3 s | 18.4 s | 1.3× | 7.2 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/datacube/delaunay/alma/jax_cpu_sparse_fp64_wtilde/hpc_ral_cpu/gradient.json) |
| Datacube, Delaunay pixels | ALMA | jax_gpu_sparse_wtilde, secondary | 624 ms | 729 ms | 1.2× | 7.2 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/datacube/delaunay/alma/jax_gpu_sparse_fp64_wtilde/hpc_a100/gradient.json) |
| Datacube, Delaunay pixels | ALMA high resolution | jax_cpu_sparse_wtilde, secondary | 21.5 s | 32.2 s | 1.5× | 2.1 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/datacube/delaunay/alma_high/jax_cpu_sparse_fp64_wtilde/hpc_ral_cpu/gradient.json) |
| Datacube, Delaunay pixels | ALMA high resolution | jax_gpu_sparse_wtilde, secondary | 737 ms | 889 ms | 1.2× | 2.1 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/datacube/delaunay/alma_high/jax_gpu_sparse_fp64_wtilde/hpc_a100/gradient.json) |
| Several datasets, Delaunay pixels | Hubble | jax_cpu_sparse, secondary | 6.0 s | 14.1 s | 2.3× | 0.21 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/multi_dataset/delaunay/hst/jax_cpu_sparse_fp64/hpc_ral_cpu/gradient.json) |
| Several datasets, Delaunay pixels | Hubble | jax_gpu_dense | 108 ms | 166 ms | 1.5× | 0.21 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/multi_dataset/delaunay/hst/jax_gpu_dense_fp64/hpc_a100/gradient.json) |
| Several galaxies, Delaunay pixels | Hubble | jax_cpu_sparse, secondary | 3.8 s | 8.8 s | 2.3× | 2.6 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/multi_galaxy/delaunay/hst/jax_cpu_sparse_fp64/hpc_ral_cpu/gradient.json) |
| Several galaxies, Delaunay pixels | Hubble | jax_gpu_dense | 49.4 ms | 74.7 ms | 1.5× | 2.6 | Not smooth, 0 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/multi_galaxy/delaunay/hst/jax_gpu_dense_fp64/hpc_a100/gradient.json) |
| Several galaxies, Gaussian light (MGE) | Hubble | jax_cpu_dense | 24.8 ms | 103 ms | 4.2× | 1.2 | Matches, 3 of 3 directions agree | Agrees in every direction tested. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/multi_galaxy/mge/hst/jax_cpu_dense_fp64/hpc_ral_cpu/gradient.json) |
| Several galaxies, Gaussian light (MGE) | Hubble | jax_gpu_dense | 6.9 ms | 19.1 ms | 2.8× | 1.2 | Matches, 3 of 3 directions agree | Agrees in every direction tested. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/multi_galaxy/mge/hst/jax_gpu_dense_fp64/hpc_a100/gradient.json) |
| Several galaxies, rectangular pixels | Hubble | jax_cpu_sparse, secondary | 3.4 s | 9.1 s | 2.7× | 0.92 | Not smooth, 0 of 3 directions agree | The likelihood is rough. At the smallest step the gradient is within 0.1% in two directions and 7% off in the third. The cause is not confirmed, and nobody has ruled on whether this is acceptable. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/multi_galaxy/rectangular/hst/jax_cpu_sparse_fp64/hpc_ral_cpu/gradient.json) |
| Several galaxies, rectangular pixels | Hubble | jax_gpu_dense | 36.9 ms | 61.6 ms | 1.7× | 0.92 | Not smooth, 0 of 3 directions agree | The likelihood is rough. At the smallest step the gradient is within 0.1% in two directions and 7% off in the third. The cause is not confirmed, and nobody has ruled on whether this is acceptable. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/multi_galaxy/rectangular/hst/jax_gpu_dense_fp64/hpc_a100/gradient.json) |
| Many galaxies (hard), Delaunay pixels | Hubble | jax_gpu_dense, experimental | 50.8 ms | 84.5 ms | 1.7× | 0.56 | Not smooth, 1 of 3 directions agree | The likelihood is rough at larger steps. A separate December check at a different point found that the gradient matches at very small steps. The cause has not been measured for this model, and nobody has ruled on whether this is acceptable. | [2026-12-04, 2026.12.1.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/multi_galaxy_hard/delaunay/hst/jax_gpu_dense_fp64/hpc_a100/gradient.json) |
| Many galaxies (hard), Gaussian light (MGE) | Hubble | jax_cpu_dense, experimental | 50.6 ms | 169 ms | 3.3× | 0.035 | Matches, 3 of 3 directions agree | Agrees in every direction tested. | [2026-12-02, 2026.12.1.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/multi_galaxy_hard/mge/hst/jax_cpu_dense_fp64/hpc_ral_cpu/gradient.json) |
| Many galaxies (hard), Gaussian light (MGE) | Hubble | jax_gpu_dense, experimental | 12.3 ms | 37.8 ms | 3.1× | 0.035 | Matches, 3 of 3 directions agree | Agrees in every direction tested. | [2026-12-02, 2026.12.1.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/multi_galaxy_hard/mge/hst/jax_gpu_dense_fp64/hpc_a100/gradient.json) |
| Many galaxies (hard), rectangular pixels | Hubble | jax_gpu_dense, experimental | 42.7 ms | 72.4 ms | 1.7× | 0.13 | Not smooth, 0 of 3 directions agree | The likelihood is rough. A separate December check at a different point also found that the gradient does not match, even at very small steps. The cause is not confirmed, and nobody has ruled on whether this is acceptable. | [2026-12-04, 2026.12.1.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/multi_galaxy_hard/rectangular/hst/jax_gpu_dense_fp64/hpc_a100/gradient.json) |
| Group, Delaunay pixels | Euclid | jax_cpu_sparse, secondary | 5.4 s | 12.7 s | 2.3× | 1.6 | Wrong here, 0 of 3 directions agree | CPU and GPU give the same likelihood but a different gradient. The cause is not known. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/group/delaunay/euclid/jax_cpu_sparse_fp64/hpc_ral_cpu/gradient.json) |
| Group, Delaunay pixels | Euclid | jax_gpu_dense | 54.7 ms | 85.9 ms | 1.6× | 1.7 | Not smooth, 2 of 3 directions agree | The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/group/delaunay/euclid/jax_gpu_dense_fp64/hpc_a100/gradient.json) |
| Group, Gaussian light (MGE) | Euclid | jax_cpu_dense | 39.7 ms | 146 ms | 3.7× | 3.8e-08 | Matches, 3 of 3 directions agree | Agrees in every direction tested. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/group/mge/euclid/jax_cpu_dense_fp64/hpc_ral_cpu/gradient.json) |
| Group, Gaussian light (MGE) | Euclid | jax_gpu_dense | 6.9 ms | 18.6 ms | 2.7× | 3.8e-08 | Matches, 3 of 3 directions agree | Agrees in every direction tested. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/group/mge/euclid/jax_gpu_dense_fp64/hpc_a100/gradient.json) |
| Group, rectangular pixels | Euclid | jax_cpu_sparse, secondary | 4.7 s | 13.2 s | 2.8× | 1.1 | Not smooth, 0 of 3 directions agree | The likelihood is rough: the gradient matches only at the very smallest steps. The cause is not confirmed, and nobody has ruled on whether this is acceptable. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/group/rectangular/euclid/jax_cpu_sparse_fp64/hpc_ral_cpu/gradient.json) |
| Group, rectangular pixels | Euclid | jax_gpu_dense | 43.7 ms | 74.1 ms | 1.7× | 1.1 | Not smooth, 0 of 3 directions agree | The likelihood is rough: the gradient matches only at the very smallest steps. The cause is not confirmed, and nobody has ruled on whether this is acceptable. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/group/rectangular/euclid/jax_gpu_dense_fp64/hpc_a100/gradient.json) |
| Point source, source plane | Simulated | jax_cpu | 0.17 ms | 0.60 ms | 3.6× | 0.013 | Matches, 3 of 3 directions agree | Agrees in every direction tested. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/point_source_source/source_plane/simple/jax_cpu_na_fp64/hpc_ral_cpu/gradient.json) |
| Point source, source plane | Simulated | jax_gpu | 0.30 ms | 0.60 ms | 2.0× | 0.013 | Matches, 3 of 3 directions agree | Agrees in every direction tested. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/point_source_source/source_plane/simple/jax_gpu_na_fp64/hpc_a100/gradient.json) |
| Point source, image plane | Simulated | jax_cpu | 1.3 ms | 2.9 ms | 2.1× | 0.16 | Flat steps, 0 of 3 directions agree | The solver matches whole images, so the likelihood moves in steps. JAX still returns a gradient that is not zero, and a search cannot use it. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/point_source_image/image_plane/simple/jax_cpu_na_fp64/hpc_ral_cpu/gradient.json) |
| Point source, image plane | Simulated | jax_gpu | 0.91 ms | 1.4 ms | 1.6× | 0.16 | Flat steps, 0 of 3 directions agree | The solver matches whole images, so the likelihood moves in steps. JAX still returns a gradient that is not zero, and a search cannot use it. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/point_source_image/image_plane/simple/jax_gpu_na_fp64/hpc_a100/gradient.json) |
| Cluster, image plane | Simulated | jax_cpu, triangle variant | 5.6 ms | 12.7 ms | 2.3× | 1 | Flat steps, 0 of 3 directions agree | The older triangle solver matches whole images, so the likelihood moves in steps. JAX still returns a gradient that is not zero, and a search cannot use it. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/cluster/image_plane/simple/jax_cpu_na_fp64/hpc_ral_cpu/triangle/gradient.json) |
| Cluster, image plane | Simulated | jax_gpu, triangle variant | 2.4 ms | 6.5 ms | 2.7× | 1 | Flat steps, 0 of 3 directions agree | The older triangle solver matches whole images, so the likelihood moves in steps. JAX still returns a gradient that is not zero, and a search cannot use it. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/cluster/image_plane/simple/jax_gpu_na_fp64/hpc_a100/triangle/gradient.json) |
| Cluster, source plane | Simulated | jax_cpu | 0.27 ms | 3.2 ms | 11.6× | 8e-08 | Matches, 3 of 3 directions agree | Agrees in every direction tested. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/cluster/source_plane/simple/jax_cpu_na_fp64/hpc_ral_cpu/gradient.json) |
| Cluster, source plane | Simulated | jax_gpu | 0.58 ms | 1.7 ms | 3.0× | 1.5e-07 | Matches, 3 of 3 directions agree | Agrees in every direction tested. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/cluster/source_plane/simple/jax_gpu_na_fp64/hpc_a100/gradient.json) |
| Weak lensing, isothermal | Simulated | jax_cpu_dense | 0.16 ms | 0.78 ms | 4.8× | 1e-09 | Matches, 3 of 3 directions agree | Agrees in every direction tested. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/weak/isothermal/simple/jax_cpu_dense_fp64/hpc_ral_cpu/gradient.json) |
| Weak lensing, isothermal | Simulated | jax_gpu_dense | 0.22 ms | 0.43 ms | 1.9× | 1.9e-10 | Matches, 3 of 3 directions agree | Agrees in every direction tested. | [2026-11-01, 2026.10.25.1](https://github.com/PyAutoLabs/autolens_profiling/blob/41062636a7f86e45863852fab2446f669bca6989/results/weak/isothermal/simple/jax_gpu_dense_fp64/hpc_a100/gradient.json) |

</details>

Recorded reasons:

- The triangles change as the model moves, so the likelihood is rough rather than smooth. Measured on Hubble imaging. Accepted as expected behaviour ([ruling](https://github.com/PyAutoLabs/PyAutoMind/blob/7e224ba634d8dad76323189c7034c104ea5c093f/draft/research/autolens_profiling/likelihood_lifecycle_epic.md#L306)). Applies to: Imaging, Delaunay pixels (Adaptive optics, Euclid, Hubble, JWST); Imaging, Delaunay pixels, natural neighbour (Hubble); Interferometer, Delaunay pixels (SMA, ALMA, ALMA high resolution, JVLA); Datacube, Delaunay pixels (SMA, ALMA, ALMA high resolution); Several datasets, Delaunay pixels (Hubble); Several galaxies, Delaunay pixels (Hubble); Group, Delaunay pixels (Euclid). Recorded 2026-11-02: [source 1](https://github.com/PyAutoLabs/PyAutoMind/blob/7e224ba634d8dad76323189c7034c104ea5c093f/complete/2026/11/likelihood-lifecycle-p6-delaunay-hilbert-roughness.md), [source 2](https://github.com/PyAutoLabs/PyAutoMind/blob/7e224ba634d8dad76323189c7034c104ea5c093f/draft/research/autolens_profiling/densely_non_smooth_pixelized_likelihoods_what_gr.md).
- The likelihood is rough at larger steps. A separate December check at a different point found that the gradient matches at very small steps. The cause has not been measured for this model, and nobody has ruled on whether this is acceptable. Applies to: Many galaxies (hard), Delaunay pixels (Hubble). Recorded 2026-12-22: [source 1](https://github.com/PyAutoLabs/PyAutoMind/blob/7e224ba634d8dad76323189c7034c104ea5c093f/complete/2026/12/multi-galaxy-hard-pixelized.md), [source 2](https://github.com/PyAutoLabs/autolens_profiling/issues/544), [source 3](https://github.com/PyAutoLabs/autolens_profiling/blob/d9f50e826f6d668b243f9a44f73e4c70aff525b6/results/multi_galaxy_hard/delaunay/hst/jax_gpu_dense_fp64/hpc_a100/gradient.json).
- The likelihood is rough: the gradient matches only at the very smallest steps. The cause is not confirmed, and nobody has ruled on whether this is acceptable. Applies to: Imaging, rectangular pixels (Euclid, Hubble); Group, rectangular pixels (Euclid). Recorded 2026-11-02: [source 1](https://github.com/PyAutoLabs/PyAutoMind/blob/7e224ba634d8dad76323189c7034c104ea5c093f/draft/research/autolens_profiling/densely_non_smooth_pixelized_likelihoods_what_gr.md).
- The likelihood is rough, and the gradient does not match even at the smallest step: it is 0.6% to 19% off. The cause is not confirmed, and nobody has ruled on whether this is acceptable. Applies to: Imaging, rectangular pixels (Adaptive optics). Recorded 2026-11-02: [source 1](https://github.com/PyAutoLabs/PyAutoMind/blob/7e224ba634d8dad76323189c7034c104ea5c093f/draft/research/autolens_profiling/densely_non_smooth_pixelized_likelihoods_what_gr.md), [source 2](https://github.com/PyAutoLabs/autolens_profiling/blob/d9f50e826f6d668b243f9a44f73e4c70aff525b6/results/imaging/rectangular/ao/jax_cpu_sparse_fp64/hpc_ral_cpu/gradient.json), [source 3](https://github.com/PyAutoLabs/autolens_profiling/blob/d9f50e826f6d668b243f9a44f73e4c70aff525b6/results/imaging/rectangular/ao/jax_gpu_dense_fp64/hpc_a100/gradient.json).
- The likelihood is rough, and the gradient does not match even at the smallest step: it is 1.5% to 3% off. The cause is not confirmed, and nobody has ruled on whether this is acceptable. Applies to: Imaging, rectangular pixels (JWST). Recorded 2026-11-02: [source 1](https://github.com/PyAutoLabs/PyAutoMind/blob/7e224ba634d8dad76323189c7034c104ea5c093f/draft/research/autolens_profiling/densely_non_smooth_pixelized_likelihoods_what_gr.md), [source 2](https://github.com/PyAutoLabs/autolens_profiling/blob/d9f50e826f6d668b243f9a44f73e4c70aff525b6/results/imaging/rectangular/jwst/jax_cpu_sparse_fp64/hpc_ral_cpu/gradient.json), [source 3](https://github.com/PyAutoLabs/autolens_profiling/blob/d9f50e826f6d668b243f9a44f73e4c70aff525b6/results/imaging/rectangular/jwst/jax_gpu_dense_fp64/hpc_a100/gradient.json).
- The likelihood is rough. At the smallest step the gradient is within 0.1% in two directions and 7% off in the third. The cause is not confirmed, and nobody has ruled on whether this is acceptable. Applies to: Several galaxies, rectangular pixels (Hubble). Recorded 2026-11-02: [source 1](https://github.com/PyAutoLabs/PyAutoMind/blob/7e224ba634d8dad76323189c7034c104ea5c093f/draft/research/autolens_profiling/densely_non_smooth_pixelized_likelihoods_what_gr.md), [source 2](https://github.com/PyAutoLabs/autolens_profiling/blob/d9f50e826f6d668b243f9a44f73e4c70aff525b6/results/multi_galaxy/rectangular/hst/jax_cpu_sparse_fp64/hpc_ral_cpu/gradient.json), [source 3](https://github.com/PyAutoLabs/autolens_profiling/blob/d9f50e826f6d668b243f9a44f73e4c70aff525b6/results/multi_galaxy/rectangular/hst/jax_gpu_dense_fp64/hpc_a100/gradient.json).
- The likelihood is rough. A separate December check at a different point also found that the gradient does not match, even at very small steps. The cause is not confirmed, and nobody has ruled on whether this is acceptable. Applies to: Many galaxies (hard), rectangular pixels (Hubble). Recorded 2026-12-22: [source 1](https://github.com/PyAutoLabs/PyAutoMind/blob/7e224ba634d8dad76323189c7034c104ea5c093f/complete/2026/12/multi-galaxy-hard-pixelized.md), [source 2](https://github.com/PyAutoLabs/autolens_profiling/issues/544).
- The likelihood is noisy: it changes by about 0.000001 between evaluations, which swamps the small steps this check needs. The source of the noise is not known. Applies to: Interferometer, rectangular pixels (SMA). Recorded 2026-11-02: [source 1](https://github.com/PyAutoLabs/PyAutoMind/blob/7e224ba634d8dad76323189c7034c104ea5c093f/draft/research/autolens_profiling/noisy_interferometer_rectangular_likelihood_fd_c.md), [source 2](https://github.com/PyAutoLabs/autolens_profiling/blob/07a9cf2d00631a7c2bd4c95b25349f544fa357ba/wiki/research/gradient_campaign_impact_border_tie.md).
- Noise in the likelihood is the most likely cause, as measured for SMA. It has not been confirmed for this instrument. Applies to: Interferometer, rectangular pixels (ALMA, ALMA high resolution, JVLA). Recorded 2026-11-02: [source 1](https://github.com/PyAutoLabs/autolens_profiling/blob/07a9cf2d00631a7c2bd4c95b25349f544fa357ba/wiki/research/gradient_campaign_impact_border_tie.md).
- Noise in the likelihood probably adds to this, because the gradient is small here. Applies to: Interferometer, Delaunay pixels (SMA); Datacube, Delaunay pixels (SMA). Recorded 2026-11-02: [source 1](https://github.com/PyAutoLabs/autolens_profiling/blob/07a9cf2d00631a7c2bd4c95b25349f544fa357ba/wiki/research/gradient_campaign_impact_border_tie.md).
- The test point is the prior's central value, a perfect circle, where the gradient is wrong. It agrees once the model is moved slightly off the circle. Applies to: Imaging, Gaussian light (MGE) (Hubble). Recorded 2026-11-02: [source 1](https://github.com/PyAutoLabs/autolens_profiling/blob/07a9cf2d00631a7c2bd4c95b25349f544fa357ba/wiki/research/gradient_correctness_sweep.md), [source 2](https://github.com/PyAutoLabs/PyAutoMind/blob/7e224ba634d8dad76323189c7034c104ea5c093f/draft/bug/autogalaxy/wrong_jax_gradient_on_mge_likelihoods_fd.md).
- The test point is the prior's central value, a perfect circle. That is the cause measured for Hubble. This record checked no other point, so it cannot confirm it here. Applies to: Imaging, Gaussian light (MGE) (Adaptive optics, Euclid, JWST). Recorded 2026-11-02: [source 1](https://github.com/PyAutoLabs/autolens_profiling/blob/07a9cf2d00631a7c2bd4c95b25349f544fa357ba/wiki/research/gradient_correctness_sweep.md), [source 2](https://github.com/PyAutoLabs/PyAutoMind/blob/7e224ba634d8dad76323189c7034c104ea5c093f/draft/bug/autogalaxy/wrong_jax_gradient_on_mge_likelihoods_fd.md).
- The test point is the prior's central value, a perfect circle. This is probably the same cause as for Gaussian light imaging, but it has not been confirmed. Applies to: Interferometer, Gaussian light (MGE) (SMA). Recorded 2026-11-02: [source 1](https://github.com/PyAutoLabs/autolens_profiling/blob/07a9cf2d00631a7c2bd4c95b25349f544fa357ba/wiki/research/gradient_correctness_sweep.md), [source 2](https://github.com/PyAutoLabs/PyAutoMind/blob/7e224ba634d8dad76323189c7034c104ea5c093f/draft/bug/autogalaxy/wrong_jax_gradient_on_mge_likelihoods_fd.md), [source 3](https://github.com/PyAutoLabs/autolens_profiling/blob/07a9cf2d00631a7c2bd4c95b25349f544fa357ba/wiki/research/gradient_campaign_impact_border_tie.md).
- The solver matches whole images, so the likelihood moves in steps. JAX still returns a gradient that is not zero, and a search cannot use it. Applies to: Point source, image plane (Simulated) · default variant. Recorded 2026-11-02: [source 1](https://github.com/PyAutoLabs/PyAutoMind/blob/7e224ba634d8dad76323189c7034c104ea5c093f/draft/research/autolens_profiling/piecewise_constant_image_plane_point_and_cluster.md), [source 2](https://github.com/PyAutoLabs/autolens_profiling/blob/07a9cf2d00631a7c2bd4c95b25349f544fa357ba/wiki/research/gradient_campaign_impact_border_tie.md).
- The older triangle solver matches whole images, so the likelihood moves in steps. JAX still returns a gradient that is not zero, and a search cannot use it. Applies to: Cluster, image plane (Simulated) · triangle variant. Recorded 2026-11-02: [source 1](https://github.com/PyAutoLabs/PyAutoMind/blob/7e224ba634d8dad76323189c7034c104ea5c093f/draft/research/autolens_profiling/piecewise_constant_image_plane_point_and_cluster.md), [source 2](https://github.com/PyAutoLabs/autolens_profiling/blob/07a9cf2d00631a7c2bd4c95b25349f544fa357ba/wiki/research/gradient_campaign_impact_border_tie.md).
- CPU and GPU give the same likelihood but a different gradient. The cause is not known. Applies to: Group, Delaunay pixels (Euclid) · CPU only. Recorded 2026-11-02: [source 1](https://github.com/PyAutoLabs/PyAutoMind/blob/7e224ba634d8dad76323189c7034c104ea5c093f/draft/research/autolens_profiling/unexplained_gradient_gaps_cpu_sparse_delaunay_and_mge.md), [source 2](https://github.com/PyAutoLabs/autolens_profiling/blob/07a9cf2d00631a7c2bd4c95b25349f544fa357ba/wiki/research/gradient_correctness_sweep.md).
- CPU also gives a different gradient from GPU for the same likelihood. The cause is not known. Applies to: Imaging, Delaunay pixels (JWST) · CPU only. Recorded 2026-11-02: [source 1](https://github.com/PyAutoLabs/PyAutoMind/blob/7e224ba634d8dad76323189c7034c104ea5c093f/draft/research/autolens_profiling/unexplained_gradient_gaps_cpu_sparse_delaunay_and_mge.md), [source 2](https://github.com/PyAutoLabs/autolens_profiling/blob/07a9cf2d00631a7c2bd4c95b25349f544fa357ba/wiki/research/gradient_correctness_sweep.md).
- CPU also gives a different gradient from GPU for the same likelihood. The cause is not known. Applies to: Imaging, Delaunay pixels, natural neighbour (Hubble) · CPU only. Recorded 2026-11-02: [source 1](https://github.com/PyAutoLabs/PyAutoMind/blob/7e224ba634d8dad76323189c7034c104ea5c093f/draft/research/autolens_profiling/unexplained_gradient_gaps_cpu_sparse_delaunay_and_mge.md).
- CPU also gives a different gradient from GPU for the same likelihood. The cause is not known. Applies to: Interferometer, Delaunay pixels (JVLA) · CPU only. Recorded 2026-11-02: [source 1](https://github.com/PyAutoLabs/PyAutoMind/blob/7e224ba634d8dad76323189c7034c104ea5c093f/draft/research/autolens_profiling/unexplained_gradient_gaps_cpu_sparse_delaunay_and_mge.md), [source 2](https://github.com/PyAutoLabs/autolens_profiling/blob/07a9cf2d00631a7c2bd4c95b25349f544fa357ba/wiki/research/gradient_correctness_sweep.md).

- The JAX gradient is compared with finite differences: move the model a small step each way and see how much the likelihood changes. This is done along random directions, over a range of step sizes, in double precision.
- It passes when every direction agrees to within 1 part in 10,000 for several step sizes in a row.
- “Likelihood” and “likelihood + gradient” are single calls after the first. The first call includes compiling. These differ from the speeds in the table above, which come from batches or numba.
- A match is not advice to use a gradient search when the likelihood failed its smoothness check: the table above then says “Not yet”.
- Error at every step size is not in the captured summary. Each record's evidence link has it.

## Inference Timings

### PyAutoFit

PyAutoFit inference benchmarking is collected on the [PyAutoInsight board](https://pyautolabs.github.io/PyAutoInsight/).

### PyAutoLens

**lens-walltime: cached · latest fetch unavailable**

<details><summary>autolens_inference — inference timings</summary>

108 results.

All rows: nautilus sampler

| Dataset type | Model | Instrument | Setup | Hardware class | Lens light | Profiling runtime (s) | Seed | Cores (cores) | Wall (s) | Likelihood evals (evals) | Implied time (s / eval) |
|---|---|---|---|---|---|---:|---:|---:|---:|---:|---:|
| group | delaunay | euclid | `jax_gpu_dense` | hpc_a100 | default | [**0.03656**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F826e517e5786c2398767) | 0 | 8 | **2168.9** | 47260 | **0.04589** |
| group | delaunay | euclid | `jax_gpu_dense` | hpc_a100 | default | [**0.03656**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F826e517e5786c2398767) | 1 | 8 | **1521.2** | 33500 | **0.04541** |
| group | delaunay | euclid | `jax_gpu_dense` | hpc_a100 | light_fixed | — | 0 | 8 | **1771.8** | 46760 | **0.03789** |
| group | delaunay | euclid | `jax_gpu_dense` | hpc_a100 | light_fixed | — | 1 | 8 | **1125.7** | 29800 | **0.03778** |
| group | delaunay | euclid | `numba_cpu_sparse` | hpc_ral_cpu | default | [**0.80373**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F22696238c7226a6971dd) | 0 | 8 | **10398.0** | 39200 | **0.26525** |
| group | delaunay | euclid | `numba_cpu_sparse` | hpc_ral_cpu | default | [**0.80373**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F22696238c7226a6971dd) | 1 | 8 | **10783.9** | 42260 | **0.25518** |
| group | delaunay | euclid | `numba_cpu_sparse` | hpc_ral_cpu | light_fixed | — | 0 | 8 | **8113.1** | 47880 | **0.16945** |
| group | delaunay | euclid | `numba_cpu_sparse` | hpc_ral_cpu | light_fixed | — | 1 | 8 | **7086.1** | 41580 | **0.17042** |
| group | mge | euclid | `jax_cpu_dense` | hpc_ral_cpu | default | [**0.03737**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2Feb438402eb57e940aa63) | 0 | 8 | **1684.2** | 48940 | **0.03441** |
| group | mge | euclid | `jax_cpu_dense` | hpc_ral_cpu | default | [**0.03737**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2Feb438402eb57e940aa63) | 1 | 8 | **1737.1** | 50480 | **0.03441** |
| group | mge | euclid | `jax_cpu_dense` | hpc_ral_cpu | light_fixed | — | 0 | 8 | **1619.5** | 51480 | **0.03146** |
| group | mge | euclid | `jax_cpu_dense` | hpc_ral_cpu | light_fixed | — | 1 | 8 | **1495.5** | 47360 | **0.03158** |
| group | mge | euclid | `jax_gpu_dense` | hpc_a100 | default | [**0.00083**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2Fc631285eca889fc2c2c4) | 0 | 8 | **411.3** | 47460 | **0.00867** |
| group | mge | euclid | `jax_gpu_dense` | hpc_a100 | default | [**0.00083**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2Fc631285eca889fc2c2c4) | 1 | 8 | **430.9** | 49420 | **0.00872** |
| group | mge | euclid | `jax_gpu_dense` | hpc_a100 | light_fixed | — | 0 | 8 | **407.5** | 49000 | **0.00832** |
| group | mge | euclid | `jax_gpu_dense` | hpc_a100 | light_fixed | — | 1 | 8 | **417.9** | 49920 | **0.00837** |
| group | rectangular | euclid | `jax_gpu_dense` | hpc_a100 | default | [**0.02983**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F506bcbce87ad6c020945) | 0 | 8 | **866.5** | 22060 | **0.03928** |
| group | rectangular | euclid | `jax_gpu_dense` | hpc_a100 | default | [**0.02983**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F506bcbce87ad6c020945) | 1 | 8 | **889.9** | 22600 | **0.03938** |
| group | rectangular | euclid | `jax_gpu_dense` | hpc_a100 | light_fixed | — | 0 | 8 | **773.0** | 22660 | **0.03411** |
| group | rectangular | euclid | `jax_gpu_dense` | hpc_a100 | light_fixed | — | 1 | 8 | **767.4** | 22300 | **0.03441** |
| group | rectangular | euclid | `numba_cpu_sparse` | hpc_ral_cpu | default | [**0.89958**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2Fa393fa2e139fd0560564) | 0 | 8 | **7039.9** | 22460 | **0.31344** |
| group | rectangular | euclid | `numba_cpu_sparse` | hpc_ral_cpu | default | [**0.89958**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2Fa393fa2e139fd0560564) | 1 | 8 | **8166.8** | 22200 | **0.36787** |
| group | rectangular | euclid | `numba_cpu_sparse` | hpc_ral_cpu | light_fixed | — | 0 | 8 | **3677.2** | 21820 | **0.16853** |
| group | rectangular | euclid | `numba_cpu_sparse` | hpc_ral_cpu | light_fixed | — | 1 | 8 | **4059.2** | 22180 | **0.18301** |
| imaging | delaunay | hst | `jax_gpu_dense` | hpc_a100 | default | [**0.03419**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F73c19173fcc983318b61) | 0 | 8 | **1274.3** | 31480 | **0.04048** |
| imaging | delaunay | hst | `jax_gpu_dense` | hpc_a100 | default | [**0.03419**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F73c19173fcc983318b61) | 1 | 8 | **1048.4** | 25180 | **0.04164** |
| imaging | delaunay | hst | `jax_gpu_dense` | hpc_a100 | light_fixed | — | 0 | 8 | **963.3** | 26620 | **0.03619** |
| imaging | delaunay | hst | `jax_gpu_dense` | hpc_a100 | light_fixed | — | 1 | 8 | **820.1** | 23020 | **0.03563** |
| imaging | delaunay | hst | `numba_cpu_sparse` | hpc_ral_cpu | default | [**0.95168**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F321ec1f6f2a5955a9a20) | 0 | 8 | **6938.3** | 31360 | **0.22125** |
| imaging | delaunay | hst | `numba_cpu_sparse` | hpc_ral_cpu | default | [**0.95168**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F321ec1f6f2a5955a9a20) | 1 | 8 | **8648.2** | 38660 | **0.22370** |
| imaging | delaunay | hst | `numba_cpu_sparse` | hpc_ral_cpu | light_fixed | — | 0 | 8 | **4262.9** | 31140 | **0.13689** |
| imaging | delaunay | hst | `numba_cpu_sparse` | hpc_ral_cpu | light_fixed | — | 1 | 8 | **4563.6** | 34060 | **0.13399** |
| imaging | delaunay_nn | hst | `jax_gpu_dense` | hpc_a100 | default | [**0.04174**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2Fc661098ad46c65fa59b2) | 0 | 8 | **1083.4** | 21620 | **0.05011** |
| imaging | delaunay_nn | hst | `jax_gpu_dense` | hpc_a100 | default | [**0.04174**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2Fc661098ad46c65fa59b2) | 1 | 8 | **1073.0** | 21340 | **0.05028** |
| imaging | delaunay_nn | hst | `jax_gpu_dense` | hpc_a100 | light_fixed | — | 0 | 8 | **873.8** | 20100 | **0.04347** |
| imaging | delaunay_nn | hst | `jax_gpu_dense` | hpc_a100 | light_fixed | — | 1 | 8 | **850.4** | 19580 | **0.04343** |
| imaging | delaunay_nn | hst | `numba_cpu_sparse` | hpc_ral_cpu | default | [**1.29480**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F05dde64a0eb7fdd0c4a1) | 0 | 8 | **7211.6** | 24100 | **0.29924** |
| imaging | delaunay_nn | hst | `numba_cpu_sparse` | hpc_ral_cpu | default | [**1.29480**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F05dde64a0eb7fdd0c4a1) | 1 | 8 | **6400.2** | 22920 | **0.27924** |
| imaging | delaunay_nn | hst | `numba_cpu_sparse` | hpc_ral_cpu | light_fixed | — | 0 | 8 | **3787.5** | 21860 | **0.17326** |
| imaging | delaunay_nn | hst | `numba_cpu_sparse` | hpc_ral_cpu | light_fixed | — | 1 | 8 | **3730.9** | 20760 | **0.17972** |
| imaging | mge | hst | `jax_cpu_dense` | hpc_ral_cpu | default | [**0.01629**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F54979849c807d452c510) | 0 | 8 | **1374.0** | 44980 | **0.03055** |
| imaging | mge | hst | `jax_cpu_dense` | hpc_ral_cpu | default | [**0.01629**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F54979849c807d452c510) | 1 | 8 | **1451.1** | 47480 | **0.03056** |
| imaging | mge | hst | `jax_cpu_dense` | hpc_ral_cpu | light_fixed | — | 0 | 8 | **1388.8** | 47700 | **0.02911** |
| imaging | mge | hst | `jax_cpu_dense` | hpc_ral_cpu | light_fixed | — | 1 | 8 | **1302.7** | 44480 | **0.02929** |
| imaging | mge | hst | `jax_gpu_dense` | hpc_a100 | default | [**0.00039**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F8a475e9abd97a8c4a1c0) | 0 | 8 | **402.2** | 45800 | **0.00878** |
| imaging | mge | hst | `jax_gpu_dense` | hpc_a100 | default | [**0.00039**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F8a475e9abd97a8c4a1c0) | 1 | 8 | **451.7** | 48760 | **0.00926** |
| imaging | mge | hst | `jax_gpu_dense` | hpc_a100 | light_fixed | — | 0 | 8 | **434.9** | 48020 | **0.00906** |
| imaging | mge | hst | `jax_gpu_dense` | hpc_a100 | light_fixed | — | 1 | 8 | **372.3** | 43080 | **0.00864** |
| imaging | rectangular | hst | `jax_cpu_dense` | hpc_a100 | default | — | 0 | 8 | **32440.9** | 30400 | **1.06713** |
| imaging | rectangular | hst | `jax_cpu_dense` | hpc_a100 | default | — | 1 | 8 | **24129.2** | 22020 | **1.09579** |
| imaging | rectangular | hst | `jax_cpu_dense` | hpc_a100 | light_fixed | — | 0 | 8 | **21739.0** | 23780 | **0.91417** |
| imaging | rectangular | hst | `jax_cpu_dense` | hpc_a100 | light_fixed | — | 1 | 8 | **20092.1** | 20940 | **0.95951** |
| imaging | rectangular | hst | `jax_cpu_sparse` | hpc_a100 | default | [**1.15558**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F5e126050d5a2da290c4f) | 0 | 8 | **36050.5** | 21720 | **1.65978** |
| imaging | rectangular | hst | `jax_gpu_dense` | hpc_a100 | default | [**0.01328**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F5d93f1a08e8a7d5e3c9e) | 0 | 4 | **558.6** | 23680 | **0.02359** |
| imaging | rectangular | hst | `jax_gpu_dense` | hpc_a100 | default | [**0.01328**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F5d93f1a08e8a7d5e3c9e) | 1 | 4 | **525.0** | 21640 | **0.02426** |
| imaging | rectangular | hst | `jax_gpu_dense` | hpc_a100 | light_fixed | — | 0 | 4 | **490.5** | 22820 | **0.02149** |
| imaging | rectangular | hst | `jax_gpu_dense` | hpc_a100 | light_fixed | — | 1 | 4 | **449.7** | 20780 | **0.02164** |
| imaging | rectangular | hst | `jax_gpu_sparse` | hpc_a100 | default | [**0.02924**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2Fb737f77c5c2c2a9c9231) | 0 | 4 | **826.9** | 23060 | **0.03586** |
| imaging | rectangular | hst | `jax_gpu_sparse` | hpc_a100 | default | [**0.02924**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2Fb737f77c5c2c2a9c9231) | 1 | 4 | **811.5** | 22980 | **0.03531** |
| imaging | rectangular | hst | `jax_gpu_sparse` | hpc_a100 | light_fixed | — | 0 | 4 | **1624.9** | 48700 | **0.03336** |
| imaging | rectangular | hst | `jax_gpu_sparse` | hpc_a100 | light_fixed | — | 1 | 4 | **1396.9** | 41880 | **0.03336** |
| imaging | rectangular | hst | `numba_cpu_sparse` | hpc_ral_cpu | default | [**0.56651**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F5f82f2a2be617991560c) | 0 | 8 | **2605.2** | 22920 | **0.11366** |
| imaging | rectangular | hst | `numba_cpu_sparse` | hpc_ral_cpu | default | [**0.56651**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F5f82f2a2be617991560c) | 1 | 8 | **2562.1** | 22240 | **0.11520** |
| imaging | rectangular | hst | `numba_cpu_sparse` | hpc_ral_cpu | light_fixed | — | 0 | 8 | **2329.4** | 24340 | **0.09570** |
| imaging | rectangular | hst | `numba_cpu_sparse` | hpc_ral_cpu | light_fixed | — | 1 | 8 | **2076.2** | 21960 | **0.09455** |
| interferometer | delaunay | sma | `jax_gpu_sparse_wtilde` | hpc_a100 | default | [**0.01136**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F742eaf1292ed737e591e) | 0 | 8 | **164.4** | 6900 | **0.02383** |
| interferometer | delaunay | sma | `jax_gpu_sparse_wtilde` | hpc_a100 | default | [**0.01136**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F742eaf1292ed737e591e) | 1 | 8 | **220.3** | 8560 | **0.02574** |
| interferometer | delaunay | sma | `numba_cpu_sparse_wtilde` | hpc_ral_cpu | default | [**0.27934**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2Fb2d01ef74bf71e49d774) | 0 | 8 | **333.3** | 5280 | **0.06313** |
| interferometer | delaunay | sma | `numba_cpu_sparse_wtilde` | hpc_ral_cpu | default | [**0.27934**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2Fb2d01ef74bf71e49d774) | 1 | 8 | **1994.4** | 21960 | **0.09082** |
| interferometer | mge | sma | `jax_cpu_dense_nufft` | hpc_ral_cpu | default | [**0.08329**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F02e5496a9c9da3407d87) | 0 | 8 | **562.5** | 3960 | **0.14205** |
| interferometer | mge | sma | `jax_cpu_dense_nufft` | hpc_ral_cpu | default | [**0.08329**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F02e5496a9c9da3407d87) | 1 | 8 | **598.4** | 4200 | **0.14248** |
| interferometer | mge | sma | `jax_gpu_dense_nufft` | hpc_a100 | default | [**0.00060**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F4c9e3b4239cc98b8a7ff) | 0 | 8 | **38.5** | 3960 | **0.00973** |
| interferometer | mge | sma | `jax_gpu_dense_nufft` | hpc_a100 | default | [**0.00060**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F4c9e3b4239cc98b8a7ff) | 1 | 8 | **44.5** | 4580 | **0.00971** |
| interferometer | rectangular | sma | `jax_gpu_sparse_wtilde` | hpc_a100 | default | [**0.00675**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2Fa39d6114339d546f6bd6) | 0 | 8 | **182.2** | 9500 | **0.01918** |
| interferometer | rectangular | sma | `jax_gpu_sparse_wtilde` | hpc_a100 | default | [**0.00675**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2Fa39d6114339d546f6bd6) | 1 | 8 | **198.8** | 11260 | **0.01765** |
| interferometer | rectangular | sma | `numba_cpu_sparse_wtilde` | hpc_ral_cpu | default | [**0.23086**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F0e27b1175ce084dff51e) | 0 | 8 | **1371.2** | 12240 | **0.11203** |
| multi_dataset | delaunay | hst | `jax_gpu_dense` | hpc_a100 | default | [**0.17631**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2Fb5dea27fcaf8b14ec9bb) | 0 | 8 | **4755.1** | 60400 | **0.07873** |
| multi_dataset | delaunay | hst | `jax_gpu_dense` | hpc_a100 | default | [**0.17631**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2Fb5dea27fcaf8b14ec9bb) | 1 | 8 | **3504.1** | 46580 | **0.07523** |
| multi_dataset | delaunay | hst | `jax_gpu_dense` | hpc_a100 | light_fixed | — | 0 | 8 | **3577.4** | 56840 | **0.06294** |
| multi_dataset | delaunay | hst | `jax_gpu_dense` | hpc_a100 | light_fixed | — | 1 | 8 | **3064.3** | 48080 | **0.06373** |
| multi_dataset | delaunay | hst | `numba_cpu_sparse` | hpc_ral_cpu | default | [**2.85239**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2Ff57f23fc63823bcdf1bc) | 0 | 8 | **18440.5** | 46100 | **0.40001** |
| multi_dataset | delaunay | hst | `numba_cpu_sparse` | hpc_ral_cpu | default | [**2.85239**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2Ff57f23fc63823bcdf1bc) | 1 | 8 | **24358.1** | 60620 | **0.40182** |
| multi_dataset | delaunay | hst | `numba_cpu_sparse` | hpc_ral_cpu | light_fixed | — | 0 | 8 | **11133.8** | 43180 | **0.25785** |
| multi_dataset | delaunay | hst | `numba_cpu_sparse` | hpc_ral_cpu | light_fixed | — | 1 | 8 | **18929.6** | 75740 | **0.24993** |
| multi_galaxy | delaunay | hst | `jax_gpu_dense` | hpc_a100 | default | [**0.03050**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F5a510cca4fff0c0d5b58) | 0 | 8 | **3951.3** | 98140 | **0.04026** |
| multi_galaxy | delaunay | hst | `jax_gpu_dense` | hpc_a100 | default | [**0.03050**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F5a510cca4fff0c0d5b58) | 1 | 8 | **3213.7** | 79180 | **0.04059** |
| multi_galaxy | delaunay | hst | `jax_gpu_dense` | hpc_a100 | light_fixed | — | 0 | 8 | **3494.6** | 103000 | **0.03393** |
| multi_galaxy | delaunay | hst | `jax_gpu_dense` | hpc_a100 | light_fixed | — | 1 | 8 | **2630.3** | 76200 | **0.03452** |
| multi_galaxy | delaunay | hst | `numba_cpu_sparse` | hpc_ral_cpu | default | [**0.85033**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2Ffc2096cb1c848e64b674) | 0 | 8 | **17909.3** | 83000 | **0.21577** |
| multi_galaxy | delaunay | hst | `numba_cpu_sparse` | hpc_ral_cpu | default | [**0.85033**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2Ffc2096cb1c848e64b674) | 1 | 8 | **17193.6** | 81840 | **0.21009** |
| multi_galaxy | delaunay | hst | `numba_cpu_sparse` | hpc_ral_cpu | light_fixed | — | 0 | 8 | **12079.9** | 81180 | **0.14880** |
| multi_galaxy | delaunay | hst | `numba_cpu_sparse` | hpc_ral_cpu | light_fixed | — | 1 | 8 | **11378.0** | 80520 | **0.14131** |
| multi_galaxy | mge | hst | `jax_cpu_dense` | hpc_ral_cpu | default | [**0.02658**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F2ee75bc51ab781c2df4e) | 0 | 8 | **4169.6** | 131160 | **0.03179** |
| multi_galaxy | mge | hst | `jax_cpu_dense` | hpc_ral_cpu | default | [**0.02658**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F2ee75bc51ab781c2df4e) | 1 | 8 | **3816.3** | 131700 | **0.02898** |
| multi_galaxy | mge | hst | `jax_cpu_dense` | hpc_ral_cpu | light_fixed | — | 0 | 8 | **4050.9** | 135700 | **0.02985** |
| multi_galaxy | mge | hst | `jax_cpu_dense` | hpc_ral_cpu | light_fixed | — | 1 | 8 | **3271.3** | 132420 | **0.02470** |
| multi_galaxy | mge | hst | `jax_gpu_dense` | hpc_a100 | default | [**0.00058**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2Fad7e6ff9cd88a460649a) | 0 | 8 | **1294.8** | 131460 | **0.00985** |
| multi_galaxy | mge | hst | `jax_gpu_dense` | hpc_a100 | default | [**0.00058**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2Fad7e6ff9cd88a460649a) | 1 | 8 | **1306.9** | 133340 | **0.00980** |
| multi_galaxy | mge | hst | `jax_gpu_dense` | hpc_a100 | light_fixed | — | 0 | 8 | **1287.3** | 133980 | **0.00961** |
| multi_galaxy | mge | hst | `jax_gpu_dense` | hpc_a100 | light_fixed | — | 1 | 8 | **1231.2** | 132420 | **0.00930** |
| multi_galaxy | rectangular | hst | `jax_gpu_dense` | hpc_a100 | default | [**0.02184**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F6d59cdcd3eb1e4abf967) | 0 | 8 | **2152.2** | 66960 | **0.03214** |
| multi_galaxy | rectangular | hst | `jax_gpu_dense` | hpc_a100 | default | [**0.02184**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2F6d59cdcd3eb1e4abf967) | 1 | 8 | **2053.2** | 64180 | **0.03199** |
| multi_galaxy | rectangular | hst | `jax_gpu_dense` | hpc_a100 | light_fixed | — | 0 | 8 | **1873.1** | 65460 | **0.02861** |
| multi_galaxy | rectangular | hst | `jax_gpu_dense` | hpc_a100 | light_fixed | — | 1 | 8 | **1867.5** | 66000 | **0.02829** |
| multi_galaxy | rectangular | hst | `numba_cpu_sparse` | hpc_ral_cpu | default | [**1.09857**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2Fa3ef052bb150d3365992) | 0 | 8 | **17641.3** | 68400 | **0.25791** |
| multi_galaxy | rectangular | hst | `numba_cpu_sparse` | hpc_ral_cpu | default | [**1.09857**](https://pyautolabs.github.io/PyAutoPulse/?view=setup&instance=lens&record=lifecycle%2Fa3ef052bb150d3365992) | 1 | 8 | **16812.7** | 65860 | **0.25528** |
| multi_galaxy | rectangular | hst | `numba_cpu_sparse` | hpc_ral_cpu | light_fixed | — | 0 | 8 | **8425.1** | 64640 | **0.13034** |
| multi_galaxy | rectangular | hst | `numba_cpu_sparse` | hpc_ral_cpu | light_fixed | — | 1 | 8 | **8686.0** | 65160 | **0.13330** |

</details>

<details><summary>Capture, qualification and legacy diagnostics</summary>


## lens-walltime

<!-- pulse:instance name=lens-walltime receipt=8a1a39b642b1d5b0228ff81f63a21d4d4d8dd5be outcome=unavailable shown=8a1a39b642b1d5b0228ff81f63a21d4d4d8dd5be -->

**Cached:** showing the last good capture (commit `8a1a39b6`, fetched 2026-12-23T10:05:05Z, evidence unknown (no reason given)). The latest fetch (2026-12-27T11:35:50Z) was **unavailable**: GET https://raw.githubusercontent.com/PyAutoLabs/autolens_inference/8a1a39b642b1d5b0228ff81f63a21d4d4d8dd5be/dashboard/walltime_validation.json: HTTP Error 503: Backend.max_conn reached.
Project `autolens_inference`, scope `None`, read from [PyAutoLabs/autolens_inference](https://github.com/PyAutoLabs/autolens_inference) `dashboard/walltime_validation.json` at [`8a1a39b6`](https://github.com/PyAutoLabs/autolens_inference/tree/8a1a39b642b1d5b0228ff81f63a21d4d4d8dd5be); producer revision `47e753fa`; generated 2026-12-23T00:30:29Z; comparison policy `None`. [Project dashboard](https://pyautolabs.github.io/autolens_inference/) · [receipt](https://github.com/PyAutoLabs/PyAutoPulse/blob/main/receipts/lens-walltime.json).

- **Integrity:** cached · latest fetch unavailable
- **Freshness:** freshness policy unspecified · evidence time unknown (evidence unknown (no reason given))
- **Qualification:** 329 full-fit records (walltime-validation carries no qualification flag)

### lens-walltime / limitations

- Full-fit measurements: one Nautilus stage of one SLaM chain per record, never a per-likelihood cost; the sampler is <sampler>:<stage> because the key has no stage
- wall_s is the sampler clock (samples_info.json). implied_s_per_eval = wall_s / likelihood_evals (implied_ms_per_eval the same in ms) is the one per-evaluation number, on every hardware: it deliberately includes the sampler's overhead (Nautilus bookkeeping, batching), so it is the cost a fit actually pays per evaluation, an upper bound on the bare likelihood call
- parallel_efficiency = wall_1 / (n x wall_n) among cores-sweep records (results tag cores_<n>, folded into sampler as <sampler>:<stage>:cores_<n>) identical in key apart from that suffix, relative to the group's 1-core record; null without a 1-core record and on every record outside a sweep: 6 of 329 records carry it (6 cores-sweep record(s))
- parity_status is not_assessed unless a declared ruling of record names the run (parity_basis); the exporter computes no parity verdict
- 231 of 329 records pair with a profiling-summary@3 runtime record of the lens snapshot cached in catalogue/pulse_lens_runtime_reference.json on an exact (likelihood, instrument, setup_id, host_class, model_variant) match, the current record first, then the one whose size bin equals the run's source pixels, then the newest (profiling_status says which); a stage is paired under the likelihood it evaluates: a row's likelihood_evaluated declaration when its stage makes one (null = none, never paired), else the row's likelihood, with the stages that solve no inversion never paired; profiling_per_call_s is Pulse's per-call time of that record, predicted_ms_per_eval the same in ms; unmatched: 46 no profiling runtime record with model_variant light_fixed; 10 no profiling runtime record with setup_id jax_cpu_dense_fp64; 35 stage declares it evaluates no profiled likelihood (likelihood_evaluated: null, a parametric stage of a pixelized chain); 7 stage has no inversion (parametric); no matching profiling likelihood
- 56 record(s) at release pin 2026.10.17.1 are adopted as day-zero evidence by the human ruling of 2026-11-02 ("day zero may span versions where the code changes do not affect run times"), not re-run on the day-zero tag
- 10 record(s) of slurm job 414189 ran on release pin 2026.10.25.1 plus PyAutoArray#677 (library commit d24c2477 = the tag with 56db9c0f cherry-picked: serial Sibson interpolation inside Nautilus workers); the rerun of 414150, which failed on a GNU OpenMP fork; their release_pin names the pin alone, library_patch carries the patch
- size_match compares the run's source pixels (rectangular mesh_shape product, Delaunay mesh_pixels Hilbert vertices) with the profiling record's size bin: 167 match, 0 differ (a different-size likelihood than the run's), 64 unknown because a side records no count
- 17 CPU-backend record(s) keep host_class hpc_a100 from their config prefix: the row records no host that proves a RAL CPU node
- 26 stage(s) omitted: stages loaded from another config (--stages-from) are not this run's fit
- 166 stage(s) omitted: non-default model-variant stages identical to the default run's (one --lens-light both job, one fit) are listed once, under default
</details>


## Extra Information

- [Comparing CPU-parallel and GPU-batched setups](https://github.com/PyAutoLabs/PyAutoPulse/blob/main/knowledge/cpu_parallel_vs_gpu_batched.md)
- [Gradient witness: where the evaluation point sits matters](https://github.com/PyAutoLabs/PyAutoPulse/blob/main/knowledge/gradient_witness_evaluation_point.md)
- [XLA:CPU deadlock on repeated calls (jaxlib 0.11.2)](https://github.com/PyAutoLabs/PyAutoPulse/blob/main/knowledge/xla_cpu_deadlock_jaxlib_0_11_2.md)

<!-- decision-history:562135600793f146716313805af5bad5a15e5cc228fad39c62d426531b3e81d4 -->
## Decision History

- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/weak-isothermal-standard-gpu-a100.md">Designation: weak/isothermal standard gpu_a100</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/weak-isothermal-standard-cpu-many-core.md">Designation: weak/isothermal standard cpu_many_core</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/point-source-source-source-plane-standard-gpu-a100.md">Designation: point_source_source/source_plane standard gpu_a100</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/point-source-source-source-plane-standard-cpu-many-core.md">Designation: point_source_source/source_plane standard cpu_many_core</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/point-source-image-image-plane-standard-gpu-a100.md">Designation: point_source_image/image_plane standard gpu_a100</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/point-source-image-image-plane-standard-cpu-many-core.md">Designation: point_source_image/image_plane standard cpu_many_core</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/multi-galaxy-rectangular-standard-gpu-a100.md">Designation: multi_galaxy/rectangular standard gpu_a100</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/multi-galaxy-rectangular-standard-cpu-many-core.md">Designation: multi_galaxy/rectangular standard cpu_many_core</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/multi-galaxy-mge-standard-gpu-a100.md">Designation: multi_galaxy/mge standard gpu_a100</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/multi-galaxy-mge-standard-cpu-many-core.md">Designation: multi_galaxy/mge standard cpu_many_core</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/multi-galaxy-delaunay-standard-gpu-a100.md">Designation: multi_galaxy/delaunay standard gpu_a100</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/multi-galaxy-delaunay-standard-cpu-many-core.md">Designation: multi_galaxy/delaunay standard cpu_many_core</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/multi-dataset-delaunay-standard-gpu-a100.md">Designation: multi_dataset/delaunay standard gpu_a100</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/multi-dataset-delaunay-standard-cpu-many-core.md">Designation: multi_dataset/delaunay standard cpu_many_core</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/interferometer-rectangular-standard-gpu-a100.md">Designation: interferometer/rectangular standard gpu_a100</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/interferometer-rectangular-standard-cpu-many-core.md">Designation: interferometer/rectangular standard cpu_many_core</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/interferometer-mge-standard-gpu-a100.md">Designation: interferometer/mge standard gpu_a100</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/interferometer-mge-standard-cpu-many-core.md">Designation: interferometer/mge standard cpu_many_core</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/interferometer-delaunay-standard-gpu-a100.md">Designation: interferometer/delaunay standard gpu_a100</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/interferometer-delaunay-standard-cpu-many-core.md">Designation: interferometer/delaunay standard cpu_many_core</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/imaging-rectangular-standard-gpu-a100.md">Designation: imaging/rectangular standard gpu_a100</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/imaging-rectangular-standard-cpu-many-core.md">Designation: imaging/rectangular standard cpu_many_core</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/imaging-mge-standard-gpu-a100.md">Designation: imaging/mge standard gpu_a100</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/imaging-mge-standard-cpu-many-core.md">Designation: imaging/mge standard cpu_many_core</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/imaging-delaunay-standard-gpu-a100.md">Designation: imaging/delaunay standard gpu_a100</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/imaging-delaunay-standard-cpu-many-core.md">Designation: imaging/delaunay standard cpu_many_core</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/imaging-delaunay-nn-standard-gpu-a100.md">Designation: imaging/delaunay_nn standard gpu_a100</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/imaging-delaunay-nn-standard-cpu-many-core.md">Designation: imaging/delaunay_nn standard cpu_many_core</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/group-rectangular-standard-gpu-a100.md">Designation: group/rectangular standard gpu_a100</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/group-rectangular-standard-cpu-many-core.md">Designation: group/rectangular standard cpu_many_core</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/group-mge-standard-gpu-a100.md">Designation: group/mge standard gpu_a100</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/group-mge-standard-cpu-many-core.md">Designation: group/mge standard cpu_many_core</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/group-delaunay-standard-gpu-a100.md">Designation: group/delaunay standard gpu_a100</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/group-delaunay-standard-cpu-many-core.md">Designation: group/delaunay standard cpu_many_core</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/datacube-delaunay-standard-cpu-many-core.md">Designation: datacube/delaunay standard cpu_many_core</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/cluster-source-plane-standard-gpu-a100.md">Designation: cluster/source_plane standard gpu_a100</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/cluster-source-plane-standard-cpu-many-core.md">Designation: cluster/source_plane standard cpu_many_core</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/cluster-image-plane-standard-gpu-a100.md">Designation: cluster/image_plane standard gpu_a100</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/cluster-image-plane-standard-cpu-many-core.md">Designation: cluster/image_plane standard cpu_many_core</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/xla-cpu-deadlock-eigen-workaround.md">Keep --xla_cpu_multi_thread_eigen=false for the 2d JAX CPU legs (jaxlib 0.11.2 deadlock)</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/cluster-pointsolver-starting-grid.md">Keep the 1.0″ PointSolver starting grid for cluster fits, with a validation check</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/direct-conv-symmetric-gate.md">Gate the symmetric direct_conv kernel at work fraction 0.7, with ymin column ordering</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/interferometer-route-gate-cost-model.md">Route interferometer curvature by a calibrated two-constant cost model</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/adaptsplit-zero-weight-delaunay-only.md">Exclude zero-weight mappings from AdaptSplit pixel signals on Delaunay meshes only</a>
- <a href="https://github.com/PyAutoLabs/PyAutoPulse/blob/main/decisions/linear-solver-mapper-default-jacobi.md">Keep Jacobi PDIP as the Mapper default and raw+polish as the MGE-only default</a>
