import test from 'node:test';
import assert from 'node:assert/strict';
import { printedAnswerSpace, remainingAnswerLines } from '../js/engine/pdf-answer-space.js';
import { answerLineCount } from '../js/engine/test-pdf-render.js';

// A white RGBA canvas with helpers to draw ink.
function canvas(width, height) {
  const data = new Uint8ClampedArray(width * height * 4).fill(255);
  const ink = (x, y) => { const i = (y * width + x) * 4; data[i] = data[i + 1] = data[i + 2] = 0; };
  return {
    image: { data, width, height },
    dots(y, from, to, step = 6) { for (let x = from; x < to; x += step) { ink(x, y); ink(x + 1, y); } },
    rect(x, y, w, h) {
      for (let i = x; i < x + w; i += 1) { ink(i, y); ink(i, y + h); }
      for (let j = y; j <= y + h; j += 1) { ink(x, j); ink(x + w - 1, j); }
    },
    text(x, y, w, h) { // a rough block of glyph strokes
      for (let j = y; j < y + h; j += 1) for (let i = x; i < x + w; i += 1) if ((i * 7 + j * 3) % 5 < 2) ink(i, j);
    },
  };
}

test('printed dotted answer lines are counted, text is not', () => {
  const page = canvas(900, 300);
  page.text(80, 20, 600, 14);
  page.dots(120, 80, 820);
  page.dots(170, 80, 820);
  assert.deepEqual(printedAnswerSpace(page.image), { lines: 2, choiceBoxes: false });

  const plain = canvas(900, 200);
  plain.text(80, 20, 600, 14);
  plain.text(80, 60, 600, 14);
  assert.deepEqual(printedAnswerSpace(plain.image), { lines: 0, choiceBoxes: false });
});

test('stacked multiple-choice boxes and an OCR answer box are found', () => {
  const choices = canvas(900, 320);
  for (const y of [40, 100, 160, 220]) choices.rect(120, y, 18, 18);
  assert.equal(printedAnswerSpace(choices.image).choiceBoxes, true);

  const ocr = canvas(900, 120);
  ocr.rect(300, 40, 36, 36);
  assert.equal(printedAnswerSpace(ocr.image).choiceBoxes, true);

  const two = canvas(900, 200);
  for (const y of [40, 100]) two.rect(120, y, 14, 14);
  assert.equal(printedAnswerSpace(two.image).choiceBoxes, false);
});

test('ruled lines are only added for answer space the crop does not print', () => {
  assert.equal(remainingAnswerLines(answerLineCount(1), 1, { lines: 0, choiceBoxes: true }), 0);
  assert.equal(remainingAnswerLines(answerLineCount(1), 1, { lines: 2, choiceBoxes: false }), 0);
  assert.equal(remainingAnswerLines(answerLineCount(4), 4, { lines: 1, choiceBoxes: false }), answerLineCount(4) - 2);
  assert.equal(remainingAnswerLines(answerLineCount(9), 9, { lines: 0, choiceBoxes: true }), answerLineCount(9));
  assert.equal(remainingAnswerLines(answerLineCount(2), 2, null), answerLineCount(2));
});
