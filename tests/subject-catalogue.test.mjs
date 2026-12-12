import assert from 'node:assert/strict';
import test from 'node:test';
import { catalogueLevel, familyKey, specificationCount, subjectFamilies } from '../js/engine/subject-catalogue.js';

test('GCSE and International GCSE have different families even on the same board', () => {
  const gcse = { level: 'GCSE', subject: 'English Literature', board: 'Edexcel', spec_code: '1ET0' };
  const igcse = { ...gcse, spec_code: '4ET1', qualifications: [{ label: 'International GCSE' }] };
  const modular = { ...igcse, spec_code: '4XET1', subject: 'English Literature (Modular)' };
  assert.equal(catalogueLevel(igcse), 'International GCSE');
  assert.deepEqual([...subjectFamilies([gcse, igcse, modular]).values()], [[gcse], [igcse, modular]]);
  assert.equal(specificationCount([igcse, modular]), '2 specifications · 1 exam board');
});

test('explicit families group separate specifications and retain distinct subjects', () => {
  const a = { level: 'GCSE', subject: 'Geography A', subject_family: 'Geography', board: 'Edexcel', spec_code: '1GA0' };
  const b = { ...a, subject: 'Geography B', spec_code: '1GB0' };
  const aq = { level: 'GCSE', subject: 'Geography', board: 'AQA', spec_code: '8035' };
  const different = { level: 'GCSE', subject: 'Geology', board: 'Eduqas', spec_code: 'C480QS' };
  const groups = subjectFamilies([a, b, aq, different]);
  assert.deepEqual(groups.get(familyKey(a)), [a, b, aq]);
  assert.deepEqual(groups.get(familyKey(different)), [different]);
  assert.equal(specificationCount(groups.get(familyKey(a))), '3 specifications · 2 exam boards');
});
