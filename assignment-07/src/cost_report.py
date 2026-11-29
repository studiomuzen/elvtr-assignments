#!/usr/bin/env python3
"""Assignment 7 cost report: reads the Claude Code transcripts of the AMBUSH! project and writes
cost/cost-report.md and cost/cost-report.json. Python 3, standard library only.

Same counting and the same price table as the game repo's scripts/token_audit.py
(docs/course/token-audit.md): one API call = one assistant message id; "<synthetic>" ignored;
API-equivalent prices from the claude-api skill's table cached 2026-11-03. The difference: this
script uses each message's own timestamp (local clock), so it can cover the whole project and
split it by day; token_audit.py selects files by modification time from 16 Nov.

Usage: python3 src/cost_report.py [--logs DIR] [--out cost]
"""
import argparse, glob, json, os
from collections import defaultdict
from datetime import datetime, timezone

PRICES = {  # USD per million tokens; see token-audit.md "Method and limits"
    "claude-sonnet-5-5": {"input": 2.00, "output": 10.00, "cache_read": 0.10},
    "claude-opus-5-5": {"input": 4.00, "output": 20.00, "cache_read": 0.20},
    "claude-fable-5-2": {"input": 8.00, "output": 40.00, "cache_read": 0.20},
    "claude-haiku-5-5": {"input": 0.10, "output": 0.50, "cache_read": None},  # cache-read rate not sourced
}
PIPELINE_AGENTS = ["lore", "writer", "sonic-2", "voice"]  # the briefing pipeline's own agents
RULE_DAY = "2026-11-17"  # the token-burn rules were given on the evening of 17 Nov
BEFORE = ("2026-11-11", "2026-11-17")  # seven days up to and including the rule day
AFTER = ("2026-11-18", "2026-11-24")   # the seven days after


def tier(model):
    for t in ("fable", "opus", "sonnet", "haiku"):
        if t in model:
            return t
    return "other"


def new():
    return {"calls": 0, "tokens": 0, "out": 0, "cost": 0.0, "unpriced_calls": 0, "unpriced_tokens": 0}


def add(s, tokens, out, cost):
    s["calls"] += 1
    s["tokens"] += tokens
    s["out"] += out
    if cost is None:
        s["unpriced_calls"] += 1
        s["unpriced_tokens"] += tokens
    else:
        s["cost"] += cost


def scan(logs):
    seen = set()
    by_agent, by_day, by_day_sub_tier = defaultdict(new), defaultdict(new), defaultdict(new)
    by_model = defaultdict(new)
    runs = defaultdict(lambda: {"agent": None, "day": None, "tokens": 0, "cost": 0.0, "tiers": set()})
    first = last = None
    for path in sorted(glob.glob(os.path.join(logs, "**", "*.jsonl"), recursive=True)):
        sub = "/subagents/" in path
        agent = "hq (main session)"
        if sub:
            try:
                agent = json.load(open(path[:-6] + ".meta.json", encoding="utf-8")).get("agentType") or agent
            except (OSError, ValueError):
                agent = "unknown subagent"
        with open(path, encoding="utf-8", errors="replace") as fh:
            for line in fh:
                if '"usage"' not in line:
                    continue
                try:
                    d = json.loads(line)
                except ValueError:
                    continue
                msg = d.get("message")
                if not isinstance(msg, dict) or msg.get("role") != "assistant":
                    continue
                u, model = msg.get("usage"), msg.get("model") or "unknown"
                if not isinstance(u, dict) or model == "<synthetic>":
                    continue
                mid = msg.get("id") or d.get("requestId")
                if mid is None or mid in seen:
                    continue
                seen.add(mid)
                ts = d.get("timestamp")
                if not ts:
                    continue
                t = datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone()
                day = t.strftime("%Y-%m-%d")
                first = min(first or t, t)
                last = max(last or t, t)
                inp, out = int(u.get("input_tokens") or 0), int(u.get("output_tokens") or 0)
                cr = int(u.get("cache_read_input_tokens") or 0)
                cc = u.get("cache_creation") or {}
                w5, w1 = cc.get("ephemeral_5m_input_tokens"), cc.get("ephemeral_1h_input_tokens")
                if w5 is None and w1 is None:
                    w5, w1 = int(u.get("cache_creation_input_tokens") or 0), 0
                w5, w1 = int(w5 or 0), int(w1 or 0)
                tokens = inp + out + cr + w5 + w1
                p = PRICES.get(model)
                cost = None
                if p and not (cr and p["cache_read"] is None):
                    cost = (inp * p["input"] + cr * (p["cache_read"] or 0) + w5 * p["input"] * 1.25
                            + w1 * p["input"] * 2.0 + out * p["output"]) / 1e6
                add(by_agent[agent], tokens, out, cost)
                add(by_model[model], tokens, out, cost)
                add(by_day[day], tokens, out, cost)
                if sub:
                    add(by_day_sub_tier[(day, tier(model))], tokens, out, cost)
                    r = runs[path]
                    r["agent"], r["day"] = agent, r["day"] or day
                    r["tokens"] += tokens
                    r["cost"] += cost or 0.0
                    r["tiers"].add(tier(model))
    return by_agent, by_day, by_day_sub_tier, runs, first, last, by_model


def window(days, lo, hi):
    return [d for d in days if lo <= d <= hi]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--logs", default=os.path.expanduser("~/.claude/projects/-Users-muzen-Projects-ELVTR"))
    ap.add_argument("--out", default="cost")
    a = ap.parse_args()
    by_agent, by_day, sub_tier, runs, first, last, by_model = scan(a.logs)
    os.makedirs(a.out, exist_ok=True)
    total = new()
    for s in by_agent.values():
        for k in total:
            total[k] += s[k]

    def period(lo, hi):
        rs = [r for r in runs.values() if lo <= r["day"] <= hi]
        calls = {t: sum(sub_tier[(d, t)]["calls"] for d in window(sorted(by_day), lo, hi)) for t in ("fable", "opus", "sonnet", "haiku")}
        n = sum(calls.values()) or 1
        opus_runs = [r for r in rs if "opus" in r["tiers"] or "fable" in r["tiers"]]
        return {
            "days": f"{lo} to {hi}",
            "subagent_runs": len(rs),
            "subagent_runs_using_opus_or_fable": len(opus_runs),
            "share_of_runs_using_opus_or_fable_pct": round(100 * len(opus_runs) / (len(rs) or 1), 1),
            "subagent_calls_by_tier": calls,
            "opus_share_of_subagent_calls_pct": round(100 * (calls["opus"] + calls["fable"]) / n, 1),
            "haiku_share_of_subagent_calls_pct": round(100 * calls["haiku"] / n, 1),
            "tokens_per_subagent_run": round(sum(r["tokens"] for r in rs) / (len(rs) or 1)),
            "priced_cost_per_subagent_run_usd": round(sum(r["cost"] for r in rs) / (len(rs) or 1), 2),
            "subagent_priced_cost_usd": round(sum(r["cost"] for r in rs), 2),
            "all_priced_cost_usd": round(sum(by_day[d]["cost"] for d in window(sorted(by_day), lo, hi)), 2),
            "all_tokens": sum(by_day[d]["tokens"] for d in window(sorted(by_day), lo, hi)),
        }

    before, after = period(*BEFORE), period(*AFTER)
    pipe = {k: by_agent[k] for k in PIPELINE_AGENTS if k in by_agent}
    pipe_runs = {k: sum(1 for r in runs.values() if r["agent"] == k) for k in pipe}
    result = {
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "first_message": first.strftime("%Y-%m-%d"), "last_message": last.strftime("%Y-%m-%d"),
        "total": total, "by_model": dict(by_model), "by_agent": dict(by_agent), "by_day": dict(sorted(by_day.items())),
        "pipeline_agents": pipe, "pipeline_runs": pipe_runs, "before": before, "after": after,
    }
    json.dump(result, open(os.path.join(a.out, "cost-report.json"), "w"), indent=1, default=list)

    L = []
    w = L.append
    w("# Cost report (generated by `src/cost_report.py`; do not hand-edit)\n")
    w(f"Generated {result['generated']}. Transcript messages from {result['first_message']} to {result['last_message']}. "
      "Costs are API-equivalent (token counts times list prices), not a bill: the work ran on a flat subscription.\n")
    w("## Whole project\n")
    w("| Calls | Tokens (input incl. cache + output) | Output tokens | Cost, priced calls (USD) | Unpriced calls | Tokens in unpriced calls |")
    w("|---:|---:|---:|---:|---:|---:|")
    w(f"| {total['calls']:,} | {total['tokens']:,} | {total['out']:,} | ${total['cost']:,.2f} | {total['unpriced_calls']:,} | {total['unpriced_tokens']:,} |\n")
    w("Unpriced calls are counted in tokens and left out of dollars. Two kinds: models that are not in the price source (the older models used in October) and Haiku 5.5 calls with cache reads (its cache-read rate is not in the price source).\n")
    w("## By model, whole project\n")
    w("| Model | Calls | Tokens | Cost, priced calls (USD) | Unpriced calls | Tokens in unpriced calls |")
    w("|---|---:|---:|---:|---:|---:|")
    for k, s in sorted(by_model.items(), key=lambda kv: -kv[1]["tokens"]):
        w(f"| {k} | {s['calls']:,} | {s['tokens']:,} | ${s['cost']:,.2f} | {s['unpriced_calls']:,} | {s['unpriced_tokens']:,} |")
    w("")
    w("## By agent, whole project\n")
    w("| Agent | Runs | Calls | Tokens | Cost, priced calls (USD) | Unpriced calls |")
    w("|---|---:|---:|---:|---:|---:|")
    for k, s in sorted(by_agent.items(), key=lambda kv: -kv[1]["tokens"]):
        n = sum(1 for r in runs.values() if r["agent"] == k) if k != "hq (main session)" else "-"
        w(f"| {k} | {n} | {s['calls']:,} | {s['tokens']:,} | ${s['cost']:,.2f} | {s['unpriced_calls']:,} |")
    w("\n## The briefing pipeline's own agents, whole project\n")
    w("| Agent | Runs | Calls | Tokens | Cost, priced calls (USD) | Unpriced calls |")
    w("|---|---:|---:|---:|---:|---:|")
    pt = new()
    for k, s in pipe.items():
        w(f"| {k} | {pipe_runs[k]} | {s['calls']:,} | {s['tokens']:,} | ${s['cost']:,.2f} | {s['unpriced_calls']:,} |")
        for f in pt:
            pt[f] += s[f]
    w(f"| **Sum** | {sum(pipe_runs.values())} | {pt['calls']:,} | {pt['tokens']:,} | ${pt['cost']:,.2f} | {pt['unpriced_calls']:,} |")
    w("\nNot in this sum: the share of hq (the orchestrating session), forge-ui (the briefing screen code), saboteur and integrator that went to briefings; the transcripts do not label work by feature.\n")
    w(f"## Before and after the token-burn rules of the evening of {RULE_DAY}\n")
    w("Subagent runs only (the orchestrating session is listed in the last two rows). A run is one subagent transcript, dated by its first call.\n")
    w("| Measure | Before | After |")
    w("|---|---:|---:|")
    rows = [("Days", "days"), ("Subagent runs", "subagent_runs"),
            ("Runs that used Opus or Fable", "subagent_runs_using_opus_or_fable"),
            ("Share of runs that used Opus or Fable (%)", "share_of_runs_using_opus_or_fable_pct"),
            ("Opus and Fable share of subagent calls (%)", "opus_share_of_subagent_calls_pct"),
            ("Haiku share of subagent calls (%)", "haiku_share_of_subagent_calls_pct"),
            ("Tokens per subagent run", "tokens_per_subagent_run"),
            ("Priced cost per subagent run (USD)", "priced_cost_per_subagent_run_usd"),
            ("Subagent priced cost, whole period (USD)", "subagent_priced_cost_usd"),
            ("All tokens incl. main session", "all_tokens"),
            ("All priced cost incl. main session (USD)", "all_priced_cost_usd")]
    for label, key in rows:
        b, c = before[key], after[key]
        f = (lambda v: f"{v:,}" if isinstance(v, (int, float)) else str(v))
        w(f"| {label} | {f(b)} | {f(c)} |")
    w(f"\nSubagent calls by model tier, before: {before['subagent_calls_by_tier']}; after: {after['subagent_calls_by_tier']}.\n")
    w("## By day\n")
    w("| Day | Calls | Tokens | Cost, priced calls (USD) | Subagent calls: fable / opus / sonnet / haiku |")
    w("|---|---:|---:|---:|---|")
    for d, s in sorted(by_day.items()):
        t = " / ".join(str(sub_tier[(d, x)]["calls"]) for x in ("fable", "opus", "sonnet", "haiku"))
        w(f"| {d} | {s['calls']:,} | {s['tokens']:,} | ${s['cost']:,.2f} | {t} |")
    open(os.path.join(a.out, "cost-report.md"), "w").write("\n".join(L) + "\n")
    print(f"wrote {a.out}/cost-report.md: {total['calls']:,} calls, {total['tokens']:,} tokens, ${total['cost']:,.2f} priced")


if __name__ == "__main__":
    main()
