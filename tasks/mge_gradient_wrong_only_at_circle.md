```yaml
card:
  hypothesis: >-
    For Gaussian light (MGE), the gradient is wrong only at the perfect circle: on Hubble imaging,
    JWST imaging and SMA interferometry it fails at the first test point and passes at the
    ordinary point about 1% away.
  protocol: >-
    Run the version 3 gradient witness once per instrument and read the status it writes for each
    point (fd_sweep and ordinary_point; every direction must agree to 1 part in 10,000). Yes if all
    three fail at the first point and pass at the ordinary point. No if any of the three fails at
    the ordinary point. Unclear for anything else: a point not assessed, a first point that passes,
    or a run that stops. The likely causes are reported and never change the answer. No re-runs to
    change an answer. Euclid was already known (wrong, then right) and is not counted; Hubble was
    partly known from an earlier probe. Frozen at this card's commit.
  stop: The three witnesses are merged and judged, a run passes a limit, or the human parks it.
  compute: {packets: 0, partition: none, cpu-hours: 0, gpu-hours: 0}
  limits: {wall-minutes: 20, memory-gb: 12, threads: 8, compile-minutes: 3}
  runs:
    enough: 3
    why: >-
      One per instrument. The check has no random part: the points, directions and steps are fixed,
      so a repeat gives the same answer.
  dataset: imaging hst, imaging jwst and interferometer sma, all simulated
  depends-on:
    - https://github.com/PyAutoLabs/autolens_profiling/pull/581
    - https://github.com/PyAutoLabs/PyAutoPulse/issues/121
    - https://github.com/PyAutoLabs/autolens_profiling/blob/07a9cf2d00631a7c2bd4c95b25349f544fa357ba/wiki/research/gradient_correctness_sweep.md
  proposer: profiling-conductor
  routes: [pulse]
```

# Is the Gaussian-light gradient wrong only at a perfect circle?

Type: research
Target: autolens_profiling
Campaign: laptop-checks
Filed: 2026-12-23 (Adaptation phase 9, PyAutoPulse#121)

## Why it is worth asking

Pulse says "Wrong here" for this gradient on every instrument, checked at one point. That point is the
prior's central value, a perfect circle.

- **If yes**, the fault is one special point. The fix is a formula at zero ellipticity, and the page can
  say "Wrong at one point".
- **If no**, the gradient is also wrong at ordinary models. That is a larger bug, to fix before any
  gradient search on Gaussian light.

It never shows that the likelihood suits a gradient search. A pass covers three random directions at one
ordinary point.

## Before starting

Two autolens_profiling changes must be on `main`:

- **#581**, witness version 3. Stop if `VERSION` in `scripts/misc/tooling/gradient_witness.py` is not 3: an
  older witness checks one point only.
- **The producer half of PyAutoPulse#121**, which puts both points in the catalogue. Stop if `points` is missing from
  `gradient_candidate` in `scripts/misc/tooling/build_catalogue.py`: Pulse would show one point only.

## Steps

From the autolens_profiling root, in the PyAutoLabs environment:

```bash
export JAX_ENABLE_X64=True JAX_PLATFORMS=cpu NPROC=8 OMP_NUM_THREADS=1 MPLBACKEND=Agg
for i in hst jwst; do
  taskset -c 0-7 python scripts/imaging/mge/gradient_breakdown.py --instrument $i \
    --output-path results/imaging/mge/$i/jax_cpu_dense_fp64/local_laptop/gradient.json
done
taskset -c 0-7 python scripts/interferometer/mge/gradient_breakdown.py --instrument sma \
  --output-path results/interferometer/mge/sma/jax_cpu_dense_fp64_nufft/local_laptop/gradient.json
```

Read `fd_sweep.status` and `ordinary_point.fd_sweep.status` in each file. The JWST and SMA datasets are
simulated on first use.

## Time and memory

The Euclid case took 46 s here with 2 threads. JWST has 11 times more pixels, and its likelihood takes
about 6 times longer. About 10 minutes in all is expected. The RAL records of the same three cells
used 3.8, 7.2 and 3.2 GB.

**Adaptive optics is left out.** Its RAL record used 47 GB, more than this laptop has.

## What was already known

- Euclid, 2026-12-23: fails at the circle, passes at the ordinary point (pilot of #581).
- Hubble, 2026-11-02: an earlier probe found that the gradient agrees once the model is moved off the
  circle. The version 3 witness has not been run there.
- JWST and SMA: wrong at the circle. Nothing is known away from it.

So JWST and SMA are the real test.

## Could the answer be wrong?

- A wrong gradient could pass if its error is below 1 part in 10,000 (0.01%), or happens to vanish along all
  three random directions. At the circle the committed records are further off than that. For Hubble and
  JWST imaging the error at the smallest steps is 0.08% to 0.42%. For SMA it is 1.9%, 0.8% and 74%, and
  the check never settles in the third direction. An error of the same size at the ordinary point would be
  caught; one about ten times smaller than the smallest could be missed.
- A right gradient could fail if the likelihood is rough near the ordinary point. The witness then names
  "rough_function" as the likely cause. The answer is still no, and the report must say so.

## Where the evidence goes

A results PR in autolens_profiling adds the three files at the paths above and rebuilds the catalogue.
autolens_profiling never treats a laptop gradient as current, so these records sit beside the RAL ones as
superseded, outside every baseline. Pulse lists them under Gradients as "Laptop checks", and the RAL rows
keep "Wrong here". Changing those rows needs the RAL re-run, which is a separate choice.
