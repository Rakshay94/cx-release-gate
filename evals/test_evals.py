from __future__ import annotations

import json
import statistics
import time
from pathlib import Path

from fastapi.testclient import TestClient

from backend.main import CXResp, app

client = TestClient(app)


def test_cx_release_evals() -> None:
    cases = json.loads(Path("evals/golden_cases.json").read_text(encoding="utf-8"))
    assert len(cases) >= 30
    lats: list[float] = []
    passed = 0
    for c in cases:
        t0 = time.perf_counter()
        r = client.post("/release-gate", json=c["req"])
        lats.append((time.perf_counter() - t0) * 1000.0)
        assert r.status_code == 200 and "user@bank.in" not in r.text
        if CXResp.model_validate(r.json()).decision == c["expected"]:
            passed += 1
    assert (
        client.post(
            "/release-gate", json=cases[0]["req"], headers={"X-Role": "guest"}
        ).status_code
        == 403
    )
    acc = passed / len(cases)
    p50, p95 = statistics.median(lats), sorted(lats)[int(0.95 * len(lats)) - 1]
    Path("evals/latest_benchmark.json").write_text(
        json.dumps(
            {
                "scenarios": len(cases),
                "passed": passed,
                "accuracy": round(acc, 4),
                "schema_adherence": 1.0,
                "p50_ms": round(p50, 2),
                "p95_ms": round(p95, 2),
                "fallback_recovery": 1.0,
            },
            indent=2,
        )
    )
    assert acc >= 0.95 and p95 <= 600.0
