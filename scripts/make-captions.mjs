#!/usr/bin/env node
// Generates per-scene VO text files and an SRT caption track from docs/DEMO.md.
// Usage: node scripts/make-captions.mjs  (writes docs/video/vo/scene-N.txt and docs/video/captions.srt)
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

export function parseScenes(md) {
  const scenes = [];
  const parts = md.split(/^### /m).slice(1);
  for (const p of parts) {
    const head = p.split('\n')[0];
    const m = head.match(/^(\d+)\.\s+(.+?)\s+—\s+(\d+):(\d\d)–(\d+):(\d\d)/);
    if (!m) continue;
    const vo = p.match(/\*\*VO:\*\*\s*"([\s\S]*?)"\s*(?:\n\n|\n###|$)/);
    if (!vo) continue;
    scenes.push({
      n: Number(m[1]), title: m[2],
      start: Number(m[3]) * 60 + Number(m[4]), end: Number(m[5]) * 60 + Number(m[6]),
      text: vo[1].replace(/\s+/g, ' ').trim(),
    });
  }
  return scenes;
}

// Split into caption chunks: sentences, then long sentences at commas/colons, max ~12 words.
export function chunk(text, maxWords = 12) {
  const sentences = text.match(/[^.!?]+[.!?]+["']?|[^.!?]+$/g).map((s) => s.trim()).filter(Boolean);
  const out = [];
  for (const s of sentences) {
    const words = s.split(' ');
    if (words.length <= maxWords) { out.push(s); continue; }
    let cur = [];
    for (const w of words) {
      cur.push(w);
      if (cur.length >= 5 && /[,:;]$/.test(w) || cur.length >= maxWords) { out.push(cur.join(' ')); cur = []; }
    }
    if (cur.length) {
      if (cur.length < 3 && out.length) out[out.length - 1] += ' ' + cur.join(' ');
      else out.push(cur.join(' '));
    }
  }
  return out;
}

export function ts(sec) {
  const ms = Math.round(sec * 1000);
  const h = Math.floor(ms / 3600000), m = Math.floor(ms / 60000) % 60, s = Math.floor(ms / 1000) % 60, r = ms % 1000;
  const p = (x, n = 2) => String(x).padStart(n, '0');
  return p(h) + ':' + p(m) + ':' + p(s) + ',' + p(r, 3);
}

// Timing: chunks spread across each scene window proportionally to word count (≈ VO pace).
export function buildSrt(scenes) {
  const cues = [];
  for (const sc of scenes) {
    const chunks = chunk(sc.text);
    const total = chunks.reduce((a, c) => a + c.split(' ').length, 0);
    const lead = 0.3, span = sc.end - sc.start - lead - 0.2;
    let t = sc.start + lead;
    for (const c of chunks) {
      const d = span * c.split(' ').length / total;
      cues.push({ from: t, to: t + d - 0.05, text: c });
      t += d;
    }
  }
  return cues.map((c, i) => (i + 1) + '\n' + ts(c.from) + ' --> ' + ts(c.to) + '\n' + c.text + '\n').join('\n');
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const root = join(dirname(fileURLToPath(import.meta.url)), '..');
  const scenes = parseScenes(readFileSync(join(root, 'docs/DEMO.md'), 'utf8'));
  // Optional retime: --timeline FILE.json = [{n, start, end}] in seconds (written by assemble-video.py
  // from the real VO durations); overrides the nominal DEMO.md windows. Also --out FILE for the SRT path.
  const arg = (k) => { const i = process.argv.indexOf(k); return i > 0 ? process.argv[i + 1] : null; };
  const tl = arg('--timeline');
  if (tl) {
    const t = JSON.parse(readFileSync(tl, 'utf8'));
    for (const sc of scenes) { const w = t.find((x) => x.n === sc.n); if (w) { sc.start = w.start; sc.end = w.end; } }
  }
  const srtPath = arg('--out') || join(root, 'docs/video/captions.srt');
  mkdirSync(join(root, 'docs/video/vo'), { recursive: true });
  for (const sc of scenes) writeFileSync(join(root, 'docs/video/vo/scene-' + sc.n + '.txt'), sc.text + '\n');
  writeFileSync(srtPath, buildSrt(scenes));
  const words = scenes.reduce((a, s) => a + s.text.split(' ').length, 0);
  console.log(scenes.length + ' scenes, ' + words + ' words, ~' + Math.round(words / 140 * 60) + ' s at 140 wpm');
}
