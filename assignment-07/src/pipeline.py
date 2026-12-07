#!/usr/bin/env python3
"""AMBUSH! briefing pipeline, end to end in one command (Assignment 7). Python 3, standard library only.

  1 WRITE   the Assignment 6 style loop (generator, evaluator, refiner; best round wins) writes the briefing
  2 VOICE   a headless Claude Code agent records it with ElevenLabs through the MCP connector; ffmpeg sets loudness
  3 DATA    the lines become a cue file in the exact format the game's briefing screen loads
            (Assets/Resources/Audio/Voice/Staging/<name>.json: audio, cues[start_s, end_s, uk, en])
  4 CHECK   the same checks the game's loader implies (fields, order, no overlap, cues inside the audio);
            with --install, the files are copied into the Unity project and days.json is pointed at them

Nothing is installed into the game unless --install is given. Every stage writes into runs/<stamp>/ and
run.json records times, tokens, API-equivalent cost and ElevenLabs characters as reported by the tools.
"""
import argparse, json, os, re, shutil, subprocess, sys, time, urllib.request

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A6 = os.path.join(os.path.dirname(HERE), "assignment-06")
GAME_REPO = os.environ.get("AMBUSH_REPO", os.path.expanduser("~/Projects/ELVTR"))  # the ElevenLabs MCP connector is configured for this folder
TASK_DAY = {"day3_briefing": 3}  # style-loop task -> campaign day
VOICE_ID = "4m9JlYe3SXVOj4qPhtRN"  # "Veselyna", the stand-in voice of the Day 1 briefing in the build (game repo audio/CREDITS.md)
VOICE_MODEL = "eleven_multilingual_v2"  # multilingual model: English text keeps the voice's Ukrainian accent
LANG_NAME = {"en": "English", "uk": "Ukrainian"}
EN_FORMAT = "Output format: each spoken line in English, one line each (no Ukrainian text, no subtitle line), then one line 'Delivery:' with the urgency level and how it is spoken."
VOICE_TOOLS = ["ToolSearch", "mcp__elevenlabs__account_get_usage", "mcp__elevenlabs__creative_generate_speech",
               "mcp__elevenlabs__creative_get_flow_run_status", "mcp__elevenlabs__creative_get_generations"]
CYR = re.compile(r"[Ѐ-ӿ]")


def say(stage, text):
    print(f"[{time.strftime('%H:%M:%S')}] {stage:<7} {text}", flush=True)


def stage_write(task, run, log, lang="uk"):
    out = os.path.join(run, "1_style_loop")
    usage = os.path.join(run, "1_style_loop_usage.jsonl")
    say("WRITE", f"style loop on task {task} (generator -> evaluator -> refiner, model calls via claude -p)")
    t = time.time()
    env = dict(os.environ, A6_USAGE_LOG=usage)
    if lang == "en":  # same loop, but its output-format sentence asks for English lines only (assignment-06 itself is untouched)
        code = ("import sys; sys.path.insert(0, sys.argv[1]); import prompts as P, run; t = P.TASKS[sys.argv[2]]; "
                "assert P.FORMAT in t['text']; t['text'] = t['text'].replace(P.FORMAT, sys.argv[4]); "
                "sys.argv = ['run.py', '--task', sys.argv[2], '--out', sys.argv[3]]; run.main()")
        subprocess.run([sys.executable, "-c", code, os.path.join(A6, "src"), task, out, EN_FORMAT], check=True, env=env)
    else:
        subprocess.run([sys.executable, os.path.join(A6, "src", "run.py"), "--task", task, "--out", out], check=True, env=env)
    chosen = json.load(open(os.path.join(out, task, "chosen.json"), encoding="utf-8"))
    calls = [json.loads(x) for x in open(usage, encoding="utf-8")] if os.path.exists(usage) else []
    tok = sum(sum(int(v or 0) for k, v in (c.get("usage") or {}).items() if k.endswith("_tokens")) for c in calls)
    log["write"] = {"seconds": round(time.time() - t), "model_calls": len(calls), "tokens": tok,
                    "cost_usd_reported_by_cli": round(sum(c.get("total_cost_usd") or 0 for c in calls), 4),
                    "scores_by_round": chosen["scores_by_round"], "chosen_round": chosen["chosen_round"],
                    "chosen_overall": chosen["chosen_overall"]}
    say("WRITE", f"rounds {chosen['scores_by_round']}, returned round {chosen['chosen_round']} ({chosen['chosen_overall']})")
    return os.path.join(out, task, "final.md")


def parse_lines(final_md, lang="uk"):
    """Pairs of (Ukrainian line, English line) and the delivery note, from the loop's own output format.
    With lang "en" a line with no Ukrainian half is accepted too, as ("", English line)."""
    pairs, uk, delivery = [], None, ""
    for raw in open(final_md, encoding="utf-8"):
        line = raw.strip()
        if not line:
            continue
        if line.lower().startswith("delivery:") or line.lower().startswith("**delivery"):
            delivery = re.sub(r"^\**delivery:?\**:?\s*", "", line, flags=re.I)
            continue
        clean = re.sub(r"^[A-Za-z][A-Za-z .()]{0,24}:\s*", "", line.strip("*_ "))  # a speaker label ("Sparrow:") is not spoken
        clean = clean.strip("*_ ").strip("«»\"“” ").strip()
        if line.startswith("**") and not CYR.search(line):
            continue  # a heading
        if CYR.search(clean):
            uk = clean if uk is None else uk + " " + clean
        elif uk is not None:
            pairs.append((uk, clean))
            uk = None
        elif lang == "en":
            pairs.append(("", clean))
    if not pairs:
        raise SystemExit(f"no {'English lines' if lang == 'en' else 'Ukrainian/English line pairs'} found in {final_md}")
    return pairs, delivery


def spoken(pair, lang):
    """The text that is voiced and timed: the English line in en mode, the Ukrainian line in uk mode."""
    return pair[1] if lang == "en" else pair[0]


def stage_voice(pairs, name, run, log, lang="uk"):
    d = os.path.join(run, "2_voice")
    os.makedirs(d, exist_ok=True)
    text = " ".join(spoken(p, lang) for p in pairs)
    say("VOICE", f"ElevenLabs via MCP, voice {VOICE_ID}, model {VOICE_MODEL}, {len(text)} characters of {LANG_NAME[lang]}")
    prompt = (
        "You are the voice step of a build pipeline. Use the ElevenLabs tools (load them with ToolSearch if needed).\n"
        "1. Call account_get_usage and note character_count.\n"
        f"2. Call creative_generate_speech ONCE with voice_id {VOICE_ID}, model_id {VOICE_MODEL}, language {LANG_NAME[lang]}, generations_count 1, and exactly this text:\n"
        f"{text}\n"
        "3. Poll creative_get_flow_run_status (waiting as it tells you) until it completes or fails. Never call generate a second time.\n"
        "4. Call account_get_usage again.\n"
        "Reply with ONLY one JSON object, no code fence: "
        '{"ok": true|false, "audio_url": "<https URL of the generated audio file>", "generation_id": "...", "model": "...", '
        '"characters_before": N, "characters_after": N, "credits_reported": N or null, "error": "..." }')
    t = time.time()
    r = subprocess.run(["claude", "-p", prompt, "--model", "sonnet", "--output-format", "json",
                        "--allowedTools", *VOICE_TOOLS], capture_output=True, text=True, timeout=600, cwd=GAME_REPO)
    data = json.loads(r.stdout)
    m = re.search(r"\{.*\}", data.get("result") or "", re.S)
    rep = json.loads(m.group(0)) if m else {"ok": False, "error": "no JSON in the agent's reply"}
    # the signed download link is a secret of the account: it is used below and never written to disk
    json.dump({k: v for k, v in rep.items() if k != "audio_url"},
              open(os.path.join(d, "agent_report.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    u = data.get("usage") or {}
    log["voice"] = {"seconds": round(time.time() - t), "agent_tokens": sum(int(v or 0) for k, v in u.items() if k.endswith("_tokens")),
                    "agent_cost_usd_reported_by_cli": data.get("total_cost_usd"), "agent_turns": data.get("num_turns"),
                    "elevenlabs": {k: rep.get(k) for k in ("generation_id", "model", "characters_before", "characters_after", "credits_reported")},
                    "voice_id": VOICE_ID, "model_requested": VOICE_MODEL, "language": LANG_NAME[lang], "characters_sent": len(text)}
    if not rep.get("ok") or not str(rep.get("audio_url", "")).startswith("https://"):
        raise SystemExit(f"VOICE failed: {rep.get('error') or rep}")
    orig = os.path.join(d, "original" + (os.path.splitext(rep["audio_url"].split("?")[0])[1] or ".mp3"))
    req = urllib.request.Request(rep["audio_url"], headers={"User-Agent": "ambush-pipeline"})
    with urllib.request.urlopen(req, timeout=120) as resp, open(orig, "wb") as f:
        shutil.copyfileobj(resp, f)
    ogg = os.path.join(d, name + ".mp3")  # MP3, like the Day 1 briefing in the build (this ffmpeg has no Vorbis encoder)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", orig, "-af", "loudnorm=I=-19:TP=-1.5:LRA=11",
                    "-ar", "44100", "-c:a", "libmp3lame", "-b:a", "160k", ogg], check=True)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", ogg],
                               capture_output=True, text=True, check=True).stdout.strip())
    log["voice"]["audio_seconds"] = round(dur, 2)
    say("VOICE", f"{os.path.basename(ogg)}: {dur:.1f} s, loudness set to -19 LUFS")
    return ogg, dur


def stage_data(pairs, delivery, day, audio_name, dur, run, log, lang="uk"):
    """Cue file in the game's format. With audio: cues share the clip in proportion to their spoken-line length
    (Ukrainian with --lang uk, English with --lang en; the "uk" field is empty in en mode)
    (not word alignment). Without audio: a reading clock, as the game's text-only tracks for days 2 to 5 use."""
    d = os.path.join(run, "3_data")
    os.makedirs(d, exist_ok=True)
    n = [len(spoken(p, lang)) for p in pairs]
    if lang == "en":
        pairs = [("", en) for _, en in pairs]  # the Ukrainian text line is dropped from the cue file
    cues, t = [], 0.2
    if dur:
        gap = 0.15
        speak = max(1.0, dur - 0.2 - gap * (len(pairs) - 1) - 0.1)
        for (uk, en), k in zip(pairs, n):
            length = speak * k / sum(n)
            cues.append({"start_s": round(t, 2), "end_s": round(t + length, 2), "uk": uk, "en": en})
            t += length + gap
    else:
        for (uk, en), k in zip(pairs, n):
            length = max(2.4, k / 15.0 + 0.6)
            cues.append({"start_s": round(t, 1), "end_s": round(t + length, 1), "uk": uk, "en": en})
            t += length + 0.4
    subs_name = f"brief_d{day:02d}_subs"
    note = ("Assignment 7 pipeline run: lines from the style loop, " +
            ("audio from ElevenLabs, cue times proportional to line length." if dur else "text only (no audio), cue times from a reading clock.") +
            (" Spoken in English by the Ukrainian-accent voice (multilingual model)." if lang == "en" else " Ukrainian unchecked by a native speaker.") +
            " Delivery: " + delivery)
    track = {"audio": audio_name or "", "note": note, "cues": cues}
    path = os.path.join(d, subs_name + ".json")
    with open(path, "w", encoding="utf-8") as f:
        f.write('{\n "audio": %s,\n "note": %s,\n "cues": [\n' % (json.dumps(track["audio"]), json.dumps(note, ensure_ascii=False)))
        f.write(",\n".join("  " + json.dumps(c, ensure_ascii=False) for c in cues))
        f.write("\n ]\n}\n")
    rows = os.path.join(d, "script_rows.csv")  # same eight columns as the game's voice_lines/script.csv
    with open(rows, "w", encoding="utf-8", newline="\n") as f:
        f.write('"line_id","speaker","ukrainian_text","english_subtitle","delivery_note","level","status","urgency"\n')
        for i, (uk, en) in enumerate(pairs, 1):
            cells = [f"brief_d{day:02d}_a7_{i:02d}", "sparrow", "" if lang == "en" else uk, en, delivery if i == 1 else "", f"06-d{day}", "draft", ""]
            f.write(",".join('"' + c.replace('"', '""') + '"' for c in cells) + "\n")
    log["data"] = {"cue_file": os.path.relpath(path, run), "cues": len(cues), "track_seconds": cues[-1]["end_s"],
                   "language": LANG_NAME[lang], "timing": "proportional to line length over the audio" if dur else "reading clock, no audio"}
    say("DATA", f"{subs_name}.json: {len(cues)} cues, {cues[-1]['end_s']} s; script_rows.csv: {len(pairs)} rows")
    return path, subs_name


def stage_check(subs_path, ogg, dur, day, subs_name, install, log, lang="uk"):
    t = json.load(open(subs_path, encoding="utf-8"))
    problems = []
    if not isinstance(t.get("cues"), list) or not t["cues"]:
        problems.append("no cues")
    prev = 0.0
    for i, c in enumerate(t.get("cues") or [], 1):
        for k in ("start_s", "end_s", "uk", "en"):
            if k not in c:
                problems.append(f"cue {i}: missing {k}")
        if not c.get("en") or (lang == "uk" and not c.get("uk")):
            problems.append(f"cue {i}: empty text")
        if not c["start_s"] < c["end_s"]:
            problems.append(f"cue {i}: start is not before end")
        if c["start_s"] < prev:
            problems.append(f"cue {i}: overlaps the cue before it")
        prev = c["end_s"]
    if dur and prev > dur + 0.05:
        problems.append(f"last cue ends at {prev} s, after the audio ({dur:.2f} s)")
    if dur and not 15 <= dur <= 40:
        problems.append(f"audio is {dur:.1f} s; the audio rules ask for a briefing of 20 to 30 s (warning band 15 to 40)")
    log["check"] = {"problems": problems, "installed": None}
    if problems:
        say("CHECK", "FAILED: " + "; ".join(problems))
        return False
    say("CHECK", "cue file passes: fields present, in order, no overlaps" + (", inside the audio" if dur else ""))
    if install:
        stag = os.path.join(install, "Assets", "Resources", "Audio", "Voice", "Staging")
        if not os.path.isdir(stag):
            raise SystemExit(f"--install: {stag} not found")
        done = [shutil.copy2(subs_path, stag)]
        if ogg:
            done.append(shutil.copy2(ogg, stag))
        audio = os.path.splitext(os.path.basename(ogg))[0] if ogg else ""
        for rel in ("Assets/Resources/Data/campaign/days.json", "Assets/Data/campaign/days.json"):
            p = os.path.join(install, rel)
            if not os.path.exists(p):
                continue
            s = open(p, encoding="utf-8").read()
            s2, k = re.subn(r'("briefing_audio":\s*)"[^"]*"(,\s*"briefing_subs":\s*"%s")' % re.escape(subs_name),
                            lambda m: m.group(1) + json.dumps(audio) + m.group(2), s)
            if k == 1 and s2 != s:
                open(p, "w", encoding="utf-8").write(s2)
                done.append(p)
        log["check"]["installed"] = done
        say("CHECK", f"installed {len(done)} files into the Unity project; the briefing screen loads them by name at the next build")
    else:
        say("CHECK", "not installed (no --install); the game is untouched")
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--task", default="day3_briefing", choices=list(TASK_DAY))
    ap.add_argument("--lang", choices=["en", "uk"], default="en", help="language that is written, voiced and timed (default en: English, Ukrainian accent)")
    ap.add_argument("--no-voice", action="store_true", help="text-only cue track (spends no ElevenLabs characters)")
    ap.add_argument("--reuse-lines", metavar="FINAL_MD", help="skip the style loop and use this final.md")
    ap.add_argument("--install", metavar="UNITY_PROJECT", help="copy the results into this Unity project folder")
    ap.add_argument("--out", default=os.path.join(HERE, "runs"))
    a = ap.parse_args()
    day = TASK_DAY[a.task]
    run = os.path.join(a.out, time.strftime("%Y%m%d-%H%M%S"))
    os.makedirs(run)
    log = {"started": time.strftime("%Y-%m-%d %H:%M:%S"), "task": a.task, "day": day, "lang": a.lang}
    t0 = time.time()
    ok = False
    try:
        final = a.reuse_lines or stage_write(a.task, run, log, a.lang)
        if a.reuse_lines:
            log["write"] = {"reused": os.path.abspath(a.reuse_lines)}
        pairs, delivery = parse_lines(final, a.lang)
        ogg, dur = (None, None) if a.no_voice else stage_voice(pairs, f"brief_d{day:02d}_sparrow", run, log, a.lang)
        subs, subs_name = stage_data(pairs, delivery, day, os.path.splitext(os.path.basename(ogg))[0] if ogg else "", dur, run, log, a.lang)
        ok = stage_check(subs, ogg, dur, day, subs_name, a.install, log, a.lang)
    finally:
        log["seconds_total"] = round(time.time() - t0)
        log["ok"] = ok
        json.dump(log, open(os.path.join(run, "run.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    say("DONE" if ok else "FAILED", f"{log['seconds_total']} s; everything is in {run}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
