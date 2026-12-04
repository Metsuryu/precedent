#!/usr/bin/env python3
"""Assemble the Precedent demo video (1920x1080 MP4) from slides, screen clips and TTS voice-over.

Usage:
  python3 scripts/assemble-video.py                  # final if every clip exists, else placeholder cards for missing ones
  python3 scripts/assemble-video.py --draft          # force placeholder cards for all screen scenes
  python3 scripts/assemble-video.py --out PATH --no-burn

Inputs : docs/video/vo/scene-N.wav (scripts/render-vo.sh), docs/video/slides/*.png (scripts/make-slides.py),
         docs/video/clips/scene-N.mp4 for screen scenes 2-5 (scripts/record-screen.sh, see docs/video/SHOTLIST.md)
Outputs: docs/video/out/precedent-demo-draft.mp4 (draft) or precedent-demo.mp4 (all real clips),
         docs/video/out/captions.srt (retimed to the real VO), docs/video/out/timeline.json
Scene length = max(VO + 0.4 s lead + 0.6 s tail, clip length). A shorter clip holds its last frame. A clip over its
cap is fitted automatically (fit_clip): 1) static stretches >= FREEZE_MIN s (freezedetect; e.g. Rovo thinking, slow
agent clicks) are cut down to KEEP_STILL s each; 2) if still too long, it is sped up uniformly (max MAX_SPEED x);
3) if still too long, the end is trimmed (warning). Whole video must stay under 178 s. Captions are burned in (use --no-burn for
a clean video; upload out/captions.srt as soft captions instead). Audio is loudness-normalised to -16 LUFS.
"""
import argparse, json, os, subprocess, sys, shutil
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
V = os.path.join(ROOT, "docs/video")
OUT = os.path.join(V, "out")
W, H, FPS = 1920, 1080, 30
LEAD, TAIL, LIMIT = 0.4, 0.6, 178.0
BG = "#0B1F3A"
FREEZE_MIN, KEEP_STILL, MAX_SPEED = 1.5, 1.0, 4.0
# kind: slide scenes list (file, seconds or None = rest of scene); screen scenes use clips/scene-N.mp4
SCENES = {
    1: dict(kind="slides", slides=[("scene1-title.png", 3.2), ("scene1-thread.png", None)]),
    2: dict(kind="screen", cap=28, title="Capture in Confluence", shot="Confluence 'Engineering decision log (Precedent demo)' - Decision record macro (DEC-1)"),
    3: dict(kind="screen", cap=36, title="The warning on the Jira issue", shot="Jira MOBL-58 - Precedent panel: Possible contradiction DEC-1; MOBL-63 quiet"),
    4: dict(kind="screen", cap=50, title="Ask Rovo", shot="Rovo agent Precedent: contradiction, who to ask, post comment, record decision"),
    5: dict(kind="screen", cap=32, title="Decision log + reuse (tools, skill)", shot="Jira Decision log, Precedent agent Tools + Skill, skills/decision-check/SKILL.md"),
    6: dict(kind="slides", slides=[("scene6-architecture.png", None), ("scene6-end.png", 3.8)]),
}

def sh(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode:
        sys.exit("FAILED: " + " ".join(cmd[:6]) + "...\n" + r.stderr[-2000:])
    return r.stdout

def dur(path):
    return float(sh(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).strip())

def placeholder(n, info, vo_len, path):
    im = Image.new("RGB", (W, H), "#1B2B45")
    d = ImageDraw.Draw(im)
    f = lambda s, b=False: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if b else ""), s)
    d.rectangle((60, 60, W - 60, H - 60), outline="#4C9AFF", width=4)
    d.text((120, 140), "PLACEHOLDER - screen scene %d" % n, font=f(64, True), fill="#FFB020")
    d.text((120, 260), info["title"], font=f(52, True), fill="white")
    d.text((120, 350), info["shot"], font=f(34), fill="#A9B8CF")
    d.text((120, 440), "Replace with docs/video/clips/scene-%d.mp4  (VO %.1f s, max %d s)" % (n, vo_len, info["cap"]), font=f(34), fill="#A9B8CF")
    d.text((120, 520), "See docs/video/SHOTLIST.md", font=f(34), fill="#A9B8CF")
    im.save(path)

def freezes(path):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", path, "-vf", "freezedetect=n=0.003:d=%s" % FREEZE_MIN, "-map", "0:v", "-f", "null", "-"],
                       capture_output=True, text=True)
    out, start = [], None
    for line in r.stderr.splitlines():
        if "freeze_start:" in line: start = float(line.split("freeze_start:")[1].split()[0])
        elif "freeze_end:" in line and start is not None:
            out.append((start, float(line.split("freeze_end:")[1].split()[0]))); start = None
    if start is not None: out.append((start, dur(path)))
    return out

def fit_clip(n, clip, cap, tmp):
    """Return (path, note): the clip itself if within cap, else a fitted copy."""
    cl = dur(clip)
    if cl <= cap + 0.05: return clip, ""
    keep, t = [], 0.0
    for a, b in freezes(clip):
        cut_from = a + KEEP_STILL
        if b - cut_from > 0.2:
            keep.append((t, cut_from)); t = b
    keep.append((t, cl))
    kept = sum(b - a for a, b in keep)
    speed = min(MAX_SPEED, max(1.0, kept / cap))
    final = kept / speed
    note = "scene %d clip %.1fs -> cut stills to %.1fs" % (n, cl, kept)
    if speed > 1.0: note += ", sped up %.2fx -> %.1fs" % (speed, final)
    if final > cap + 0.05: note += ", WARNING end trimmed to %ds" % cap
    sel = "+".join("between(t,%.3f,%.3f)" % ab for ab in keep)
    out = os.path.join(tmp, "fit-%d.mp4" % n)
    sh(["ffmpeg", "-hide_banner", "-y", "-i", clip, "-an", "-vf",
        "select='%s',setpts=N/FRAME_RATE/TB,setpts=PTS/%.4f,fps=%d" % (sel, speed, FPS),
        "-t", "%.3f" % cap, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out])
    return out, note

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--draft", action="store_true", help="ignore real clips, use placeholder cards")
    ap.add_argument("--out"); ap.add_argument("--no-burn", action="store_true")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    tmp = os.path.join(OUT, "tmp"); shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
    segs, timeline, t0, all_real = [], [], 0.0, True
    for n, sc in SCENES.items():
        vo = os.path.join(V, "vo/scene-%d.wav" % n)
        if not os.path.exists(vo): sys.exit("missing %s (run scripts/render-vo.sh)" % vo)
        vl = dur(vo)
        need = LEAD + vl + TAIL
        seg = os.path.join(tmp, "seg-%d.mp4" % n)
        # visual parts: list of (kind, path, seconds)
        parts, clip = [], None
        if sc["kind"] == "slides":
            total = need
            fixed = sum(s for _, s in sc["slides"] if s)
            for f, s in sc["slides"]:
                parts.append(("img", os.path.join(V, "slides", f), s if s else total - fixed))
        else:
            clip = os.path.join(V, "clips/scene-%d.mp4" % n)
            if a.draft or not os.path.exists(clip):
                all_real = False; clip = None
                ph = os.path.join(tmp, "ph-%d.png" % n); placeholder(n, sc, vl, ph)
                total = need
                parts.append(("img", ph, total))
            else:
                clip, note = fit_clip(n, clip, sc["cap"], tmp)
                if note: print(note)
                cl = dur(clip)
                total = max(need, cl)
                parts.append(("clip", clip, total))
        # inputs + filtergraph
        cmd = ["ffmpeg", "-hide_banner", "-y"]
        flt, labels = [], []
        for i, (k, p, s) in enumerate(parts):
            if k == "img": cmd += ["-loop", "1", "-framerate", str(FPS), "-t", "%.3f" % s, "-i", p]
            else: cmd += ["-i", p]
            flt.append("[%d:v]scale=%d:%d:force_original_aspect_ratio=decrease,pad=%d:%d:(ow-iw)/2:(oh-ih)/2:color=%s,"
                       "setsar=1,fps=%d,format=yuv420p,tpad=stop_mode=clone:stop_duration=%.3f,trim=duration=%.3f,setpts=PTS-STARTPTS[v%d]"
                       % (i, W, H, W, H, BG[1:], FPS, 30, s, i))
            labels.append("[v%d]" % i)
        flt.append("%sconcat=n=%d:v=1:a=0[vv]" % ("".join(labels), len(parts)))
        cmd += ["-i", vo]
        ai = len(parts)
        flt.append("[%d:a]aresample=48000,aformat=channel_layouts=stereo,adelay=%d:all=1,apad=whole_dur=%.3f[aa]" % (ai, int(LEAD * 1000), total))
        cmd += ["-filter_complex", ";".join(flt), "-map", "[vv]", "-map", "[aa]", "-t", "%.3f" % total,
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", seg]
        sh(cmd)
        segs.append(seg)
        timeline.append(dict(n=n, start=round(t0 + 0.1, 3), end=round(t0 + LEAD + vl + 0.2, 3), scene_start=round(t0, 3), scene_len=round(total, 3), vo=round(vl, 3)))
        t0 += total
    if t0 > LIMIT: sys.exit("total %.1fs exceeds %.0fs limit" % (t0, LIMIT))
    tlf = os.path.join(OUT, "timeline.json"); json.dump(timeline, open(tlf, "w"), indent=1)
    srt = os.path.join(OUT, "captions.srt")
    sh(["node", os.path.join(ROOT, "scripts/make-captions.mjs"), "--timeline", tlf, "--out", srt])
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join("file '%s'\n" % s for s in segs))
    out = a.out or os.path.join(OUT, "precedent-demo.mp4" if all_real else "precedent-demo-draft.mp4")
    vf = "null"
    if not a.no_burn:
        style = "FontName=DejaVu Sans,FontSize=15,PrimaryColour=&H00FFFFFF,OutlineColour=&H80000000,BackColour=&H80000000,BorderStyle=3,Outline=2,Shadow=0,MarginV=30,Alignment=2"
        vf = "subtitles=%s:force_style='%s'" % (srt, style)
    sh(["ffmpeg", "-hide_banner", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-vf", vf,
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", out])
    shutil.rmtree(tmp, ignore_errors=True)
    d = dur(out)
    print("wrote %s  duration %.1fs (%d:%04.1f)  size %.1f MB  %s" % (out, d, d // 60, d % 60, os.path.getsize(out) / 1e6,
          "FINAL (all real clips)" if all_real else "DRAFT (placeholders for missing screen clips)"))
    for t in timeline: print("  scene %d: start %.1f len %.1f (vo %.1f)" % (t["n"], t["scene_start"], t["scene_len"], t["vo"]))

main()
