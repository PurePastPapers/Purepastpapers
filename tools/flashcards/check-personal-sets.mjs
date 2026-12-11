// Run with tools/flashcards/local-stack/run-browser-check.mjs against disposable accounts.
import assert from 'node:assert/strict';
import { execFileSync, spawn } from 'node:child_process';
import { once } from 'node:events';
import { readFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';

assert.equal(new URL(process.env.PPP_LOCAL_STACK_ORIGIN).hostname, '127.0.0.1', 'Use the disposable local Flashcards QA stack');
assert.match(process.env.PGDATABASE || '', /^ppp_fc_[a-z0-9_]+$/, 'Use a disposable PostgreSQL database');
const { install } = await import(resolve(process.env.PPP_FLASHCARD_QA_NETWORK_MODULE));
const { chromium } = createRequire(import.meta.url)('playwright');
const [account] = JSON.parse(await readFile(process.env.PPP_FLASHCARD_QA_ACCOUNTS, 'utf8'));
const server = spawn(process.execPath, ['tools/serve.mjs', '5173'], { stdio: ['ignore', 'pipe', 'inherit'] });
await once(server.stdout, 'data');
const origin = 'http://localhost:5173';
const browser = await chromium.launch({ executablePath: process.env.PPP_CHROMIUM_EXECUTABLE });
const url = origin + '/#/flashcards';
const errors = [];
const changeDate = (id) => {
  assert.match(id, /^[0-9a-f-]{36}$/i);
  execFileSync('psql', ['-X', '-q', '-v', 'ON_ERROR_STOP=1', '-c',
    "update public.flashcard_reviews set reviewed_at = date_trunc('day', now() at time zone 'UTC') at time zone 'UTC' - interval '1 second' where deck_id = '" + id + "'"]);
};

async function newPage(viewport, isMobile = false) {
  const context = await browser.newContext({ viewport, isMobile, hasTouch: isMobile });
  await install(context);
  const page = await context.newPage();
  page.setDefaultTimeout(15_000);
  page.on('pageerror', (error) => errors.push(error.message));
  await page.goto(url);
  await page.waitForURL(/#\/login\?next=/);
  await page.getByLabel('Email', { exact: true }).fill(account.email);
  await page.locator('input[name=password]').fill(account.password);
  await page.getByRole('button', { name: 'Log in', exact: true }).click();
  try {
    if (!isMobile) {
      const privacy = page.getByRole('dialog', { name: 'Please agree to our privacy policy' });
      await privacy.getByRole('checkbox').check();
      await privacy.getByRole('button', { name: 'Agree and continue' }).click();
    }
    await page.getByRole('heading', { name: 'Your own sets', exact: true }).waitFor();
  } catch (error) {
    throw new Error('Could not reach Flashcards after sign-in (' + new URL(page.url()).hash + '). '
      + (await page.locator('h1, .form-error, .flashcards__status').allTextContents()).join(' '), { cause: error });
  }
  return page;
}

const title = 'Synthetic daily quota set';
const childTitle = 'Synthetic child set';
const tile = (page) => page.locator('.fc-own').filter({ has: page.getByRole('heading', { name: title, exact: true }) });
const more = (page) => tile(page).getByRole('button', { name: 'More options for ' + title, exact: true });
const exact = (locator, name) => locator.getByRole('button', { name, exact: true });
const progress = (page, pattern) => tile(page).locator('[data-daily-new]').filter({ hasText: pattern }).waitFor();

async function settings(page) {
  await more(page).click();
  await exact(page.getByRole('dialog', { name: title, exact: true }), 'Study settings').click();
  const dialog = page.getByRole('dialog', { name: 'Set settings', exact: true });
  const dailyLimit = dialog.locator('[name=newLimit]');
  assert.ok(await dailyLimit.evaluate((input) => input === document.activeElement));
  return { dialog, dailyLimit };
}

async function rate(page, reviewCount) {
  const show = page.getByRole('button', { name: /^Show answer/ });
  await show.click();
  await page.locator('[data-action=grade][data-grade="4"]').click();
  await page.locator('[data-study-progress]').filter({ hasText: new RegExp('^' + reviewCount + ' reviewed') }).waitFor();
}

try {
  const desktop = await newPage({ width: 1440, height: 900 });
  const ids = await desktop.evaluate(async ({ parentName, childName }) => {
    const api = await import('/js/flashcards/api.js');
    const parent = await api.createDeck({ title: parentName });
    await api.createDeck({ title: childName, parent_id: parent.id });
    for (let number = 1; number <= 12; number++) {
      await api.saveNote({ deck_id: parent.id, type: 'basic', front: 'QA question ' + number, back: 'QA answer ' + number, tags: [] });
    }
    return { parent: parent.id };
  }, { parentName: title, childName: childTitle });
  await desktop.reload();
  await progress(desktop, '0/20 new today');
  let { dialog, dailyLimit } = await settings(desktop);
  await dailyLimit.fill('');
  await exact(dialog, 'Save changes').click();
  await dialog.getByRole('alert').filter({ hasText: 'Choose a whole number' }).waitFor();
  await dailyLimit.fill('10');
  await exact(dialog, 'Save changes').click();
  await progress(desktop, '0/10 new today');

  await exact(tile(desktop), 'Study').click();
  for (let number = 1; number <= 10; number++) await rate(desktop, number);
  const cap = desktop.getByRole('dialog', { name: /10 new cards for today/ });
  await exact(cap, 'Stop for today').click();
  await desktop.getByRole('heading', { name: 'All caught up' }).waitFor();
  assert.equal(await desktop.getByRole('button', { name: /^Show answer/ }).count(), 0);
  await exact(desktop, '← Back to the set').click();
  await desktop.locator('[data-daily-new]').filter({ hasText: '10/10 new today' }).waitFor();
  await desktop.locator('.page-head [data-action=cram]').click();
  await desktop.getByRole('button', { name: /^Show answer/ }).click();
  const scheduleRequests = [];
  desktop.on('request', (request) => {
    if (new URL(request.url()).pathname.endsWith('/functions/v1/flashcard-review')) scheduleRequests.push(request);
  });
  await desktop.locator('[data-action=grade][data-grade="4"]').click();
  await exact(desktop, '← Back to the set').click();
  assert.equal(scheduleRequests.length, 0, 'Cram must not write a scheduled review');
  await desktop.locator('[data-action=back-decks]').click();
  await progress(desktop, /10\/10 new today.*Daily new limit reached/);

  const mobile = await newPage({ width: 390, height: 844 }, true);
  await progress(mobile, /10\/10 new today.*Daily new limit reached/);
  ({ dialog, dailyLimit } = await settings(mobile));
  assert.equal(await dailyLimit.inputValue(), '10');
  await dailyLimit.fill('11');
  await exact(dialog, 'Save changes').click();
  await progress(mobile, '10/11 new today');
  await exact(tile(mobile), 'Study').click();
  await rate(mobile, 1);
  await exact(mobile.getByRole('dialog', { name: /11 new cards for today/ }), 'Stop for today').click();
  await mobile.getByRole('heading', { name: 'All caught up' }).waitFor();
  assert.equal(await mobile.getByRole('button', { name: /^Show answer/ }).count(), 0);

  changeDate(ids.parent);
  await mobile.reload();
  await progress(mobile, '0/11 new today');
  await tile(mobile).getByText('1 new available').waitFor();
  assert.ok(await mobile.evaluate(() => document.documentElement.scrollWidth <= innerWidth), 'mobile layout fits the viewport');

  const deleteRequests = [];
  mobile.on('request', (request) => {
    if (new URL(request.url()).pathname.endsWith('/rpc/flashcard_delete_deck')) deleteRequests.push(request);
  });
  const requestDelete = async () => {
    await more(mobile).tap();
    await exact(mobile.getByRole('dialog', { name: title, exact: true }), 'Delete set').tap();
    return mobile.getByRole('dialog', { name: 'Delete ' + title + '?', exact: true });
  };
  dialog = await requestDelete();
  await dialog.getByText(/Sets inside it move up a level/).waitFor();
  await exact(dialog, 'Cancel').tap();
  await tile(mobile).waitFor();
  assert.equal(deleteRequests.length, 0);
  dialog = await requestDelete();
  await exact(dialog, 'Delete set').tap();
  await tile(mobile).waitFor({ state: 'hidden' });
  assert.equal(deleteRequests.length, 1);
  await mobile.reload();
  await mobile.getByRole('heading', { name: childTitle, exact: true }).waitFor();
  assert.equal(await tile(mobile).count(), 0);
  assert.equal(await mobile.getByText('inside ' + title, { exact: false }).count(), 0);
  assert.deepEqual(errors, []);
  console.log('Flashcards signed-in desktop and mobile: quota editing, 10/10 completion, increase, UTC reset, and confirmed personal-set deletion passed. Signed-out deep link requires sign-in.');
} finally {
  await browser.close();
  server.kill();
}
