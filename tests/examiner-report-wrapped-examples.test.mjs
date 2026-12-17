import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { reportPanel } from '../js/data/examiner-reports.js';
import { sectionsFor } from '../js/engine/examiner-report.js';

const paperId = 'EDX_9BN0_2023_JUNE_03';
const load = kind => JSON.parse(readFileSync(new URL(`../data/${kind}/biology/${paperId}.json`, import.meta.url)));
const report = load('reports');
const pack = load('packs');

for (const [suffix, sectionId, start, page, sentenceEnd, fragment] of [
  ['Q06_U02', 's21', 35, 39, 'gene mutation that gained the mark.', 'mark.'],
  ['Q08_U01', 's29', 55, 56, 'next example for a clue.', 'clue.'],
  ['Q08_U02', 's30', 57, 57, 'decide on your behalf.', 'on your behalf.'],
]) {
  test(`9BN0/03 June 2023 ${suffix} keeps the wrapped line inside its example`, () => {
    assert.equal(report.source_sha256, '0650799d4f1b2b644e94de8615988ee6df7b0aecc16a1b611c317dffc1d71f5d');
    const key = paperId + '_' + suffix;
    const unit = pack.questions.find(q => q.question_id === key);
    const { matches } = sectionsFor(unit, report);
    const { section } = matches.find(m => m.relation === 'own' && m.section.id === sectionId);
    assert.equal(section.paras.filter(p => p.k === 'ex' && p.t.endsWith(sentenceEnd)).length, 1);
    assert.ok(!section.paras.some(p => p.t.trim() === fragment));
    for (const view of ['question', 'scheme']) {
      const rendered = String(reportPanel({ key, units: [unit], paper: pack.papers[0], view, verifiedReport: report }));
      const examples = rendered.match(/<details class="er-ex">[\s\S]*?<\/details>/)?.[0];
      assert.ok(examples?.includes(sentenceEnd + '</li>'));
      assert.ok(examples.includes(`#page=${page}"`));
      const visible = rendered.replace(examples, '');
      assert.ok(visible.includes(`#page=${start}"`));
      assert.ok(!visible.includes('>' + fragment + '<'));
      assert.ok(!visible.includes(sentenceEnd));
    }
  });
}

test('9BN0/03 June 2022 Q4 keeps ligatures and line references in the examples', () => {
  const verifiedReport = JSON.parse(readFileSync(new URL('../data/reports/biology/EDX_9BN0_2022_JUNE_03.json', import.meta.url)));
  assert.equal(verifiedReport.source_sha256, '3f50eb65f39e53b599afdf4ff74249fb8c9b52bbc8889e41048c5a9260d69c6d');
  for (const [id, endings] of [
    ['s16', ['three signiﬁcant ﬁgures.']],
    ['s22', ['MP3 – line ﬁve and MP4 – last two lines.']],
    ['s18', ['MP2 lines 4 to 7.', 'measure the diameters.', 'MP4 – lines 11 and 12.']],
  ]) {
    const { paras } = verifiedReport.sections.find(section => section.id === id);
    assert.equal(paras.filter(p => p.k === 'p').length, 1);
    for (const ending of endings) {
      assert.equal(paras.filter(p => p.k === 'ex' && p.t.endsWith(ending)).length, 1, ending);
    }
  }
});

test('9BN0/03 June 2018 Q7(b) keeps the continuation after e.g. inside the page 57 tip', () => {
  const file = 'biology/EDX_9BN0_2018_JUNE_03.json';
  const report = JSON.parse(readFileSync(new URL('../data/reports/' + file, import.meta.url)));
  const pack = JSON.parse(readFileSync(new URL('../data/packs/' + file, import.meta.url)));
  const unit = pack.questions.find(item => item.question_id.endsWith('_Q07_U02'));
  const key = unit.question_id;
  const { matches } = sectionsFor(unit, report);
  const section = matches.find(({ section }) => section.id === 's24').section;
  assert.ok(section.paras.some(p => p.k === 'tip' && p.t.endsWith('e.g. for sodium ions.')));
  assert.ok(!section.paras.some(p => p.t === 'for sodium ions.'));
  for (const view of ['question', 'scheme']) {
    const panel = String(reportPanel({ key, units: [unit], paper: pack.papers[0], view, verifiedReport: report }));
    assert.match(panel, /<p class="er-tip"><strong>Examiner tip<\/strong> [^<]+e\.g\. for sodium ions\.<\/p>/);
    assert.ok(!panel.includes('>for sodium ions.<'));
  }
});


test('June 2018 Biology preserves the printed tip roles and page 25 value', () => {
  const path = '../data/reports/biology/EDX_9BN0_2018_JUNE_03.json';
  const report = JSON.parse(readFileSync(new URL(path, import.meta.url)));
  const tipAt = (sectionId, phrase) => {
    const section = report.sections.find(item => item.id === sectionId);
    assert.equal(section.paras.filter(para => para.k === 'tip' && para.t.includes(phrase)).length, 1);
  };
  tipAt('s2', 'Make sure the answer fully targets the question being asked.');
  tipAt('s3', 'Be aware that similar and same are not the equivalents.');
  tipAt('s9', 'the actual value (@ 0.786).');
  const section = report.sections.find(item => item.id === 's9');
  assert.ok(!section.paras.some(para => para.t === '0.786).'));
  assert.equal(report.sections.flatMap(section => section.paras).filter(para => para.k === 'tip').length, 23);
});
