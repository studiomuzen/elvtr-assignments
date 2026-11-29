# Snapshot of the first cost run (29 Nov 2026, 11:55), before the October logs were deleted

`src/cost_report.py` was first run at 11:55 on 29 Nov over 116 main-session transcripts (8 Oct to 29 Nov). Minutes later Claude Code's own 30-day log cleanup removed every transcript older than 30 October (116 files became 16), so that run cannot be repeated. The numbers below are copied from that run's printed output. `cost-report.md` beside this file is the repeatable report and covers 30 Oct to 29 Nov only.

Whole project, 8 Oct to 29 Nov: 64,016 calls; 10,921,430,587 tokens; 58.6 million output tokens; $2,922.38 for the priced calls; 20,806 unpriced calls holding 3,510,648,991 tokens.

| Model | Calls | Tokens | Cost, priced calls (USD) | Unpriced calls |
|---|---:|---:|---:|---:|
| claude-sonnet-5-5 | 22,699 | 2,675,282,737 | $788.39 | 0 |
| claude-opus-5-5 | 14,723 | 2,523,234,743 | $1,135.81 | 0 |
| claude-opus-4-7 | 12,696 | 2,256,376,276 | not priced (not in the price source) | 12,696 |
| claude-fable-5-2 | 5,749 | 2,211,357,511 | $998.06 | 0 |
| claude-fable-5-1 | 2,209 | 1,011,446,380 | not priced | 2,209 |
| claude-haiku-4-5 | 4,622 | 150,870,661 | not priced | 4,622 |
| claude-haiku-5-5 | 688 | 49,156,766 | $0.12 | 649 |
| claude-sonnet-4-6 | 630 | 43,705,513 | not priced | 630 |

Days that are no longer in the logs (all on models without a sourced price, so $0 priced):

| Day | Calls | Tokens |
|---|---:|---:|
| 2026-10-08 | 88 | 7,303,918 |
| 2026-10-09 | 4 | 603,764 |
| 2026-10-10 | 12 | 2,214,716 |
| 2026-10-17 | 2 | 421,232 |
| 2026-10-18 | 24 | 4,481,182 |
| 2026-10-19 | 862 | 62,447,463 |
| 2026-10-20 | 3,890 | 392,403,471 |
| 2026-10-21 | 89 | 28,272,078 |
| 2026-10-22 | 508 | 145,202,785 |
| 2026-10-23 | 1,798 | 526,641,640 |
| 2026-10-24 | 592 | 94,570,859 |
| 2026-10-27 | 417 | 111,500,025 |
| 2026-10-28 | 4,069 | 539,705,954 |
| 2026-10-29 | 5,482 | 521,571,601 |

Agent rows from that run that differ from the repeatable report (whole project): forge 500 runs, 1,472,614,992 tokens; painter 88 runs, 489,303,193; cartographer 74 runs, 118,394,535; sentry 153 runs, 101,310,752; lore 23 runs, 39,402,898 tokens, $26.90; writer 14 runs, 7,692,097 tokens, $5.41; sonic-2 6 runs, 142,527,784 tokens, $25.07; voice 1 run, 216,109 tokens, $0.14.
