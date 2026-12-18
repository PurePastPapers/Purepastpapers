// What counts as a pass on one part of an Examki review.
//
// A small question has to be full marks. Nobody gets 20/20 on an extended answer, so a question
// worth BIG_QUESTION_MARKS or more passes at 75%. Whole-number arithmetic only (marks * 4 is at
// least max * 3), so the browser, the Edge Function and the database agree exactly; the SQL in
// 20261216120000_examki_big_question_pass.sql repeats this rule.
//
// Pure: no DOM, storage or network. Imported by scheduler.js, which runs on the server too, so
// keep it free of browser-only code.

export const BIG_QUESTION_MARKS = 9;

/** True when `marksAwarded` out of `maxMarks` passes: full marks, or 75% on a big question. */
export function passesMarks(marksAwarded, maxMarks) {
  return maxMarks >= BIG_QUESTION_MARKS ? marksAwarded * 4 >= maxMarks * 3 : marksAwarded === maxMarks;
}

/** The lowest mark that passes: all of them, or three quarters (rounded up) on a big question. */
export function passMark(maxMarks) {
  return maxMarks >= BIG_QUESTION_MARKS ? Math.ceil((maxMarks * 3) / 4) : maxMarks;
}
