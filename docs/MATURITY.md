# Product maturity — HMI-Timing

| Level | Status | Evidence |
|-------|--------|----------|
| maturity level 1–2 | done | concept: time-to-certified-diagnosis and a NO_MATCH state for an unrecognised accident |
| maturity level 3 | done | `src/hmitime/` loader, window features, split-conformal sets, display policy, Mahalanobis and energy scores |
| maturity level 4 | done (closed-set timing only, simulator) | public NPPAD runs (`n_runs=316` usable of 336 downloaded CSVs), timing-to-certified-diagnosis CDF in `outputs/results.json`, open-set + score audits, unit tests, CI |
| **maturity level 5** | **reached for reproducible empirical evaluation on public simulator data** | full pipeline download → `outputs/results.json`; ten random run-level splits; measured majority-label and RF-point baselines plus open-set scores; limits stated (no plant, no operator study) |

The open-set safeguard did **not** reach maturity level 4 for reliable use. Holding out one accident type, the empty conformal set, the Mahalanobis distance, and the logistic energy score all fail to flag that type reliably. Details are in the README and `outputs/results.json`.

**2026-12-17 reject remediation (ANUCENE-D-26-02277):** remapped from Annals of Nuclear Energy to Nuclear Engineering and Design; public NPPAD evaluation retained; honest HMI timing and open-set limits.

Known limits: one simulated PWR, 12 accident types with CSV runs, no sensor faults, no operator actions after insertion, no safety classification.