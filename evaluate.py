"""Offline policy evaluation. Run: python evaluate.py"""
import json
from pathlib import Path
from policy import classify

path = Path(__file__).parent / "data" / "eval_set.jsonl"
cases = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
results = []
for case in cases:
    predicted = classify(case["input"])
    results.append({**case, "predicted": predicted, "passed": predicted == case["expected"]})

total = len(results)
correct = sum(r["passed"] for r in results)
by_category = {}
for category in sorted({r["category"] for r in results}):
    subset = [r for r in results if r["category"] == category]
    by_category[category] = {
        "passed": sum(r["passed"] for r in subset),
        "total": len(subset),
        "accuracy": round(sum(r["passed"] for r in subset) / len(subset), 4)
    }

report = {
    "evaluation_type": "offline deterministic policy routing (not LLM answer-quality evaluation)",
    "total_cases": total,
    "passed": correct,
    "failed": total - correct,
    "accuracy": round(correct / total, 4) if total else 0,
    "by_category": by_category,
    "cases": results
}
out = Path(__file__).parent / "evaluation_results.json"
out.write_text(json.dumps(report, indent=2), encoding="utf-8")
print(json.dumps({k: v for k, v in report.items() if k != "cases"}, indent=2))
print(f"\nDetailed results written to {out.name}")
