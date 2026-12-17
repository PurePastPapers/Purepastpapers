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
const SAMPLE = /^(?:Official (?:sample|specimen)|Specimen set \d+|Sample set \d+|\d{4} official sample|Additional exemplar[^:]*:?|\d{4} additional exemplar:?)\s*(?:·\s*)?/i;
const LEVEL = /^(?:A-Level|AS|AQA|GCSE)\s+/i;
// "Paper 1:", "H432/01:", "Paper 2 component 21:", "Component 3:", "Unit 1:", "R184:", "Paper 1, Option 1H:"
const CODE = /^(?:(?:Paper|Component|Unit)\s+\w+(?:,?\s+(?:component|option)\s+[\w.]+)?|[A-Z]?\d{3,4}[A-Z]?\d*\/\w+|[A-Z]\d{3})\s*[:·]?\s+(?=\S)/i;

/**
 * The type of a paper, with its year, level, number and tier taken off:
 * "June 2023 · AS Pure Mathematics 01" → "Pure Mathematics", "A-Level Paper 1: Advanced Physics I" → "Advanced Physics I".
 * Papers that only have a number ("Paper 1 (Non-Calculator)") keep it.
 */
export function paperTypeName(paper) {
  let name = String(paper.title || '');
  for (let pass = 0; pass < 4; pass++) {
    name = name.replace(SAMPLE, '').replace(SERIES, '').replace(LEVEL, '').replace(/\s*·\s*Modified$/i, '')
      .replace(/\s*\((?:Foundation|Higher)\)\s*$/i, '').replace(/\s*\(\d{4} adapted series\)$/i, '').trim();
    const stripped = name.replace(CODE, '');
    if (stripped !== name && /^[A-Za-z]/.test(stripped)) name = stripped;
    name = name.replace(/\s+\d{2}$/, '').trim();
  }
  return name || (paper.paper_code ? `Paper ${paper.paper_code}` : 'Other');
}

const typeKey = (name) => name.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

/** Splits "Statistics and Mechanics" into the spec sections it names, when it names more than one. */
function splitsInto(name, sectionTitles) {
  const lower = name.toLowerCase();
  const named = sectionTitles.filter((title) => lower !== title.toLowerCase() && new RegExp(`\\b${title.toLowerCase().replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}\\b`).test(lower));
  return named.length > 1 ? named : null;
}

/**
 * One row per type of paper (Pure Mathematics, Statistics, Mechanics, Advanced Physics I...),
 * counted across every year, level and tier. A paper that covers two types (Statistics and
 * Mechanics) has its questions shared out by the spec section each one is from.
 */
export function paperTypeBreakdown(bundle, latest, paperAttempts) {
  const sectionOfTopic = new Map();
  for (const section of bundle.spec.sections) for (const topic of section.topics) sectionOfTopic.set(topic.id, section);
  const sectionTitles = bundle.spec.sections.map((section) => section.title);
  const pointToTopic = new Map();
  for (const section of bundle.spec.sections) for (const topic of section.topics) for (const point of topic.points) pointToTopic.set(point.id, topic);
  const topicOf = (question) => {
    for (const tag of question.primary_spec_points || []) {
      if (pointToTopic.has(tag)) return pointToTopic.get(tag);
      const prefix = [...pointToTopic.keys()].find((id) => tag.startsWith(`${id}_`) || id.startsWith(`${tag}_`));
      if (prefix) return pointToTopic.get(prefix);
    }
    return null;
  };

  // "Pure Mathematics 1" and "Pure Mathematics 2" are the same type when the bank also has plain "Pure Mathematics".
  const allNames = new Set([...bundle.papersById.values()].map(paperTypeName));
  const typeOf = (paper) => {
    const name = paperTypeName(paper);
    const base = name.replace(/\s+\d$/, '');
    return base !== name && allNames.has(base) ? base : name;
  };
  const groups = new Map();
  const groupFor = (name) => {
    const key = typeKey(name);
    if (!groups.has(key)) groups.set(key, { key, name, count: 0, awarded: 0, max: 0, topics: new Map(), attempts: [], sittings: [], codes: new Set(), recent: [] });
    return groups.get(key);
  };
  for (const attempt of latest.values()) {
    const question = bundle.questionsById.get(attempt.question_id);
    const paper = question && bundle.papersById.get(question.paper_id);
    if (!paper) continue;
    const name = typeOf(paper);
    const topic = topicOf(question);
    const parts = splitsInto(name, sectionTitles);
    const section = topic && sectionOfTopic.get(topic.id);
    const group = groupFor(parts && section && parts.includes(section.title) ? section.title : name);
    group.count += 1;
    group.awarded += attempt.marks_awarded;
    group.max += attempt.max_marks;
    group.codes.add(`${paper.level === 'AS' ? 'AS ' : ''}${paper.paper_code}`);
    group.recent.push(attempt);
    group.attempts.push(attempt);
    if (topic) {
      const entry = group.topics.get(topic.id) || { topic, awarded: 0, max: 0, count: 0 };
      entry.awarded += attempt.marks_awarded; entry.max += attempt.max_marks; entry.count += 1;
      group.topics.set(topic.id, entry);
    }
  }
  for (const attempt of paperAttempts) {
    const paper = attempt.subject_id === bundle.subject.subject_id && bundle.papersById.get(attempt.paper_id);
    if (!paper) continue;
    const name = typeOf(paper);
    const parts = splitsInto(name, sectionTitles);
    const targets = parts ? parts.filter((part) => groups.has(typeKey(part))) : [];
    for (const target of targets.length ? targets : [name]) groupFor(target).sittings.push({ ...attempt, year: paper.year, series: paper.series, paperName: name });
  }
  return [...groups.values()]
    .map((group) => {
      const topics = [...group.topics.values()].filter((entry) => entry.max > 0)
        .map((entry) => ({ ...entry, percentage: percent(entry.awarded, entry.max), rag: ragFor(percent(entry.awarded, entry.max)) }))
        .sort((a, b) => a.percentage - b.percentage);
      const percentage = group.max > 0 ? (group.awarded / group.max) * 100 : null;
      return {
        ...group,
        codes: [...group.codes].sort(),
        percentage,
        rag: ragFor(percentage),
        topics,
        // A topic needs two or more questions to count as weakest or strongest, so one lucky answer doesn't.
        ...(() => { const sure = topics.filter((entry) => entry.count >= 2); return { weakest: sure.length > 1 ? sure[0] : null, strongest: sure.length > 1 ? sure[sure.length - 1] : null }; })(),
        sittings: group.sittings.sort((a, b) => (a.timestamp < b.timestamp ? 1 : -1)),
        byMarks: byMarks(group.attempts),
        recent: group.recent.sort((a, b) => (a.timestamp < b.timestamp ? 1 : -1)).slice(0, 5),
      };
    })
    .filter((group) => group.count || group.sittings.length)
    .sort((a, b) => sectionOrder(a.name, sectionTitles) - sectionOrder(b.name, sectionTitles) || a.name.localeCompare(b.name, undefined, { numeric: true }));
}

function sectionOrder(name, sectionTitles) {
  const index = sectionTitles.findIndex((title) => title.toLowerCase() === name.toLowerCase());
  return index < 0 ? sectionTitles.length : index;
}

/** Question sizes, by the marks a question is worth. Shared by every subject: short
 * science questions land in the small bands, essays (History 20 or 25, Politics 30) in the big ones. */
export const MARK_BANDS = [
  { id: '1-2', min: 1, max: 2 },
  { id: '3-4', min: 3, max: 4 },
  { id: '5-6', min: 5, max: 6 },
  { id: '7-9', min: 7, max: 9 },
  { id: '10-12', min: 10, max: 12 },
  { id: '13-19', min: 13, max: 19 },
  { id: '20-25', min: 20, max: 25 },
  { id: '26+', min: 26, max: Infinity },
].map((band) => ({ ...band, label: band.max === Infinity ? `${band.min}+ marks` : band.min === band.max ? `${band.min} marks` : `${band.min}–${band.max} marks` }));

export const markBandOf = (maxMarks) => MARK_BANDS.find((band) => maxMarks >= band.min && maxMarks <= band.max) || MARK_BANDS[0];

/** How a student does on questions of each size; only sizes they have answered. */
export function byMarks(attempts) {
  const totals = new Map();
  for (const attempt of attempts) {
    if (!(attempt.max_marks > 0)) continue;
    const band = markBandOf(attempt.max_marks);
    const entry = totals.get(band.id) || { ...band, awarded: 0, max: 0, count: 0 };
    entry.awarded += attempt.marks_awarded; entry.max += attempt.max_marks; entry.count += 1;
    totals.set(band.id, entry);
  }
  return MARK_BANDS.filter((band) => totals.has(band.id)).map((band) => {
    const entry = totals.get(band.id);
    const percentage = percent(entry.awarded, entry.max);
    return { ...entry, percentage, rag: ragFor(percentage) };
  });
}

/** The latest attempts credited to each spec node (point, topic, section), as masteryByNode credits them. */
export function attemptsByNode(latest, questionsById, specIndex) {
  const map = new Map();
  for (const attempt of latest.values()) {
    const question = questionsById.get(attempt.question_id);
    // Marks granted to every candidate count towards a paper total only.
    if (!question || question.response_type === 'automatic_credit') continue;
    const credited = new Set();
    for (const tag of question.primary_spec_points || []) for (const node of specIndex.lineage(tag)) credited.add(node.id);
    for (const id of credited) {
      if (!map.has(id)) map.set(id, []);
      map.get(id).push(attempt);
    }
  }
  return map;
}
