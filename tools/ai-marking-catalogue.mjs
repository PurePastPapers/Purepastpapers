// Run from the repository root. --write refreshes the bundled server routing table.
import fs from 'node:fs';
import { execFileSync } from 'node:child_process';
import { aiMarkingEvidenceGap } from '../js/data/ai-marking-evidence.js';
import { mergePaperQuestions, resolvePackQuestion } from '../supabase/functions/ai-marking/official.ts';
import { auditEvidenceReason, matchedSourceReviewReason } from './ai-marking-audit.mjs';

const read = path => JSON.parse(fs.readFileSync(path, 'utf8'));
const rankMatchedSources = process.argv.includes('--rank-matched-sources');
const audit = rankMatchedSources || process.argv.includes('--audit');
const reviewQueue = new Map();
const auditRows = [];
const portfolio = read('data/subjects.json');
const index = read('data/packs/index.json').packs.filter(entry => entry.enabled !== false);
const routes = new Map();
const rows = [];
const emptyCounts = () => ({individual: 0, picker: 0, build: 0, paper: 0, unavailable: 0, evidenceGaps: {}});

for (const subject of portfolio) {
  const entries = index.filter(entry => entry.subject_id === subject.subject_id);
  const inventory = audit && fs.existsSync('data/papers/' + subject.subject_id + '.json')
    ? read('data/papers/' + subject.subject_id + '.json')
    : [];
  const paperIndex = new Map(inventory.map(paper => [paper.paper_id, paper]));
  const overlay = entries.find(entry => entry.file === 'jpe-scored-parts.json');
  const overlayQuestions = overlay ? read('data/packs/' + overlay.file).questions : [];
  const byQualification = new Map();
  for (const entry of entries) {
    if (entry === overlay) continue;
    const [slug, filename] = entry.file.split('/');
    const paper = filename?.replace(/\.json$/, '');
    const canonicalPack = /^[a-z0-9_-]+$/.test(slug) && /^[A-Z0-9_]+$/.test(paper);
    const pack = read('data/packs/' + entry.file);
    if (audit) for (const paper of pack.papers || []) paperIndex.set(paper.paper_id, paper);
    const questions = canonicalPack
      ? mergePaperQuestions(paper, [pack.questions || [], overlayQuestions])
      : pack.questions || [];
    const humanities = subject.category_group !== 'stem';
    for (const q of questions) {
      if (q.subject_id !== subject.subject_id || q.historical_only) continue;
      const key = JSON.stringify([q.level, q.qualification_code || q.spec_code || subject.spec_code]);
      if (!byQualification.has(key)) byQualification.set(key, emptyCounts());
      const counts = byQualification.get(key);
      const eligibilityGap = subject.has_written_exam ? aiMarkingEvidenceGap(q) : 'no written exam';
      const evidence = !eligibilityGap && canonicalPack && resolvePackQuestion(q, questions, slug, humanities);
      if (audit) {
        counts.audit ??= { scoringUnits: 0, eligible: 0, excludedNonScoring: 0, reasons: {} };
        const detail = counts.audit;
        if (!Number.isSafeInteger(q.marks) || q.marks <= 0) detail.excludedNonScoring++;
        else if (!evidence) {
          detail.scoringUnits++;
          const reason = auditEvidenceReason(q, paperIndex.get(q.paper_id),
            eligibilityGap || 'pack route, crop path or prerequisite incomplete',
            probe => canonicalPack && resolvePackQuestion(probe,
              q.depends_on_question_ids?.length ? questions.map(item => item === q ? probe : item) : questions,
              slug, humanities));
          detail.reasons[reason] = (detail.reasons[reason] || 0) + 1;
          if (rankMatchedSources && reason === matchedSourceReviewReason) {
            const paperId = q.paper_id;
            if (!reviewQueue.has(paperId)) reviewQueue.set(paperId, {
              paperId, subject: subject.subject_id, board: subject.board, qualification: JSON.parse(key), questionIds: [],
            });
            reviewQueue.get(paperId).questionIds.push(q.question_id);
          }
        } else {
          detail.scoringUnits++;
          detail.eligible++;
        }
      }
      if (!evidence) {
        const reason = eligibilityGap || 'pack route, crop path or prerequisite incomplete';
        counts.unavailable++;
        counts.evidenceGaps[reason] = (counts.evidenceGaps[reason] || 0) + 1;
        continue;
      }
      const route = {slug, subject: q.subject_id, level: q.level, code: q.qualification_code, humanities,
        ...(overlayQuestions.some(item => item.paper_id === paper) ? {overlay: overlay.file} : {})};
      if (routes.has(paper) && JSON.stringify(routes.get(paper)) !== JSON.stringify(route)) throw Error('Ambiguous route ' + paper);
      routes.set(paper, route);
      counts.paper++;
      if (subject.practice_modes?.includes('individual')) counts.individual++;
      if (subject.practice_modes?.includes('picker')) counts.picker++;
      if (subject.practice_modes?.includes('timed_test') && q.include_in_custom_pool !== false) counts.build++;
    }
  }
  for (const {code, label, is_as: isAS} of subject.qualifications || [{code: subject.spec_code, label: subject.level}]) {
    if ([...byQualification.keys()].some(key => JSON.parse(key)[1] === code)) continue;
    const counts = emptyCounts();
    counts.evidenceGaps[subject.has_written_exam ? 'no indexed scoreable parts' : 'no written exam'] = 0;
    byQualification.set(JSON.stringify([isAS ? 'AS' : subject.level, code || label]), counts);
  }
  for (const [key, counts] of byQualification) {
    const {audit: detail, ...matrixCounts} = counts;
    if (audit) auditRows.push({
      subject: subject.subject_id, board: subject.board, qualification: JSON.parse(key),
      ...(detail ?? {scoringUnits: 0, eligible: 0, excludedNonScoring: 0, reasons: {}}),
      ...(!detail && {absence: subject.has_written_exam ? 'no indexed scoreable parts' : 'no written exam'}),
    });
    rows.push({subject: subject.subject_id, board: subject.board, qualification: JSON.parse(key), ...matrixCounts});
  }
}

const grouped = new Map();
for (const [paper, route] of routes) {
  const key = JSON.stringify(route);
  if (!grouped.has(key)) grouped.set(key, []);
  grouped.get(key).push(paper);
}
const output = JSON.stringify([...grouped].map(([key, papers]) => ({...JSON.parse(key), papers: papers.sort()})), null, 2) + '\n';
const target = 'supabase/functions/ai-marking/catalogue.json';
if (process.argv.includes('--write')) fs.writeFileSync(target, output);
else if (fs.readFileSync(target, 'utf8') !== output) throw Error('Stale AI marking catalogue');
if (audit) {
  const emptyAuditTotals = () => ({scoringUnits: 0, eligible: 0, ineligible: 0, excludedNonScoring: 0, reasons: {}});
  const totals = emptyAuditTotals();
  const boards = new Map();
  for (const row of auditRows) {
    const held = row.scoringUnits - row.eligible;
    if (Object.values(row.reasons).reduce((sum, count) => sum + count, 0) !== held) {
      throw Error('Coverage audit counts do not reconcile for ' + row.qualification.join(' '));
    }
    if (!boards.has(row.board)) boards.set(row.board, emptyAuditTotals());
    for (const target of [totals, boards.get(row.board)]) {
      target.scoringUnits += row.scoringUnits;
      target.eligible += row.eligible;
      target.ineligible += held;
      target.excludedNonScoring += row.excludedNonScoring;
      for (const [reason, count] of Object.entries(row.reasons)) {
        target.reasons[reason] = (target.reasons[reason] || 0) + count;
      }
    }
  }
  const matchedSourcePapers = [...reviewQueue.values()]
    .sort((a, b) => b.questionIds.length - a.questionIds.length || a.paperId.localeCompare(b.paperId));
  if (rankMatchedSources && matchedSourcePapers.reduce((sum, paper) => sum + paper.questionIds.length, 0)
      !== (totals.reasons[matchedSourceReviewReason] || 0)) {
    throw Error('Matched-source paper queue does not reconcile with the audit');
  }
  console.log(JSON.stringify({
    commit: execFileSync('git', ['rev-parse', 'HEAD'], {encoding: 'utf8'}).trim(),
    totals,
    boards: Object.fromEntries([...boards].sort(([a], [b]) => a.localeCompare(b))),
    rows: auditRows,
    ...(rankMatchedSources && { matchedSourcePapers }),
  }, null, 2));
} else {
  console.log(JSON.stringify(rows, null, 2));
}
