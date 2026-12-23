```yaml
card:
  hypothesis: >-
    The weak-lensing and source-plane point-source likelihoods behave on a GPU as they do on a CPU:
    each property check that passed or failed on the laptop CPU gives the same result on the
    laptop GPU.
  protocol: >-
    Run the property probes once per likelihood on the laptop GPU and compare the status of
    repeatability, prior_finite and smoothness with the committed CPU records: six comparisons.
    Yes if all six statuses are equal. No if any reads failed where the CPU passed, or passed where
    the CPU failed. Unclear if any is inconclusive or not measured and none is opposite, or a run
    stops. The limits are the agreed ones (repeat_abs_v1, irregularity_v1, rounding_floor_v1),
    unchanged. mock_truth and local_shape are reported and not judged. No GPU result was known when
    this was written. Frozen at this card's commit.
  stop: Both GPU records are merged and judged, a run passes a limit, or the human parks it.
  compute: {packets: 0, partition: none, cpu-hours: 0, gpu-hours: 0}
  limits: {wall-minutes: 15, memory-gb: 6, threads: 4, compile-minutes: 5}
  runs:
    enough: 2
    why: >-
      One per likelihood. The probes fix their points, directions and draws, and each repeats its
      own evaluations: 30 calls for repeatability, 256 prior draws, and 246 or more for smoothness.
  dataset: weak simple and point_source_source simple, both simulated
  depends-on:
    - https://github.com/PyAutoLabs/autolens_profiling/pull/577
    - https://github.com/PyAutoLabs/autolens_profiling/blob/4637b9dce90bcc78d844aaa0e74128e549db3ccf/scripts/misc/hazards/README.md
  proposer: profiling-conductor
  routes: [pulse]
```

# Do the first two property results hold on a GPU?

Type: research
Target: autolens_profiling
Campaign: laptop-checks
Filed: 2026-12-23 (Adaptation phase 9, PyAutoPulse#121)

## Why it is worth asking

Pulse has property results for two likelihoods, both from a CPU. Many searches run on a GPU, which adds
numbers in a different order and compiles different code. CPU and GPU already disagree on the gradient of
some Delaunay likelihoods.

- **If yes**, the next likelihoods can be checked on a CPU first, with a GPU check only where a gradient
  already disagrees.
- **If no**, a property result holds only for the device it was measured on, and each likelihood needs both.

Two simple likelihoods on one small GPU cannot show that every likelihood agrees, or that an A100 does.

## Steps

From the autolens_profiling root, with `~/venv/PyAutoGPU` active and PyAutoLabs' `activate.sh` sourced:

```bash
export JAX_ENABLE_X64=True JAX_PLATFORM_NAME=cuda JAX_PLATFORMS=cuda,cpu OMP_NUM_THREADS=1 MPLBACKEND=Agg
taskset -c 0-3 python scripts/weak/isothermal/likelihood_runtime.py --properties \
  --output-path results/weak/isothermal/simple/jax_gpu_dense_fp64/local_gpu/properties.json
taskset -c 0-3 python scripts/point_source_source/source_plane/likelihood_runtime_solved.py --properties \
  --output-path results/point_source_source/source_plane/simple/jax_gpu_na_fp64/local_gpu/properties.json
```

Check that `jax.devices()` lists the GPU first. If it lists a CPU, stop: the run would repeat the known one.

## Time and memory

Building both likelihoods on the GPU took 8 s each, with 1.2 GB of memory. The probes add a few hundred
short evaluations and their compiles. About 5 minutes in all is expected. It has not been timed.

## What was already known (laptop CPU, committed)

| Check | Weak lensing | Point source, source plane |
|---|---|---|
| repeatability | passed (2.3e-13) | passed (exact) |
| prior_finite | passed, 256 of 256 | passed, 256 of 256 |
| smoothness | passed | failed: narrow spikes in 2 of 3 directions |

The spikes sit where an image crosses the critical curve, about 0.003 from the test point. They come from
the lens model, so they are expected on a GPU too. A pass there would mean that the GPU run missed them.

## Could the answer be wrong?

- 256 draws with no failure still allow a fault in up to about 1.2% of the prior (95% limit).
- Smoothness cannot see structure narrower than its spacing, or smaller than 0.1% of a slice.
- The GPU environment has its own Python and library versions. A difference could come from those, so
  record both and say so in the report.

## Where the evidence goes

A results PR in autolens_profiling adds the two files at the paths above and rebuilds the catalogue. Property
records from a laptop may be current, so Pulse shows them under Likelihood Properties beside the CPU
ones. They are not timings and enter no baseline.

## Why not ask whether the spikes are general?

That is the better question, and it cannot be run yet. `likelihood_runtime_solved.py` always uses the
`simple` dataset and ignores `--instrument`, and its other datasets have no mocks for `mock_truth`. It needs a
small autolens_profiling change first: honour `--instrument`, skip `mock_truth` where there are no
mocks, and add the second dataset to the planned cells.
