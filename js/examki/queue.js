import { isSafeUrl } from '../core/dom.js';
import { testPool } from '../engine/practice-modes.js';

function instant(value) {
  if (value instanceof Date) return value.getTime();
  if (typeof value === 'number') return value;
  return typeof value === 'string' ? Date.parse(value) : NaN;
}

/** Due oldest first. Shuffle only equal due times, preferring a different group from the preceding card. */
export function orderExamkiQueue(entries, { now = Date.now(), random = Math.random, groupOf = entry => entry.subject_id } = {}) {
  const at = instant(now);
  if (!Number.isFinite(at)) throw new TypeError('Examki requires a valid queue timestamp.');

  // Paginated data can include an older version of a card during a concurrent review.
  const latest = new Map();
  for (const entry of entries) {
    if (!entry.question_id) continue;
    const previous = latest.get(entry.question_id);
    if (!previous || (entry.revision ?? 0) >= (previous.revision ?? 0)) {
      latest.set(entry.question_id, entry);
    }
  }

  const due = [...latest.values()].map(entry => ({ entry, time: instant(entry.due_at ?? entry.due ?? entry.state?.due) }))
    .filter(({ time }) => Number.isFinite(time) && time <= at)
    .sort((first, second) => first.time - second.time);

  const ordered = [];
  let previousGroup = null;
  for (let start = 0; start < due.length;) {
    let end = start + 1;
    while (end < due.length && due[end].time === due[start].time) end++;
    const tied = due.slice(start, end).map(({ entry }) => ({ entry, group: groupOf(entry) }));
    for (let index = tied.length - 1; index > 0; index--) {
      const other = Math.floor(random() * (index + 1));
      [tied[index], tied[other]] = [tied[other], tied[index]];
    }
    while (tied.length) {
      const next = previousGroup == null ? 0 : tied.findIndex(({ group }) => group !== previousGroup);
      const [{ entry, group }] = tied.splice(Math.max(next, 0), 1);
      ordered.push(entry);
      previousGroup = group;
    }
    start = end;
  }
  return ordered;
}

/** Resolve the target and only its genuine prerequisites, all in printed order. */
export function resolveExamkiQuestion(questionId, { questionsById, papersById }) {
  const target = questionsById.get(questionId);
  const paper = papersById.get(target?.paper_id);
  if (!target || paper?.paper_type !== 'real_past_paper') return null;

  const groupIds = target.linked_group?.question_ids || [questionId];
  const order = new Map(groupIds.map((id, index) => [id, index]));
  if (!order.has(questionId)) return null;

  const required = new Set([questionId]);
  const pending = [target];
  for (const question of pending) {
    for (const id of question.depends_on_question_ids || []) {
      const dependency = questionsById.get(id);
      // Existing linked groups validate paper order and official answer options.
      if (!dependency || dependency.paper_id !== target.paper_id
        || !order.has(id) || order.get(id) >= order.get(question.question_id)) return null;
      if (!required.has(id)) {
        required.add(id);
        pending.push(dependency);
      }
    }
  }

  const parts = groupIds.filter(id => required.has(id)).map(id => questionsById.get(id));
  if (parts.some(part => part?.source_type !== 'real_past_paper' || part.historical_only)
    || testPool(parts, papersById).length !== parts.length) return null;
  return { target, paper, parts };
}

/**
 * What Examki can show for a question: its resolved parts when every part has a printable
 * prompt and an exact official scheme, or null. `holds` lists parts held from marking.
 * A card's `maxMarks` must still match the question's tariff.
 */
export function selectExamkiQuestion(questionId, bundle, { holds = new Set(), maxMarks = null } = {}) {
  if (!bundle || bundle.subject?.has_written_exam === false) return null;
  const selection = resolveExamkiQuestion(questionId, bundle);
  if (!selection || (maxMarks != null && selection.target.marks !== maxMarks)) return null;
  if (selection.parts.some(part => holds.has(part.question_id) || part.provenance?.scheme_fallback
    || part.provenance?.scheme_document_kind || part.provenance?.part_scheme_tariff_discrepancy
    || (!part.content?.question_html && !isSafeUrl(part.content?.question_image_url)))) return null;
  return selection;
}
