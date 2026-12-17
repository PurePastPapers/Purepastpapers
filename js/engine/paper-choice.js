import { isCompletePaper } from './analytics.js';
import { collapseLinked } from './linked-parts.js';

export function paperPracticeEntries(questions, questionsById) {
  return collapseLinked(questions, questionsById)
    .filter(entry => (entry.parts || [entry]).every(unit => !unit.context?.required_stimulus_unavailable));
}

export function canSitPaper(paper, { hasQuestions, hasPaperPdf }) {
  return !paper.resources_only && isCompletePaper(paper) && (hasQuestions || hasPaperPdf);
}

// AQA prints the shared two-booklet duration on each 50-mark option.
// Derive practice pacing from the official metadata so catalogue imports keep their original values.
export function isAqaFurtherMathsPaper3Option(paper) {
  return paper?.subject_id === 'AQA_ALEVEL_FMATH_7367' && /^3[DMS]$/.test(paper.paper_code)
    && paper.total_marks === 50 && paper.duration_minutes === 120;
}

export const AQA_FURTHER_MATHS_PAPER_3_NOTE =
  'AQA Paper 3 combines two options for 100 marks in 2 hours. Suggested practice for this 50-mark option is 1 hour.';

// The two 32-mark booklets share one sitting. The 2021 and 2022
// editions have their own 55-minute timing and no shared label.
export function isPearsonHistoryBooklet(paper) {
  return paper?.subject_id === 'EDX_GCSE_HIST_1HI0' && /^(?:B[1-4]|P[1-5])$/.test(paper.paper_code)
    && paper.total_marks === 32 && [105,110].includes(paper.duration_minutes)
    && /both Paper 2 booklets/i.test(paper.duration_label || '');
}

export function paperPracticeMinutes(paper) {
  if (isPearsonHistoryBooklet(paper)) return Math.ceil(paper.duration_minutes / 2);
  return isAqaFurtherMathsPaper3Option(paper) ? 60 : paper.duration_minutes;
}

export function optionPracticeNote(paper) {
  if (isAqaFurtherMathsPaper3Option(paper)) return AQA_FURTHER_MATHS_PAPER_3_NOTE;
  if (!isPearsonHistoryBooklet(paper)) return null;
  return 'Edexcel History Paper 2 allows ' + paper.duration_minutes +
    ' minutes for both booklets. Suggested practice for this 32-mark booklet is ' +
    paperPracticeMinutes(paper) + ' minutes.';
}

/** Derive option time from the mark tariff rather than scaling the imported estimate. */
export function questionPracticeMinutes(question, paper) {
  return question.source_type === 'real_past_paper' && (isAqaFurtherMathsPaper3Option(paper) || isPearsonHistoryBooklet(paper))
    ? question.marks * paperPracticeMinutes(paper) / paper.total_marks
    : question.estimated_minutes;
}

// A paper option may be one essay or several scored parts of a numbered question.
export const DISTINCT_WORKS = 'two_distinct_works';

export function paperChoiceGroups(paper) {
  return (paper.choice_groups || []).map((group, index) => {
    const count = paper.choice_choose?.[index];
    return {
      count: Number.isInteger(count) && count > 0 ? Math.min(count, group.length) : 1,
      options: group.map(option => Array.isArray(option) ? option : [option]),
    };
  });
}

export function paperWorkChoicesValid(questionIds, questionsById) {
  if (questionIds.length !== 2) return false;
  const [first, second] = questionIds.map(id => questionsById?.get(id)?.work);
  return Boolean(first?.id && second?.id && first.id !== second.id
    && ['text', 'film'].includes(first.type) && ['text', 'film'].includes(second.type)
    && (first.type === 'text' || second.type === 'text'));
}

function paperSittingWorkChoicesValid(paper, questionIds, questionsById) {
  const [group] = paperChoiceGroups(paper);
  if (!group) return false;
  const options = new Set(group.options.flat());
  const compulsory = paper.question_ids.filter(id => !options.has(id));
  return questionIds.length === compulsory.length + 2
    && compulsory.every(id => questionIds.includes(id))
    && paperWorkChoicesValid(questionIds.filter(id => options.has(id)), questionsById);
}

/** Returns the compulsory questions and exactly the chosen options in paper order.
 * Null means the selection is incomplete or invalid. */
export function paperQuestionSelection(paper, groups, selections, questionsById) {
  const excluded = new Set();
  const kept = new Set();
  for (const [index, { count, options }] of groups.entries()) {
    const selected = new Set(selections[index]);
    if (selected.size !== count || [...selected].some(option => !Number.isInteger(option) || option < 0 || option >= options.length)) return null;
    // The two alternatives within a 4HI1 depth study share the compulsory parts.
    if (paper.subject_id === 'EDX_IGCSE_HIST_4HI1' && selected.size > 1) {
      const chosenIds = [...selected].flatMap(option => options[option]);
      if (new Set(chosenIds).size !== chosenIds.length) return null;
    }
    options.forEach((option, optionIndex) => {
      option.forEach(id => (selected.has(optionIndex) ? kept : excluded).add(id));
    });
  }
  // Options may share questions (AQA GCSE Geography June 2022 Paper 2: Section B, or Question 3 plus one of
  // Questions 4, 5, 6), so a question in any chosen option stays in.
  for (const id of kept) excluded.delete(id);
  const selected = paper.question_ids.filter(id => !excluded.has(id));
  if (paper.choice_rule === DISTINCT_WORKS && !paperSittingWorkChoicesValid(paper, selected, questionsById)) return null;
  return selected;
}

/** An incomplete extraction can be sat from the original source for its official total. */
export function paperSessionQuestionIds(paper, questionIds, questionsById) {
  if (paper.choice_rule === DISTINCT_WORKS && !paperSittingWorkChoicesValid(paper, questionIds, questionsById)) return [];
  const questions = questionIds.map(id => questionsById.get(id));
  if (questions.some(question => !question || question.context?.required_stimulus_unavailable)) return [];
  const marks = questions.reduce((sum, question) => sum + question.marks, 0);
  return marks === paper.total_marks ? questionIds : [];
}

// A paper can have the right raw mark sum but no complete route, or a single
// valid alternative among several redacted ones. Keep the published indexes
// intact for the choice labels and for selections with shared questions.
export function paperSittingOptions(paper, questionsById) {
  const groups = paperChoiceGroups(paper).map(group => ({ ...group, available: new Set() }));
  if (!paper.question_ids?.length || paper.historical_only || paper.resources_only || !isCompletePaper(paper)
      || (paper.choice_rule && paper.choice_rule !== DISTINCT_WORKS)) return { groups, interactive: false };

  let interactive = false;
  let remaining = groups.reduce((n,g) => n + g.options.length, 0);
  const selections = groups.map(() => []);
  // Use the same scoring, work and shared-option rules as the session.
  // Stop once every option has been seen in at least one complete route.
  function visit(i, start) {
    if (i === groups.length) {
      const ids = paperQuestionSelection(paper, groups, selections, questionsById);
      if (!ids || !paperSessionQuestionIds(paper, ids, questionsById).length) return;
      interactive = true;
      selections.forEach((chosen, index) => {
        const { available } = groups[index];
        for (const option of chosen) {
          if (!available.has(option)) remaining--;
          available.add(option);
        }
      });
      return;
    }
    const { count, options } = groups[i];
    const selected = selections[i];
    if (selected.length === count) return visit(i + 1, 0);
    const last = options.length - count + selected.length;
    for (let k = start; k <= last && remaining; k++) {
      selected.push(k);
      visit(i, k + 1);
      selected.pop();
    }
  }
  visit(0, 0);
  return { groups, interactive };
}

export function canAssignPaper(paper, questionsById) {
  return Boolean(paper && !paper.is_sample && paperSittingOptions(paper, questionsById).interactive);
}
