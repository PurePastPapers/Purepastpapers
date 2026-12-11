// Finds the answer space an official question crop already carries, so the PDF does not
// rule a second set of lines under it. Two things count:
//  - printed answer lines: rows of evenly spaced dots running across the page;
//  - answer boxes for a multiple-choice or tick question: three or more boxes of one size
//    stacked in a column (Edexcel/AQA), or one empty box big enough to write a letter in
//    (OCR "Your answer").
// Works on RGBA pixels ({ data, width, height }, as from getImageData). The outer 5% of each
// side is ignored: Pearson crops carry a hatched "do not write in this area" margin there.

const DARK = 600; // r + g + b below this is ink (a grey of about 200)

function inkRows(pixels, width, height, left, right) {
  const rows = new Array(height);
  for (let y = 0; y < height; y += 1) {
    const row = new Uint8Array(right - left);
    const base = y * width * 4;
    for (let x = left; x < right; x += 1) {
      const index = base + x * 4;
      row[x - left] = pixels[index] + pixels[index + 1] + pixels[index + 2] < DARK ? 1 : 0;
    }
    rows[y] = row;
  }
  return rows;
}

/** Start and length of every run of ink in one row. */
function runsOf(row) {
  const starts = [];
  const lengths = [];
  let start = -1;
  for (let x = 0; x <= row.length; x += 1) {
    const ink = x < row.length && row[x];
    if (ink && start < 0) start = x;
    else if (!ink && start >= 0) { starts.push(start); lengths.push(x - start); start = -1; }
  }
  return { starts, lengths };
}

const sum = (row, from = 0, to = row.length) => {
  let total = 0;
  for (let x = from; x < to; x += 1) total += row[x];
  return total;
};

function median(values) {
  const sorted = [...values].sort((a, b) => a - b);
  return sorted[Math.floor(sorted.length / 2)];
}

/** Rows of printed dots (Edexcel, AQA and OCR answer lines), merged into lines. */
function dottedLines(rows, width, height) {
  const found = [];
  const dotLength = Math.max(3, width * 0.004);
  for (let y = 0; y < height; y += 1) {
    const row = rows[y];
    if (sum(row) < 15) continue;
    const { starts, lengths } = runsOf(row);
    const dots = starts.filter((_, index) => lengths[index] <= dotLength);
    if (dots.length < 15) continue;
    const gaps = dots.slice(1).map((x, index) => x - dots[index]);
    const step = median(gaps);
    if (step > width * 0.02 || step < 2) continue;
    // The longest stretch of evenly spaced dots: text has short runs too, but not regular ones.
    let best = 0, bestStart = 0, current = 0, start = 0;
    gaps.forEach((gap, index) => {
      if (Math.abs(gap - step) <= Math.max(1.5, step * 0.35)) current += 1;
      else { current = 0; start = index + 1; }
      if (current > best) { best = current; bestStart = start; }
    });
    if (best < 15 || best * step < width * 0.15) continue;
    const from = dots[bestStart];
    const to = dots[bestStart + best] + 1;
    // A dotted line stands alone: the rows just above and below it are (nearly) blank there.
    const own = sum(row, from, to);
    const near = Math.max(sum(rows[Math.max(0, y - 4)], from, to), sum(rows[Math.min(height - 1, y + 4)], from, to));
    if (near > own * 0.35) continue;
    found.push(y);
  }
  const lines = [];
  for (const y of found) {
    const last = lines[lines.length - 1];
    if (last && y - last[1] <= 3) last[1] = y;
    else lines.push([y, y]);
  }
  return lines.length;
}

/** Small closed rectangles with white surroundings (answer boxes, not letters or photos). */
function answerBoxes(rows, width, height) {
  const columns = new Map();
  for (let y = 0; y < height; y += 1) {
    const { starts, lengths } = runsOf(rows[y]);
    starts.forEach((x, index) => {
      const length = lengths[index];
      if (length < width * 0.012 || length > width * 0.08) return;
      const key = Math.floor(x / 3);
      if (!columns.has(key)) columns.set(key, []);
      columns.get(key).push([y, x, length]);
    });
  }
  const found = [];
  const inkFraction = (top, bottom, left, right) => {
    let ink = 0;
    for (let y = top; y < bottom; y += 1) ink += sum(rows[y], left, right);
    return ink;
  };
  for (const segments of columns.values()) {
    for (let i = 0; i < segments.length; i += 1) {
      const [top, x, length] = segments[i];
      for (let j = i + 1; j < segments.length; j += 1) {
        const [bottom, x2, length2] = segments[j];
        const tall = bottom - top;
        if (tall < length * 0.4 || tall < width * 0.01) continue;
        if (tall > length * 1.4) break;
        if (Math.abs(length2 - length) > 3 || Math.abs(x2 - x) > 2) continue;
        let leftSide = 0, rightSide = 0;
        for (let y = top; y < bottom; y += 1) {
          if (rows[y][x] || rows[y][x + 1]) leftSide += 1;
          if (rows[y][x + length - 1] || rows[y][x + length - 2]) rightSide += 1;
        }
        if (leftSide < tall * 0.9 || rightSide < tall * 0.9) continue;
        const r0 = Math.max(0, top - 5), r1 = Math.min(height, bottom + 6);
        const c0 = Math.max(0, x - 5), c1 = Math.min(width, x + length + 5);
        const inner0 = Math.max(0, top - 1), inner1 = Math.min(height, bottom + 2);
        const ring = inkFraction(r0, r1, c0, c1) - inkFraction(inner0, inner1, Math.max(0, x - 1), Math.min(width, x + length + 1));
        const ringArea = (r1 - r0) * (c1 - c0) - (inner1 - inner0) * (Math.min(width, x + length + 1) - Math.max(0, x - 1));
        const innerArea = Math.max(0, tall - 5) * Math.max(0, length - 6);
        const inside = innerArea ? inkFraction(top + 3, bottom - 2, x + 3, x + length - 3) / innerArea : 1;
        if (ringArea <= 0 || ring / ringArea > 0.12 || inside > 0.35) break;
        found.push({ x, y: top, width: length, height: tall, inside });
        break;
      }
    }
  }
  const boxes = [];
  for (const box of found.sort((a, b) => a.y - b.y || a.x - b.x)) {
    if (!boxes.some(other => Math.abs(other.x - box.x) < 6 && Math.abs(other.y - box.y) < 6)) boxes.push(box);
  }
  return boxes;
}

/** The most boxes of one size stacked in a column, each clear of the one above. */
function stackedBoxes(boxes, width) {
  let most = 0;
  for (const box of boxes) {
    const tops = boxes
      .filter(other => Math.abs(other.x - box.x) <= width * 0.012
        && Math.abs(other.width - box.width) <= Math.max(3, box.width * 0.15)
        && Math.abs(other.height - box.height) <= Math.max(3, box.height * 0.2))
      .map(other => other.y)
      .sort((a, b) => a - b);
    let chain = 0, last = -Infinity;
    for (const y of tops) {
      if (y - last >= box.height * 1.5) { chain += 1; last = y; }
    }
    most = Math.max(most, chain);
  }
  return most;
}

/**
 * What answer space the crop already prints: `{ lines, choiceBoxes }`. `lines` counts the
 * dotted answer lines; `choiceBoxes` is true for multiple-choice or tick-box layouts.
 */
export function printedAnswerSpace({ data, width, height }) {
  if (!data || width < 120 || height < 20) return { lines: 0, choiceBoxes: false };
  const left = Math.floor(width * 0.05);
  const right = width - left;
  const inner = right - left;
  const rows = inkRows(data, width, height, left, right);
  const lines = dottedLines(rows, inner, height);
  const boxes = answerBoxes(rows, inner, height);
  const letterBox = boxes.some(box => box.width >= inner * 0.028 && box.inside < 0.03);
  return { lines, choiceBoxes: stackedBoxes(boxes, inner) >= 3 || letterBox };
}

/**
 * Ruled lines still to draw under a crop, given the lines a mark tariff would get on its own.
 * A tick-box or multiple-choice question (up to 2 marks) is answered in its boxes. Printed
 * dotted lines count double: exam papers rule about two lines per mark, the PDF 1.6.
 */
export function remainingAnswerLines(wanted, marks, printed) {
  if (!printed) return wanted;
  if (printed.choiceBoxes && Number(marks) <= 2) return 0;
  return Math.max(0, wanted - 2 * (printed.lines || 0));
}
