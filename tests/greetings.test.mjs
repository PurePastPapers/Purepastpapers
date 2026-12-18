import assert from 'node:assert/strict';
import test from 'node:test';
import { DAILY_GREETINGS } from '../js/ui/greetings-daily.js';
import { DEFAULT_NOTE, greetingFor } from '../js/ui/greetings.js';

test('every date of the year, 29 February included, has a greeting that names the pupil', () => {
  const day = new Date(2024, 0, 1); // a leap year
  let count = 0;
  while (day.getFullYear() === 2024) {
    const { heading, note } = greetingFor('Sam', day, () => 0);
    assert.match(heading, /Sam/, `${day.toDateString()}: ${heading}`);
    assert.doesNotMatch(heading, /\[name\]/);
    assert.ok(note.length > 0);
    count += 1;
    day.setDate(day.getDate() + 1);
  }
  assert.equal(count, 366);
  assert.equal(Object.keys(DAILY_GREETINGS).length, 366);
});

test('special days carry their own note, or keep the usual line when they have none', () => {
  assert.deepEqual(greetingFor('Sam', new Date(2026, 11, 25)), { heading: 'Merry Christmas, Sam', note: DEFAULT_NOTE });
  const newton = greetingFor('Sam', new Date(2027, 0, 4));
  assert.equal(newton.heading, 'Gravity says hi, Sam');
  assert.match(newton.note, /Isaac Newton/);
  assert.deepEqual(greetingFor('Sam', new Date(2027, 0, 6)), {
    heading: 'Happy Epiphany, Sam',
    note: 'Epiphany, the twelfth day of Christmas, is on 6 January',
  });
});

test('no greeting is used on two dates', () => {
  const lines = Object.values(DAILY_GREETINGS).map((entry) => entry.greeting);
  assert.equal(new Set(lines).size, lines.length);
});

test('a date with two greetings can show either', () => {
  const first = greetingFor('Sam', new Date(2027, 1, 28), () => 0.9).heading;
  const second = greetingFor('Sam', new Date(2027, 1, 28), () => 0.1).heading;
  assert.deepEqual([first, second], ['Strong bonds, Sam', 'Last day of February, Sam']);
});
