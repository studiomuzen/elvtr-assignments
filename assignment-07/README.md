**PLAY NOW: https://crisis-jones.itch.io/ambush — runs in the browser, no install. Click Run game, then Continue through the briefing. Controls: left-click or drag to select, right-click to move or attack, F to open fire, 1 to 6 then click to use a drone, W A S D to move the camera, Space for the battle map, P to pause.**

# Assignment 7: Complete AI Dev Pipeline

| | |
|---|---|
| Student | Noah |
| Game | AMBUSH! |
| Concept brief | A real-time tactics game. You command a Ukrainian battalion defending the fictional river town of Bilokamin, one day at a time. Each morning you get a spoken briefing and a supply budget, buy soldiers, vehicles and drones, place them, and then the attack comes down the road. Your squads start concealed; the game is about choosing the moment to open fire. The web demo is the first four days. |
| Engine | Unity 6 (6000.4), URP 2D, WebGL build on itch.io |
| Pipeline in this assignment | The **briefing pipeline**: write the lines, record the voice, produce the data file, the game's briefing screen loads it by name |
| Pipeline repo | https://github.com/studiomuzen/elvtr-assignments/tree/main/assignment-07 (the writing stage is [assignment-06](../assignment-06)). The game repo is private; its files are cited here as paths. |

## The automated flow

```
1 WRITE   style loop: generator -> evaluator -> refiner, best round wins     (claude -p, Sonnet; assignment-06/src/run.py)
2 VOICE   headless agent calls ElevenLabs through the MCP connector, once;    ffmpeg sets loudness to -19 LUFS
3 DATA    lines -> cue file {audio, cues[start_s, end_s, uk, en]} + script rows in the game's CSV format
4 CHECK   fields, order, no overlaps, cues inside the audio; --install copies into the Unity project
          and points days.json at the files
   game   days.json names the files; BriefingScreenUI / VoiceBits load them with Resources.Load at run time
```

One command, from this folder: `./run_pipeline.sh` (options: `--lang en|uk`, `--no-voice`, `--reuse-lines <final.md>`, `--install <Unity project folder>`). The default language is English: the lines are written in English, voiced with the same ElevenLabs voice on the multilingual model (`eleven_multilingual_v2`, so the voice keeps its Ukrainian accent), and the cue file carries the English line only; `--lang uk` gives the earlier Ukrainian voice with English subtitles. It needs Python 3, the `claude` CLI logged in, ffmpeg, and the ElevenLabs MCP connector configured for the game repo folder (`AMBUSH_REPO`, default `~/Projects/ELVTR`). Nothing is copied into the game unless `--install` is given.

The run of 29 Nov 2026 is in [`runs/20261129-120724/`](runs/20261129-120724): three style rounds (6.23, 8.38, 8.69; round 3 returned), a 29.6 s recording, a six-cue file, all checks passed, **120 seconds** in total. [`run.json`](runs/20261129-120724/run.json) has the times, tokens and characters.

**What is true about the link between this pipeline and the itch build.** The build loads briefings exactly this way: a cue file and an optional audio file in `Assets/Resources/Audio/Voice/Staging/`, named in `Assets/Resources/Data/campaign/days.json`. The files that are in the build were written into those folders by the project's agents (writer for the lines, sonic-2 with ElevenLabs over MCP for the voice) on 16 to 18 November, with no hand reformatting. The style loop is a newer writing stage: **the Day 3 briefing made by today's run is not in the itch build**, because it has not been approved, installed and rebuilt. The script in this folder is the same flow as one command.

## Audit (full version: [audit.md](audit.md))

**What the pipeline produced that is in the build** (web demo zip built 25 Nov; files last changed 18 Nov):

| File in `Assets/Resources/Audio/Voice/Staging/` | What it is | Made by |
|---|---|---|
| `brief_d01_sparrow_A_veselyna.mp3` | Sparrow's Day 1 briefing, 33.4 s, Ukrainian | ElevenLabs over MCP (stand-in voice "Veselyna") |
| `brief_d01_subs.json` | 10 cues, Ukrainian with English subtitles, from "Likhtar, this is Sparrow. Morning briefing." to "Hold the line for five minutes. Do not let their armour settle on it." | lines by the writer agent; cue times follow the recording |
| `brief_d02_subs.json` to `brief_d05_subs.json` | 7 cues each, text only (the screen runs them on its own clock); the demo plays days 1 to 4 | writer (commit `0bfe00512`, 18 Nov) |
| `tip_d01_vasyl_01.ogg` and `tip_d01_subs.json` | Vasyl's Day 1 tip, 7.5 s, 3 cues | ElevenLabs over MCP (stand-in voice), sonic-2 |

**Manual steps that remain.** (1) Noah's approvals: he reads every script before any recording, picks the voices, and a native speaker must check the Ukrainian; none of the build's voices is approved as final (they are labelled stand-ins). (2) An orchestrating session commits the agents' files and starts the Unity build, the 18-case test gate and the Mac and web builds; Noah uploads the zip to itch by hand. (3) Bug fixes: today's first two runs needed two fixes (no OGG encoder in this ffmpeg; the loop's "Sparrow:" speaker labels were sent to the voice as words, kept in [`failed-runs/`](failed-runs)); earlier, the writer put staging notes inside subtitle text and they were moved by hand; the Day 1 cue file and the script CSV have drifted apart (revision 2 against revision 3); the Day 1 tip in the build still says "This is Teacher", a call sign Noah had already changed to "Miner". (4) Review: the art and adversarial review gates were not run on the newest briefing work. (5) Cue times in this script are proportional to line length, not aligned to the words.

**What would remove them.** One source of truth (the script CSV with a status column) from which the cue files and `days.json` are generated, so the two cannot drift; a transcription check of every take against its text, which would have caught the spoken speaker label; calling ElevenLabs directly instead of through an agent; a build job that runs the gate and pushes the web build with itch's `butler`. The approvals and the native-speaker check should stay manual.

**One architectural decision to change.** Briefings are baked into the player through Unity's `Resources/` folder (`VoiceSubs.ResourceDir = "Audio/Voice/Staging/"`, `Resources.Load`). Every changed line therefore needs a full rebuild, the gate and a new 135 MB upload, which is why today's output is not playable yet. The exact alternative: ship each day as `StreamingAssets/briefings/dNN/subs.json` and `voice.mp3`, and load them at run time with `UnityWebRequest` (`UnityWebRequestMultimedia.GetAudioClip` for the audio) from `Application.streamingAssetsPath`, keeping `Resources` as the fallback. In a WebGL build those are plain files beside the player, so step 4 of this pipeline could publish a new briefing by replacing two small files.

## Cost analysis, from the real run

Method: **API-equivalent pricing** (token counts from the Claude Code transcripts times list prices), the same method and price table as the game repo's `docs/course/token-audit.md`. It is not a bill: the project ran on flat subscriptions, and the cash actually paid is given separately below, from Noah's own plan prices. Everything below is generated by [`src/cost_report.py`](src/cost_report.py) into [`cost/cost-report.md`](cost/cost-report.md).

| What | Tokens | API-equivalent cost |
|---|---:|---:|
| Whole project, 30 Oct to 29 Nov, calls with a sourced price | 7.42 billion | **$2,925** |
| Same period, calls without a sourced price (Fable 5.1, most Haiku calls, a few Opus 4.7 calls) | 1.07 billion | not priced |
| 8 to 29 Oct, older models, no sourced price ([snapshot](cost/snapshot-before-log-cleanup.md)) | 2.43 billion | not priced |
| The briefing pipeline's own agents (lore, writer, sonic-2, voice; 44 runs) | 189.8 million | $57.53 |
| One pipeline run today (run `20261129-120724`) | 541,203 | $0.46, plus 306 ElevenLabs characters |
| All three runs today (two failed on bugs) | 1.59 million | $1.22, plus 906 ElevenLabs characters |

- **Total actual cost:** $2,925 API-equivalent for the priced 68 % of all tokens; the other 32 % (3.5 billion tokens) ran on models whose price is not in the source and is left unpriced on purpose. As a rough guide only, at the priced average of $0.39 per million tokens the unpriced part would add about $1,400.
- **Cash actually paid (flat subscriptions, figures from Noah):** Claude Max 20x $200 a month, ElevenLabs Creator $22 a month, Midjourney Standard $30 a month: **$252 a month**. The project began on 8 October (first commit), so to 29 November that is about **$430 prorated** (52 days) and **$504 billed** (two monthly cycles). This is an upper bound for the game: the same plans also cover other work. Against it, the same usage at API prices would have been at least $2,925.
- **ElevenLabs:** Creator plan, 363,000 characters a month. The highest reading on record is 39,382 characters on 16 Nov (11 % of the month); the counter has since reset, and today's three recordings used 906 characters. The month's final reading was not recorded.
- **Most expensive step.** For the project: the orchestrating main session, 46.5 % of the tokens from 30 Oct to 29 Nov and $1,138 of the priced cost, more than any worker agent. Inside the one-command run: the voice step. Its agent used 499,020 tokens (92 % of the run) to send 306 characters, because a headless agent loads the project rules and the connector's whole tool list on every call. A direct API call would use none.
- **Can a solo developer sustain it?** Not at API prices as the project ran before 17 November: the peak day (17 Nov) was $734 API-equivalent and the week $1,734. On a flat plan it was possible but hit the plan's weekly limit, which is what forced the rules below. After them the same project ran at $312 a week API-equivalent. The pipeline run itself (about 50 cents and 306 characters per briefing) is easily sustainable; the orchestration around it is the cost.

## Mid-project cost reduction: the 17 November rules

On the evening of 17 November the project changed its rules (game repo `docs/proposals/token-burn-2026-11-17.md`, then `CLAUDE.md`): Sonnet as the default for worker agents, with Opus only for hard tickets; Haiku or plain scripts for mechanical work; reports of five lines; then a 45-minute cap per agent (18 Nov). Seven days before against seven days after, subagent runs, from the transcripts:

| Measure | 11 to 17 Nov | 18 to 24 Nov |
|---|---:|---:|
| Subagent runs | 601 | 224 |
| Runs that used Opus or Fable | 130 (21.6 %) | 0 |
| Opus and Fable share of subagent calls | 29.8 % | 0 % |
| Haiku share of subagent calls | 1.6 % | 1.7 % |
| Tokens per subagent run | 4,846,811 | 1,679,599 |
| API-equivalent cost per subagent run | $1.75 | $0.56 |
| All cost in the week, main session included | $1,733.79 | $312.33 |

Read honestly: cost per run fell by 68 % and tokens per run by 65 %, which is the fair comparison. The weekly total fell by 82 %, but part of that is simply less work (a feature freeze began; runs fell by 63 %). The "Haiku for mechanical work" rule did not show up in the calls: Haiku's share stayed under 2 %. The "before" week includes 17 November itself, since the rules came that evening. The effect of shorter reports was not measured separately.

## Video: shot list (about 2 to 3 minutes)

The submitted video is Noah's own screen recording of one real run of `./run_pipeline.sh` (88 seconds, 29 Nov, 14:19), uploaded by him. The list below is the plan it follows.

The run takes 2 to 6 minutes (120 s and 342 s were measured today; the style loop varies). Speed up the waiting, or record step 2 with `--reuse-lines runs/20261129-120724/1_style_loop/day3_briefing/final.md` to skip the loop.

1. **The command (10 s).** Terminal in `assignment-07/`. Show the flow diagram in this README, then type `./run_pipeline.sh`.
2. **Agents working (30 s, sped up).** The `WRITE` lines: each round's score from the evaluator, then "returned round N". Then the `VOICE` line: ElevenLabs through MCP.
3. **Output files appearing (25 s).** A Finder window on `runs/<new stamp>/` beside the terminal: `1_style_loop`, `2_voice`, `3_data`, `run.json` appear. Open `round_1/draft.md` and `final.md` side by side to show what the loop changed.
4. **The result (30 s).** Play `2_voice/brief_d03_sparrow.mp3` (with sound). Open `3_data/brief_d03_subs.json` beside the game's own `Assets/Resources/Audio/Voice/Staging/brief_d03_subs.json`: the same format. Show the `CHECK` lines.
5. **How the game picks it up (20 s).** In the game repo: the `Staging/` folder, `days.json` lines 29 to 30 (`briefing_audio`, `briefing_subs`), and `VoiceBits.cs` line 94 (`Resources.Load`). No code names a line of text.
6. **The itch build (40 s).** Browser at https://crisis-jones.itch.io/ambush: Run game, New Game, the Day 1 briefing plays Sparrow's ElevenLabs voice with the cues from `brief_d01_subs.json`; Continue to Setup for Vasyl's tip. Say plainly that the build shows the pipeline's November output and that today's Day 3 take goes in at the next approved build.

## Files

`run_pipeline.sh`, `src/pipeline.py` (the pipeline) · `src/cost_report.py`, `cost/` (cost report, and a snapshot explaining the October logs) · `runs/` (today's good run) · `failed-runs/` (the run that exposed the speaker-label bug, audio removed) · `audit.md`.
