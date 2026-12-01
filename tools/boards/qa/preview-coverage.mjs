// Read the loopback preview through the same loaders and filters as the application.
import { readFile } from 'node:fs/promises';
import { getSubjects, getBundle, specIndex } from '../../../js/data/content-repository.js';
import { validateBundle } from '../../../js/data/schema.js';
import { filterQuestions } from '../../../js/engine/filter-engine.js';
import { testPool, testEntries, practiceAvailability } from '../../../js/engine/practice-modes.js';
import { aiMarkingCandidate } from '../../../js/data/ai-marking.js';
import { loadReportIndex, loadReport } from '../../../js/data/examiner-reports.js';
import { sectionsFor } from '../../../js/engine/examiner-report.js';
import { isCompletePaper } from '../../../js/engine/analytics.js';

const base = new URL(process.argv[2] || 'http://127.0.0.1:5174');
if (!['localhost', '127.0.0.1', '[::1]'].includes(base.hostname)) {
  throw new Error('Supply the loopback URL printed by preview.py.');
}
const transport = globalThis.fetch;
globalThis.fetch = (input, options) => {
  const url = new URL(input, base);
  const path = url.protocol === 'file:' ? url.pathname.slice(url.pathname.lastIndexOf('/data/')) : url.pathname;
  return transport(new URL(path, base), options);
};

const live = new Set(JSON.parse(await readFile(new URL('../../../data/subjects.json', import.meta.url)))
  .map(subject => subject.subject_id));
const candidates = (await getSubjects()).filter(subject => !live.has(subject.subject_id));
if (!candidates.length) throw new Error('The preview has no additional qualifications.');
if ((await loadReportIndex()).failed) throw new Error('Could not load the examiner report index.');

const qualifications = [];
const errors = [];
for (const subject of candidates) {
  const bundle = await getBundle(subject.subject_id);
  for (const { level, id, message } of validateBundle(bundle, specIndex)) {
    if (level === 'error') errors.push({ qualification: subject.spec_code, id, message });
  }
  const pool = testPool(bundle.questions, bundle.papersById);
  const { matches } = filterQuestions(pool, { learnedOnly: false }, { specIndex, papersById: bundle.papersById });
  const entries = testEntries(matches, pool, bundle.questionsById);
  const reports = new Map(await Promise.all(bundle.papers.map(async paper => [paper.paper_id, await loadReport(paper)])));
  const reportScopes = {};
  for (const question of matches) {
    const { scope } = sectionsFor(question, reports.get(question.paper_id));
    reportScopes[scope] = (reportScopes[scope] || 0) + 1;
  }
  const timed = bundle.papers.filter(paper => !paper.resources_only && paper.question_ids.length && isCompletePaper(paper)).length;
  qualifications.push({ code: subject.spec_code, papers: bundle.papers.length, timed, scoredQuestions: matches.length,
    practiceEntries: entries.length, aiCandidates: matches.filter(aiMarkingCandidate).length, reportScopes,
    modes: practiceAvailability(subject, entries).modes });
}
console.log(JSON.stringify({ qualifications, errors }, null, 2));
if (errors.length) process.exitCode = 1;
