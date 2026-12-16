// Replay the exact scope in the current checkout, separately from per-ID reviews.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { assessmentResourceLinks, practiceFormulaeLinks } from '../../../js/ui/assessment-resources.js';

const load = p => JSON.parse(readFileSync(p));
const source = load(new URL('./booklet.json', import.meta.url));
const { url } = source.booklet;
const subjectIds = ['EDX_ALEVEL_FMATH_9FM0', 'EDX_ALEVEL_MATH_9MA0'];
const papers = [];
function check(paper) {
  assert.ok(source.specifications[paper.spec_code], paper.paper_id);
  assert.equal(paper.board, 'Edexcel');
  assert.ok(paper.paper_id.startsWith('EDX_' + paper.spec_code + '_'));
  for (const html of [
    assessmentResourceLinks(paper), practiceFormulaeLinks([paper, paper]),
    practiceFormulaeLinks([paper, paper], { marking: true }),
  ]) {
    assert.equal(String(html).split(url).length, 2, paper.paper_id);
  }
}
for (const subject of subjectIds) {
  for (const paper of load('data/papers/' + subject + '.json')) check(paper);
}
for (const entry of load('data/packs/index.json').packs) {
  if (entry.enabled === false || !subjectIds.includes(entry.subject_id)) continue;
  for (const paper of load('data/packs/' + entry.file).papers) {
    check(paper);
    papers.push(paper);
  }
}
assert.deepEqual(papers.map(p => p.paper_id).sort(), source.packPapers);
assert.equal(String(practiceFormulaeLinks(papers)).split(url).length, 2);
console.log(papers.length, 'pack papers and both paper catalogues use the verified URL.');
