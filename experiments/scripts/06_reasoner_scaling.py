"""Re-run the repository's own micro-benchmarks (scripts/benchmark.py,
PerformanceBenchmark class) with repetitions, and extend the reasoner
scaling test to larger graphs. Output: results/microbench.json
"""
import json
import statistics as st
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / "middleware" / "scripts"))
sys.path.insert(0, str(ROOT.parent / "middleware" / "backend"))
import logging  # noqa: E402

logging.disable(logging.WARNING)
from benchmark import PerformanceBenchmark  # noqa: E402

REPS = 5
SIZES = [10, 50, 100, 200, 500, 1000, 2000]
b = PerformanceBenchmark()
logging.disable(logging.CRITICAL)
out = {"reps": REPS, "micro": {}, "reasoner": []}
for name, fn in (("signature_eip191", lambda: b.run_signature_benchmark(200)),
                 ("mapping_original_jinja", lambda: b.run_mapping_benchmark(200)),
                 ("trust_engine_original", lambda: b.run_trust_engine_benchmark(500))):
    xs = [fn()["avg_latency_ms"] for _ in range(REPS)]
    out["micro"][name] = {"mean_ms": round(st.mean(xs), 3), "sd_ms": round(st.stdev(xs), 3)}
for size in SIZES:
    runs = [b.run_reasoner_benchmark([size])[0] for _ in range(REPS)]
    ts = [r["reasoning_time_ms"] for r in runs]
    out["reasoner"].append({"batches": size, "input_triples": runs[0]["input_triplets"],
                            "inferred": runs[0]["inferred_triplets"],
                            "mean_ms": round(st.mean(ts), 1), "sd_ms": round(st.stdev(ts), 1)})
(ROOT / "results" / "microbench.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
