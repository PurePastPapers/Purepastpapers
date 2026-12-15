// Check the exact report changes in the working tree against the pinned source.
// Requires the baseline commit locally. No PDFs or browser screenshots are written.
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import { reportPanel } from '../../../js/data/examiner-reports.js';
import { sectionsFor } from '../../../js/engine/examiner-report.js';
import { esc } from '../../../js/core/dom.js';

const load = path => JSON.parse(readFileSync(path));
const proof = load(new URL('./report-joins.json', import.meta.url));
const packed = load('data/packs/index.json').packs.filter(p => p.enabled !== false);
const digest = bytes => createHash('sha256').update(bytes).digest('hex');
const sampled = new Set();
const other = new Set();
let count = 0;
assert.equal(proof.baseline, '2261aef5153f4a1741d1eac4a62526f9ad67f8d1');
for (const record of proof.reports) {
  const { paper_id: pid, path, source_sha256, joins } = record;
  assert.match(path, /^data\/reports\/[a-z0-9_-]+\/[A-Z0-9_]+\.json$/);
  const before = execFileSync('git', ['show', proof.baseline + ':' + path], { maxBuffer: 16 * 1024 * 1024 });
  const after = readFileSync(path);
  assert.equal(digest(before), record.before);
  assert.equal(digest(after), record.after);
  const old = JSON.parse(before);
  const revised = JSON.parse(after);
  assert.equal(old.source_sha256, source_sha256);
  assert.equal(old.paper_id, pid);
  const files = packed.filter(p => p.file.endsWith('/' + pid + '.json'));
  assert.equal(files.length, 1);
  const pack = load('data/packs/' + files[0].file);
  const questions = new Map(pack.questions.map(q => [q.question_id, q]));
  const paper = pack.papers.find(p => p.paper_id === pid);
  // Descending paragraph indices keep the recorded positions stable during splicing.
  for (const [sectionId, i, page, first, last, inside, outside] of joins) {
    const section = old.sections.find(s => s.id === sectionId);
    assert.ok(section.pages.includes(page));
    assert.ok(Math.abs(first[0] - last[0]) <= 2 && last[1] - first[3] >= -6 && last[1] - first[3] <= 16);
    const [lead, tail] = section.paras.slice(i, i + 2);
    assert.equal(lead.k, 'ex');
    assert.equal(tail.k, 'p');
    assert.deepEqual(Object.keys(tail).sort(), ['k', 't']);
    assert.ok(tail.t.length < 25);
    lead.t += ' ' + tail.t;
    section.paras.splice(i + 1, 1);
    count++;
    inside.forEach(id => sampled.add(id));
    outside.forEach(id => other.add(id));
    for (const key of [...inside, ...outside]) {
      const unit = questions.get(key);
      assert.ok(sectionsFor(unit, revised).matches.some(m => m.section.id === sectionId), key);
      const html = String(reportPanel({ key, units: [unit], paper, verifiedReport: revised }));
      const examples = html.match(/<details class="er-ex">[\s\S]*?<\/details>/g) || [];
      assert.ok(examples.some(block => block.includes(esc(lead.t))), key);
    }
  }
  // This source line begins with an en dash. The old parser consumed it as a bullet.
  if (record.dashContinuation) {
    const { section, index, question_id: key, page } = record.dashContinuation;
    const block = old.sections.find(s => s.id === section);
    assert.ok(block.pages.includes(page));
    const [lead, tail] = block.paras.slice(index, index + 2);
    assert.equal(lead.k, 'ex');
    assert.match(lead.t, /MP3$/);
    assert.equal(tail.k, 'li');
    assert.equal(tail.t, 'line ﬁve and MP4 – last two lines.');
    lead.t += ' – ' + tail.t;
    block.paras.splice(index + 1, 1);
    const html = String(reportPanel({ key, units: [questions.get(key)], paper, verifiedReport: revised }));
    assert.ok(html.match(/<details class="er-ex">[\s\S]*?<\/details>/g).some(part => part.includes(esc(lead.t))));
    sampled.add(key);
    count++;
  }
  // This also rejects changes to URLs, targets, source pages, assets and other text.
  assert.deepEqual(old, revised, pid);
}
assert.ok(![...sampled].some(id => other.has(id)));
console.log({ reports: proof.reports.length, joins: count, sampled: sampled.size, other: other.size });
