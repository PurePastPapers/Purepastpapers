// Inspect the same content the learner sees, and compare stable identities with a base checkout.
// Add --release to require source and browser review records for all targets (or selected --code values).
import { execFileSync } from 'node:child_process';
import { readFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';
import { parseArgs } from 'node:util';
import { getBundle, getPackIndex, getSubjects } from '../../../js/data/content-repository.js';
import { loadReport, loadReportIndex } from '../../../js/data/examiner-reports.js';
import { isCompletePaper } from '../../../js/engine/analytics.js';
import { reportScopeReviewedFor, sectionsFor } from '../../../js/engine/examiner-report.js';
import { eligibleQualificationCodes, levelOf } from '../../../js/engine/paper-identity.js';
import { testEntries, testPool } from '../../../js/engine/practice-modes.js';
import { officialResourceUrl, questionSchemePdfLinks } from '../../../js/engine/question-resources.js';
import { practiceModes, practicePool, scopeBundle } from '../../../js/ui/student.js';

const root = new URL('../../../', import.meta.url);
const { values: options } = parseArgs({ options: {
  baseline: { type: 'string', default: 'origin/main' },
  code: { type: 'string', multiple: true, default: [] },
  evidence: { type: 'string', default: 'docs/audits/alevel-board-expansion/evidence/' },
  release: { type: 'boolean' },
  preview: { type: 'string' },
} });
const readJson = async (path, base = root) => JSON.parse(await readFile(new URL(path, base), 'utf8'));
const transport = globalThis.fetch;
const preview = options.preview ? new URL(options.preview) : null;
if (preview && (preview.protocol !== 'http:' || !['localhost', '127.0.0.1', '[::1]'].includes(preview.hostname))) {
  throw new Error('Use the HTTP loopback URL printed by tools/boards/preview.py');
}
globalThis.fetch = async (path) => {
  if (preview) {
    const relative = new URL(path, root).href.slice(root.href.length);
    return transport(new URL(relative, preview));
  }
  try {
    const contents = await readJson(path);
    return { ok: true, json: async () => contents };
  } catch (error) {
    if (error.code !== 'ENOENT') throw error;
    return { ok: false, status: 404 };
  }
};

const git = (...args) => execFileSync('git', args, {
  cwd: fileURLToPath(root), encoding: 'utf8', maxBuffer: 64 * 1024 * 1024,
});
const baseline = git('rev-parse', '--verify', `${options.baseline}^{commit}`).trim();
const fromBase = (path) => JSON.parse(git('show', `${baseline}:${path}`));
const plan = await readJson('docs/audits/alevel-board-expansion/targets.json');
const targets = Object.entries(plan.subjects).flatMap(([subject, boards]) =>
  Object.entries(boards).flatMap(([board, codes]) => codes.map(code => ({ subject, board, code }))));
const targetCodes = new Set(targets.map(target => target.code));
for (const code of options.code) {
  if (!targetCodes.has(code)) throw new Error(`Unknown expansion target ${code}`);
}
const registry = (await getSubjects()).filter(subject => subject.level === 'A-Level');
const registered = new Map(registry.map(subject => [subject.subject_id, subject]));
const originalSubjects = fromBase('data/subjects.json').filter(subject => subject.level === 'A-Level');
const originalIds = new Set(originalSubjects.map(subject => subject.subject_id));
const issues = [];
const check = (passed, message) => { if (!passed) issues.push(message); };

check(registered.size === registry.length, 'Duplicate A-level subject ID');
for (const subject of originalSubjects) {
  const current = registered.get(subject.subject_id);
  check(current && ['subject', 'board', 'spec_code', 'sp_prefix', 'id_stem'].every(field => current[field] === subject[field]),
    `Existing subject identity changed or disappeared: ${subject.subject_id}`);
}

const bundles = new Map();
function bundleFor(id) {
  if (!bundles.has(id)) bundles.set(id, getBundle(id));
  return bundles.get(id);
}
const enabled = new Map((await getPackIndex()).packs.filter(entry => entry.enabled !== false).map(entry => [entry.file, entry]));
const changedFiles = new Set(git('diff', '--name-only', '--no-renames', baseline, '--',
  'data/packs', 'data/papers', 'data/questions').trim().split('\n').filter(Boolean));
for (const entry of fromBase('data/packs/index.json').packs) {
  if (entry.enabled !== false && (!entry.subject_id || originalIds.has(entry.subject_id)) &&
      (!enabled.has(entry.file) || enabled.get(entry.file).subject_id !== entry.subject_id)) {
    changedFiles.add(`data/packs/${entry.file}`);
  }
}
const oldPaths = new Set(git('ls-tree', '-r', '--name-only', baseline, '--',
  'data/packs', 'data/papers', 'data/questions').trim().split('\n'));
const paperKeys = ['subject_id', 'paper_id'];
const unitKeys = ['subject_id', 'paper_id', 'question_id', 'marks', 'question_number', 'parent_question_id'];
for (const path of changedFiles) {
  if (!oldPaths.has(path) || path === 'data/packs/index.json') continue;
  const old = fromBase(path);
  const items = path.startsWith('data/packs/') ? [...(old.papers || []), ...(old.questions || [])] : old;
  for (const record of items) {
    if (!originalIds.has(record.subject_id)) continue;
    // Older placeholders in base JSON can be superseded by packs. Their lookups must
    // survive as well, but the active pack is authoritative for the scored identity.
    const isUnit = Boolean(record.question_id);
    const bundle = registered.has(record.subject_id) ? await bundleFor(record.subject_id) : null;
    const current = isUnit ? bundle?.questionsById.get(record.question_id) : bundle?.papersById.get(record.paper_id);
    const keys = isUnit && (!path.startsWith('data/questions/') || record.include_in_custom_pool === true)
      ? unitKeys : paperKeys;
    check(current && keys.every(key => (current[key] ?? null) === (record[key] ?? null)),
      `Historical ${isUnit ? 'question' : 'paper'} identity changed or disappeared: ${record.question_id || record.paper_id}`);
  }
}

const boardHosts = {
  AQA: ['aqa.org.uk'], Edexcel: ['qualifications.pearson.com'], OCR: ['ocr.org.uk'],
  'WJEC Eduqas': ['eduqas.co.uk', 'wjec.co.uk'],
};
function official(url, board) {
  const safe = officialResourceUrl(url);
  if (!safe) return false;
  const { hostname: host, pathname } = new URL(safe);
  if (board === 'AQA' && host === 'cdn.sanity.io' && /^\/files\/p28bar15\/green\//.test(pathname)) return true;
  return boardHosts[board].some(domain => host === domain || host.endsWith(`.${domain}`));
}
const qualifications = [];
const reportIndex = await loadReportIndex();
if (reportIndex.failed) throw new Error('Could not read the examiner report index');
const evidenceBase = new URL(`${options.evidence.replace(/\/$/, '')}/`, root);
for (const { subject, board, code } of targets) {
  if (options.code.length && !options.code.includes(code)) continue;
  const matches = registry.filter(row => (row.subject_family || row.subject) === subject && row.board === board &&
    (row.spec_code === code || row.qualifications?.some(item => item.code === code && !item.is_as)));
  check(matches.length <= 1, `${code}: more than one registration for this qualification`);
  const row = matches[0];
  if (!row) {
    qualifications.push({ subject, board, code, state: 'unregistered' });
    if (options.release) issues.push(`${code}: qualification is unregistered`);
    continue;
  }
  const bundle = scopeBundle(await bundleFor(row.subject_id), {
    preferences: { moduleRoutes: { [row.subject_id]: { showAll: true } } },
  });
  const forCode = record => levelOf(record, row) === 'A-Level' && eligibleQualificationCodes(record, row).includes(code);
  const papers = bundle.papers.filter(paper => forCode(paper) && !paper.is_sample && paper.paper_type === 'real_past_paper');
  const pool = testPool(practicePool(bundle), bundle.papersById).filter(unit => forCode(unit) && unit.source_type === 'real_past_paper');
  const cards = testEntries(pool, pool, bundle.questionsById);
  const cardUnits = new Set(cards.flatMap(card => card.part_ids || [card.question_id]));
  const complete = papers.filter(paper => paper.question_ids.length && isCompletePaper(paper) &&
    paper.question_ids.every(id => cardUnits.has(id)));
  const resourceOnly = plan.resourceOnlyCodes.includes(code);
  qualifications.push({ subject, board, code, state: resourceOnly ? 'assessment_resources' : cards.length ? 'practice_available' : 'catalogue_only',
    papers: papers.length, catalogue: papers.filter(paper => !paper.question_ids.length).length,
    complete: complete.length, scored: cardUnits.size, modes: practiceModes(bundle).modes });

  if (!options.release) continue;
  const pass = (value, message) => check(value, `${code}: ${message}`);
  const provisional = plan.provisionalCodes.includes(code);
  if (provisional) pass(false, 'England-only rank remains provisional');
  if (resourceOnly) {
    pass(row.has_written_exam === false && !papers.length && !pool.length && !practiceModes(bundle).modes.length,
      'non-written qualification exposes written practice');
  } else {
    pass(row.has_written_exam === true && practiceModes(bundle).modes.includes('timed_test') &&
      practiceModes(bundle).modes.some(mode => ['individual', 'picker'].includes(mode)), 'practice or Build a Test unavailable');
    pass(complete.length > 0, 'no complete interactive paper');
  }

  const evidence = await readJson(`${code}.json`, evidenceBase).catch(error => {
    if (error.code !== 'ENOENT') throw error;
    pass(false, 'missing official comparison and browser review record');
    return null;
  });
  if (!evidence) continue;
  pass(evidence.subject_id === row.subject_id, 'review record belongs to another subject');
  pass(official(evidence.specification, board), 'review requires an official specification URL');
  pass(typeof evidence.inventory === 'string' && Boolean(evidence.inventory.trim()), 'review requires a current-spec release and availability inventory');
  pass(Array.isArray(evidence.gaps) && evidence.gaps.every(gap => gap.component && gap.reason && gap.source),
    'record each unavailable component and its evidence');
  const scenarios = resourceOnly ? ['resources'] : ['individual', 'builder_review', 'paper'];
  for (const scenario of scenarios) {
    const replay = evidence.browser?.[scenario];
    pass(replay?.artifact && replay?.revision && replay?.route?.startsWith('#/'), `missing ${scenario} browser replay evidence`);
  }
  if (resourceOnly) continue;

  const reviewedPapers = new Set(Object.keys(evidence.papers || {}));
  const completeIds = new Set(complete.map(paper => paper.paper_id));
  pass([...reviewedPapers].every(id => completeIds.has(id)), 'a reviewed paper is missing or incomplete');
  for (const paper of papers) {
    if (!completeIds.has(paper.paper_id)) {
      pass(evidence.gaps?.some(gap => gap.paper_id === paper.paper_id), `${paper.paper_id}: unrecorded catalogue or incomplete paper`);
      continue;
    }
    const review = evidence.papers?.[paper.paper_id];
    const context = `${paper.paper_id}`;
    pass(review?.comparison && review?.question_paper === paper.full_paper_pdf_url &&
      review?.mark_scheme === paper.full_mark_scheme_pdf_url
      && official(review.question_paper, board) && official(review.mark_scheme, board),
    `${context}: review must compare the matching official question paper and scheme`);
    pass(paper.level === 'A-Level' && paper.qualification_code === code && paper.spec_code === code,
      `${context}: paper has ambiguous or incorrect qualification identity`);
    const report = await loadReport(paper);
    const notice = reportIndex.unavailable?.[paper.paper_id];
    const verifiedUnavailable = review?.report_status === 'unpublished' && notice?.status === 'not_published'
      && evidence.gaps?.some(gap => gap.paper_id === paper.paper_id && gap.component === 'examiner_report');
    pass(verifiedUnavailable || (report && official(report.source_url, board) && review?.examiner_report === report.source_url),
      `${context}: official report or verified publisher non-publication evidence required`);
    for (const id of paper.question_ids) {
      const unit = bundle.questionsById.get(id);
      pass(unit?.paper_id === paper.paper_id && unit.level === 'A-Level' &&
        unit.qualification_code === code && unit.spec_code === code, `${id}: incorrect question or parent paper identity`);
      const hasCrop = unit?.content?.question_image_url && unit.provenance?.source_regions?.length;
      const hasScheme = unit && (unit.content?.mark_scheme_image_url || unit.content?.mark_scheme_html ||
        questionSchemePdfLinks(unit).some(link => /#page=\d+/.test(link.url)));
      pass(hasCrop && hasScheme, `${id}: missing prompt crop provenance or scoped scheme`);
      if (report && !sectionsFor(unit, report).matches.length) {
        pass(reportScopeReviewedFor(unit, report), `${id}: unresolved examiner report scope`);
      }
    }
  }
}
console.log(JSON.stringify({ baseline, qualifications, issues }, null, 2));
if (issues.length) process.exitCode = 1;
