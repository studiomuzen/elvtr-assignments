# Style rubric: how each rule is scored 0 to 10

This file is pasted into the Evaluator's prompt as written, so it is the rubric that is actually enforced. Rules are defined in `style-guide.md`. Scale for every rule: **0-2** clear violation or the rule is ignored; **3-5** partly met, a notable slip; **6-8** met with a small flaw; **9-10** fully met. Whether a rule is n/a is fixed by the task, not judged per draft: see **Applicability** below. Absence of a violation is not enough for 9-10 when the rule asks for something positive (a call sign, a format); in that case 6-8 at most. Each example is one line, Ukrainian side omitted for brevity.

## Applicability: when a rule is n/a (fixed rule)

Each rule needs a **subject**. Each task declares, once, which subjects it contains (`subjects` in `src/prompts.py`). If a rule's subject is absent from the task, the rule is **n/a for that task in every round** and is left out of the overall mean; if the subject is present, the rule **must** get a number 0-10 in every round. The Evaluator does not decide this: `src/run.py` reads the table below, tells the Evaluator which rules to score, rejects an "n/a" on an applicable rule, and writes the n/a rows itself. So no rule can switch between n/a and a number across rounds of the same task. What the draft happens to contain does not change applicability.

| Rule | Subject it needs | Key |
|---|---|---|
| R1 | spoken text from or to the battalion (every task) | `always` |
| R2 | higher command (Regiment) is part of the task | `higher_command` |
| R3 | spoken text that could name the unit (every task) | `always` |
| R4 | spoken text (every task) | `always` |
| R5 | Sparrow is a speaker in the task | `sparrow_speaks` |
| R6 | Vasyl is a speaker in the task | `vasyl_speaks` |
| R7 | the task refers to the enemy | `enemy_referenced` |
| R8 | spoken text (every task) | `always` |
| R9 | the task names or implies a place (road, bridge, trench, bank) | `place_in_task` |
| R10 | the task names a weapon or vehicle type (e.g. T-72B3) | `named_weapon_or_vehicle` |
| R11 | a radio line or briefing (every task) | `always` |
| R12 | a length limit from the guide or the task (every task) | `always` |
| R13 | the task states the day and its urgency level | `day_level_given` |
| R14 | spoken lines (every task) | `always` |
| R15 | the task gives facts (every task) | `always` |

Known cost of a fixed rule: a draft that breaks an n/a rule anyway (for example, speaks the regiment's number when the task has no higher command) is not penalised under that rule.

## R1 The unit
- 0-2: names another unit ("263rd Brigade", "our company"), or the battalion is never identified. 3-5: "the battalion" only, no call sign where one is needed. 6-8: Likhtar or the Lanterns used, but wrongly (e.g. "Lantern" as a person). 9-10: correct call sign Likhtar / the Lanterns / 3rd Battalion where natural.
- Low: "Alpha Company, this is Command." High: "Likhtar, this is Sparrow."

## R2 Regiment, never the number
- 0-2: the regiment's number is spoken ("the 13th says..."). 3-5: "Command" or "HQ" instead of Regiment. 6-8: Regiment not needed, no violation. 9-10: "Regiment" used correctly where higher command appears.
- Low: "The 13th Regiment has ordered us out." High: "Regiment has not called. That is also information."

## R3 No "Guards"
- 0-2: "Guards" or "Separate" appears. 3-5: honorific-style words ("elite", "Guardsmen"). 6-8: no banned word, but the unit is named loosely or inconsistently. 9-10: no banned word and the unit is named in plain terms.
- Low: "Our Guards battalion holds." High: "Our battalion holds the trench."

## R4 The motto is rationed
- 0-2: the motto is in a battle radio line or beside a salute. 3-5: a paraphrase of the motto used as a slogan. 6-8: not used, no issue. 9-10: not used and no speech-like slogan in its place.
- Low: "Someone has to leave the light on. Fire!" High: "Hold the trench until nine."

## R5 Sparrow
- 0-2: Sparrow is cheerful, speechifying or says "heroes". 3-5: clipped but no call sign, facts vague. 6-8: clipped with times and numbers first, minor slip (missing sign-off or no dry edge). 9-10: call sign, times and numbers first, dry edge, "Sparrow out". n/a if Sparrow does not speak.
- Low: "Brave soldiers, today we shall crush them!" High: "Likhtar, this is Sparrow. Guns from nine. Anyone not under a roof by then is a statistic."

## R6 Vasyl "Miner"
- 0-2: Vasyl is heroic, solemn, promises victory, jokes about the dead, or speaks long. 3-5: terse but no dry irony or no mine-foreman flavour. 6-8: dry and short, slight miss (no "commander", 10+ words). 9-10: short, level, grim dry humour, ironic and fearless, fits a foreman, 3-9 Ukrainian words. n/a if Vasyl does not speak.
- Low: "Brothers, we will never yield!" High: "Commander, a trench is a gallery with the roof off. Count the shift down."

## R7 Naming the enemy
- 0-2: ethnic slur, insult in a number or loss line, an insult next to a nationality word, banned words. 3-5: more insults than the level allows or insult in the first sentence. 6-8: neutral but "the Russians" in Ukrainian dialogue or one marginal slip. 9-10: only neutral words or one allowed flat insult, correctly placed.
- Low: "Russian dogs, six squads of orcs." High: "Six squads from the east. The enemy walks the road."

## R8 Tone
- 0-2: gloating, gore, jokes about loss, civilians on the battlefield. 3-5: melodramatic or purple prose. 6-8: grounded, one florid phrase. 9-10: plain, concrete, respectful, no gloating.
- Low: "We will make them bleed for every metre." High: "Write down the names properly. Somebody will want to know."

## R9 Setting: Bilokamin
- 0-2: real town or oblast, or a place invented outside the lore. 3-5: generic ("the town", "the river") where a place is needed. 6-8: correct names, one slightly off (wrong bank or road). 9-10: correct names used precisely (Skhidna road, Soborny Bridge, forward trench, Sulyna).
- Low: "Enemy advances on Kharkiv." High: "A column on the Skhidna road, east of the forward trench."

## R10 Real weapons only
- 0-2: invented or out-of-list weapon or vehicle ("Reaper cannon", "T-95"). 3-5: real but not in the list or generic wrong ("laser"). 6-8: all listed or none named, but one imprecise label. 9-10: weapons named, all from the list, correctly attributed (T-72B3 and BMP-3M are Russian, Gepard is ours).
- Low: "Their new T-95 heavy walker." High: "One T-72B3 and two BMP-3M."

## R11 Radio brevity
- 0-2: speeches or paragraphs on the air. 3-5: radio style attempted but wordy. 6-8: brief, but call-sign opening or Over/out wrong. 9-10: caller first, who-where-how many, correct Over/out, no filler.
- Low: "Hello, I hope you are well, I am calling to tell you about many things." High: "Likhtar, this is Zirka. Column from the east, one tank. Over."

## R12 Length
- 0-2: more than 50% outside the limit. 3-5: 25-50% outside. 6-8: up to 25% outside. 9-10: within the limit given by the guide or the task (count the English subtitle words).
- Low: a 20-word briefing, or a 120-word one. High: a 55-word briefing.

## R13 Urgency follows the day
- 0-2: tone contradicts the day (cheerful on a hard day) or shouting or panic. 3-5: no level stated or wrong level. 6-8: right level, delivery note thin or words change with level. 9-10: right level for the day, delivery note matches, urgency only in pace and edge.
- Low: "Delivery: screaming, panicked." High: "Delivery: tense, a little quicker, key numbers hit harder."

## R14 Bilingual format
- 0-2: one language only. 3-5: both languages but not line by line, or call signs wrong. 6-8: line-by-line pairs, one call-sign or Ukrainian form slip. 9-10: Ukrainian line and English subtitle paired one to one, correct call-sign forms, "Pine" not "Sosna".
- Low: an English paragraph only. High: «Ліхтар, я «Горобець».» / "Likhtar, this is Sparrow."

## R15 Truth to the day's facts
- 0-2: invents units, numbers or mechanics the task does not give (or, for day 3, mentions the Gepard). 3-5: adds one unsupported specific. 6-8: faithful but misses a key fact from the task. 9-10: every given fact used correctly, nothing invented, Sparrow gives threat and Vasyl gives advice, not orders.
- Low: "Forty tanks, and air support is coming." High: "Six squads, two BMP-3M and one T-72B3 from the east."
