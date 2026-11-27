#!/usr/bin/env python3
"""Generator -> Evaluator -> Refiner loop. Run from the folder root: python3 src/run.py [--task NAME] [--threshold 8.5] [--max-rounds 4] [--out runs]"""
import argparse, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from llm import call_model
import prompts as P

RULE_IDS = [f"R{i}" for i in range(1, 16)]


def rule_subjects():
    """Rule -> subject key, read from the Applicability table in style-rubric.md (the published rubric is the source)."""
    found = dict(re.findall(r"^\| (R\d+) \|[^|]*\| `([a-z_]+)` \|$", P.read("style-rubric.md"), re.M))
    assert sorted(found, key=lambda r: int(r[1:])) == RULE_IDS, "Applicability table must list R1..R15"
    return found


def applicability(task):
    """Fixed per task: a rule applies if its subject is 'always' or is declared in the task's subjects.
    Returns {rule: None if it applies, else the n/a reason}. The draft and the model have no say."""
    subj = set(task["subjects"])
    return {r: None if k == "always" or k in subj else
            f"n/a by fixed rule: subject '{k}' is absent from the task (style-rubric.md, Applicability)"
            for r, k in rule_subjects().items()}


def generate(task):
    return call_model(P.GENERATOR_SYSTEM, P.SETTING + "\n\nTASK: " + task["text"]).strip()


def evaluate(task, draft):
    """Evaluator sees the guide, rubric, task and draft only. Which rules are n/a and the overall are decided here, not by the model."""
    na = applicability(task)
    todo = [r for r in RULE_IDS if na[r] is None]
    prompt = (f"STYLE GUIDE\n{P.read('style-guide.md')}\n\nRUBRIC\n{P.read('style-rubric.md')}\n\n"
              f"TASK\n{task['text']}\n\nRULES TO SCORE (fixed for this task; an integer for each, never n/a)\n{', '.join(todo)}\n\n"
              f"DRAFT\n{draft}\n")
    err = None
    for _ in range(3):
        raw = call_model(P.EVALUATOR_SYSTEM, prompt)
        try:
            m = re.search(r"\{.*\}", raw, re.S)
            by = {r["rule"]: r for r in json.loads(m.group(0))["rules"]}
            assert all(i in by for i in todo), "missing rules"
            out = []
            for i in RULE_IDS:
                if na[i] is not None:  # whatever the model said about this rule is ignored
                    out.append({"rule": i, "score": "n/a", "reason": na[i]})
                    continue
                s = int(by[i]["score"])  # "n/a" on an applicable rule raises here and the call is repeated
                assert 0 <= s <= 10
                out.append({"rule": i, "score": s, "reason": str(by[i].get("reason", ""))})
            nums = [r["score"] for r in out if r["score"] != "n/a"]
            return {"rules": out, "overall": round(sum(nums) / len(nums), 2), "rules_counted": len(nums),
                    "rules_na": [i for i in RULE_IDS if na[i] is not None],
                    "overall_method": "mean of numeric rule scores; n/a rules fixed by the task's subjects and excluded; computed in Python"}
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


def choose(overalls):
    """Best round wins: highest overall; a tie goes to the earlier round. Returns (round number, reason)."""
    best = max(overalls)
    tied = [i + 1 for i, o in enumerate(overalls) if o == best]
    n = tied[0]
    if len(tied) > 1:
        why = f"rounds {', '.join(map(str, tied))} tie at {best}; the earlier round wins"
    elif n == len(overalls):
        why = f"highest overall ({best}); it is also the last round"
    else:
        why = f"highest overall ({best}); the last round, {len(overalls)}, scored lower ({overalls[-1]})"
    return n, why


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
        rounds.append({"round": n, "overall": scores["overall"], "scores": scores, "draft": draft})
        print(f"{name} round {n}: overall {scores['overall']}", flush=True)
        if scores["overall"] >= threshold:
            stop = f"overall >= {threshold}"; break
    stop = stop or f"reached {max_rounds} rounds"
    overalls = [r["overall"] for r in rounds]
    pick, why = choose(overalls)
    res = {"task": name, "scores_by_round": overalls, "rounds_run": len(rounds), "stop_reason": stop,
           "chosen_round": pick, "chosen_overall": overalls[pick - 1], "chosen_why": why,
           "rules_na_every_round": rounds[0]["scores"]["rules_na"], "rules_counted": rounds[0]["scores"]["rules_counted"]}
    save(os.path.join(out, name), "chosen.json", res)
    save(os.path.join(out, name), "final.md", rounds[pick - 1]["draft"] + "\n")
    print(f"{name}: returned round {pick} ({why})", flush=True)
    return res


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
    rows = ["| Task | Round 1 | Round 2 | Round 3 | Round 4 | Stop reason | Returned round | Returned overall | Why this round | n/a every round |",
            "|---|---|---|---|---|---|---|---|---|---|"]
    for s in summ:
        c = [str(x) for x in s["scores_by_round"]] + ["-"] * (4 - len(s["scores_by_round"]))
        rows.append(f"| {s['task']} | " + " | ".join(c) + f" | {s['stop_reason']} | {s['chosen_round']} | {s['chosen_overall']} | "
                    f"{s['chosen_why']} | {', '.join(s['rules_na_every_round'])} |")
    save(a.out, "summary.md", "# Overall score per round\n\n" + "\n".join(rows) + "\n")
    print("\n".join(rows))


if __name__ == "__main__":
    main()
