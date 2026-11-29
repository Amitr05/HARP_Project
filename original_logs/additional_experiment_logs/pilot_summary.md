# S1S2-Bench pilot summary (MOCK ADAPTERS — pipeline validation, not results)

Bench: 24 items x 3 paired contracts = 72 rows. Simulated unit prices follow the public vendor table [59] (S1 $0.0004/call, cheap LLM $0.0304, frontier $0.0836).

## Pass A — mechanisms

| mechanism | quality | $/1k | p50 ms | p95 ms |
|---|---|---|---|---|
| MockS1 | 0.250 | 0.13 | 0 | 250 |
| MockLLM-cheap | 0.756 | 30.40 | 4000 | 4000 |
| MockLLM-frontier | 0.882 | 83.60 | 11000 | 11000 |
| Hybrid-H3 | 0.194 | 28.00 | 0 | 11250 |

## Pass B — routers (retry-tax accounting active)

| router | quality | true $/1k | FVR | retry tax $/1k | regret | routing acc | ECE(S1) |
|---|---|---|---|---|---|---|---|
| HARP | 0.771 | 62.93 | 0.000 | 0.00 | 0.485 | 0.278 | 0.292 |
| R0-always-S2 | 0.882 | 83.60 | 0.000 | 0.00 | 0.545 | 0.181 | 0.292 |
| R1-always-S1 | 0.757 | 61.78 | 0.333 | 27.86 | 0.489 | 0.264 | 0.292 |
| R2-random | 0.938 | 73.20 | 0.250 | 20.90 | 0.403 | 0.306 | 0.292 |
| R3-difficulty-only | 0.910 | 62.80 | 0.639 | 53.41 | 0.344 | 0.389 | 0.292 |

## Fast-sufficiency (rho_eps, eps=0.05)

| family | hops | rho_eps |
|---|---|---|
| factoid | 1 | 0.33 |
| intent | 1 | 0.33 |
| math | 1 | 0.11 |
| math | 2 | 0.17 |
| multihop | 1 | 0.33 |
| multihop | 2 | 0.08 |
| nli | 1 | 0.33 |
| sentiment | 1 | 0.33 |

HARP over-escalation: 16.67% · under-escalation: 5.56%

## Notes
- MockS1 is a stand-in with family/hop-dependent accuracy — NOT Jev measurements.
- FVR(HARP)=0 is by construction (unit-tested); FVR(difficulty-only)>0 is the effect under study.
- Replace mock adapters with real API adapters to turn this into actual results.
