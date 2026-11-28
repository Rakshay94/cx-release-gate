import { z } from "zod";
export const CXRespSchema = z.object({ pilot_id: z.string(), sanitized_sample: z.string(), decision: z.enum(["SHIP_PRODUCTION", "BLOCK_HALLUCINATION", "BLOCK_LATENCY_AHT"]), latency_ms: z.number() });
