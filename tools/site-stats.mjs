// Headline numbers for the public home page (data/stats.json), worked out from the live data so
// they grow as papers and questions are added. The home page reads the file instead of loading
// every subject's banks.
//
//   npm run stats          → rewrite data/stats.json
//   (the Home page stats workflow refreshes the file after data changes on main)
//
// papers_with_questions and questions count real papers only: site-written demo papers and
// resources-only components (NEA, speaking) are left out, and a question counts once however
// many packs mention it. This is the same count as the content-coverage audit (882 / 22,372 on
// 2026-11-28).

import { readFile, writeFile } from 'node:fs/promises';
import { fileURLToPath } from 'node:url';

const DATA = new URL('../data/', import.meta.url);
export const STATS_FILE = new URL('stats.json', DATA);

const load = async (path, fallback) => {
  try {
    return JSON.parse(await readFile(new URL(path, DATA), 'utf8'));
  } catch (error) {
    if (fallback !== undefined && error.code === 'ENOENT') return fallback;
    throw error;
  }
};

export const isDemoPaper = (paper) =>
  /_DEMO(_|$)/.test(paper.paper_id) || Boolean(paper.is_sample && /^Demo/i.test(paper.sample_note || paper.series || ''));

/** { subjects, spec_points, catalogue_papers, papers_with_questions, questions } */
export async function computeSiteStats() {
  const subjects = await load('subjects.json');
  const packs = [];
  for (const entry of (await load('packs/index.json', { packs: [] })).packs || []) {
    if (entry.enabled !== false) packs.push({ entry, pack: await load(`packs/${entry.file}`) });
  }
  let specPoints = 0;
  let cataloguePapers = 0;
  let papersWithQuestions = 0;
  let questionCount = 0;
  for (const subject of subjects) {
    const id = subject.subject_id;
    const spec = await load(`specs/${id}.json`, { sections: [] });
    specPoints += (spec.sections || []).reduce((n, section) => n + (section.topics || []).reduce((m, topic) => m + (topic.points || []).length, 0), 0);

    const papers = new Map((await load(`papers/${id}.json`, [])).map((paper) => [paper.paper_id, paper]));
    const questions = new Map((await load(`questions/${id}.json`, [])).map((question) => [question.question_id, question]));
    for (const { entry, pack } of packs) {
      if (entry.subject_id && entry.subject_id !== id) continue;
      for (const paper of pack.papers || []) if (paper.subject_id === id) papers.set(paper.paper_id, { ...papers.get(paper.paper_id), ...paper });
      for (const question of pack.questions || []) if (question.subject_id === id) questions.set(question.question_id, question);
    }
    const perPaper = new Map();
    for (const question of questions.values()) perPaper.set(question.paper_id, (perPaper.get(question.paper_id) || 0) + 1);
    for (const paper of papers.values()) {
      if (isDemoPaper(paper) || paper.resources_only) continue;
      cataloguePapers += 1;
      const count = perPaper.get(paper.paper_id) || 0;
      if (count) {
        papersWithQuestions += 1;
        questionCount += count;
      }
    }
  }
  return {
    subjects: subjects.length,
    spec_points: specPoints,
    catalogue_papers: cataloguePapers,
    papers_with_questions: papersWithQuestions,
    questions: questionCount,
  };
}

export const formatStats = (stats) => `${JSON.stringify(stats, null, 2)}\n`;

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const stats = await computeSiteStats();
  await writeFile(STATS_FILE, formatStats(stats));
  console.log(`data/stats.json: ${Object.entries(stats).map(([key, value]) => `${key} ${value}`).join(' · ')}`);
}
