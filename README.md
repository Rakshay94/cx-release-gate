# CX Release Gate — Hallucination & AHT Compliance Gate

- **Project ID:** `P19` (Wave 4 — Product Manager / Data PM)
- **Mapped JDs:** JD-22 (Fractal Cogentiq CX) & JD-23 (Atlassian FDE PM)
- **Security Policy:** [SECURITY.md](./SECURITY.md)

## Executive Problem Statement
Enterprise AI pilots fail production handoff due to hallucinations, AHT regressions, and transcript PII leaks.

## Architecture
FastAPI + PII Scrubber + Groundedness/AHT Release Gate + React/TypeScript/Zod UI

## Quickstart
```bash
docker compose -f infra/docker-compose.yml up --build
```

## Measured `/evals` Benchmarks (`python -m pytest evals/ -v`)
| Metric | Measured Result |
|---|---|
| Golden Scenarios (`evals/golden_cases.json`) | `32 / 32` (`100.0%`) |
| Schema Adherence (Pydantic + Zod) | `100.0%` |
| Latency `p50` / `p95` | `8.36 ms` / `9.66 ms` |

## Interview Case-Study Talking Points
Connect groundedness >=0.90 and AHT <=240s directly to automated production release gates.
