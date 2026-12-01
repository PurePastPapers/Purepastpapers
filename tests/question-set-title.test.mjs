import assert from 'node:assert/strict';
import { test } from 'node:test';
import { getSession, init } from '../js/data/api.js';
import { linkGroups } from '../js/engine/linked-parts.js';
import { startQuestionSet } from '../js/ui/student.js';

test('a manually selected set counts a dependency and its target as one question', async () => {
  await init();
  const question = (question_id, question_number, part_label, prerequisites = []) => ({
    question_id, question_number, part_label, paper_id: 'P',
    depends_on_question_ids: prerequisites,
  });
  const units = [
    question('A', '4', '(b)'),
    question('B', '4', '(c)', ['A']),
    question('C', '5', ''),
  ];
  const paper = { paper_id: 'P', question_ids: units.map(unit => unit.question_id) };
  const questionIndex = new Map(units.map(unit => [unit.question_id, unit]));
  linkGroups(questionIndex, new Map([[paper.paper_id, paper]]));
  let route;
  await startQuestionSet({
    subject: { subject_id: 'math', subject: 'Further Mathematics' },
    questions: units.map(unit => questionIndex.get(unit.question_id)),
  }, path => { route = path; });
  const session = getSession(route.split('/').at(-1));
  assert.equal(session.title, 'Further Mathematics: 2 chosen questions');
  assert.deepEqual(session.question_ids, paper.question_ids);
});
