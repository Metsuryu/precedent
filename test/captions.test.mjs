import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { parseScenes, chunk, buildSrt, ts } from '../scripts/make-captions.mjs';

const md = readFileSync(new URL('../docs/DEMO.md', import.meta.url), 'utf8');

test('DEMO.md has six scenes with VO, contiguous and under 3:00', () => {
  const s = parseScenes(md);
  assert.equal(s.length, 6);
  for (let i = 1; i < s.length; i++) assert.equal(s[i].start, s[i - 1].end);
  assert.ok(s.at(-1).end <= 180);
  for (const sc of s) assert.ok(sc.text.length > 50 && !sc.text.includes('**'));
});

test('chunks keep all words and stay short', () => {
  const t = 'One two three, four five six seven eight nine ten eleven twelve thirteen fourteen. Done here.';
  const c = chunk(t);
  assert.equal(c.join(' '), t);
  for (const x of c) assert.ok(x.split(' ').length <= 14);
});

test('SRT cues are ordered and inside scene windows', () => {
  const s = parseScenes(md);
  const srt = buildSrt(s);
  const times = [...srt.matchAll(/(\d\d):(\d\d):(\d\d),(\d{3}) --> (\d\d):(\d\d):(\d\d),(\d{3})/g)]
    .map((m) => [+m[2] * 60 + +m[3] + +m[4] / 1000, +m[6] * 60 + +m[7] + +m[8] / 1000]);
  assert.ok(times.length >= 20);
  for (let i = 0; i < times.length; i++) {
    assert.ok(times[i][1] > times[i][0]);
    if (i) assert.ok(times[i][0] >= times[i - 1][1]);
  }
  assert.ok(times.at(-1)[1] <= s.at(-1).end);
  assert.equal(ts(61.5), '00:01:01,500');
});
