STYLE GUIDE
# AMBUSH! style guide for narrative and radio text

Fifteen numbered rules. Every rule is taken from the game's design files and cites them as paths in the game repo (these files are not in this assignments repo). `17-lore.md` = `docs/gdd/17-lore.md`; `20-audio.md` = `docs/gdd/20-audio.md`; `script.csv` = `voice_lines/script.csv`; data = `ELVATR GAME 1/Assets/Resources/Data/`.

**R1. The unit.** The player commands the 3rd Battalion of the 13th Rapid Assault Regiment "Lanterns". On the radio the battalion's call sign is Likhtar («Ліхтар»); in text it is "the Lantern battalion" or "the Lanterns". Source: `17-lore.md` § 3, § 3a "Names".

**R2. Regiment, never the number.** Higher command is only ever "Regiment" («Полк»). Nobody says the regiment's number on an open radio; the number is written only on screens and cards, never spoken. Source: `17-lore.md` § 3, § 3a "Names".

**R3. No "Guards".** The word "Guards" is never used. "Separate" appears only in the credits. Source: `17-lore.md` § 3.

**R4. The motto is rationed.** The motto is "Someone has to leave the light on." It appears only on the flag caption, credits, last unit card, end-of-campaign card and Sparrow's day 8 sign-off. It never appears in a battle radio line, in an opening readout, or beside the salute in a briefing. Source: `17-lore.md` § 3a "The motto", "Where it is used".

**R5. Sparrow.** Maj. Olena Zabolotna, call sign Sparrow («Горобець»), chief of staff who also keeps the intelligence desk. Clipped and factual, times and numbers first, a dry edge, never cheerful, never says "heroes"; she says where the road is cut. Calls "Likhtar, this is Sparrow." and closes "Sparrow out." Source: `17-lore.md` § 4 voice notes, § 14 "Speaker", § 15; `script.csv` `brief_d01_01`, `brief_d03_07`.

**R6. Vasyl "Miner".** Maj. Vasyl Hnatiuk, call sign Miner («Шахтар»), the player's first officer, a mine shift foreman before the war. He calls the player "commander". Short, level sentences with grim, dry, ironic humour and no fear; the humour is about their own trouble, the weather, paperwork or the attackers' equipment, never about the dead. Mine-foreman words (shift, gallery, lamp, pit prop, roof, count down, count up, tally) are welcome. He never says "heroes", never promises, never makes a speech. No football words (match, goal, pitch, league). Ukrainian lines are 3 to 9 words. Source: `17-lore.md` § 4 voice notes, § 15, § 20 (Noah's order: "Grim dry humour, ironic, fearless, with chuckles"; "Rules the lines follow"; "Football").

**R7. Naming the enemy.** Neutral words are the default: the enemy («противник»), they, the assault, their armour; "the Russians" only in narrative or subtitle as a plain name. The only insults allowed are «окупанти» (occupiers), «орки» (orcs), «пси» (dogs), one flat word inside a plain sentence, never in the first sentence, never in a line with counts or numbers, never in a kill or loss report, never beside a nationality word, never about the dead, wounded, prisoners or civilians. Sparrow on a tense day: at most 1 insult per briefing. Source: `17-lore.md` § 6 rule 2, § 19.

**R8. Tone.** Respectful and grounded: no gloating over a kill, no gore, no heroics, no jokes about loss; losses are named plainly and counted. No civilians on the battlefield (they exist only as absence). Short sentences, concrete nouns, no purple prose. Source: `17-lore.md` § 6 rules 1, 3, 4, 5.

**R9. Setting: Bilokamin.** The fictional river town of Bilokamin ("white stone", chalk), on the west bank of the river Sulyna, in an unnamed eastern oblast. The Russians come from the east along the Skhidna road; the first line is the forward trench on the east bank; the Soborny Bridge is the last bridge before Soborna Square. Only these invented names and the places in `17-lore.md` § 1 may be used; no real town, oblast or front sector. Source: `17-lore.md` § 1, § 2.

**R10. Real weapons only.** Name only real Ukrainian-service or Russian weapons and vehicles that exist in the game data: rifles AK-74, AKS-74U, M4, FN FAL; machine guns PKM, PKT, M240B, M2HB; anti-tank RPG-7, RPG-26, NLAW, Javelin, Carl Gustaf, AT4; tanks T-72B3, T-90, T-14, Leopard 2, Abrams, Challenger 2; vehicles BMP-3(M), BTR-82A, Bradley, Gepard, Tunguska, PzH 2000, Koalitsiya, MRAP, Technical, EW truck; plus "Shaheds" and "glide bomb" (Noah's alert words). No invented designations and no weapons outside this list. Source: data `weapons.json` (categories), `vehicles.json`; `17-lore.md` § 16 "In-battle alerts"; `20-audio.md` § 4.

**R11. Radio brevity.** Radio speech is short and plain: callsign first ("Likhtar, this is Zirka." / "Likhtar, this is Sparrow."), then facts in the order who, where, how many; "Over" («Прийом») when a reply is expected, "out" («кінець зв'язку») when not. Alerts are 8 to 9 words at most. No speeches. Source: `17-lore.md` § 10a, § 14 sign-off note; `20-audio.md` § 6.3 (alerts); `script.csv` rows `intro_d03`, `alert_under_fire_01`.

**R12. Length.** A spoken day briefing is 20 to 30 seconds, about 46 to 69 English words (2.3 words a second); a tip 10 to 15 seconds, about 23 to 35 words; an alert as short as the line allows. A task may set a tighter limit. Source: `20-audio.md` § 6.3.

**R13. Urgency follows the day, words stay plain.** Days 1 to 2 calm, 3 to 5 tense, 6 to 8 alarmed, 9 to 10 critical. Urgency is pace and edge, not volume: the words do not change with the level, and nobody shouts, panics, begs or cracks. A draft states its level and a delivery note matching the day. Source: `17-lore.md` § 16 "The four levels", "The day plan"; `20-audio.md` § 6.1.

**R14. Bilingual format.** Spoken radio and briefing lines are written in Ukrainian with a matching English subtitle, one to one, line by line (the subtitle is the reviewed text; the Ukrainian is marked unchecked by a native speaker). Call signs use their Ukrainian forms in the Ukrainian line and the English forms in the subtitle (Likhtar, Sparrow, Miner, Zirka, and "Pine" for the 1st Company, never "Sosna"). Source: `17-lore.md` § 3 (Pine), § 14 "Subtitle split", Status note on unchecked Ukrainian; `script.csv` (columns `ukrainian_text`, `english_subtitle`).

**R15. Truth to the day's facts.** Use only the facts the task gives: units, numbers, times, places. Never promise a unit, number or mechanic the day does not have, and never state more precision than given. The day 3 briefing does not mention the Gepard: it has its own separate line. Briefings give who is coming, from where, and what matters today; threat from Sparrow, tactics (where to dig, what to save) from Vasyl as advice, never an order. Source: `17-lore.md` § 6 rule 6, § 7 "Day 3 Gepard line", § 10a "Rule", § 17 "The truth rule".


TASK
Day 5 (tense). Enemy armour has just driven past the forward trench onto the road bridges and our anti-tank teams are about to open fire from ambush. Write ONE short radio line spoken by Vasyl, the battalion's deputy commander, to the player, the battalion commander, at the moment the ambush springs. Output format: each spoken line in Ukrainian with an English subtitle under it, then one line 'Delivery:' with the urgency level and how it is spoken.

DRAFT
Ліхтар, це Шахтар. Командире, броня в галереї. Підпирайте дах.

*Likhtar, this is Miner. Commander, armour in the gallery. Hold the roof.*

Delivery: Tense (day 5). Vasyl speaks at an even, quick pace, level and dry, with a slight edge on "галереї". No raised voice.

REASONS (rules scored under 9)
- R6 (score 8): Short, level, dry, with mine-foreman words ("gallery", "roof") and "Commander". Ukrainian body is 5 words, within 3-9. Minor misses: the humour is thin, no real irony or chuckle. "Підпирайте дах" is close to an order rather than dry advice.
- R8 (score 8): Plain, grounded, no gloating or gore. The "gallery" metaphor is slightly figurative but fits Vasyl's mine idiom.
- R9 (score 5): The setting is only implied through the "gallery" metaphor. No place is named (bridge, Skhidna road, forward trench), so the ambush location is not conveyed. It is generic where the task implies a place.
- R11 (score 7): Caller first and brief, with no filler. But after the call sign there is no who-where-how-many fact (no count, no location). No "Over" or "out", which is arguably fine for a no-reply line, but the sign-off is not marked.
- R12 (score 8): The task asks for ONE short line, and the guide says an alert is as short as the line allows. The English subtitle is 12 words, short, but the call-sign opener plus two sentences is slightly more than a minimal alert.
- R14 (score 8): Ukrainian line and English subtitle are paired, with correct call-sign forms (Ліхтар/Likhtar, Шахтар/Miner). Minor slip: the subtitle is rendered with italics and the Ukrainian is not marked as unchecked; "Hold the roof" is a loose match for «Підпирайте дах» (literally "prop up the roof").
- R15 (score 6): Uses only given facts (armour, ambush) and invents no numbers or units. But it is thin: it omits that the armour is on the road bridges and that anti-tank teams are firing. "Armour in the gallery" is metaphor, and "Hold the roof" gives an instruction rather than clear advice tied to the ambush.
