import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { readFileSync } from 'node:fs';
import { validateBundle } from '../../js/data/schema.js';
import { createSpecIndex } from '../../js/engine/spec-index.js';
import { isCompletePaper } from '../../js/engine/analytics.js';
import { sectionsFor } from '../../js/engine/examiner-report.js';
import { scopeOf, paperInScope, questionInScope } from '../../js/engine/module-routes.js';
import { canSitPaper, paperPracticeEntries } from '../../js/engine/paper-choice.js';
import { aiMarkingEvidenceGap } from '../../js/data/ai-marking-evidence.js';

const read = path => JSON.parse(readFileSync(new URL('../../data/' + path, import.meta.url)));
const fragment = path => read('imports/aqagcsehistory/' + path + '.json');
const subject = fragment('subject-registry-fragment');
const sid = subject.subject_id;
const specIndex = createSpecIndex();
specIndex.add(read('specs/' + sid + '.json'));
const papers = read('papers/' + sid + '.json');
const questions = read('questions/' + sid + '.json');
const index = fragment('pack-index-fragment');
const reports = fragment('report-index-fragment');
const stagedReport = entry => read('imports/aqagcsehistory/reports/' + entry.file.split('/').at(-1));
const sources = new Map(fragment('source-inventory').series.map(row => [row.sitting + '/' + row.option, row]));
const sourceDependent = { '1A': [1, 2, 3], '1B': [1, 2], '2A': [1], '2B': [1] };
const auditPapers = [];
const checkedOptions = new Set();
const coverage = fragment('coverage').series;
const reviews = new Map(readFileSync(new URL('topic-review.tsv', import.meta.url), 'utf8').trimEnd().split('\n').slice(1).map(line => {
  const [id, parts, fingerprint] = line.split('\t');
  return [id, { parts: parts.split('+'), fingerprint }];
}));
let reportLinks = 0;

assert.equal(index.length, new Set(index.map(entry => entry.file)).size);
assert.equal(subject.module_routes.routes['8145'].length, 240);
const options = subject.module_routes.modules.map(option => option.id);
const scopes = subject.module_routes.routes['8145'].map(route => {
  assert.deepEqual(route.modules.map(option => option.slice(0, 2)), ['1A', '1B', '2A', '2B']);
  const scope = scopeOf(subject, { levels: ['8145'], routes: { '8145': route.code } });
  assert.equal(scope.configured, true);
  assert.deepEqual([...scope.modules.get('8145')], route.modules);
  return { scope, options: new Set(route.modules) };
});
assert.deepEqual(coverage.filter(item => item.status === 'held').map(item => [item.sitting, item.option]), [
  ['NOV20', '1BB'], ['NOV21', '1BE'], ['JUN25', '2BA'],
]);
assert.match(coverage.find(item => item.sitting === 'NOV20' && item.option === '1BB').reason, /matched the exact scheme/);
for (const entry of index) {
  const pack = read('packs/' + entry.file);
  const [paper] = pack.papers;
  const catalogue = read('aqagcsehistory-assets/' + paper.paper_id + '.json');
  const option = paper.paper_code;
  const group = option.slice(0, 2);
  const month = paper.series === 'June' ? 'JUN' : 'NOV';
  const source = sources.get(month + String(paper.year).slice(-2) + '/' + option);
  assert.equal(paper.full_paper_pdf_url, source.question_paper.url);
  assert.equal(paper.full_mark_scheme_pdf_url, source.mark_scheme.url);
  assert.equal(paper.resource_booklet_pdf_url, source.insert?.url);
  checkedOptions.add(option);
  for (const route of scopes) assert.equal(paperInScope(paper, route.scope), route.options.has(option));
  assert.equal(isCompletePaper(paper), false);
  assert.equal(canSitPaper(paper, { hasQuestions: true, hasPaperPdf: true }), false);
  assert.equal(paper.available_marks, pack.questions.reduce((sum, question) => sum + question.marks, 0));
  assert.equal(paper.available_marks + paper.excluded_questions.reduce((sum, item) => sum + item.marks, 0), paper.total_marks);
  const byId = new Map(pack.questions.map(question => [question.question_id, question]));
  assert.deepEqual(paper.question_ids, [...byId.keys()]);
  assert.deepEqual(paperPracticeEntries(pack.questions, byId).map(question => question.question_id), paper.question_ids);
  assert.equal(Object.keys(catalogue.assets).length, pack.questions.length * 2);
  const reportEntry = reports[paper.paper_id];
  const report = reportEntry && stagedReport(reportEntry);
  auditPapers.push({
    paper_id: paper.paper_id, state: 'partial', board: 'AQA', level: 'GCSE', spec_code: '8145',
    paper_code: option, year: paper.year, series: paper.series, total_marks: paper.total_marks,
    question_paper: { url: source.question_paper.url }, mark_scheme: { url: source.mark_scheme.url },
    ...(source.examiner_report
      ? { examiner_report: { url: source.examiner_report.url }, report_status: report ? 'scoped_link_bundle' : 'paper_level_only' }
      : { report_status: 'unavailable', report_reason: 'No exact option or section report in the public AQA catalogue.' }),
  });
  for (const q of pack.questions) {
    assert.equal(q.option, option);
    for (const route of scopes) assert.equal(questionInScope(q, paper, route.scope), route.options.has(option));
    assert.equal(q.depends_on_question_ids?.length ?? 0, 0);
    const review = reviews.get(q.question_id);
    assert.ok(review, q.question_id);
    assert.deepEqual(q.primary_spec_points, review.parts.map(part => `AQA_HIST_8145_${option}_PART_${part}`));
    for (const id of q.primary_spec_points) assert.ok(specIndex.has(id), id);
    const fingerprint = createHash('sha256').update(JSON.stringify([q.question_id, q.preview_text, q.marks,
      q.provenance.question_source_sha256, q.provenance.scheme_source_sha256])).digest('hex');
    assert.equal(q.provenance.topic_review_fingerprint, fingerprint);
    assert.equal(review.fingerprint, fingerprint);
    assert.equal(q.provenance.reviewer_type, 'model');
    assert.equal(sourceDependent[group].includes(Number(q.question_number)), false);
    assert.equal(q.marks, q.provenance.base_marks + q.provenance.spag_marks);
    assert.equal(q.scheme_scope, 'full_question');
    assert.equal(q.scheme_question_number, q.question_number);
    assert.equal(q.provenance.question_source_url, source.question_paper.url);
    assert.equal(q.provenance.scheme_source_url, source.mark_scheme.url);
    assert.equal(aiMarkingEvidenceGap(q), 'source review, provenance or tariff incomplete');
    for (const crop of ['question_image_url', 'mark_scheme_image_url']) {
      const name = q.content[crop].split('/').at(-1);
      const image = catalogue.assets[name];
      const bytes = Buffer.from(image.base64, 'base64');
      assert.equal(bytes.subarray(8, 12).toString(), 'WEBP');
      assert.equal(image.sha256, createHash('sha256').update(bytes).digest('hex'));
    }
    if (!report) continue;
    assert.equal(report.source_url, paper.examiner_report_url);
    assert.equal(report.general.paras.length, 0);
    for (const { section } of sectionsFor(q, report).matches) {
      assert.equal(section.paras.length, 0);
      assert.equal(section.targets[0].option, option);
      assert.equal(Number(section.targets[0].q), Number(q.question_number));
      assert.ok(section.pages[0] >= 2);
      reportLinks++;
    }
  }
  papers.push(paper);
  questions.push(...pack.questions);
}
assert.deepEqual([...checkedOptions].sort(), options.slice().sort());
assert.equal(questions.length, reviews.size);
for (const [option, pageNumbers] of [['1AB', [7, 8, 8]], ['2BC', [10, 11, 12]]]) {
  const paperID = `AQA_8145_2022_JUNE_${option}`;
  const metadata = stagedReport(reports[paperID]);
  assert.deepEqual(metadata.sections.map(section => section.pages[0]), pageNumbers);
}
const questionsById = new Map(questions.map(question => [question.question_id, question]));
assert.equal(questionsById.size, questions.length);
const issues = validateBundle({ subject, papers, questions, questionsById }, specIndex);
assert.deepEqual(issues.filter(issue => issue.level === 'error'), []);
if (process.argv.includes('--qa-inventory')) console.log(JSON.stringify({ papers: auditPapers }, null, 2));
else console.log(JSON.stringify({ packs: index.length, resourceOnly: papers.length - index.length, questions: questions.length,
  questionReportLinks: reportLinks, checkedOptions: checkedOptions.size, checkedRoutes: scopes.length, errors: 0, warnings: issues.length, aiEnabled: 0 }));
