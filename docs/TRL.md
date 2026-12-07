# Technology readiness – HMI-Timing

| Level | Status | Evidence |
|-------|--------|----------|
| TRL 1–2 | done | concept: time-to-certified-diagnosis and a NO_MATCH state for an unrecognised accident |
| TRL 3 | done | `src/hmitime/` loader, window features, split-conformal sets, display policy, Mahalanobis and energy scores |
| TRL 4 | **reached for closed-set timing only (simulator)** | public NPPAD runs (`n_runs=316` usable of 336 downloaded CSVs), timing-to-certified-diagnosis CDF in `outputs/results.json`, open-set + score audits, unit tests, CI |
| TRL 5 | not reached | needs plant or full-scope-simulator replay with known initiating events, and an operator study |

The open-set safeguard is **not** at TRL 4. Holding out one accident type, the empty conformal set, the Mahalanobis distance, and the logistic energy score all fail to flag that type reliably. Details are in the README and `outputs/results.json`.

**2026-12-07 reject remediation (ADVEI-D-26-14006):** enlarged public-simulator evaluation retained; host remapped to RESS / NED / NPIC-friendly venues in `article/META.json`. No plant data invented.

Known limits: one simulated PWR, 12 accident types with CSV runs, no sensor faults, no operator actions after insertion, no safety classification.
