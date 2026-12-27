```yaml
card:
  hypothesis: >-
    On one A100, the time for a batch of B likelihoods is a fixed overhead plus a constant cost per
    extra likelihood, for both point-source image-plane simple and rectangular HST imaging, and a
    floor counted from arithmetic and memory traffic stays below that cost per extra likelihood.
  protocol: >-
    One exclusive A100 job, fp64, one release, both cells. Time batches of 1, 4, 16, 64 and 256
    (point source) and 1, 2, 4, 8 and 16 (rectangular), every batch through the vmap program, and
    fit time = fixed + extra x B by least squares on relative residuals of the medians. Hold out
    32 and 128 (point source) and 6 and 12 (rectangular). Repeat everything in a second process.
    Floor per extra likelihood = the larger of FLOPs / measured matrix-multiply rate and bytes /
    measured memory bandwidth, both rates measured in the same job. Yes if, for both cells, all
    held-out medians are within 10% of the line, fixed and extra agree within 10% between the two
    processes, and the floor is below extra. No if any held-out median misses by more than 10% in
    both processes, or a floor is above extra. Otherwise unclear. The limited-by label follows the
    rule in this file. What was already known is listed in this file. Frozen at this card's commit.
  stop: The two-process job is merged and judged, the job passes its hours, or the human parks it.
  compute: {packets: 1, partition: gpu, cpu-hours: 0, gpu-hours: 2}
  runs:
    enough: 2
    why: >-
      Two processes show whether the two fitted numbers repeat. Each timing inside a process is a
      median of at least 50 calls after warm-up.
  dataset: point_source_image/image_plane simple and imaging/rectangular/hst dense, both simulated
  depends-on:
    - https://github.com/PyAutoLabs/autolens_profiling/blob/902f102b7cb8418839dca0cc7d30c7c2dd9d203b/results/misc/likelihood_breakdown/point_source_image/gpu_bottleneck_map_hpc_ral_a100_fp64.json
    - https://github.com/PyAutoLabs/autolens_profiling/blob/902f102b7cb8418839dca0cc7d30c7c2dd9d203b/results/imaging/rectangular/hst/jax_gpu_dense_fp64/hpc_a100/runtime.json
  proposer: profiling-conductor
  routes: [pulse]
```

# How far is each GPU likelihood from its floor, and what limits it?

Type: research
Target: autolens_profiling
Campaign: measurement-tools
Filed: 2026-12-27 (human request in chat: "write the pilot up as a Pulse campaign task")

## The question

Can Pulse show, for each likelihood, a theoretical fastest time next to the actual time? The idea was to
count FLOPs and divide by the hardware's peak. On a GPU that number misleads for a single call, so this
pilot tests a version that should not.

## Why FLOPs / peak is not the GPU number

A single A100 call is often mostly fixed overhead: launching kernels, not doing arithmetic. The point-source
call does 3.45M FLOPs, which is 0.36 µs at the A100's 9.7 TFLOPS fp64 peak. It takes 0.91 ms, about 2,600
times longer. In the static-lattice A/B, cutting the cluster likelihood's FLOPs 3.5 times cut its A100 time
by 7%.

## The GPU numbers to use instead

Fit the batch time as `fixed + extra x B`, then report:

| Number | Meaning |
|---|---|
| `fixed` | overhead paid once per batch |
| `extra` | cost of each additional likelihood, and the best per-likelihood time that batching can reach |
| `B_half = fixed / extra` | the batch size at which overhead and work cost the same |
| `extra / floor` | how far the work itself is from the hardware limit |

The first three need no FLOP count, so they work for every JAX likelihood, including pixelized ones.

First estimates from committed A100 results (fp64):

| Likelihood | `fixed` | `extra` | `B_half` | Batching can gain at most |
|---|---|---|---|---|
| Point source, image plane, simple | 1.04 ms | 8.2 µs | ~126 | ~126x |
| MGE, HST, dense | 5.8 ms | 0.30 ms | ~19 | ~20x |
| Rectangular, HST, dense | 15.8 ms | 23.7 ms | ~0.7 | ~1.7x |

The point-source row is a five-batch fit. The other two rows come from two points each, a single call and one
batch (64 and 16), so they are rough. They already suggest different work: larger batches for the first two,
and less work per likelihood for the third.

For point source, `extra` is about 25 times the peak-FLOPs floor of 0.33 µs.

## The limited-by label

At a stated batch size B, in this order:

1. **overhead**, if B is below `B_half`. Batch more, or launch fewer kernels.
2. **compute** or **memory**, whichever floor is larger, if `extra` is at most 5 times that floor. Cut
   arithmetic, or cut memory traffic.
3. **unexplained** otherwise. Neither floor accounts for the time, so trace it before optimising.

The factor of 5 is a choice, not a measurement. Report `extra / floor` beside the label.

## Counting the work

XLA's `cost_analysis()` cannot be used alone. Checked 2026-12-27 on jax 0.10.2, CPU backend, n = 1000:

| Program | XLA FLOPs | True FLOPs |
|---|---|---|
| matrix multiply | 2.0e9 | 2.0e9 |
| Cholesky | 5e6 | 3.3e8 |
| Cholesky solve, 1000 right-hand sides | none | 2.0e9 |
| fixed loop of 50 matrix multiplies | 2.0e9 | 1.0e11 |

It also lists `exp` and similar functions separately from FLOPs. The non-negative solver is a loop of
Cholesky factorisations, so the rectangular cell needs a hand count: matrix products from their shapes, and
n³/3 per factorisation times the measured number of iterations. Count bytes for loops and factorisations by
hand too. Record how each number was counted (`xla` or `hand`), and leave it blank if neither is sound.

## Steps

1. In autolens_profiling, add the batch sweep, the hand counts and a small calibration cell (fp64 matrix
   multiply, Cholesky, memory copy, empty kernel launch). This is a code change, so it goes through a Mind
   prompt and start_dev. Test the hand counts on the CPU against programs with a known count.
2. Run the one A100 job. **It needs the human's go.** It has not been timed: the point-source map with
   more legs took 6 minutes, and the rectangular sweep's compile times are unknown. Two hours is a ceiling.
3. Judge it under the frozen protocol and report both cells.
4. The human rules on the real question: **does the label change what we would work on next?** If not, stop.

## What was already known

- Point-source batches 1, 4, 16, 64 and 256 are committed (job 366916). Leaving out one interior batch
  and refitting predicts it within 7%. Leaving out 1 or 256 misses by 13 to 15%. So the line is only
  approximate, and the held-out batches here are interior ones.
- Rectangular has a single call and a batch of 16 only. Its fit is untested.

## Could the answer be wrong?

- **Small batches give a wrong `extra`.** The point-source runtime cell stops at a batch of 3, which gives
  170 µs per extra likelihood, 20 times the value from the full sweep. Several cells with a batch of 3 even
  give a negative `fixed`. Do not derive these numbers from existing batch-of-3 rows.
- **Identical lanes flatter a batch.** The rectangular cell copies one model across the batch. With different
  models, the solver loop runs until its slowest lane finishes. Also time a batch of 16 different draws, and
  report it without judging it.
- **A floor belongs to one method.** Changing the method changes the FLOPs, and so the floor. Never rank
  methods by `extra / floor`, because a wasteful method can score better than a faster one. Compare methods by
  actual time.

## Not in this pilot

- **CPU and numba cells.** On the CPU, FLOPs track time much better: the same static-lattice change made the
  cluster call 5.2 times faster on 8 cores of a Xeon 8490H. They need their own calibration and, for numba, hand counts.
- **Board columns.** Adding these numbers to Pulse means extending the `profiling-summary` contract. That is
  a separate task, filed only if the human rules that the label is useful.

## Where the evidence goes

Results and the calibration record go to autolens_profiling in one PR. The verdict and the human's ruling go
in this file and in `campaigns.yaml`.
