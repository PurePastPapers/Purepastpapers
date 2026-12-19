#!/usr/bin/env node
/**
 * Recompute and assert every mathematical/statistical value in
 * tools/psychology/ai/p2c-questions.md and p2c-schemes.md.
 *
 * Usage: node tools/psychology/ai/verify_math.mjs
 */
import assert from 'node:assert/strict';

function nCr(n, r) {
  if (r < 0 || r > n) return 0;
  let num = 1;
  let den = 1;
  for (let i = 1; i <= r; i += 1) {
    num *= n - (r - i);
    den *= i;
  }
  return num / den;
}

function signTestCritical(N, alpha, twoTailed) {
  let crit = -1;
  const factor = twoTailed ? 2 : 1;
  for (let k = 0; k <= Math.floor(N / 2); k += 1) {
    let cum = 0;
    for (let i = 0; i <= k; i += 1) cum += nCr(N, i);
    const p = (factor * cum) / Math.pow(2, N);
    if (p <= alpha + 1e-12) crit = k;
  }
  return crit;
}

// 1. Q34: Guided breathing exercise Sign test (two-tailed, p <= 0.05)
{
  const pairs = [
    [16, 12], [14, 11], [11, 11], [18, 13], [12, 14],
    [15, 10], [9, 7], [17, 14], [13, 9], [15, 12],
  ];
  const diffs = pairs.map(([before, after]) => after - before);
  const ties = diffs.filter((d) => d === 0).length;
  const plus = diffs.filter((d) => d > 0).length;
  const minus = diffs.filter((d) => d < 0).length;
  const N = plus + minus;
  const S = Math.min(plus, minus);
  assert.equal(pairs.length, 10);
  assert.equal(ties, 1);
  assert.equal(plus, 1);
  assert.equal(minus, 8);
  assert.equal(N, 9);
  assert.equal(S, 1);

  // Critical value table for N = 7..10 at alpha = 0.05
  assert.equal(signTestCritical(7, 0.05, false), 0);
  assert.equal(signTestCritical(7, 0.05, true), 0);
  assert.equal(signTestCritical(8, 0.05, false), 1);
  assert.equal(signTestCritical(8, 0.05, true), 0);
  assert.equal(signTestCritical(9, 0.05, false), 1);
  assert.equal(signTestCritical(9, 0.05, true), 1);
  assert.equal(signTestCritical(10, 0.05, false), 1);
  assert.equal(signTestCritical(10, 0.05, true), 1);

  const crit = signTestCritical(N, 0.05, true);
  assert.equal(crit, 1);
  assert.equal(S <= crit, true, 'Q34 must be significant at p <= 0.05 two-tailed');
}

// 2. Q35: Caffeine curfew Sign test (one-tailed, p <= 0.05 vs p <= 0.01)
{
  const pairs = [
    [6.5, 7.5], [7.0, 7.5], [6.0, 6.0], [5.5, 6.5], [7.5, 7.0],
    [6.0, 7.0], [6.5, 7.0], [5.0, 6.0], [7.0, 7.0], [6.0, 6.5],
    [5.5, 6.5], [6.5, 7.5],
  ];
  const diffs = pairs.map(([before, after]) => Number((after - before).toFixed(2)));
  const ties = diffs.filter((d) => d === 0).length;
  const plus = diffs.filter((d) => d > 0).length;
  const minus = diffs.filter((d) => d < 0).length;
  const N = plus + minus;
  const S = Math.min(plus, minus);
  assert.equal(pairs.length, 12);
  assert.equal(ties, 2);
  assert.equal(plus, 9);
  assert.equal(minus, 1);
  assert.equal(N, 10);
  assert.equal(S, 1);

  // Critical value table for N = 9..12 at one-tailed 0.05 and 0.01
  assert.equal(signTestCritical(9, 0.05, false), 1);
  assert.equal(signTestCritical(9, 0.01, false), 0);
  assert.equal(signTestCritical(10, 0.05, false), 1);
  assert.equal(signTestCritical(10, 0.01, false), 0);
  assert.equal(signTestCritical(11, 0.05, false), 2);
  assert.equal(signTestCritical(11, 0.01, false), 1);
  assert.equal(signTestCritical(12, 0.05, false), 2);
  assert.equal(signTestCritical(12, 0.01, false), 1);

  assert.equal(S <= signTestCritical(N, 0.05, false), true, 'Q35 significant at 0.05 one-tailed');
  assert.equal(S <= signTestCritical(N, 0.01, false), false, 'Q35 NOT significant at 0.01 one-tailed');
}

// 3. Q28: Descriptive statistics (mean, median, range with outlier)
{
  const scores = [12, 14, 14, 15, 16, 17, 18, 19, 37];
  const sum = scores.reduce((a, b) => a + b, 0);
  const mean = sum / scores.length;
  const sorted = [...scores].sort((a, b) => a - b);
  const median = sorted[Math.floor(sorted.length / 2)];
  const range = sorted[sorted.length - 1] - sorted[0];
  assert.equal(scores.length, 9);
  assert.equal(sum, 162);
  assert.equal(mean, 18);
  assert.equal(median, 16);
  assert.equal(range, 25);
  assert.equal(scores.filter((s) => s < mean).length, 6, 'strictly fewer than mean is 6 of 9');
}

// 4. Q29: Presentation of quantitative data (percentage & ratio from frequency table)
{
  // 40 participants: 24 preferred digital notes, 16 preferred handwritten notes
  const digital = 24;
  const handwritten = 16;
  const total = digital + handwritten;
  assert.equal(total, 40);
  assert.equal((digital / total) * 100, 60);
  assert.equal((handwritten / total) * 100, 40);
  // Simplest ratio 24:16 = 3:2
  assert.equal(digital / 8, 3);
  assert.equal(handwritten / 8, 2);
}

// 5. Q30: Negatively skewed distribution ordering (mean < median < mode)
{
  const mean = 74.2;
  const median = 81.0;
  const mode = 86.0;
  assert.ok(mean < median && median < mode);
}

// 6. Q10: Stratified sample of 20 from 400 (240 Year 12, 160 Year 13)
{
  const y12 = (240 / 400) * 20;
  const y13 = (160 / 400) * 20;
  assert.equal(y12, 12);
  assert.equal(y13, 8);
  assert.equal(y12 + y13, 20);
}

console.log('verify_math: all Psychology RM calculations and critical values verified ok');
