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
Day 3, called 'Guns from nine' (tense). Write the spoken morning briefing, 20 to 30 seconds, by the battalion's intelligence officer Sparrow. Facts: the enemy barrage starts at nine; afterwards a column comes from the east along the main road: six infantry squads, two BMP-3M and their first tank, a T-72B3; our line is the forward trench on the east bank; the night convoy brought us a tank of our own. Weather overcast and dry. Output format: each spoken line in Ukrainian with an English subtitle under it, then one line 'Delivery:' with the urgency level and how it is spoken.

DRAFT
**Day 3 — "Guns from nine"**

Sparrow: Увага всім. Розвідка, ранковий брифінг.
*Attention, everyone. Intelligence, morning briefing.*

Sparrow: О дев'ятій починається обстріл. Гармати працюватимуть з дев'ятої.
*At nine, the barrage begins. Their guns open up from nine.*

Sparrow: Після обстрілу зі сходу по головній дорозі піде колона: шість піхотних відділень, дві БМП-3М і їхній перший танк, Т-72Б3.
*After the barrage, a column comes from the east along the main road: six infantry squads, two BMP-3Ms, and their first tank, a T-72B3.*

Sparrow: Тримаємо передову траншею на східному березі.
*We hold the forward trench on the east bank.*

Sparrow: Нічна колона привезла нам власний танк. Тепер у нас є чим відповісти.
*The night convoy brought us a tank of our own. Now we have something to answer with.*

Sparrow: Погода: хмарно, сухо. Видимість добра. Не поспішайте, чекайте команди.
*Weather: overcast and dry. Visibility is good. Don't rush, wait for the order.*

Delivery: High urgency, controlled. Sparrow speaks low and clipped, with a short pause before "о дев'ятій" to land the time, then steadies on the column and picks up a note of grim confidence at "власний танк."

REASONS (rules scored under 9)
- R1 (score 4): The battalion is never identified. It opens with a generic "Attention, everyone. Intelligence, morning briefing." and no "Likhtar" or Lanterns appears anywhere.
- R3 (score 7): No "Guards" or "Separate" appears. The unit is not named in plain terms either, so this is only a clean absence.
- R4 (score 8): The motto is not used. "Now we have something to answer with" is a mild slogan-like line but not a paraphrase of the motto.
- R5 (score 4): There is no "Likhtar, this is Sparrow." opening and no "Sparrow out." It starts with the vague "Attention, everyone." and has no dry edge. The delivery note adds "grim confidence", which is not her voice. It is clipped, but "Visibility is good" is padding.
- R8 (score 7): The tone is grounded with no gore or gloating. "Now we have something to answer with" leans slightly toward a morale line.
- R9 (score 6): The forward trench and east bank are correct. The route is the generic "main road" rather than the Skhidna road, and the Sulyna and Soborny Bridge are not named.
- R11 (score 3): It has no callsign-first opening and no "Over" or "out". It reads as a spoken paragraph with filler such as "Attention, everyone" and "Visibility is good". Line 3 runs to 24 words.
- R12 (score 6): The English subtitle totals about 79 words against a 46-69 limit, roughly 15% over.
- R13 (score 3): Day 3 is tense, but the draft states "High urgency, controlled", which is the wrong level. The "grim confidence" note also drifts from pace-and-edge delivery.
- R14 (score 7): Ukrainian lines are paired one to one with English subtitles. No call signs appear in the lines, and the Delivery note is in English only. The Ukrainian of line 2 is redundant and the subtitle adds "Their" that the Ukrainian lacks.
- R15 (score 4): It invents "Visibility is good", which the task does not give. "Don't rush, wait for the order" is an order from Sparrow, where tactics should be Vasyl's advice. "Now we have something to answer with" implies an effect that was not given. The core facts (barrage at nine, six squads, two BMP-3M, T-72B3, forward trench, our tank) are present.
