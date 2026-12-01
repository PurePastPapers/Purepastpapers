import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import { sectionsFor, unitParts } from '../js/engine/examiner-report.js';

const paperId = 'EDX_1CH0_2020_NOVEMBER_1H';
const pack = JSON.parse(readFileSync(new URL(`../data/packs/gcsechem/${paperId}.json`, import.meta.url)));

test('reports follow the reviewed printed part when the source tariff label differs', () => {
  const first = pack.questions.find((question) => question.question_id === `${paperId}_Q07_U02`);
  const corrected = pack.questions.find((question) => question.question_id === `${paperId}_Q07_U03`);
  assert.deepEqual(unitParts(first), ['(a)(ii)']);
  assert.deepEqual(unitParts(corrected), ['(b)']);
  const report = { paper_id: paperId, sections: [
    { id: 'a-ii', targets: [{ q: '7', part: '(a)(ii)' }] },
    { id: 'b', targets: [{ q: '7', part: '(b)' }] },
  ] };
  assert.deepEqual(sectionsFor(first, report).matches.map(({ section }) => section.id), ['a-ii']);
  assert.deepEqual(sectionsFor(corrected, report).matches.map(({ section }) => section.id), ['b']);
});

test('linked and nested tariff parts retain their existing matching scope', () => {
  assert.deepEqual(unitParts({ part_label: '(b)(i)–(ii)', provenance: { original_parts: ['(b)(i)', '(b)(ii)'] } }), ['(b)(i)', '(b)(ii)']);
  assert.deepEqual(unitParts({ part_label: '(b)', provenance: { original_parts: ['(b)(i)'] } }), ['(b)(i)']);
});
