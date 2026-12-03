// Data Hub breakdowns beyond the spec tree: how a student does in each topic, and in
// each exam paper (Paper 1, Paper 2, ...) across every year it was set. Pure functions.

import { percent } from '../core/utils.js';
import { ragFor } from './analytics.js';

/** Topics with at least one answered question, weakest first. */
export function topicRanking(bundle, mastery) {
  const rows = [];
  for (const section of bundle.spec.sections) {
    for (const topic of section.topics) {
      const entry = mastery.get(topic.id);
      if (entry) rows.push({ topic, section, entry });
    }
  }
  return rows.sort((a, b) => a.entry.percentage - b.entry.percentage || b.entry.count - a.entry.count);
}

const SERIES = /^(?:(?:January|February|March|April|May|June|July|August|September|October|November|December|Autumn|Summer|Winter|Spring)\s+)?\d{4}\s*(?:·\s*)?/i;

/** A paper's name without its sitting: "June 2023 · A-Level Paper 1: Core Physics I" → "A-Level Paper 1: Core Physics I". */
export function paperGroupLabel(paper) {
  let label = String(paper.title || '');
  for (let pass = 0; pass < 3; pass++) {
    label = label.replace(/^Official sample\s*·\s*/i, '').replace(SERIES, '').replace(/\s*·\s*Modified$/i, '').trim();
  }
  if (!label) label = /^P?\d+$/.test(paper.paper_code || '') ? `Paper ${Number(paper.paper_code.replace(/^P/, ''))}` : paper.paper_code || 'Other';
  return paper.tier && !label.includes(paper.tier) ? `${label} (${paper.tier})` : label;
}

// "P1" and "01" are the same paper; AS and A-level papers of one subject stay apart.
const groupKey = (paper) => `${paper.spec_code || ''}|${paper.tier || ''}|${String(paper.paper_code || '').replace(/^P(?=\d)/, '').replace(/^0+(?=\d)/, '')}`;

/**
 * One row per exam paper of a subject: question marks from that paper across every year,
 * its weakest and strongest topic, and every full sitting logged against it.
 */
export function paperBreakdown(bundle, latest, paperAttempts, specIndex) {
  const groups = new Map();
  const groupFor = (paper) => {
    const key = groupKey(paper);
    if (!groups.has(key)) groups.set(key, { key, label: paperGroupLabel(paper), code: paper.paper_code || '', tier: paper.tier || '', count: 0, awarded: 0, max: 0, topics: new Map(), sittings: [] });
    return groups.get(key);
  };
  for (const attempt of latest.values()) {
    const question = bundle.questionsById.get(attempt.question_id);
    const paper = question && bundle.papersById.get(question.paper_id);
    if (!paper || !paper.paper_code) continue;
    const group = groupFor(paper);
    group.count += 1;
    group.awarded += attempt.marks_awarded;
    group.max += attempt.max_marks;
    const topic = specIndex.topicOf(question.primary_spec_points?.[0]);
    if (topic) {
      const entry = group.topics.get(topic.id) || { topic, awarded: 0, max: 0, count: 0 };
      entry.awarded += attempt.marks_awarded;
      entry.max += attempt.max_marks;
      entry.count += 1;
      group.topics.set(topic.id, entry);
    }
  }
  for (const attempt of paperAttempts) {
    const paper = attempt.subject_id === bundle.subject.subject_id && bundle.papersById.get(attempt.paper_id);
    if (!paper || !paper.paper_code) continue;
    groupFor(paper).sittings.push({ ...attempt, year: paper.year, series: paper.series });
  }
  return [...groups.values()]
    .map((group) => {
      const topics = [...group.topics.values()].filter((entry) => entry.max > 0)
        .map((entry) => ({ ...entry, percentage: percent(entry.awarded, entry.max) }))
        .sort((a, b) => a.percentage - b.percentage);
      const percentage = group.max > 0 ? (group.awarded / group.max) * 100 : null;
      const sittings = group.sittings.sort((a, b) => (a.timestamp < b.timestamp ? 1 : -1));
      return {
        ...group,
        percentage,
        rag: ragFor(percentage),
        weakest: topics.length > 1 ? topics[0] : null,
        strongest: topics.length > 1 ? topics[topics.length - 1] : null,
        sittings,
        best: sittings.length ? Math.max(...sittings.map((sitting) => sitting.percentage)) : null,
      };
    })
    .filter((group) => group.count || group.sittings.length)
    .sort((a, b) => a.key.localeCompare(b.key, undefined, { numeric: true }));
}
