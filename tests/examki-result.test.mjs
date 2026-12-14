import assert from 'node:assert/strict';
import test from 'node:test';
import { whyAgain } from '../js/examki/result.js';
import { gradeFromMarks } from '../js/examki/scheduler.js';

test('a pass has no reasons', () => {
  assert.deepEqual(whyAgain({ marksAwarded: 4, maxMarks: 4, ticked: true }), []);
  assert.deepEqual(whyAgain({ marksAwarded: 4, maxMarks: 4, ticked: true, shortParts: [] }), []);
});

test('full marks without the tick is explained as the tick', () => {
  const reasons = whyAgain({ marksAwarded: 4, maxMarks: 4, ticked: false });
  assert.equal(reasons.length, 1);
  assert.match(reasons[0], /did not tick/);
  assert.match(whyAgain({ marksAwarded: 4, maxMarks: 4 })[0], /did not tick/, 'a missing tick counts as unticked');
});

test('full marks on this part but not on an earlier one names the earlier part', () => {
  assert.deepEqual(whyAgain({ marksAwarded: 4, maxMarks: 4, ticked: true, shortParts: ['(a)'] }),
    ['Part (a) was not full marks. Every part has to be full marks.']);
  assert.deepEqual(whyAgain({ marksAwarded: 4, maxMarks: 4, ticked: true, shortParts: ['(a)', '(b)'] }),
    ['Parts (a), (b) were not full marks. Every part has to be full marks.']);
});

test('dropped marks are reported with the score, and the tick is not mentioned over a real miss', () => {
  const reasons = whyAgain({ marksAwarded: 3, maxMarks: 4, ticked: false });
  assert.deepEqual(reasons, ['You scored 3 out of 4 on this question. It needs full marks to pass.']);
  assert.equal(whyAgain({ marksAwarded: 0, maxMarks: 4, ticked: true, shortParts: ['(a)'] }).length, 2);
});

test('the explanation agrees with the grade: no reasons exactly when the scheduler passes it', () => {
  for (const marksAwarded of [0, 3, 4]) {
    for (const ticked of [true, false]) {
      for (const shortParts of [[], ['(a)']]) {
        const passes = gradeFromMarks({ marksAwarded, maxMarks: 4, unaided: ticked && !shortParts.length }) === 3;
        assert.equal(whyAgain({ marksAwarded, maxMarks: 4, ticked, shortParts }).length === 0, passes, JSON.stringify({ marksAwarded, ticked, shortParts }));
      }
    }
  }
});
