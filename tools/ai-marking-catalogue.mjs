// Run from the repository root. --write refreshes the bundled server routing table.
import fs from 'node:fs';
import { aiMarkingEvidenceGap } from '../js/data/ai-marking-evidence.js';
import { mergePaperQuestions, resolvePackQuestion } from '../supabase/functions/ai-marking/official.ts';

const read = path => JSON.parse(fs.readFileSync(path, 'utf8'));
const portfolio = read('data/subjects.json');
const index = read('data/packs/index.json').packs.filter(entry => entry.enabled !== false);
const routes = new Map();
const rows = [];
const emptyCounts = () => ({individual: 0, picker: 0, build: 0, paper: 0, unavailable: 0, evidenceGaps: {}});

for (const subject of portfolio) {
  const entries = index.filter(entry => entry.subject_id === subject.subject_id);
  const overlay = entries.find(entry => entry.file === 'jpe-scored-parts.json');
  const overlayQuestions = overlay ? read('data/packs/' + overlay.file).questions : [];
  const byQualification = new Map();
  for (const entry of entries) {
    if (entry === overlay) continue;
    const [slug, filename] = entry.file.split('/');
    const paper = filename?.replace(/\.json$/, '');
    const canonicalPack = /^[a-z0-9_-]+$/.test(slug) && /^[A-Z0-9_]+$/.test(paper);
    const pack = read('data/packs/' + entry.file);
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
    rows.push({subject: subject.subject_id, board: subject.board, qualification: JSON.parse(key), ...counts});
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
console.log(JSON.stringify(rows, null, 2));
