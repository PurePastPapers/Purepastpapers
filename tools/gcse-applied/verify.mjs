import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { validateBundle } from '../../js/data/schema.js';
import { createSpecIndex } from '../../js/engine/spec-index.js';
import { canSitPaper } from '../../js/engine/paper-choice.js';
import { practiceAvailability } from '../../js/engine/practice-modes.js';
import { assessmentResourceLinks } from '../../js/ui/assessment-resources.js';

const read = file => JSON.parse(readFileSync(new URL('../../data/'+file, import.meta.url)));
const path = 'imports/gcse-applied/';
const registry = read(path+'registry-fragment.json');
const source = read(path+'source-inventory.json');
const coverage = read(path+'coverage.json');
const existing = new Set(read('subjects.json').map(subject => subject.subject_id));
const allowed = new Set(['www.aqa.org.uk','filestore.aqa.org.uk','cdn.sanity.io','www.ocr.org.uk']);
const spec = createSpecIndex();
assert.deepEqual(registry.packs,[]);
assert.deepEqual(registry.reports,{});
let paired = 0;
let samples = 0;

for (const subject of registry.subjects) {
  const sid = subject.subject_id;
  const code = subject.spec_code;
  assert(!existing.has(sid),sid);
  spec.add(read('specs/'+sid+'.json'));
  const papers = read('papers/'+sid+'.json');
  const questions = read('questions/'+sid+'.json');
  assert.deepEqual(questions,[]);
  assert.deepEqual(practiceAvailability(subject,[]).modes,[]);
  const manifest = new Map(source[code].papers.map(row => [row.paper_id,row]));
  const rows = new Map(coverage[code].papers.map(row => [row.paper_id,row]));
  assert.equal(rows.size,manifest.size);
  assert.equal(papers.length,[...rows.values()].filter(row => row.status==='verified_pdf_pair').length);
  assert(papers.every(paper => paper.resources_only && !canSitPaper(paper,{hasQuestions:false,hasPaperPdf:true})));
  for (const paper of papers) {
    const row = manifest.get(paper.paper_id);
    assert.equal(paper.official_paper_code,row.official_paper_code);
    assert.equal(paper.year,row.year);
    assert.deepEqual(paper.question_ids,[]);
    for (const [field, role] of [
      ['full_paper_pdf_url','question_paper'],
      ['full_mark_scheme_pdf_url','mark_scheme'],
      ['examiner_report_url','examiner_report'],
    ]) {
      if (!paper[field]) continue;
      const url = new URL(paper[field]);
      assert.equal(url.protocol,'https:');
      assert(allowed.has(url.hostname),url.hostname);
      url.hash = '';
      assert.equal(url.href,row.documents[role].url);
    }
    const resources = paper.assessment_resources || [];
    if (paper.paper_id==='OCR_J203_2022_JUNE_02') {
      assert.equal(resources.length,1);
      assert.equal(resources[0].url,row.documents.erratum.url);
      assert.match(assessmentResourceLinks(paper).join(''),/Official correction/);
    }
    assert(!resources.some(resource => !allowed.has(new URL(resource.url).hostname)));
    paired++;
    samples += Number(paper.is_official_sample);
  }
  const issues = validateBundle({subject,papers,questions,questionsById:new Map()},spec);
  assert.deepEqual(issues.filter(issue => issue.level==='error'),[],sid);
}
console.log(`${registry.subjects.length} additive resource registrations, ${paired} matched official PDF pairs (${samples} specimens), zero scored records.`);
