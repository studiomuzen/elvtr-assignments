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

Model calls go through the Claude Code CLI in headless mode (`claude -p ... --model sonnet --output-format json`, no tools, run from an empty temporary directory so no project context leaks in). Set `A6_BACKEND=api` and `ANTHROPIC_API_KEY` to use the Messages API instead (model `claude-sonnet-5-5`, plain `urllib`); **this backend is implemented but was not exercised**, because no API key was available. Single entry point for the model: `call_model()` in `src/llm.py`, with a timeout and one retry.

## Architecture in brief

Three separate calls with three separate system prompts (`src/prompts.py`): the **Generator** (round 1) sees only the task and a one-line setting note, **not** the style guide, on purpose, so the Evaluator and Refiner have real work and the score curve measures the loop; the **Evaluator** sees the guide, the rubric, the task and the draft, and returns strict JSON with a score 0-10 (or n/a with a reason) and a reason for each of the 15 rules, no pass/fail; the **Refiner** gets the guide, the draft and the reasons for every rule scored under 9. **Overall = the mean of the numeric rule scores, computed in Python** (n/a rules excluded). Stop at overall >= 8.5 or after 4 rounds; no human input. Details and diagram: [style-loop.md](style-loop.md).

Lines are Ukrainian with a one-to-one English subtitle, because the lore and audio files require spoken lines in Ukrainian with English subtitles (rule R14); the Ukrainian is unchecked by a native speaker.

## Results

Overall score per round (from [runs/summary.md](runs/summary.md); each round's `draft.md`, `scores.json` and, from round 2, `refiner_input.md` are under `runs/<task>/round_<n>/`):

| Task | Round 1 | Round 2 | Round 3 | Round 4 | Final round | Final overall | Stop reason |
|---|---|---|---|---|---|---|---|
| vasyl_ambush_line | 6.0 | 7.92 | 7.71 | 8.0 | 4 | 8.0 | reached 4 rounds |
| sparrow_intel_report | 6.92 | 8.0 | 8.5 | - | 3 | 8.5 | overall >= 8.5 |
| day3_briefing | 6.21 | 8.36 | 8.0 | 8.71 | 4 | 8.71 | overall >= 8.5 |

Before and after (full drafts in `runs/`):

- **vasyl_ambush_line.** Round 1: «Командире, вони на мосту! Усі групи — вогонь!» with "peak urgency ... rising to a shout". Evaluator: R13 2 (shout on a tense day), R6 3 (no dry humour or mine flavour), R15 5 (an order, not advice), R9 5 (no place named). Round 4: «Командире, броня на мостах. Протитанкові почали зміну.» / "The anti-tank teams have started their shift." with a level, tense delivery.
- **sparrow_intel_report.** Round 1 had no call sign opening and no sign-off (R5 4, R11 4). Round 3 opens "Likhtar, this is Sparrow. 07:30." and closes "Sparrow out."
- **day3_briefing.** Round 1 never named the battalion ("Attention, everyone"), said "High urgency" on a tense day, and spoke seven lines (R1 3, R5 4, R11 4, R13 4). Round 4: "Likhtar, this is Sparrow. The barrage starts at nine.", the Skhidna road, the forward trench, "Tense (day 3)", "Sparrow out".

What the Evaluator caught most: missing call signs and sign-offs, the wrong urgency level, shouting, generic places instead of the lore's names, orders where Vasyl should advise, and a missing dry edge.

## Limitations

- The loop is not monotonic: Refiner rounds sometimes lost points on one rule while fixing another (vasyl round 3 and day3 round 3 dropped). Final drafts are not always the best round; the loop stops on the latest round, not the best.
- vasyl_ambush_line did not reach 8.5 in four rounds (8.0). Remaining weak spots: no named place, no call-sign opening, little humour.
- A model scores its own family's output with a single pass per round; scores move by a point or two between identical-looking drafts. The Evaluator marks rules like R2 (Regiment) as n/a in some rounds and as 7 in others, so the overall mean is partly affected by that choice.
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
