// Why a review counted as "Again", in plain English, so a 4/4 that still comes back is explained.
//
// A review only passes when this question reaches its pass mark (full marks, or 75% on a question
// worth 9 marks or more), every other part shown with it reaches its own pass mark, and the pupil
// ticked "I worked out my answer without help". This mirrors `gradeFromMarks` in scheduler.js and
// the page's own check before it sends a review.
//
// Pure: no DOM, storage or network.

import { BIG_QUESTION_MARKS, passesMarks, passMark } from './pass.js';

/**
 * The reasons a review is Again, most useful first. Empty when it passes.
 * `shortParts` are the labels of the other parts that were below their pass mark.
 */
export function whyAgain({ marksAwarded, maxMarks, ticked, shortParts = [] }) {
  const reasons = [];
  if (!passesMarks(marksAwarded, maxMarks)) {
    reasons.push(maxMarks >= BIG_QUESTION_MARKS
      ? `You scored ${marksAwarded} out of ${maxMarks} on this question. Questions worth ${BIG_QUESTION_MARKS} marks or more pass at ${passMark(maxMarks)}.`
      : `You scored ${marksAwarded} out of ${maxMarks} on this question. It needs full marks to pass.`);
  }
  if (shortParts.length) {
    const labels = shortParts.join(', ');
    reasons.push(`${shortParts.length === 1 ? 'Part' : 'Parts'} ${labels} ${shortParts.length === 1 ? 'was' : 'were'} below the pass mark. Every part has to pass: full marks, or 75% on a part worth ${BIG_QUESTION_MARKS} marks or more.`);
  }
  // Only name the tickbox when it is the one thing missing, so it never buries a real miss.
  if (!reasons.length && ticked !== true) {
    reasons.push('You did not tick "I worked out my answer without help". Tick it when you did, and it counts.');
  }
  return reasons;
}
