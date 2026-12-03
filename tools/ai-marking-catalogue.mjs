// Run from the repository root. --write refreshes the bundled server routing table.
import fs from 'node:fs';
import { resolvePackQuestion } from '../supabase/functions/ai-marking/official.ts';

const read = path => JSON.parse(fs.readFileSync(path, 'utf8'));
const subjects = read('data/subjects.json');
const index = read('data/packs/index.json').packs.filter(entry => entry.enabled !== false);
const routes = {};
const rows = [];
for (const subject of subjects) {
  const byQualification = new Map();
  for (const entry of index.filter(entry => entry.subject_id === subject.subject_id)) {
    const [slug, filename] = entry.file.split('/');
    const paper = filename?.replace(/\.json$/, '');
    const canonicalPack = /^[a-z0-9_-]+$/.test(slug) && /^[A-Z0-9_]+$/.test(paper);
    const pack = read('data/packs/' + entry.file);
    for (const q of pack.questions || []) {
      if (q.subject_id !== subject.subject_id) continue;
      const key = JSON.stringify([q.level, q.qualification_code || q.spec_code || subject.spec_code]);
      if (!byQualification.has(key)) byQualification.set(key, {individual: 0, picker: 0, build: 0, paper: 0, unavailable: 0});
      const counts = byQualification.get(key);
      const humanities = subject.category_group !== 'stem';
      if (!subject.has_written_exam || !canonicalPack || q.paper_id !== paper || !resolvePackQuestion(q, pack.questions, slug, humanities)) {
        counts.unavailable++;
        continue;
      }
      const route = {slug, subject: q.subject_id, level: q.level, code: q.qualification_code, humanities};
      if (routes[paper] && JSON.stringify(routes[paper]) !== JSON.stringify(route)) throw Error('Ambiguous route ' + paper);
      routes[paper] = route;
      counts.paper++;
      if (subject.practice_modes?.includes('individual')) counts.individual++;
      if (subject.practice_modes?.includes('picker')) counts.picker++;
      if (subject.practice_modes?.includes('timed_test') && q.include_in_custom_pool !== false) counts.build++;
    }
  }
  for (const { code, label, is_as: isAS } of subject.qualifications || [{code: subject.spec_code, label: subject.level}]) {
    const alreadyCounted = [...byQualification.keys()].some(key => JSON.parse(key)[1] === code);
    if (!alreadyCounted) byQualification.set(JSON.stringify([isAS ? 'AS' : subject.level, code || label]), {individual: 0, picker: 0, build: 0, paper: 0, unavailable: 0});
  }
  for (const [key, counts] of byQualification) rows.push({subject: subject.subject_id, board:subject.board, qualification:JSON.parse(key), ...counts});
}
const grouped = new Map();
for (const [paper, route] of Object.entries(routes)) {
  const key = JSON.stringify(route);
  if (!grouped.has(key)) grouped.set(key, []);
  grouped.get(key).push(paper);
}
const output = JSON.stringify([...grouped].map(([key,papers]) => ({...JSON.parse(key),papers:papers.sort()})), null, 2) + '\n';
const target = 'supabase/functions/ai-marking/catalogue.json';
if (process.argv.includes('--write')) fs.writeFileSync(target, output);
else if (fs.readFileSync(target,'utf8') !== output) throw Error('Stale AI marking catalogue');
console.log(JSON.stringify(rows, null, 2));
