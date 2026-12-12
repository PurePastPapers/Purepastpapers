import test from 'node:test';
import assert from 'node:assert/strict';
import { batteryChargeQuestionId, batteryEnergyQuestionId, batteryPrerequisite, motorResistanceQuestionId } from '../js/data/ai-marking-follow-through.js';
import { validateOfficialMark } from '../supabase/functions/ai-marking/openai.ts';

test('typed prerequisite exposes only the canonical preceding number in joules', () => {
  const battery = { question_id: batteryChargeQuestionId, depends_on_question_ids: [batteryEnergyQuestionId] };
  assert.deepEqual(batteryPrerequisite(battery, 'Energy = 20 kJ'), { questionId: batteryEnergyQuestionId, joules: 20000 });
  assert.deepEqual(batteryPrerequisite(battery, '6.91 Wh × 3600 = 24,876 J'), { questionId: batteryEnergyQuestionId, joules: 24876 });
  assert.equal(batteryPrerequisite(battery, 'unknown earlier value'), null);
  assert.equal(batteryPrerequisite({ ...battery, depends_on_question_ids: [motorResistanceQuestionId] }, '20 kJ'), null);
  assert.equal(batteryPrerequisite({ ...battery, question_id: motorResistanceQuestionId }, '20 kJ'), null);
});

test('official validation accepts ordering and equivalent typography without dropping proof requirements', () => {
  const result = {
    status: 'marked',
    points: [
      { id: '2', awarded: 1, support: '0.095Ω', feedback: 'Correct resistance.' },
      { id: '1', awarded: 1, support: '55 ÷ 576', feedback: 'Uses the correct substitution.' },
    ],
  };
  assert.deepEqual(validateOfficialMark(result, 2, 'R = 55÷576 = 0.095 ohms', false).points.map(p => p.id), ['1', '2']);
  assert.equal(validateOfficialMark(result, 2, 'R = 55 ÷ 576 = 0.095 W', false).status, 'abstained');
  assert.equal(validateOfficialMark({ ...result, points: [result.points[0], result.points[0]] }, 2, '0.095 Ω', false).status, 'abstained');
});
