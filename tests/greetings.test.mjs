import assert from 'node:assert/strict';
import test from 'node:test';
import { greetingsFor, pickGreeting } from '../js/ui/greetings.js';

test('there are lots of greetings and every one names the pupil', () => {
  const lines = greetingsFor(new Date(2026, 11, 17, 18, 0)).map((line) => line('Sam'));
  assert.ok(lines.length >= 50, `only ${lines.length} greetings`);
  for (const line of lines) assert.match(line, /Sam/);
  assert.equal(new Set(lines).size, lines.length, 'duplicate greeting');
});

test('time-of-day greetings only show at the right time', () => {
  const at = (h) => greetingsFor(new Date(2026, 2, 11, h, 0)).map((line) => line('Sam'));
  assert.ok(at(8).includes('Good morning, Sam'));
  assert.ok(!at(8).includes('Good evening, Sam'));
  assert.ok(at(19).includes('Good evening, Sam'));
  assert.ok(!at(19).includes('Good morning, Sam'));
  assert.ok(at(23).includes('Burning the midnight oil, Sam?'));
  assert.ok(!at(14).includes('Burning the midnight oil, Sam?'));
});

test('the same greeting never shows twice in a row', () => {
  const date = new Date(2026, 11, 17, 18, 0);
  let previous = pickGreeting('Sam', date, () => 0);
  for (let i = 0; i < 20; i++) {
    const next = pickGreeting('Sam', date, () => 0);
    assert.notEqual(next, previous);
    previous = next;
  }
});
