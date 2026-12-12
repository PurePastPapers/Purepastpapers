export const motorResistanceQuestionId = 'EDX_9PH0_2022_JUNE_01_Q11_U02';
export const batteryEnergyQuestionId = 'EDX_8PH0_2016_JUNE_01_Q14_U01';
export const batteryChargeQuestionId = 'EDX_8PH0_2016_JUNE_01_Q14_U02';

const quantity = '[+-]?(?:[0-9]+(?:\\.[0-9]+)?|\\.[0-9]+)(?:[ ]*(?:e|[x×][ ]*10[ ]*\\^?[ ]*)[+-]?[0-9]+)?';

export function normalizePhysicsNumber(value) {
  return String(value).trim().normalize('NFKC')
    .replace(/\u2212/g, '-')
    .replace(/(?<=\d)[, ](?=\d{3}(?!\d))/g, '');
}

export function parsePhysicsNumber(token) {
  return Number(token.replace(/[ ]*(?:e|[x×][ ]*10[ ]*\^?[ ]*)/i, 'e'));
}

export function finalPhysicsQuantity(value, units = '[A-Za-zμΩ]+') {
  const lastLine = normalizePhysicsNumber(value).split(/[\n;=]/).at(-1)?.trim();
  const match = lastLine?.match(new RegExp(`^(?:the (?:(?:maximum|stored) (?:charge|energy)|resistance) is |my calculation gives )?(${quantity})(?:[ ]*(${units}))?[.]?$`, 'i'));
  if (!match) return null;
  const number = parsePhysicsNumber(match[1]);
  return Number.isFinite(number) && Math.abs(number) <= 1e9 ? { number, unit: match[2] || '' } : null;
}

export function batteryEnergyJoules(joules) {
  return typeof joules === 'number' && Number.isFinite(joules) && Math.abs(joules) <= 1e9 ? joules : null;
}

export function batteryPrerequisite(question, answer) {
  if (question?.question_id !== batteryChargeQuestionId || question.depends_on_question_ids?.length !== 1 ||
      question.depends_on_question_ids[0] !== batteryEnergyQuestionId || typeof answer !== 'string' ||
      answer.length > 6000) return null;
  const energy = finalPhysicsQuantity(answer, 'k?j(?:oules?)?');
  if (!energy?.unit) return null;
  const joules = batteryEnergyJoules(energy.unit[0].toLowerCase() === 'k' ? energy.number * 1000 : energy.number);
  return joules === null ? null : { questionId: batteryEnergyQuestionId, joules };
}
