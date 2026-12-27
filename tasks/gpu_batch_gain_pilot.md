```yaml
card:
  hypothesis: >-
    On one A100, the time for a batch of B likelihoods is a fixed overhead plus a constant cost per
    extra likelihood, for both point-source image-plane simple and rectangular HST imaging, so one
    number says how much batching can gain.
  protocol: >-
    One exclusive A100 job, fp64, one release, both cells. Time batches of 1, 4, 16, 64 and 256
    (point source) and 1, 2, 4, 8 and 16 (rectangular), every batch through the vmap program, and
    fit time = fixed + extra x B by least squares on relative residuals of the medians. Hold out
    32 and 128 (point source) and 6 and 12 (rectangular). Repeat everything in a second process.
    The gain is (fixed + extra) / extra. Yes if, for both cells, all held-out medians are within
    10% of the line in both processes and the gain agrees within 10% between them. No if any
    held-out median misses by more than 10% in both processes. Otherwise unclear. What was already
    known is listed in this file. Frozen at this card's commit.
  stop: The two-process job is merged and judged, the job passes its hours, or the human parks it.
  compute: {packets: 1, partition: gpu, cpu-hours: 0, gpu-hours: 1}
  runs:
    enough: 2
    why: >-
      Two processes show whether the gain repeats. Each timing inside a process is a median of at
      least 50 calls after warm-up.
  dataset: point_source_image/image_plane simple and imaging/rectangular/hst dense, both simulated
  depends-on:
    - https://github.com/PyAutoLabs/autolens_profiling/blob/902f102b7cb8418839dca0cc7d30c7c2dd9d203b/results/misc/likelihood_breakdown/point_source_image/gpu_bottleneck_map_hpc_ral_a100_fp64.json
    - https://github.com/PyAutoLabs/autolens_profiling/blob/902f102b7cb8418839dca0cc7d30c7c2dd9d203b/results/imaging/rectangular/hst/jax_gpu_dense_fp64/hpc_a100/runtime.json
  proposer: profiling-conductor
  routes: [pulse]
```

# How much can batching speed up each GPU likelihood?

Type: research
Target: autolens_profiling
Campaign: measurement-tools
Filed: 2026-12-27 (human request in chat; trimmed the same day to the batch sweep, also in chat)

## Why it is worth asking

The step breakdown shows where a GPU likelihood spends its time. It does not show whether to batch more or to
cut the work. One number per likelihood would: **the most that batching can gain**.

Fit the batch time as `fixed + extra x B`. `fixed` is overhead paid once per batch, and `extra` is the cost of
each additional likelihood. The gain is `(fixed + extra) / extra`: the time of a single call over the best
per-likelihood time that batching can reach.

- **A large gain** means a single call is mostly overhead. Batch more.
- **A gain near 1** means batching cannot help. Use the breakdown to find work to cut.

## First estimates

From committed A100 results, fp64:

| Likelihood | `fixed` | `extra` | Gain |
|---|---|---|---|
| Point source, image plane, simple | 1.04 ms | 8.2 µs | ~126x |
| MGE, HST, dense | 5.8 ms | 0.30 ms | ~20x |
| Rectangular, HST, dense | 15.8 ms | 23.7 ms | ~1.7x |

The point-source row is a five-batch fit. The other two come from a single call and one batch (64 and 16), so
they are rough.

## Steps

1. Point source needs no new code: `gpu_bottleneck_map.py --legs vmap --vmap-batches 1,4,16,32,64,128,256`.
   The rectangular runtime cell times one batch size only, so give it a list of batch sizes. That is a
   small autolens_profiling change, through a Mind prompt and start_dev.
2. Run the one A100 job. **It needs the human's go.** It has not been timed; one hour is a ceiling.
3. Judge it under the frozen protocol. Also report the gain from the smallest and largest batch alone, without
   judging it. If two batches give the same answer as the sweep, the number is cheap to add to every cell.
4. The human rules: **does this number earn a place on the board?** If not, stop.

## What was already known

- Point-source batches 1, 4, 16, 64 and 256 are committed (job 366916). Leaving out one interior batch
  and refitting predicts it within 7%. Leaving out 1 or 256 misses by 13 to 15%. So the line is only
  approximate, and the held-out batches here are interior ones.
- Rectangular has a single call and a batch of 16 only. Its fit is untested.

## Could the answer be wrong?

- **Small batches mislead.** The point-source runtime cell stops at a batch of 3, which gives an `extra` about
  20 times the value from the full sweep. Several cells with a batch of 3 even give a negative `fixed`. Do not
  derive the gain from those rows.
- **Identical lanes flatter a batch.** The rectangular cell copies one model across the batch. With different
  models, the solver loop runs until its slowest lane finishes. Also time a batch of 16 different draws, and
  report it without judging it.
- **Memory can stop a batch first.** The gain is a limit, and the largest batch that fits may not reach it.

## Left out on purpose

Human decision 2026-12-27 (chat): keep to the batch sweep.

- **A FLOPs floor, and a "limited by" label.** Actual time over a theoretical floor does not say what to change.
- **FLOPs on the board.** They stay in the A/B scripts that record them, to help explain why one implementation
  is faster. Measured time decides which one is. XLA's count reads a loop as one pass and misses most of a
  Cholesky, so it is not usable for the pixelized likelihoods.
- **CPU and numba cells.** They are not part of this question.

## Where the evidence goes

Results go to autolens_profiling in one PR. The verdict and the human's ruling go in this file and in
`campaigns.yaml`. A board column would extend the `profiling-summary` contract, as a separate task.
