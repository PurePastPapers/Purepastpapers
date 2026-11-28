// The home page counts (data/stats.json). A workflow (.github/workflows/home-stats.yml) recounts
// them after every push to main, so a branch may carry slightly older numbers without failing.
import test from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';

import { STATS_FILE, computeSiteStats } from '../tools/site-stats.mjs';

test('data/stats.json has every count the home page shows', async () => {
  const stored = JSON.parse(await readFile(STATS_FILE, 'utf8'));
  for (const key of ['subjects', 'spec_points', 'catalogue_papers', 'papers_with_questions', 'questions']) {
    assert.ok(Number.isInteger(stored[key]) && stored[key] > 0, `${key} missing; run npm run stats`);
  }
});

test('stats count real papers and questions only', async () => {
  const stats = await computeSiteStats();
  assert.ok(stats.papers_with_questions > 0 && stats.papers_with_questions <= stats.catalogue_papers);
  assert.ok(stats.questions >= stats.papers_with_questions);
});
