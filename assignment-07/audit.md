# Audit of the briefing pipeline (29 November 2026)

Scope: the pipeline that puts spoken briefings into AMBUSH!: lines, voice, data file, briefing screen. Paths under `Assets/` and `docs/` are in the private game repo. Nothing here is estimated unless it says so.

## 1. How the build consumes briefings

- `Assets/Resources/Data/campaign/days.json` has two fields per day: `briefing_audio` and `briefing_subs` (Day 1: `brief_d01_sparrow_A_veselyna`, `brief_d01_subs`; days 2 to 5: audio empty, `brief_d0N_subs`).
- `VoiceSubs.Load` (`Assets/Scripts/Data/CampaignDaysConfig.cs`) reads `Resources/Audio/Voice/Staging/<name>.json` with `JsonUtility` into `{audio, cues[{start_s, end_s, uk, en, spoken}]}`.
- `VoiceBits.cs` line 94 loads the audio clip with `Resources.Load<AudioClip>`. If the clip is missing the screen shows the cues on its own clock. No line of briefing text is in code.
- The web demo zip (`docs/release/itch/Ambush-web-demo.zip`, 135 MB, built 25 Nov 18:15) was built after these files last changed (18 Nov). The itch page answered HTTP 200 today. Noah, who uploads by hand, confirms the live build is this zip (`Ambush-web-demo.zip`, 25 Nov); no tool checked it.

## 2. What the pipeline produced that is in the build

| File | Content | Origin |
|---|---|---|
| `brief_d01_sparrow_A_veselyna.mp3` | Sparrow, Day 1, 33.4 s, Ukrainian | ElevenLabs through the MCP connector, library voice "Veselyna" (`4m9JlYe3SXVOj4qPhtRN`); labelled a stand-in, not approved |
| `brief_d01_subs.json` | 10 cues, to 39.0 s | lines by the writer agent (revision 2), cue times from the recording; the tenth cue was added on 18 Nov as text only |
| `brief_d02_subs.json` | 7 cues, 34.4 s, text only | writer agent, commit `0bfe00512` (18 Nov), with the matching rows in `voice_lines/script.csv` |
| `brief_d03_subs.json` | 7 cues, 34.0 s, text only | same commit |
| `brief_d04_subs.json` | 7 cues, 34.4 s, text only | same commit |
| `brief_d05_subs.json` | 7 cues, text only; in the build's data, not reachable in the four-day demo | same commit |
| `tip_d01_vasyl_01.ogg` | Vasyl's Day 1 tip, 7.5 s | ElevenLabs through MCP, library voice "Taras Vovk" (`11JUpgNlQsWfppULB2T8`), a sample made for choosing a voice |
| `tip_d01_subs.json` | 3 cues | sonic-2, with the sample |

The English subtitle lines, as the player reads them:

- **Day 1.** Likhtar, this is Sparrow. Morning briefing. / Fog on the river until ten. Visibility is poor. / The Russians are coming up the Skhidna road from the east, on foot. / Four squads, and two wheeled carriers with them. / Our line is the forward trench on the east bank. / Dig in before they arrive, and fight from cover. / Let them come close. Hold fire until you can see them, and put the RPG teams on the carriers. / No artillery and no drones reported today. / Stay low. Count your rounds. Sparrow out. / Hold the line for five minutes. Do not let their armour settle on it.
- **Day 1 tip (Vasyl).** This is Teacher. / Trench first, everything else after. / Fog is on your side until ten.
- **Day 2.** Likhtar, this is Sparrow. Morning briefing. / An enemy drone is over the east bank. It has been there since three. It sees everything that moves. / Whatever it marks, the guns hit. / The enemy is coming from the east along the Skhidna road. Two BTRs and one BMP, infantry behind them. / Our line is the forward trench. Do not stand in the open. / Hold the line for six minutes. Fire when they are close. Do not let their armour sit on it. / Sparrow out.
- **Day 3.** Likhtar, this is Sparrow. Morning briefing. / Enemy artillery is ranging on the town. We expect the shelling from nine. / Stay under a roof until it eases. / Then a column from the east along the Skhidna road: a BMP, their first tank, and infantry. / Our line is the forward trench. Hit the tank from the side. / Hold the line for six minutes. Do not let their tank sit on it. / Sparrow out.
- **Day 4.** Likhtar, this is Sparrow. Morning briefing. / An enemy EW station is working. Our drones are losing the link. / The guns come first. / A column from the east along the Skhidna road: a BMP, then a tank. The Tunguskas and the EW station stay back on the road. / We are working half blind. Use your own eyes. / Hold the line for seven minutes. Fire when they are close. Do not let their armour sit on it. / Sparrow out.

**Not in the build:** anything from the style loop (Assignment 6), including today's Day 3 briefing in `runs/20261129-120724/`, and the plain-English rewrites of days 1 to 4 that Noah has seen but not yet released for recording.

## 3. Today's one-command runs

| Run | Result | Style rounds | Recording | Time | Tokens | ElevenLabs characters |
|---|---|---|---|---:|---:|---:|
| 11:58 | failed at audio export: this ffmpeg has no Vorbis encoder (folder deleted; figures from its `run.json` as printed) | 6.38, 8.69 | made, not kept | 101 s | 495,480 | 288 |
| 12:00 (`failed-runs/`) | passed its checks but was wrong: the loop wrote "Sparrow:" before each line and the label was sent to the voice as words | 5.92, 8.85 | 25.3 s, removed | 342 s | 557,369 | 312 |
| 12:07 (`runs/20261129-120724`) | good | 6.23, 8.38, 8.69 | 29.6 s | 120 s | 541,203 | 306 |

The second run is the important one for an audit: every automated check passed and the output was still wrong. Only reading the cue file caught it.

## 4. Manual steps that remain

1. **Approvals (by choice).** Noah reads the script before any recording, chooses each character's voice, and wants a native speaker to check the Ukrainian. As of today no voice in the build is approved as final and no Ukrainian line has been checked by a native speaker; the files say so in their own notes.
2. **Orchestration.** A main session writes each order into the design files, briefs the agents, commits their files (code agents have no shell), and starts the Unity work. It is the largest cost in the project (section 5).
3. **Build, gate, upload.** A Unity compile, the 18-case crossing gate, the Mac build and the WebGL build are started by the integrator agent one at a time; Noah uploads the web zip to itch himself.
4. **Bug fixes found by people or by reading output.** The two above; staging notes the writer left inside subtitle text (moved by hand on 27 Nov); the Day 1 cue file (revision 2, follows the recording) against the script CSV (revision 3); "This is Teacher" still in the build after the call sign became "Miner" on 17 Nov; briefing minutes that must match the in-game timers (Day 1's timer is 590 s; the cue says five minutes).
5. **Review gates.** The style gate and the adversarial reviewer were not run on the newest briefing work.
6. **Timing.** This script spreads cues over the clip in proportion to line length. The Day 1 file in the build was timed from the recording; real alignment exists in the game repo (`scripts/audio_subs_align.py`) and is not wired into this script.

## 5. What would remove them

| Manual step | Change |
|---|---|
| Two copies of every line (CSV and cue file) drifting apart | Make `voice_lines/script.csv` the only source; generate cue files and the `days.json` fields from rows with status `approved` (stage 3 of this script already writes both formats) |
| Wrong words recorded | Transcribe every take (ElevenLabs transcription) and compare with the text before the take is accepted |
| 499,020 agent tokens to send 306 characters | Call the ElevenLabs HTTP API directly from the script with an API key; keep the agent only for judging takes |
| Rebuild and re-upload for every text change | The architectural change in section 6 |
| Hand upload | `butler push` after the gate passes; Noah has chosen to keep this manual for now |
| Facts in briefings that no longer match the game (timers, wave contents) | Fill those facts into the writer's task from the wave data file instead of prose |

The approvals and the native-speaker check are not candidates for removal.

## 6. One architectural decision to change

**Decision as built:** briefing content is compiled into the player through `Resources/` and loaded with `Resources.Load` (`VoiceSubs.ResourceDir = "Audio/Voice/Staging/"`).

**Why it hurts:** content and code ship as one 135 MB artefact. A changed sentence needs a Unity build, the gate and a new upload, so the pipeline's output cannot reach players the day it is made, and "is this line in the build?" can only be answered by knowing which commit the build came from.

**Exact alternative:** move briefings to `Assets/StreamingAssets/briefings/dNN/subs.json` and `voice.mp3`. Load the JSON with `UnityWebRequest.Get(Application.streamingAssetsPath + "/briefings/dNN/subs.json")` and the audio with `UnityWebRequestMultimedia.GetAudioClip(url, AudioType.MPEG)`, both in a coroutine that the briefing screen waits on (it already tolerates a missing clip and runs cues on its own clock). Keep the `Resources` copy as the fallback when the request fails. In a WebGL build StreamingAssets are plain files beside the player, so the pipeline's install step becomes "replace two files and push", and the same loader works in the Mac build. Costs: an asynchronous load on a screen that is synchronous today, and one more thing to test in the browser.
