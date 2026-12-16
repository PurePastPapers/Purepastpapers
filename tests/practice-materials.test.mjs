import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { assessmentResourceLinks, practiceFormulaeLinks, practiceReferencePanel } from '../js/ui/assessment-resources.js';
import { prepareTestPdf } from '../js/engine/test-pdf-content.js';

const get = path => JSON.parse(readFileSync(new URL('../data/' + path, import.meta.url)));
const item = (kind, label = kind) => ({ kind, label, url: 'https://exam.example/' + kind + '.pdf' });
const review = [item('listening_transcript'), item('transcript'), item('examiner_report')];

test('the two transcript formats and examiner reports are reserved for marking', () => {
  const p = { assessment_resources: [item('listening_audio'), ...review] };
  const live = assessmentResourceLinks(p).join('');
  assert.match(live, /listening_audio/);
  assert.doesNotMatch(live, /transcript|examiner_report/);
  const marking = assessmentResourceLinks(p, { review: true }).join('');
  for (const resource of review) assert.ok(marking.includes(resource.url));
  assert.doesNotMatch(marking, /listening_audio/);
});

test('a question can use its paper’s reference sheets without duplicate links or extra marks', () => {
  for (const [sid, kind] of [
    ['AQA_GCSE_PHYS_8463', 'equations_sheet'], ['AQA_GCSE_CHEM_8462', 'periodic_table'],
    ['AQA_GCSE_COMBSCI_8465', 'data_booklet'], ['EDX_GCSE_BUS_1BS0', 'source_booklet'],
  ]) {
    const p = sid === 'EDX_GCSE_BUS_1BS0' ? get('packs/gcsebus/EDX_1BS0_2025_JUNE_P1.json').papers[0]
      : get('papers/' + sid + '.json').find(p => p.assessment_resources?.some(r => r.kind === kind));
    const resource = p.assessment_resources.find(r => r.kind === kind);
    const questions = [{ paper_id: p.paper_id }];
    const result = String(practiceFormulaeLinks([p, p])) + String(practiceReferencePanel([p, p], { questions }));
    assert.equal(result.split(resource.url).length, 2, p.paper_id);
  }
});

test('exported questions get reference sheets, with transcripts and examiner reports only in the marking document', async () => {
  const sheet = item('science_sheet'), source = item('source_booklet');
  const report = item('pdf', 'Official examiner report (whole paper)');
  const paper = { paper_id: 'paper', title: 'Official paper', assessment_resources: [sheet, ...review] };
  const question = {
    paper_id: 'paper', question_id: 'one', question_number: '1', marks: 1,
    content: { question_html: '<p>Task</p>', mark_scheme_html: '<p>Scheme</p>' },
    context: { official_resources: [source, report, review[1]] },
  };
  const selection = { version: 1, title: 'References', totalMarks: 1,
    groups: [{ number: 1, parts: [{ id: 'one', reference: 'Q1', maxMarks: 1 }] }] };
  const pdf = await prepareTestPdf(selection, new Map([['one', { question, paper }]]), { kind: 'combined' });
  const links = groups => groups.flatMap(g => g.blocks).filter(b => b.type === 'link').map(b => b.url);
  assert.deepEqual(links(pdf.combined.questionGroups).sort(), [sheet.url, source.url].sort());
  const scheme = links(pdf.combined.schemeGroups);
  assert.ok(scheme.includes(report.url));
  assert.ok(scheme.includes(review[1].url));
  assert.equal(new Set(scheme).size, scheme.length);
  assert.equal(pdf.canExportQuestions, true);
  assert.equal(pdf.combined.totalMarks, 1);
});
