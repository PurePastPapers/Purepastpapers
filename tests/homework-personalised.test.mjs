import test from 'node:test';
import assert from 'node:assert/strict';
import { personalisedCandidates } from '../js/engine/homework-personalised.js';
const question = (id, point) => ({ question_id: id, subject_id: 's', paper_id: 'p', source_type: 'real_past_paper', marks: 4, primary_spec_points: [point], content: { question_html: 'Q', mark_scheme_html: 'A' } });
const qs = [question('a', 'one'), question('b', 'one'), question('c', 'two')];
const bundle = { subject: { subject_id: 's' }, questionsById: new Map(qs.map(q => [q.question_id, q])), papersById: new Map([['p', { paper_type: 'real_past_paper' }]]) };
const specIndex = { subjectOf: id => ['one', 'two', 'topic'].includes(id) ? 's' : 'other', expand: ids => new Set(ids.flatMap(id => id === 'topic' ? ['one', 'two'] : [id])) };
test('teacher candidate pool uses only the selected specification points', () => {
 assert.deepEqual(personalisedCandidates({ bundle, specIndex, specPoints:['one'] }).map(q => q.question_id), ['a','b']);
 assert.throws(() => personalisedCandidates({ bundle, specIndex, specPoints:['foreign'] }));
});
test('linked units cannot introduce out-of-scope parts', () => {
 const a = { ...qs[0], linked_group: { id: 'LINKED_a', question_ids: ['a', 'c'] } };
 const c = { ...qs[2], linked_group: { id: 'LINKED_a', question_ids: ['a', 'c'] } };
 const linked = { ...bundle, questionsById: new Map([[a.question_id,a],[c.question_id,c]]) };
 assert.deepEqual(personalisedCandidates({ bundle:linked, specIndex, specPoints:['one'] }), []);
 assert.equal(personalisedCandidates({ bundle:linked, specIndex, specPoints:['topic'] }).length, 1);
});
test('teacher reporting uses each submitted pupil snapshot for marks and labels', async () => {
 const { normalisePersonalisedResults } = await import('../js/ui/views/personalised-homework.js');
 const result = normalisePersonalisedResults({ recipients: [{ student_id:'s1', submitted_at:'now', snapshot:{ groups:[{parts:[{id:'a',maxMarks:4,topics:[{id:'t',label:'Topic'}],specPoints:[{id:'p',label:'Point'}]}]}]}, answers:[{question_id:'a',mark:1}] }, {student_id:'s2',submitted_at:null,answers:null}] });
 assert.equal(result.students[0].answers[0].lost_marks,3);
 assert.deepEqual(result.students[0].answers[0].spec_points,[{id:'p',label:'Point'}]);
 assert.deepEqual(result.students[1].answers,[]);
});
