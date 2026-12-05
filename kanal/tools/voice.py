"""Builds the narration sentence by sentence, measures timings, writes voice.wav + timing.json.
Usage: python voice.py <script.md> <out-dir> <piper-model.onnx | kokoro:VOICE[:SPEED]>"""
import sys, re, json, subprocess, wave, os
skript, out, model = sys.argv[1:4]
piper = os.path.join(os.path.dirname(sys.executable), "piper")
rows = [l for l in open(skript, encoding="utf-8") if re.match(r"^\| \d+ \|", l)]
sents = [l.split("|")[2].strip() for l in rows]
LEAD, GAP, SHORT_GAP = 0.05, 0.40, 0.24
parts, t, timing = [], LEAD, []
tmp = os.path.abspath(os.path.join(out, "_parts")); os.makedirs(tmp, exist_ok=True)
for i, s in enumerate(sents, 1):
    f = os.path.join(tmp, f"{i:02d}.wav")
    if model.startswith("kokoro:"):
        parts_ = model.split(":"); v = parts_[1]; sp = parts_[2] if len(parts_) > 2 else "1.0"
        subprocess.run(["npx", "hyperframes", "tts", s, "--voice", v, "--speed", sp, "-o", f],
                       check=True, capture_output=True, env=dict(os.environ, HYPERFRAMES_NO_TELEMETRY="1"))
    else:
        subprocess.run([piper, "-m", model, "-f", f, "--length-scale", "1.22", "--sentence-silence", "0"],
                       input=s.encode(), check=True, capture_output=True)
    w = wave.open(f); sr = w.getframerate(); n = w.getnframes(); w.close()
    # führende/abschließende Stille abschneiden
    subprocess.run(["ffmpeg","-y","-loglevel","error","-i",f,"-af",
        "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse",
        f+".t.wav"], check=True)
    os.replace(f+".t.wav", f)
    d = float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]))
    words = s.split()
    # Wortzeiten grob nach Zeichenlänge verteilen
    lens = [len(re.sub(r"[^\wäöüÄÖÜß]", "", x)) + 2 for x in words]; tot = sum(lens); acc = 0; wt = []
    for w_, L in zip(words, lens):
        wt.append({"w": w_, "start": round(t + d*acc/tot, 3), "end": round(t + d*(acc+L)/tot, 3)}); acc += L
    timing.append({"n": i, "text": s, "start": round(t,3), "end": round(t+d,3), "words": wt})
    parts.append((f, d))
    gap = SHORT_GAP if len(words) <= 5 else GAP
    t += d + gap
# zusammenfügen mit Pausen
lst = os.path.join(tmp, "list.txt")
with open(lst, "w") as L:
    sil = os.path.join(tmp, "sil.wav")
    for k,(f,d) in enumerate(parts):
        L.write(f"file '{f}'\n")
        gap = SHORT_GAP if len(timing[k]["words"]) <= 5 else GAP
        g = os.path.join(tmp, f"gap{k}.wav")
        subprocess.run(["ffmpeg","-y","-loglevel","error","-f","lavfi","-i",f"anullsrc=r={sr}:cl=mono","-t",str(gap),g],check=True)
        L.write(f"file '{g}'\n")
lead = os.path.join(tmp, "lead.wav")
subprocess.run(["ffmpeg","-y","-loglevel","error","-f","lavfi","-i",f"anullsrc=r={sr}:cl=mono","-t",str(LEAD),lead],check=True)
with open(lst) as L: body = L.read()
open(lst,"w").write(f"file '{lead}'\n"+body)
subprocess.run(["ffmpeg","-y","-loglevel","error","-f","concat","-safe","0","-i",lst,
    "-af","loudnorm=I=-16:TP=-1.5:LRA=11","-ar","44100",os.path.join(out,"voice.wav")],check=True)
json.dump({"total": round(t,3), "sentences": timing}, open(os.path.join(out,"timing.json"),"w"), ensure_ascii=False, indent=1)
print("gesamt", round(t,2), "s,", sum(len(x['words']) for x in timing), "Wörter")
for x in timing: print(x["n"], x["start"], x["end"], x["text"])
