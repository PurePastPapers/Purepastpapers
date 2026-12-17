// Reproduce the local single-item display check in a clean checkout.
// Captures contain publisher material. Keep all output in private working storage.
import { startTestServer } from '../../../tests/helpers/server.mjs';
import { chromium } from 'playwright';
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { resolve } from 'node:path';
const [, , destination, widthArg, ...ids] = process.argv;
const width = Number(widthArg);
if (
  !destination ||
  ![1366, 820].includes(width) ||
  !ids.length ||
  ids.some((id) => !/^[A-Z0-9_]+$/.test(id))
) {
  throw Error('Usage: node capture.mjs NEW_OUTPUT_DIRECTORY 1366|820 ID [ID ...]');
}
const root = resolve(destination);
if (root === resolve('.') || root.startsWith(resolve('.') + '/'))
  throw Error('Choose an output directory outside the checkout');
const index = JSON.parse(readFileSync('data/packs/index.json')).packs;
mkdirSync(root);
const { server, base } = await startTestServer();
let browser;
async function capture(id) {
  const paper = id.split(/_Q\d+_/)[0],
    file = index.find((x) => x.file.endsWith('/' + paper + '.json')).file;
  const dir = root + '/' + id + '/';
  mkdirSync(dir);
  const pack = JSON.parse(readFileSync('data/packs/' + file)),
    subject = pack.papers[0].subject_id;
  const q = pack.questions.find((x) => x.question_id === id);
  if (!q) throw Error('Unknown ID ' + id);
  if (
    q.depends_on_question_ids?.length ||
    pack.questions.some((x) => x.depends_on_question_ids?.includes(id))
  )
    throw Error('Requires full linked set');
  pack.questions = [q];
  for (const p of pack.papers) p.question_ids = p.question_ids.filter((x) => x === id);
  const page = await browser.newPage({
    isMobile: width < 1000,
    hasTouch: width < 1000,
    viewport: { width, height: width < 1000 ? 1180 : 950 },
  });
  page.setDefaultTimeout(30000);
  let logs = { id, file, width, subject, errors: [], steps: [] };
  page.on('pageerror', (e) => logs.errors.push(e.message));
  page.on('response', (r) => {
    if (r.status() >= 400 && !r.url().includes('cache-manifest'))
      logs.errors.push(r.status() + ' ' + r.url());
  });
  await page.route('**/data/cache-manifest.json', (r) => r.fulfill({ json: {} }));
  await page.route('**/data/packs/index.json', (r) =>
    r.fulfill({ json: { packs: [{ file, subject_id: subject }] } }),
  );
  await page.route('**/data/packs/' + file, (r) => r.fulfill({ json: pack }));
  async function snap(name, loc) {
    await page.waitForTimeout(380);
    for (const img of await loc.locator('img:visible').all()) {
      await img.scrollIntoViewIfNeeded().catch(() => {});
      await img.evaluate((i) =>
        Promise.race([i.decode().catch(() => {}), new Promise((r) => setTimeout(r, 2000))]),
      );
    }
    await page.waitForTimeout(230);
    logs.steps.push({
      name,
      url: page.url(),
      text: await loc.innerText(),
      links: await loc
        .locator('a')
        .evaluateAll((els) => els.map((a) => [a.innerText, a.getAttribute('href')])),
      images: await loc
        .locator('img:visible')
        .evaluateAll((els) =>
          els.map((i) => [i.alt, i.getAttribute('data-math-image'), i.naturalWidth, i.naturalHeight]),
        ),
      overflow: await page.evaluate(() => document.documentElement.scrollWidth > innerWidth),
    });
    await loc.screenshot({ path: dir + name + '.png', animations: 'disabled', timeout: 25000 });
  }
  try {
    await page.goto(base + '/#/practice?subject=' + subject + '&mode=individual');
    const card = page.locator('[data-card="' + id + '"]');
    await card.waitFor();
    if (!(await card.locator('button[data-scheme]').isVisible())) await card.locator('[data-open]').click();
    await snap('individual', card);
    await card.locator('button[data-scheme]').first().click();
    await snap('scheme', card);
    if (await card.locator('button[data-report]').count()) {
      await card.locator('button[data-report]').first().click();
      await snap('report', card.locator('[data-er-panel]'));
    }
    await page.goto(base + '/#/practice?subject=' + subject + '&mode=timed_test');
    await page.locator('[data-start-test]').waitFor();
    await snap('builder', page.locator('main'));
    await page.locator('[data-start-test]').click();
    const ans = page.locator('textarea[data-answer="' + id + '"]');
    await ans.waitFor({ state: 'attached' });
    await snap('test', page.locator('main'));
    if (await ans.isVisible()) await ans.fill('Local display check');
    await page.locator('[data-finish]').first().click();
    await page.getByRole('dialog').getByRole('button', { name: 'Finish', exact: true }).click();
    const picker = page.locator('[data-markbox="' + id + '"]');
    await picker.waitFor();
    await snap('marking', page.locator('main'));
    await picker.locator('[data-pick="1"], [data-nudge="1"]').first().click();
    await page.locator('[data-save-results]').click();
    await page.getByRole('heading', { name: 'Review', exact: true }).waitFor();
    const row = page.locator('.review-card details.fold--row').first();
    if ((await row.count()) && (await row.getAttribute('open')) === null)
      await row.locator(':scope > summary').click();
    const fold = page.locator('.review-card [data-er-fold]').first();
    if ((await fold.count()) && (await fold.getAttribute('open')) === null)
      await fold.locator('summary').click();
    await snap('review', page.locator('.review-card').first());
    if (
      logs.errors.length ||
      logs.steps.some((step) => step.overflow || step.images.some(([, , w, h]) => !w || !h))
    )
      throw Error('Inspect errors, overflow or images in observed.json');
    console.log('Captured', id, width);
  } catch (e) {
    process.exitCode = 1;
    console.error(id, e.message);
    logs.failure = e.message;
    await page.screenshot({ path: dir + 'failure.png', fullPage: true });
    writeFileSync(dir + 'failure.txt', await page.locator('body').innerText());
  } finally {
    writeFileSync(dir + 'observed.json', JSON.stringify(logs, null, 2));
    await page.close();
  }
}
try {
  browser = await chromium.launch();
  for (const id of ids) await capture(id);
} finally {
  await browser?.close();
  server.kill();
}
