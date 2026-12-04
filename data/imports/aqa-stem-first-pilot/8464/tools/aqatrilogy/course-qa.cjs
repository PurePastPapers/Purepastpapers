const assert = require('node:assert/strict');
const { chromium } = require('playwright');

const base = process.env.PPP_TRILOGY_PREVIEW || 'http://127.0.0.1:5484';
const aqa = 'AQA_GCSE_COMBSCI_8464';
const edexcel = 'EDX_GCSE_COMBSCI_1SC0';
const course = 'gcse-combined-science-double-award';

async function main() {
  const browser = await chromium.launch({headless: true, ...(process.env.CHROME_PATH ? {executablePath: process.env.CHROME_PATH} : {})});
  try {
    const page = await browser.newPage({serviceWorkers: 'block'});
    await page.route('**/*', route => route.request().url().startsWith(base + '/') ? route.continue() : route.abort());
    await page.goto(base + '/');
    const definitions = await page.evaluate(async ({aqa, edexcel}) => {
      const {courseKey, groupCourses} = await import('/js/data/courses.js');
      const {familyName} = await import('/js/ui/subject-dialog.js');
      const {tierRequired, savedTier} = await import('/js/engine/tiers.js');
      const registry = await (await fetch('/data/subjects.json')).json();
      const selected = registry.filter(subject => [aqa, edexcel].includes(subject.subject_id));
      return {
        courses: groupCourses(selected).map(group => [group.course, group.options.map(variant => variant.subject_id).sort()]),
        subjects: selected.map(subject => [subject.subject_id, courseKey(subject), familyName(subject), subject.subject,
          tierRequired(subject), savedTier(subject, {preferences: {tiers: {[edexcel]: 'Foundation'}}}),
          subject.spec_notes]),
      };
    }, {aqa, edexcel});
    assert.deepEqual(definitions.courses, [[course, [aqa, edexcel].sort()]]);
    const byId = Object.fromEntries(definitions.subjects.map(values => [values[0], values.slice(1)]));
    assert.deepEqual(byId[aqa].slice(0, 5), [course, 'Combined Science', 'Combined Science (Double Award)', true, null]);
    assert.deepEqual(byId[edexcel].slice(0, 5), [course, 'Combined Science', 'Combined Science (Double Award)', true, 'Foundation']);
    assert.match(byId[aqa][5], /8464 Trilogy/);

    await page.goto(base + '/#/practice?subject=' + aqa + '&mode=individual');
    await page.locator('[data-tier-prompt]').waitFor();
    for (const [tier, expected] of [['Foundation', 'AQA_8464_2025_JUNE_C1F'],
      ['Higher', 'AQA_8464_2025_JUNE_P1H']]) {
      await page.goto(base + '/#/practice?subject=' + aqa + '&mode=individual&tier=' + tier);
      const tab = page.locator('[data-practice-tier="' + tier + '"]');
      await tab.waitFor();
      assert.equal(await tab.getAttribute('aria-checked'), 'true');
      await page.locator('article[data-card^="' + expected + '"]').first().waitFor();
      const cardIds = await page.locator('article[data-card]').evaluateAll(nodes => nodes.map(node => node.dataset.card));
      assert.ok(cardIds.every(id => id.startsWith(expected)), 'Only paper IDs from that tier are visible');
      const response = await page.request.get(base + '/data/packs/aqatrilogy/' + expected + '.json');
      const pack = await response.json();
      assert.match(pack.papers[0].title, /Trilogy/);
      assert.equal(pack.papers[0].tier, tier);
      assert.ok(pack.questions.every(q => q.subject === 'Combined Science (Double Award)' && q.tier === tier));
    }
    console.log('Trilogy and Edexcel share the same course and picker family. The existing Edexcel tier remains per-spec, and the new Trilogy route prompts then shows one tier at a time.');
  } finally {
    await browser.close();
  }
}

main().catch(error => { console.error(error); process.exitCode = 1; });
