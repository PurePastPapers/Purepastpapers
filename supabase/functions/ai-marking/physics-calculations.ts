import { batteryChargeQuestionId, batteryEnergyJoules, batteryEnergyQuestionId,
  finalPhysicsQuantity, motorResistanceQuestionId, normalizePhysicsNumber } from '../../../js/data/ai-marking-follow-through.js';
import type { Mark } from './openai.ts';

export const physicsCalculationRevision = 'reviewed-physics-calculations-v1';

export function checkedBatteryEnergy(input: unknown): number | null {
  if (!input || typeof input !== 'object' || Array.isArray(input)) return null;
  const record = input as Record<string, unknown>;
  return record.questionId === batteryEnergyQuestionId ? batteryEnergyJoules(record.joules) : null;
}

export const batteryChargeRules = [
  'There are two marks for this particular question.',
  'Point 1 rewards use of V = W/Q or an equivalent substitution or rearrangement.',
  'Point 2 rewards the correct charge with coulombs or a valid equivalent unit.',
  'The official answers are about 6512 C from 24876 J or 6545 C from the printed show-that value of 25000 J.',
  'Accept appropriate rounding and a correct final answer alone for full marks.',
  'For error carried forward, also allow the supplied earlier energy in joules divided by 3.82 V.',
  'If no earlier energy is supplied, assess the working and the official values as usual. Do not assume a private earlier answer.',
  'A wrong or missing unit ordinarily loses the accuracy mark only. A wrong answer or unit is not grounds to abstain.',
  'For typed work use the student’s exact notation in support, including their unit. The supplied earlier value is context; quote the current answer for each award.',
].join(' ');

export const motorResistanceRules = [
  'This selected part is worth exactly two marks. A printed total of six refers to the whole question and must be ignored.',
  'Point 1 rewards use of P = I²R or an equivalent rearrangement with 55 W and 24 A.',
  'Point 2 rewards the correct resistance, about 0.095 ohms, including the unit or a valid equivalent.',
  'Accept an appropriately rounded correct final answer with the unit for both marks.',
  'An incorrect or missing unit loses the accuracy mark when the method is demonstrated or implied.',
  'An incorrect numerical value can earn a method mark or zero. Score it instead of abstaining.',
].join(' ');

const rounded = (value: number, digits: number) => Number(value.toPrecision(digits));

function matchesValue(value: number, expected: number) {
  if (!Number.isFinite(value) || Math.sign(value) !== Math.sign(expected)) return false;
  return Math.abs(value - expected) < 0.000001 || rounded(value, 3) === rounded(expected, 3) ||
    [2, 3, 4, 5, 6].some(digits => value === rounded(expected, digits));
}

function coulombs(value: number, unit: string) {
  if (/^c(?:oulombs?)?$/i.test(unit)) return value;
  if (/^kc$|^kilocoulombs?$/i.test(unit)) return value * 1000;
  if (unit === 'mC' || /^millicoulombs?$/i.test(unit)) return value / 1000;
  if (/^[μu]c$|^microcoulombs?$/i.test(unit)) return value / 1_000_000;
  return null;
}

const calculationRubrics = {
  [batteryChargeQuestionId]: {
    value: (earlier: number | null) => [24876 / 3.82, 24900 / 3.82, 25000 / 3.82, ...(earlier === null ? [] : [earlier / 3.82])],
    standardUnit: 'coulombs (C)',
    quantityLabel: 'charge',
    unit: coulombs,
    method: /\bq\s*=\s*(?:w|e|energy)\s*[\/÷]\s*(?:v|voltage)\b|\bv\s*=\s*(?:w|e|energy)\s*[\/÷]\s*q\b|\d(?:\s*(?:k?j))?\s*[\/÷]\s*3\.82\b/i,
    credit: 'You used the relationship between energy, voltage and charge.',
    tip: 'Divide the energy in joules by the voltage to find the charge.',
  },
  [motorResistanceQuestionId]: {
    value: () => [55 / 24 ** 2],
    standardUnit: 'ohms (Ω)',
    quantityLabel: 'resistance',
    unit(value: number, unit: string) {
      if (/^(?:ω|ohms?)$/i.test(unit)) return value;
      if (/^k(?:ω|ohms?)$/i.test(unit)) return value * 1000;
      if (/^m[ωΩ]$|^milliohms?$/i.test(unit) && !unit.startsWith('M')) return value / 1000;
      return null;
    },
    method: /\bp\s*=\s*i\s*\^?2\s*(?:[×*]\s*)?r\b|\br\s*=\s*p\s*[\/÷]\s*i\s*\^?2\b|55\s*(?:w\s*)?[\/÷]\s*\(?24\s*(?:\^?2\b|[×x*]\s*24\b)|55\s*[\/÷]\s*576\b/i,
    credit: 'You used the relationship between power, current and resistance.',
    tip: 'Divide the power by the square of the current.',
  },
} as const;

/** Score recognizable typed answers. Richer working uses the exact official rubric. */
export function reviewedPhysicsCalculation(questionId: string, answer: string, earlier: number | null): Mark | null {
  const rubric = calculationRubrics[questionId as keyof typeof calculationRubrics];
  if (!Object.hasOwn(calculationRubrics, questionId) || !answer) return null;
  const text = normalizePhysicsNumber(answer);
  if (/\b(?:or|alternatively|crossed out)\b|\u0336/i.test(text)) return null;
  const final = finalPhysicsQuantity(text);
  const methodWritten = rubric.method.test(text);
  const standalone = !/[=\n;]/.test(text) && Boolean(final);
  if (!final && !methodWritten) return null;

  const expected = rubric.value(earlier);
  const value = final ? rubric.unit(final.number, final.unit) : null;
  const accuracy = value !== null && expected.some(target => matchesValue(value, target));
  const correctMagnitude = final !== null && value === null && expected.some(target => matchesValue(final.number, target));
  if (!accuracy && !methodWritten && !correctMagnitude && !standalone) return null;

  const method = accuracy || methodWritten || correctMagnitude;
  return {
    status: 'marked', maxMarks: 2, marks: Number(method) + Number(accuracy),
    points: [
      { id: '1', awarded: Number(method), feedback: method ? rubric.credit : rubric.tip },
      { id: '2', awarded: Number(accuracy), feedback: accuracy
        ? `The ${rubric.quantityLabel} and its unit are correct.`
        : correctMagnitude ? `Give the ${rubric.quantityLabel} in ${rubric.standardUnit}.`
          : `Check the calculation and give the ${rubric.quantityLabel} in ${rubric.standardUnit}.` },
    ],
  };
}
