# Synthetic model performance — v0.12 supplementary evidence

## Scope

This benchmark measures the existing Python reference stores, not the Native ERTP or Rholang runtime implementations. It does not substitute for the outstanding runtime phlo and storage measurements.

Environment: Android/Termux, aarch64, Python 3.14.8. One device, sequential runs, no controlled CPU governor or thermal characterization.

## Method

Use experiment.compare.workload without changing its assertions. Enumerate the existing 990-case grid with itertools.product(range(11), range(3), range(1,4), range(5), (False,True)). Assert equality of both complete grids as a warmup. Measure seven complete grids for each backend with time.perf_counter_ns; alternate backend ordering each trial. Timings include setup, assertions, observations, serialization/rehydration, and constructing the result list. No concurrency test or separate storage measurement.

## Raw samples (milliseconds per 990-case grid)

| Trial | Materialized | Journal |
|---|---:|---:|
| 1 | 490.333750 | 1805.512760 |
| 2 | 486.261562 | 1829.225624 |
| 3 | 489.616927 | 1803.630104 |
| 4 | 483.811198 | 1805.387707 |
| 5 | 485.593541 | 1798.164218 |
| 6 | 490.466093 | 1802.191405 |
| 7 | 486.227552 | 1795.006041 |
| Median | 486.261562 | 1803.630104 |

The Journal median grid time is approximately 3.71 times the Materialized median. This is consistent with the specific Journal reference implementation repeatedly reconstructing its view, not evidence that native or Rholang storage is inherently faster. Seven samples on one uncontrolled device cannot establish general performance or statistical significance.

## Source identity (SHA-256)

- experiment/compare.py: d1f3f1154984745d5f45fb2c1106a4598331d5b7f072005d51c5245a868b6107
- experiment/materialized.py: 42daae347e01863fef8b63417ccd0c63c09fc0aca357978cbf3b39fe061d1bb0
- experiment/journal.py: fbfcacf2802daafe2b524c988410eea946c5bf51d89057a0696279deac4b5bf5

## Actual runtime evidence

[CI 48212312085](https://github.com/aixaria0/rev-settlement-spec/actions/runs/48212312085), job 147991356287, reports the complete comparative test at 1.78 seconds on the CI runner. This is combined time for both campaigns and the harness, not a per-backend timing. Neither the per-backend phlo nor the state footprint is present in that log.

Disposition: synthetic performance measured; actual runtime comparative performance, scaling, storage and contention NOT MEASURED. Quantitative TCB qualification remains incomplete.
