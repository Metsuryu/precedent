# Precedent demo — screen shot list (scenes 2–5)

Scenes 1 and 6 are slides (already rendered). Scenes 2–5 are screen recordings made on the box display
with `scripts/record-screen.sh`; `scripts/assemble-video.py` puts them under the voice-over.
Site: `https://one-atlas-uyme.atlassian.net` (development install, seeded "Lumen Freight" data). Use the signed-in
bot account (mariocannistra-work-2b2q31@mail.grokbot.com). **Never show secrets, API tokens or install-link admin pages.**

## Voice-over (edge-tts en-US-AndrewNeural), per scene
| Scene | VO length | Clip: min (= VO+1 s) | Clip: hard max | Output |
|---|---|---|---|---|
| 2 Capture in Confluence | 18.4 s | 19.5 s | 28 s | `docs/video/clips/scene-2.mp4` |
| 3 Warning on the Jira issue | 26.5 s | 27.5 s | 36 s | `docs/video/clips/scene-3.mp4` |
| 4 Ask Rovo | 23.3 s | 24.5 s | 50 s | `docs/video/clips/scene-4.mp4` |
| 5 Decision log + reuse | 21.0 s | 22 s | 32 s | `docs/video/clips/scene-5.mp4` |

The VO starts 0.4 s into each scene, so begin each clip on the already-loaded page. A clip shorter than the VO holds its
last frame; a clip longer than its max is rejected by the assembler. Total video must stay < 2:58 (draft with placeholders = ~1:58).
Scene 4 gets the largest max because Rovo answers take ~10 s each: record real waits, or cut to the answer once it appears.
If the VO text or voice changes, re-run `scripts/render-vo.sh` and re-read the lengths above (`ffprobe` the wavs).

## Recording mechanics
```
export DISPLAY=:1                      # the display the browser actually runs on (VNC display; check with `xdpyinfo`)
scripts/record-screen.sh start docs/video/clips/scene-3.mp4
#   ... browser steps ...
scripts/record-screen.sh stop          # prints the saved duration; check it is within min..max above
```
- Display is 1920x1200; the assembler letterboxes to 1920x1080 (dark side bars). For a tighter result make the browser window
  1920x1080 at top-left and record `RECORD_SIZE=1920x1080 scripts/record-screen.sh start ...`.
- Browser zoom 110–125 %, bookmarks bar hidden, notifications closed, same Jira theme for all shots. Keep the URL bar visible.
- Move the mouse deliberately; pause ~1 s on each result before the next click. No typing speed tricks needed: paste prompts instantly.
- Verify each clip: `ffprobe -show_entries format=duration clip.mp4` and grab a mid frame (not black).
- Then: `python3 scripts/assemble-video.py` (writes `docs/video/out/precedent-demo.mp4` when all four clips exist; else a draft).

## Pre-flight (once, before recording scene 2)
1. Jira → Apps → Decision log (`https://one-atlas-uyme.atlassian.net/jira/apps`): shows DEC-1…DEC-10. If not, `scripts/dev.sh list`; delete smoke-test
   decisions or re-seed (`scripts/dev.sh reset-decisions`, `seed`) so ids match this list. Expected: DEC-8 "Superseded by DEC-9".
2. Open `https://one-atlas-uyme.atlassian.net/browse/MOBL-58` and refresh once (warms the cache). The Precedent panel must show **Possible contradiction: DEC-1**.
   If the panel is not visible, open it from the issue's **Apps** button (seen on the fresh-site test, 2026-12-01).
3. **Delete any earlier "Decision context (Precedent)" comments on MOBL-58**, so the scene-4 comment is the only one.
4. `https://one-atlas-uyme.atlassian.net/browse/MOBL-63` must show "No related decisions".
5. Rovo: confirm agent **Precedent** answers a test prompt within ~10 s. If the Rovo side panel inside Jira is blank, use
   `https://home.atlassian.com` → **Agents** → **Precedent** for scene 4 (worked on the fresh site 2026-12-01) and paste the issue key MOBL-58 into prompts.
6. The Confluence page must be editable by the signed-in user (human-authored claim page, 2026-11-05 path).
7. Rovo Studio lists Precedent's tools (MCP connected app) for scene 5.
8. Note: DEMO.md calls the page "Platform ADRs"; the real seeded page is **"Engineering decision log (Precedent demo)"** (space EO, page 3178497).
   Showing that title on screen is fine; VO doesn't name the page.

## Scene 2 — Capture in Confluence (VO 18.4 s; clip 19.5–28 s) → `clips/scene-2.mp4`
URL: `https://one-atlas-uyme.atlassian.net/wiki/spaces/EO/pages/3178497/Engineering+decision+log+Precedent+demo`
1. Start recording with the page loaded at the top (≈ 1 s still).
2. Slowly scroll to show the **Decision record** macro cards, DEC-1 "No new datastores without an approved ADR" fully visible
   (owner Priya Raman, date, tags, rules-out terms) — ~6 s.
3. Click the pencil (Edit), click the DEC-1 macro, click **Edit** on the macro bubble → macro config panel with fields
   (Title, Decision, Rationale, Owner, tags, rules-out) — hold ~5 s. Do **not** change or publish anything: press **Close/Cancel** then **Close** the editor (discard).
4. Stop. (End on the page view.)

## Scene 3 — Warning on the Jira issue (VO 26.5 s; clip 27.5–36 s) → `clips/scene-3.mp4`
URL: `https://one-atlas-uyme.atlassian.net/browse/MOBL-58` ("Add Redis cache for search")
1. Start with the issue open, URL bar visible (≈ 1 s). Panel visible (or Apps button → **Precedent**).
2. Hold on the warning banner **Possible contradiction: DEC-1** with why-it-matched, owner, date, source link; scroll slightly to show related DEC-3 — ~10 s.
3. Click the source link → Confluence page opens (≈ 3 s on it; it is a new tab, or use Back).
4. Navigate to `https://one-atlas-uyme.atlassian.net/browse/MOBL-63` ("footer year"): panel → **No related decisions** — hold ~5 s.
5. Stop.

## Scene 4 — Ask Rovo (VO 23.3 s; clip 24.5–50 s) → `clips/scene-4.mp4`
Primary: `https://home.atlassian.com` → **Agents** → **Precedent** (or Jira top bar Rovo chat → Agents → Precedent, if the panel renders).
Prompts (paste each; wait for the answer; ~1.5 s pause on each answer):
1. `Does MOBL-58 contradict any past decisions?` → answer cites DEC-1 with owner, date, link.
2. `Who should I ask about DEC-1?` → who-to-ask (page owner/contributors/teams via Teamwork Graph; if TWG is unavailable the answer falls back to the recorded owner — acceptable, VO says "reads the Teamwork Graph"; if the answer says unavailable, still keep, or retake).
3. `Post a decision context comment on MOBL-58` → agent asks to confirm → reply `Yes, post it`. Then cut to `https://one-atlas-uyme.atlassian.net/browse/MOBL-58` → comment **"Decision context (Precedent)"** with yellow warning panel citing DEC-1 — hold ~3 s.
4. Optional if over the max: `Record a decision: Search uses the existing Postgres full-text index` → confirm → "Recorded decision". (Cut first if long. If recorded, delete/supersede afterwards so scene 5 ids still match.)
If the total of real waits exceeds 50 s, stop recording while Rovo thinks and start a new take right at the answer, then join with `ffmpeg -f concat` into `scene-4.mp4`.

## Scene 5 — Decision log + reuse (VO 21.0 s; clip 22–32 s) → `clips/scene-5.mp4`
1. Jira → top nav **Apps** → **Decision log** (`https://one-atlas-uyme.atlassian.net/jira/apps` → Decision log). Hold on counts + table ~3 s.
2. Search box: type `datastore` → **Search** (~2 s). **Clear**. Status select → **Superseded** → DEC-8 "Superseded by DEC-9" (verify on the day) ~3 s. **Clear**.
3. Click **Record decision** → modal shows (~2 s) → **Cancel** (do not save).
4. Rovo Studio (Atlassian admin/Home → Rovo Studio → Agents/Skills or the Precedent agent's tools): show Precedent's tools (MCP `precedent-mcp` connected app) ~4 s.
5. New tab `https://github.com/Metsuryu/precedent/blob/main/skills/decision-check/SKILL.md` — hold ~3 s (open skill; public repo).
6. Stop.

## After recording
`python3 scripts/assemble-video.py` → `docs/video/out/precedent-demo.mp4` (<178 s, burned-in captions, `out/captions.srt` for soft captions).
Extract 4–5 frames (`ffmpeg -ss T -i out.mp4 -frames:v 1`) to check nothing sensitive is on screen, then send Mario the file for approval.
Upload target for Codegeist 2026: **YouTube only** (see rules in the Devpost page; Vimeo is not accepted for 2026) — public, not "private/unlisted".
