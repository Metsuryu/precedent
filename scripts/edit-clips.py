#!/usr/bin/env python3
"""Cut docs/video/clips/scene-N.raw.mp4 (full browser recordings) into scene-N.mp4 using the hand-picked
segments below (raw seconds, speed factor, optional white mask boxes that hide the 'Claim demo page' banner).
Usage: python3 scripts/edit-clips.py [N ...]   (default: 2 3 4 5). Raw clips are not in git."""
import os, subprocess, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "docs/video/clips")
# mask = (x, y, w, h) white box on the raw 1920x1160 frame
CLAIM_63 = (340, 905, 970, 180)   # MOBL-63 panel: banner + button
CLAIM_58 = (340, 165, 970, 110)   # MOBL-58 after comment is posted: banner remnant + button
SEG = {
  2: [(35.0, 54.5, 1.0, None)],                       # Confluence Decision record cards
  3: [(26.0, 40.0, 1.0, None),                        # MOBL-58 panel: DEC-1 contradiction + DEC-3
      (54.0, 60.5, 1.0, None),                        # source page (Confluence)
      (86.0, 93.0, 1.0, CLAIM_63)],                   # MOBL-63 "No related decisions"
  4: [(302, 318, 4.0, None),                          # question sent, tool steps (4x)
      (325, 337, 2.5, None),                          # answer cites DEC-1, owner, date, link
      (606, 614, 4.0, None),                          # "Who should I ask about DEC-1?" sent
      (614, 622, 2.0, None),                          # who-to-ask answer
      (692, 712, 4.0, None),                          # "Post a decision context comment" + confirm card
      (718, 732, 3.5, None),                          # confirmed, "I've posted the decision context comment"
      (789, 793, 1.0, CLAIM_58)],                     # the posted comment on MOBL-58
  5: [(38, 40, 1.0, None),                            # Decision log table (7 decisions)   } ~7.5 s: "searchable decision log,
      (57, 60, 1.2, None),                            # search "datastore" -> DEC-1          }  with record and supersede built in"
      (75, 77.4, 1.2, None),                          # Superseded filter -> DEC-6           }
      (86.5, 88, 1.0, None),                          # Record decision modal                }
      (132, 142, 1.0, None),                          # Precedent agent profile: skill + 7 tools (~10 s, "agent tools... skill")
      (159, 165, 1.0, None)],                         # SKILL.md on GitHub ("open agent skill")
}
def run(n):
    raw = os.path.join(D, "scene-%d.raw.mp4" % n); out = os.path.join(D, "scene-%d.mp4" % n)
    parts, ins = [], []
    for i, (a, b, sp, mask) in enumerate(SEG[n]):
        f = "[0:v]trim=%.3f:%.3f,setpts=(PTS-STARTPTS)/%.3f" % (a, b, sp)
        if mask: f += ",drawbox=x=%d:y=%d:w=%d:h=%d:color=white:t=fill" % mask
        parts.append(f + ",fps=30[v%d]" % i); ins.append("[v%d]" % i)
    fc = ";".join(parts) + ";" + "".join(ins) + "concat=n=%d:v=1:a=0[o]" % len(parts)
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", raw, "-filter_complex", fc, "-map", "[o]",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", out], check=True)
    d = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out]))
    print("scene-%d.mp4 %.1fs" % (n, d))
for n in ([int(x) for x in sys.argv[1:]] or [2, 3, 4, 5]): run(n)
