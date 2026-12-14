// Why a review counted as "Again", in plain English, so a 4/4 that still comes back is explained.
//
// A review only passes when the question is full marks, every other part shown with it is full
// marks, and the pupil ticked "I worked out my answer without help". This mirrors
// `gradeFromMarks` in scheduler.js and the page's own check before it sends a review.
//
// Pure: no DOM, storage or network.

/**
 * The reasons a review is Again, most useful first. Empty when it passes.
 * `shortParts` are the labels of the other parts that were not full marks.
 */
export function whyAgain({ marksAwarded, maxMarks, ticked, shortParts = [] }) {
  const reasons = [];
  if (marksAwarded !== maxMarks) {
    reasons.push(`You scored ${marksAwarded} out of ${maxMarks} on this question. It needs full marks to pass.`);
  }
  if (shortParts.length) {
    const labels = shortParts.join(', ');
    reasons.push(`${shortParts.length === 1 ? 'Part' : 'Parts'} ${labels} ${shortParts.length === 1 ? 'was' : 'were'} not full marks. Every part has to be full marks.`);
  }
  // Only name the tickbox when it is the one thing missing, so it never buries a real miss.
  if (!reasons.length && ticked !== true) {
    reasons.push('You did not tick "I worked out my answer without help". Tick it when you did, and it counts.');
  }
  return reasons;
}
