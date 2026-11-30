import test from 'node:test';
import assert from 'node:assert/strict';
import { paperDisplayTitle } from '../js/ui/paper-title.js';

test('paper heading removes only the leading sitting and its separator', () => {
  for (const [title, series, expected] of [
    ['June 2023 · A-Level Pure Mathematics 01', 'June', 'A-Level Pure Mathematics 01'],
    ['October 2023 AS Paper 1', 'Autumn', 'AS Paper 1'],
    ['Summer 2023 – Component 1: Poetry · Option A', 'June', 'Component 1: Poetry · Option A'],
    [' June   2023  Paper 1 ', 'June', 'Paper 1'],
    ['June 2022 · Paper 1', 'June', 'June 2022 · Paper 1'],
    ['Paper 1 · June 2023', 'June', 'Paper 1 · June 2023'],
    ['June 20230 · Paper 1', 'June', 'June 20230 · Paper 1'],
    ['Specimen 2023 · Paper 1', 'June', 'Specimen 2023 · Paper 1'],
  ]) assert.equal(paperDisplayTitle({ title, year: 2023, series }), expected);
  assert.equal(paperDisplayTitle({title: 'June 2023 · Official sample', year:2023, is_sample:true}), 'June 2023 · Official sample');
});
