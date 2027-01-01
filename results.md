# ai-vendor-due-diligence-eval results

Fictional vendors, synthetic claims, seed 11. Built for this follow-up.

| Vendor | Pitch strength (of 5) | Evidence score (%) | Untestable claims |
|---|---|---|---|
| Vendor A (fictional) | 4.41 | 44.0 | 5 of 14 |
| Vendor B (fictional) | 3.24 | 62.5 | 1 of 14 |
| Vendor C (fictional) | 3.52 | 56.5 | 3 of 14 |

Pitch ranking: Vendor A (fictional) > Vendor C (fictional) > Vendor B (fictional)
Evidence ranking: Vendor B (fictional) > Vendor C (fictional) > Vendor A (fictional)
Ranking flipped at the top: True. Decisive check: benchmark_design.

## Untestable claims by category

| Category | Untestable | Claims | Untestable (%) |
|---|---|---|---|
| accuracy | 1 | 9 | 11.1 |
| cost_saving | 2 | 9 | 22.2 |
| speed | 0 | 6 | 0.0 |
| risk_reduction | 2 | 6 | 33.3 |
| integration | 0 | 6 | 0.0 |
| roadmap | 4 | 6 | 66.7 |

## Evidence gap by check (evidence leader minus pitch leader, of 3)

- benchmark_design: +0.86
- leakage_control: +0.29
- drift_monitoring: +0.29
- failure_reporting: +0.78
