#!/usr/bin/env python3
"""Generator -> Evaluator -> Refiner loop. Run from the folder root: python3 src/run.py [--task NAME] [--threshold 8.5] [--max-rounds 4] [--out runs]"""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from llm import call_model
import prompts as P

RULE_IDS = [f"R{i}" for i in range(1, 16)]


def generate(task):
    return call_model(P.GENERATOR_SYSTEM, P.SETTING + "\n\nTASK: " + task["text"]).strip()


def evaluate(task, draft):
    """Evaluator sees the guide, rubric, task and draft only. Overall is computed here, not by the model."""
    prompt = (f"STYLE GUIDE\n{P.read('style-guide.md')}\n\nRUBRIC\n{P.read('style-rubric.md')}\n\n"
              f"TASK\n{task['text']}\n\nDRAFT\n{draft}\n")
    err = None
    for _ in range(3):
        raw = call_model(P.EVALUATOR_SYSTEM, prompt)
        try:
            m = re.search(r"\{.*\}", raw, re.S)
            rules = json.loads(m.group(0))["rules"]
            by = {r["rule"]: r for r in rules}
            assert all(i in by for i in RULE_IDS), "missing rules"
            out = []
            for i in RULE_IDS:
                s = by[i]["score"]
                if s != "n/a":
                    s = int(s); assert 0 <= s <= 10
                out.append({"rule": i, "score": s, "reason": str(by[i].get("reason", ""))})
            nums = [r["score"] for r in out if r["score"] != "n/a"]
            return {"rules": out, "overall": round(sum(nums) / len(nums), 2), "rules_counted": len(nums),
                    "overall_method": "mean of numeric rule scores; n/a rules excluded; computed in Python"}
        except Exception as e:  # noqa: BLE001
            err = e
    raise RuntimeError(f"evaluator returned invalid JSON 3 times: {err}")


def refine(task, draft, scores):
    weak = [r for r in scores["rules"] if r["score"] != "n/a" and r["score"] < 9]
    reasons = "\n".join(f"- {r['rule']} (score {r['score']}): {r['reason']}" for r in weak)
    prompt = (f"STYLE GUIDE\n{P.read('style-guide.md')}\n\nTASK\n{task['text']}\n\nDRAFT\n{draft}\n\n"
              f"REASONS (rules scored under 9)\n{reasons}\n")
    return call_model(P.REFINER_SYSTEM, prompt).strip(), prompt


def save(d, name, text):
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, name), "w", encoding="utf-8") as f:
        f.write(text if isinstance(text, str) else json.dumps(text, indent=2, ensure_ascii=False))


def run_task(name, out, threshold, max_rounds):
    task = P.TASKS[name]
    rounds, draft, stop = [], None, None
    for n in range(1, max_rounds + 1):
        d = os.path.join(out, name, f"round_{n}")
        if n == 1:
            draft = generate(task)
        else:
            draft, rin = refine(task, draft, rounds[-1]["scores"])
            save(d, "refiner_input.md", rin)
        scores = evaluate(task, draft)
        save(d, "draft.md", draft + "\n")
        save(d, "scores.json", scores)
        rounds.append({"round": n, "overall": scores["overall"], "scores": scores})
        print(f"{name} round {n}: overall {scores['overall']}", flush=True)
        if scores["overall"] >= threshold:
            stop = f"overall >= {threshold}"; break
    stop = stop or f"reached {max_rounds} rounds"
    return {"task": name, "scores_by_round": [r["overall"] for r in rounds], "final_round": rounds[-1]["round"],
            "final_overall": rounds[-1]["overall"], "stop_reason": stop}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task", choices=list(P.TASKS))
    ap.add_argument("--threshold", type=float, default=8.5)
    ap.add_argument("--max-rounds", type=int, default=4)
    ap.add_argument("--out", default="runs")
    ap.add_argument("--summary-only", action="store_true", help="re-render summary.md from summary.json")
    a = ap.parse_args()
    names = [a.task] if a.task else list(P.TASKS)
    summ = json.load(open(os.path.join(a.out, 'summary.json'))) if a.summary_only else [run_task(n, a.out, a.threshold, a.max_rounds) for n in names]
    sj = os.path.join(a.out, "summary.json")
    if a.task and not a.summary_only and os.path.exists(sj):  # merge a single-task rerun into the existing summary
        old = {s["task"]: s for s in json.load(open(sj))}
        old.update({s["task"]: s for s in summ}); summ = [old[k] for k in P.TASKS if k in old]
    save(a.out, "summary.json", summ)
    rows = ["| Task | Round 1 | Round 2 | Round 3 | Round 4 | Final round | Final overall | Stop reason |", "|---|---|---|---|---|---|---|---|"]
    for s in summ:
        c = [str(x) for x in s["scores_by_round"]] + ["-"] * (4 - len(s["scores_by_round"]))
        rows.append(f"| {s['task']} | " + " | ".join(c) + f" | {s['final_round']} | {s['final_overall']} | {s['stop_reason']} |")
    save(a.out, "summary.md", "# Overall score per round\n\n" + "\n".join(rows) + "\n")
    print("\n".join(rows))


if __name__ == "__main__":
    main()
