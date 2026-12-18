import assert from 'node:assert/strict';
import test from 'node:test';
import { passesMarks, passMark } from '../js/examki/pass.js';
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
    ['Part (a) was below the pass mark. Every part has to pass: full marks, or 75% on a part worth 9 marks or more.']);
  assert.deepEqual(whyAgain({ marksAwarded: 4, maxMarks: 4, ticked: true, shortParts: ['(a)', '(b)'] }),
    ['Parts (a), (b) were below the pass mark. Every part has to pass: full marks, or 75% on a part worth 9 marks or more.']);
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

test('a big question names its pass mark, and 75% passes it', () => {
  assert.deepEqual(whyAgain({ marksAwarded: 14, maxMarks: 20, ticked: true }),
    ['You scored 14 out of 20 on this question. Questions worth 9 marks or more pass at 15.']);
  assert.deepEqual(whyAgain({ marksAwarded: 15, maxMarks: 20, ticked: true }), []);
  assert.deepEqual(whyAgain({ marksAwarded: 7, maxMarks: 9, ticked: true }), []);
  assert.match(whyAgain({ marksAwarded: 6, maxMarks: 9, ticked: true })[0], /pass at 7\./);
  assert.match(whyAgain({ marksAwarded: 15, maxMarks: 20, ticked: false })[0], /did not tick/, 'a pass mark without the tick is still Again');
  assert.match(whyAgain({ marksAwarded: 7, maxMarks: 8, ticked: true })[0], /needs full marks/, 'under 9 marks it is still full marks');
});

test('the pass rule: full marks below 9, 75% from 9 up, exact at every boundary', () => {
  for (let max = 1; max <= 60; max++) {
    for (let marks = 0; marks <= max; marks++) {
      const expected = max >= 9 ? marks / max >= 0.75 : marks === max;
      assert.equal(passesMarks(marks, max), expected, `${marks}/${max}`);
    }
    assert.ok(passesMarks(passMark(max), max), `the pass mark passes: ${max}`);
    if (max >= 9) assert.equal(passesMarks(passMark(max) - 1, max), false, `one below the pass mark fails: ${max}`);
  }
  assert.deepEqual([8, 9, 10, 12, 20, 40].map(passMark), [8, 7, 8, 9, 15, 30]);
});
