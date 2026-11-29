# Assignment 6: Style Guide Agent for AMBUSH!

An automated Generator -> Evaluator -> Refiner loop that enforces the narrative and style rules of AMBUSH! (a Ukrainian-defence town-battle game). The rules come only from the game's own design files; no new universe is invented.

Files: [style-guide.md](style-guide.md) (15 numbered rules with sources) · [style-rubric.md](style-rubric.md) (0-10 scale per rule, with a low and a high example; the Evaluator's prompt is built from it) · [style-loop.md](style-loop.md) (roles, overall score, stop rule, diagram) · [src/](src/) (code) · [runs/](runs/) (every round) · [runs/summary.md](runs/summary.md).

Note: the GDD files cited in the guide (`docs/gdd/17-lore.md`, `docs/gdd/20-audio.md`, `voice_lines/script.csv`, the game's `weapons.json` and `vehicles.json`) live in the game repo, not in this assignments repo; they are cited as paths there.

## How to run

Python 3, standard library only. From this folder:

```
python3 src/run.py                       # all three tasks
python3 src/run.py --task day3_briefing  # one task (vasyl_ambush_line | sparrow_intel_report | day3_briefing)
python3 src/run.py --threshold 8.5 --max-rounds 4 --out runs
python3 src/run.py --summary-only        # rebuild runs/summary.md from runs/summary.json
```

Model calls go through the Claude Code CLI in headless mode (`claude -p ... --model sonnet --output-format json`, no tools, run from an empty temporary directory so no project context leaks in). Set `A6_BACKEND=api` and `ANTHROPIC_API_KEY` to use the Messages API instead (model `claude-sonnet-5-5`, plain `urllib`); **this backend is implemented but was not exercised**, because no API key was available. Single entry point for the model: `call_model()` in `src/llm.py`, with a timeout and one retry. Set `A6_USAGE_LOG=<file>` to append each call's tokens, cost and time as one JSON line (added 29 Nov for Assignment 7's cost figures; it changes no behaviour).

## Architecture in brief

Three separate calls with three separate system prompts (`src/prompts.py`): the **Generator** (round 1) sees only the task and a one-line setting note, **not** the style guide, on purpose, so the Evaluator and Refiner have real work and the score curve measures the loop; the **Evaluator** sees the guide, the rubric, the task and the draft, and returns strict JSON with a score 0-10 and a reason for each rule that applies to the task (n/a is fixed per task by `src/run.py` from the rubric's Applicability table), no pass/fail; the **Refiner** gets the guide, the draft and the reasons for every rule scored under 9. **Overall = the mean of the numeric rule scores, computed in Python** (n/a rules excluded). Stop at overall >= 8.5 or after 4 rounds, then return the highest-scoring round (ties: the earlier one); no human input. Details and diagram: [style-loop.md](style-loop.md).

Lines are Ukrainian with a one-to-one English subtitle, because the lore and audio files require spoken lines in Ukrainian with English subtitles (rule R14); the Ukrainian is unchecked by a native speaker.

## Results

Overall score per round, from the re-run after grader feedback (from [runs/summary.md](runs/summary.md); each round's `draft.md`, `scores.json` and, from round 2, `refiner_input.md` are under `runs/<task>/round_<n>/`; the returned round and its reason are in `runs/<task>/chosen.json`, the returned draft in `runs/<task>/final.md`):

| Task | Round 1 | Round 2 | Round 3 | Round 4 | Stop reason | Returned round | Returned overall | Why this round | n/a every round |
|---|---|---|---|---|---|---|---|---|---|
| vasyl_ambush_line | 5.5 | 7.83 | 7.92 | 8.17 | reached 4 rounds | 4 | 8.17 | highest overall (8.17); it is also the last round | R2, R5, R10 |
| sparrow_intel_report | 7.23 | 8.31 | 8.77 | - | overall >= 8.5 | 3 | 8.77 | highest overall (8.77); it is also the last round | R2, R6 |
| day3_briefing | 7.15 | 7.92 | 8.77 | - | overall >= 8.5 | 3 | 8.77 | highest overall (8.77); it is also the last round | R2, R6 |

Before and after (full drafts in `runs/`):

- **vasyl_ambush_line.** Round 1: «Командире, вони на мосту, весь стовп у вогневому мішку! Даю команду: вогонь!» with "High urgency". Evaluator: R6 3 (no dry humour or mine flavour), R13 3 (wrong level for a tense day), R11 4 (no call sign opening), R12 4, R15 4 (an order, not advice). Round 4 (returned): "Likhtar, this is Miner. Commander, armour on the bridges. Anti-tank teams are firing. Watch the roof." with a level, tense delivery. Still weak: R12 5 (longer than one short line), R6 7, R9 7.
- **sparrow_intel_report.** Round 1 opened "Sparrow here", had no time, no sign-off and "High urgency" (R5 5, R11 5, R9 5, R13 6). Round 3 (returned) opens "Likhtar, this is Sparrow. 07:30." and closes "They are always punctual. Sparrow out." R15 fell to 7 for that added remark and "nearly blind".
- **day3_briefing.** Round 1 never named the battalion ("Attention, everyone"), said "High urgency" on a tense day and added "We hold it" and "To your positions" (R5 5, R11 5, R1 6, R13 6). Round 3 (returned): "Likhtar, this is Sparrow. The barrage starts at nine.", the Skhidna road, the forward trench, "Tense (day 3)", "Sparrow out". Round 2 had dropped to 3 on length (R12) before round 3 fixed it.

What the Evaluator caught most: missing call signs and sign-offs, the wrong urgency level, generic places instead of the lore's names, orders where Vasyl should advise, and a missing dry edge.

## Changes after feedback

Two changes, then the same three tasks were run again (27 Nov; the first submission's rounds are in the git history, commit `bb9c94b`).

1. **Deterministic n/a.** `style-rubric.md` now has an Applicability table: each rule lists the subject it needs (Sparrow speaks, Vasyl speaks, higher command in the task, a named weapon or vehicle, and so on). Each task declares its subjects once in `src/prompts.py`. `src/run.py` decides n/a from those two lists: a rule whose subject is absent from the task is n/a in every round and left out of the mean; every other rule must get a number in every round (the Evaluator is told which rules to score, and an "n/a" from it on an applicable rule is rejected). Checked in the new `scores.json` files: the same rules are n/a in every round of a task (vasyl: R2, R5, R10, 12 rules counted; the two Sparrow tasks: R2, R6, 13 counted). Before, R2 was n/a in some rounds and 7 in others.
2. **Best round wins.** The loop returns the highest-scoring round, not the last; a tie goes to the earlier round (`choose()` in `src/run.py`). The choice and reason are logged in `runs/<task>/chosen.json`, on the console and in the results table.

| Task | Before: rounds | Before: returned (last round) | After: rounds | After: returned (best round) |
|---|---|---|---|---|
| vasyl_ambush_line | 6.0, 7.92, 7.71, 8.0 | 8.0 (round 4) | 5.5, 7.83, 7.92, 8.17 | 8.17 (round 4) |
| sparrow_intel_report | 6.92, 8.0, 8.5 | 8.5 (round 3) | 7.23, 8.31, 8.77 | 8.77 (round 3) |
| day3_briefing | 6.21, 8.36, 8.0, 8.71 | 8.71 (round 4) | 7.15, 7.92, 8.77 | 8.77 (round 3) |

Reading this honestly: in the re-run every task's best round was also its last, so the best-round rule did not change any outcome this time; it is covered by the logic and by the reason it logs (in the first submission it would also have returned the last round for all three, since each last round was the highest). The before and after numbers are not directly comparable: the drafts are new, the set of counted rules changed (R2 is now always out; R10 is out for the Vasyl line), and one run per task says little about run-to-run spread.

## Limitations

- The loop is not monotonic: Refiner rounds can lose points on one rule while fixing another (in the first submission vasyl round 3 and day3 round 3 dropped). The loop now returns the best round, but the Refiner still continues from the latest draft, not the best one.
- vasyl_ambush_line did not reach 8.5 in four rounds (8.17). Remaining weak spots: length (the refined line grew to four short sentences), thin humour, place named only as "the bridges".
- A model scores its own family's output with a single pass per round; scores move by a point or two between identical-looking drafts. Which rules are n/a is now fixed per task, but the price is that a draft breaking an n/a rule (for example, speaking the regiment's number) is not penalised under that rule.
- Ukrainian text was not checked by a native speaker; the Evaluator's Ukrainian judgement is the model's.
- The 5-item rules about "no insult" or "no motto" can only be scored for absence on short lines, so they sit at 8 by the rubric.
- Facts in the tasks (unit counts) are the game's proposed placeholder numbers (`17-lore.md` § 13).
- Only the CLI backend was run.

## Differences from the brief

- **Regiment, call sign, motto, "Guards":** they match the files as written: the 13th Rapid Assault Regiment "Lanterns" (`17-lore.md` § 3a, final), the player's 3rd Battalion with call sign Likhtar, the motto "Someone has to leave the light on.", and "Guards" is never used. No difference.
- **Sparrow as "intel officer":** the files make her the chief of staff who also keeps the intelligence desk (`17-lore.md` § 4, § 14). The guide says so.
- **Vasyl:** "voice (grim, dry, ironic, mine-foreman)" is in the files (§ 20 and § 15), but he is the player's first officer (Major), not a commander; he calls the player "commander".
- **Language:** the brief says English unless the lore requires otherwise; the lore requires Ukrainian lines with English subtitles for spoken lines, so every draft has both.
- **"Radio-brevity"** has no single rule text in the files; the guide builds R11 from the radio lines in `17-lore.md` § 10a and § 14 and `script.csv` (call sign first, who-where-how many, "Over"/"out", alerts 8 to 9 words).
- **"Real Ukrainian/Russian weapons only"** is not worded that way in the files; the guide derives the allowed list from the game data (`weapons.json`, `vehicles.json`), which also contains Western weapons used by the Ukrainian side (Leopard 2, Abrams, Javelin and others).
- **Layout:** one folder with the files named by the owner's later brief; the three roles' prompts are in `src/prompts.py`.
