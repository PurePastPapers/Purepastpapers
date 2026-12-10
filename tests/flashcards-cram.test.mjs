import test from 'node:test';
import assert from 'node:assert/strict';
import { cardsLater, createCram, DONE_AFTER, MINUTE } from '../js/flashcards/cram.js';
import { createCard, rateCard } from '../js/flashcards/scheduler.js';

const start = Date.parse('2026-01-01T00:00:00.000Z');
const cards = (n) => Array.from({ length: n }, (_, i) => ({ id: `c${i}`, revision: 0, state: createCard(start) }));

test('minutes become cards later; a day or more means done', () => {
  assert.equal(cardsLater(30_000), 1);
  assert.equal(cardsLater(6 * MINUTE), 6);
  assert.equal(cardsLater(DONE_AFTER), null);
});

test('new card grades use the normal FSRS steps as positions', () => {
  const cram = createCram(cards(3), { now: start });
  assert.deepEqual(cram.preview(), { Again: 1, Hard: 6, Good: 10, Easy: null });
});

test('Again brings a card back after one other card; Easy finishes it', () => {
  const cram = createCram(cards(5), { now: start });
  assert.equal(cram.current().id, 'c0');
  assert.equal(cram.rate(1).later, 1);
  assert.equal(cram.current().id, 'c1');
  cram.rate(3);
  assert.equal(cram.current().id, 'c0');
  cram.rate(4);
  assert.equal(cram.learnt, 1);
  assert.equal(cram.seen, 3);
});

test('with nothing else left the waiting card comes straight back, and the cram ends', () => {
  const cram = createCram(cards(1), { now: start });
  cram.rate(3);
  assert.equal(cram.current().id, 'c0');
  let guard = 0;
  while (!cram.finished && guard++ < 50) cram.rate(3);
  assert.ok(cram.finished);
  assert.equal(cram.current(), null);
});

test('mature cards start from their real state and leave on Good', () => {
  let state = createCard(start);
  for (let day = 0; day < 4; day++) state = rateCard(state, 3, start + day * 3 * DONE_AFTER).card;
  const cram = createCram([{ id: 'old', revision: 4, state }], { now: start + 30 * DONE_AFTER });
  assert.equal(cram.preview().Good, null);
  assert.ok(cram.preview().Again >= 1);
});

test('cram never changes the cards it was given', () => {
  const list = cards(2);
  const before = JSON.stringify(list);
  const cram = createCram(list, { now: start });
  cram.rate(1); cram.rate(3);
  assert.equal(JSON.stringify(list), before);
});
