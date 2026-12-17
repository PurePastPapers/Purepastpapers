// Per-student homework selection. This module never reads or writes progress itself.
import { testEntries, testPool } from './practice-modes.js';

/** Teacher-scoped, attemptable units. The server chooses from this frozen pool. */
export function personalisedCandidates({ bundle, specIndex, specPoints }) {
  if (!Array.isArray(specPoints) || !specPoints.length || specPoints.some(id => typeof id !== 'string' || !id)) {
    throw new Error('Choose at least one specification point.');
  }
  const subjectId = bundle.subject.subject_id;
  if (specPoints.some(id => specIndex.subjectOf(id) !== subjectId)) throw new Error('Specification points must belong to the homework subject.');
  const selected = specIndex.expand(specPoints);
  const all = [...bundle.questionsById.values()];
  // Personalised homework draws on official questions only; AI-written practice is for self-study.
  const pool = testPool(all.filter(q => q.include_in_custom_pool !== false && (q.source_type || 'real_past_paper') === 'real_past_paper'), bundle.papersById);
  const matching = pool.filter(q => [...specIndex.expand(q.primary_spec_points || [])].some(id => selected.has(id)));
  // All linked parts must be attemptable and in the teacher's selected scope.
  const matchedIds = new Set(matching.map(q => q.question_id));
  const entries = testEntries(matching, pool, bundle.questionsById).filter(q => (q.part_ids || [q.question_id]).every(id => matchedIds.has(id)));
  return entries;
}
