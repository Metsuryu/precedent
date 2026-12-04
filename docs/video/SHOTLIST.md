# Precedent demo — screen shot list (scenes 2–5)

Raw browser recordings are cut into clips by `python3 scripts/edit-clips.py` (segment table inside).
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
| 5 Decision log + reuse | 22.2 s | 23 s | 32 s | `docs/video/clips/scene-5.mp4` |

The VO starts 0.4 s into each scene, so begin each clip on the already-loaded page. A clip shorter than the VO holds its
last frame. A clip longer than its max is fitted automatically: still stretches ≥1.5 s (Rovo thinking, slow clicks) are cut to 1 s, then it is sped up (≤4x), then the end is trimmed (warned). So record at natural agent speed; just pause ~2 s on each result so it survives the cut. Total video must stay < 2:58 (draft with placeholders = 1:59).
Scene 4 gets the largest max because Rovo answers take 40–60 s each; the waits are cut automatically (a blank/static panel = freeze).
If the VO text or voice changes, re-run `scripts/render-vo.sh` and re-read the lengths above (`ffprobe` the wavs).

## Recording mechanics
```
# display auto-detected = the box Chrome's X display (currently :2, 1920x1200; computer-use screenshots are the same frame at 1280x800)
scripts/record-screen.sh start docs/video/clips/scene-3.mp4
#   ... browser steps ...
scripts/record-screen.sh stop          # prints the saved duration; check it is within min..max above
```
- Records 1920x1160 (taskbar cropped); the assembler letterboxes to 1920x1080 (thin side bars). Chrome maximized, zoom 100% is fine (≈125% looks better if the layout allows).
- Browser zoom 110–125 %, bookmarks bar hidden, notifications closed, same Jira theme for all shots. Keep the URL bar visible.
- Move the mouse deliberately; pause ~1 s on each result before the next click. No typing speed tricks needed: paste prompts instantly.
- Verify each clip: `ffprobe -show_entries format=duration clip.mp4` and grab a mid frame (not black).
- Then: `python3 scripts/assemble-video.py` (writes `docs/video/out/precedent-demo.mp4` when all four clips exist; else a draft).

## Pre-flight (once, before recording scene 2)
1. Jira → Apps → Decision log (`https://one-atlas-uyme.atlassian.net/jira/apps`): shows DEC-1…DEC-7 only, DEC-6 "Superseded by DEC-7" (cleaned 2026-12-04). If extra
   decisions appear (e.g. from scene 4 retakes), remove them with `scripts/dev.sh delete DEC-n` (Jira/Rovo-sourced only), check with `scripts/dev.sh status`.
2. Open `https://one-atlas-uyme.atlassian.net/browse/MOBL-58` and refresh once (warms the cache). The Precedent panel must show **May contradict 1 past decision**, DEC-1 possible contradiction, DEC-3 and DEC-7 related.
   The panel also shows a **"Demo: claim the decision page"** banner with a **Claim demo page** button: do not click it; scroll past it / keep it out of focus.
   If the panel is not visible, open it from the issue's **Apps** button (seen on the fresh-site test, 2026-12-01).
3. **Delete any earlier "Decision context (Precedent)" comments on MOBL-58**, so the scene-4 comment is the only one.
4. `https://one-atlas-uyme.atlassian.net/browse/MOBL-63` must show "No related decisions".
5. Rovo: use the in-Jira panel on MOBL-58 (**Ask Rovo** button, right side; blank for 8–15 s, then renders) and pick agent **Precedent**.
   Do NOT use home.atlassian.com Agents: on this account it points at a different org/site and answers "404 couldn't find MOBL-58".
6. The Confluence page must be editable by the signed-in user (human-authored claim page, 2026-11-05 path).
7. Precedent agent profile shows **Tools** (7) and **Skills: precedent: Decision Check** for scene 5.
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

## Scene 4 — Ask Rovo (VO 23.3 s; clip 24.5–50 s after auto-fit) → `clips/scene-4.mp4`
On `https://one-atlas-uyme.atlassian.net/browse/MOBL-58` → **Ask Rovo** (right panel) → agent **Precedent**. Start recording once the panel has rendered.
Prompts (paste each; wait for the answer; ~1.5 s pause on each answer):
1. `Does MOBL-58 contradict any past decisions?` → answer cites DEC-1 with owner, date, link.
2. `Who should I ask about DEC-1?` → who-to-ask (page owner/contributors/teams via Teamwork Graph; if TWG is unavailable the answer falls back to the recorded owner — acceptable, VO says "reads the Teamwork Graph"; if the answer says unavailable, still keep, or retake).
3. `Post a decision context comment on MOBL-58` → agent asks to confirm → reply `Yes, post it`. Then cut to `https://one-atlas-uyme.atlassian.net/browse/MOBL-58` → comment **"Decision context (Precedent)"** with yellow warning panel citing DEC-1 — hold ~3 s.
4. Skip `Record a decision` (it would add DEC-8 and the VO only mentions it). If you do record it, `scripts/dev.sh delete DEC-8` afterwards.
One continuous take is fine: static Rovo waits are cut automatically. Several takes can be joined with `ffmpeg -f concat` into `scene-4.mp4`.
After scene 4, delete the new "Decision context (Precedent)" comment only if a retake is needed.

## Scene 5 — Decision log + reuse (VO 22.2 s; clip 23–32 s) → `clips/scene-5.mp4`
1. Jira → top nav **Apps** → **Decision log** (`https://one-atlas-uyme.atlassian.net/jira/apps` → Decision log). Hold on counts + table ~3 s.
2. Search box: type `datastore` → **Search** (~2 s). **Clear**. Status select → **Superseded** → DEC-6 "Superseded by DEC-7" ~3 s. **Clear**.
3. Click **Record decision** → modal shows (~2 s) → **Cancel** (do not save).
4. Precedent agent profile (Rovo panel → agent name → View agent/profile): show the **Tools** list (7 tools) and **Skills: precedent: Decision Check** ~4 s. (No MCP wording appears on screen; the VO mentions the MCP server only as packaging.)
5. New tab `https://github.com/Metsuryu/precedent/blob/main/skills/decision-check/SKILL.md` — hold ~3 s (open skill; public repo).
6. Stop.

## After recording
`python3 scripts/assemble-video.py` → `docs/video/out/precedent-demo.mp4` (<178 s, burned-in captions, `out/captions.srt` for soft captions).
Extract 4–5 frames (`ffmpeg -ss T -i out.mp4 -frames:v 1`) to check nothing sensitive is on screen, then send Mario the file for approval.
Upload target for Codegeist 2026: **YouTube only** (see rules in the Devpost page; Vimeo is not accepted for 2026) — public, not "private/unlisted".
