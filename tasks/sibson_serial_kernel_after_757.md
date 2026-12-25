```yaml
card:
  hypothesis: >-
    Since PyAutoArray#757, the serial Sibson kernel that a Nautilus worker runs costs the same on this
    laptop as the prange kernel on one thread. Before it, the serial kernel took 1.25 times as long.
  protocol: >-
    Run worker_route_witness.py once with its default settings and read the paired ratio "serial /
    prange@1" with its 90% interval. Yes if the whole interval is at or below 1.10. No if the whole
    interval is above 1.10. Unclear if it straddles 1.10, or if either structural check fails
    (identical outputs; worker and patch serial on one core). 1.10 is the witness's own tolerance.
    One run; no re-run to narrow the interval. Already known: 1.248, interval 1.226 to 1.294, on
    this laptop before #757, and 1.160 to 0.994 on a cloud machine with it. The laptop has not been
    measured since. Frozen at this card's commit.
  stop: One witness file is merged and judged, the run passes a limit, or the human parks it.
  compute: {packets: 0, partition: none, cpu-hours: 0, gpu-hours: 0}
  limits: {wall-minutes: 15, memory-gb: 6, threads: 8, compile-minutes: 5}
  runs:
    enough: 1
    why: >-
      One run is 5 rounds of 10 alternating pairs. The same run in November gave an interval 0.07
      wide, narrow enough to tell 1.00 from 1.25.
  dataset: Hubble DelaunayNN mesh, 1,280 vertices and 61,600 queries
  small-version-of:
    task: delaunay_nn_numba_optimal_remeasure_after_677
    differs: The Sibson kernel alone on the laptop, not the whole likelihood on RAL
  depends-on:
    - https://github.com/PyAutoLabs/PyAutoArray/pull/757
    - https://github.com/PyAutoLabs/autolens_profiling/blob/4637b9dce90bcc78d844aaa0e74128e549db3ccf/results/misc/delaunay_nn/worker_route_witness_desktop_h143s82.json
  proposer: profiling-conductor
  routes: [pulse]
```

# Did PyAutoArray#757 remove the serial Sibson penalty on the laptop?

Type: research
Target: autolens_profiling
Campaign: laptop-checks
Filed: 2026-12-23 (Adaptation phase 9, PyAutoPulse#121)

## Why it is worth asking

Nautilus workers run the serial build of the Sibson kernel. It was 1.25 times slower than the other build
on this laptop, and #757 set out to remove that. It was checked on a cloud machine only.

- **If yes**, the penalty is gone where it was found. The planned RAL re-measure can drop the 1.25 factor
  from its expectation. Most of the rise it expects would remain: the day-zero run used 8 threads
  for this kernel and a worker uses one, which #757 does not change.
- **If no**, the cloud result does not carry over, and the kernel needs another look before RAL time is spent.

RAL has one result already. On 2026-11-12, before #757, the whole likelihood on the worker route took 1.214 s
against 1.295 s on day zero ([autolens_profiling#529](https://github.com/PyAutoLabs/autolens_profiling/pull/529)).
So the expected rise did not show there, though other library changes were in that run too. It timed the whole
likelihood and did not compare the two kernels, so it does not answer this question.

Any change to PyAutoArray or numba since November could also move the ratio. A yes says that the penalty
is gone, not that #757 alone removed it.

## Steps

From the autolens_profiling root, in the PyAutoLabs environment, with nothing else running:

```bash
export MPLBACKEND=Agg PYTHON_CPU_COUNT=8
unset NUMBA_NUM_THREADS
git -C "$PYAUTO_ROOT/array/PyAutoArray" merge-base --is-ancestor 253047b2 HEAD
git -C "$PYAUTO_ROOT/array/PyAutoArray" rev-parse HEAD
taskset -c 0-7 python scripts/misc/delaunay_nn/worker_route_witness.py \
  --output-dir results/misc/delaunay_nn/experiments/sibson_serial_after_757
```

The first `git` command must succeed: it shows that #757 is in use. Record the commit from the second in the
PR, because the witness may leave its own `git_sha` empty. The laptop had 8 threads when the first
result was taken and has 12 now, so the run is held to 8.

The witness's own PASS asks another question (does the patch match a real worker?). Report it, but do not use it
for the answer.

## Time and memory

Two of its eight legs took 4 to 5 s each here. Five rounds of eight legs, with some slower ones, should take
about 5 minutes. The serial and paired legs were not run when this was written.

## Could the answer be wrong?

A 90% interval leaves about a 5% chance on each side when the true ratio sits at 1.10. At 1.00 or 1.25,
the two values that matter, the November spread puts a wrong answer far below that. Five rounds are few for
a bootstrap, so treat the interval as approximate. Laptop heat affects both kernels, which alternate call by call.

## Where the evidence goes

A results PR in autolens_profiling adds the new file in its own folder. `--output-dir` matters: without it the
run overwrites the November file. This is not a catalogue record, so no Pulse timing row or baseline
changes. It reaches Pulse as the link in this card's verdict.
