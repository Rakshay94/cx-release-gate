from __future__ import annotations

import os
import re
import sqlite3
import time
from datetime import UTC, datetime
from typing import Literal

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="CX Release Gate — Hallucination & AHT Compliance Gate", version="0.1.0")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")


class CXReq(BaseModel):
    pilot_id: str = Field(..., min_length=1, max_length=64)
    groundedness_score: float = Field(..., ge=0.0, le=1.0)
    aht_sec: float = Field(..., gt=0)
    transcript_sample: str = Field(default="", max_length=300)


class CXResp(BaseModel):
    pilot_id: str
    sanitized_sample: str
    decision: Literal["SHIP_PRODUCTION", "BLOCK_HALLUCINATION", "BLOCK_LATENCY_AHT"]
    latency_ms: float


def eval_cx(req: CXReq) -> CXResp:
    t0 = time.perf_counter()
    clean = EMAIL_RE.sub("[REDACTED_EMAIL]", req.transcript_sample)
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE cx (pid TEXT, gr REAL, aht REAL)")
    conn.execute("INSERT INTO cx VALUES (?, ?, ?)", (req.pilot_id, req.groundedness_score, req.aht_sec))
    conn.close()
    if req.groundedness_score < 0.9:
        dec: Literal["SHIP_PRODUCTION", "BLOCK_HALLUCINATION", "BLOCK_LATENCY_AHT"] = "BLOCK_HALLUCINATION"
    elif req.aht_sec > 240.0:
        dec = "BLOCK_LATENCY_AHT"
    else:
        dec = "SHIP_PRODUCTION"
    return CXResp(pilot_id=req.pilot_id, sanitized_sample=clean, decision=dec, latency_ms=round((time.perf_counter() - t0) * 1000.0, 2))


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": os.getenv("SERVICE_NAME", "cx-release-gate"), "ts": datetime.now(UTC).isoformat()}


@app.post("/release-gate", response_model=CXResp)
def release_gate(req: CXReq, x_role: str = Header(default="cx_pm")) -> CXResp:
    if x_role not in {"cx_pm", "fde_lead", "admin"}:
        raise HTTPException(status_code=403, detail="Insufficient RBAC scope.")
    return eval_cx(req)


@app.get("/sample")
def sample() -> CXResp:
    return eval_cx(CXReq(pilot_id="BFSI-CX-01", groundedness_score=0.96, aht_sec=145.0, transcript_sample="Agent assisted user@bank.in"))
