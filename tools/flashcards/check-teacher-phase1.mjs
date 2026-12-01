// Disposable browser QA: PPP_TEACHER_QA=1 node tools/flashcards/local-stack/run-browser-check.mjs tools/flashcards/check-teacher-phase1.mjs
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { once } from 'node:events';
import { readFile } from 'node:fs/promises';
import { createRequire } from 'node:module';
import { resolve } from 'node:path';
const { chromium } = createRequire(import.meta.url)('playwright');
const accounts = JSON.parse(await readFile(process.env.PPP_FLASHCARD_QA_ACCOUNTS, 'utf8'));
const network = await import(resolve(process.env.PPP_FLASHCARD_QA_NETWORK_MODULE));
const server = spawn(process.execPath, ['tools/serve.mjs'], { stdio: ['ignore', 'pipe', 'inherit'] });
await once(server.stdout, 'data');
const browser = await chromium.launch({ executablePath: process.env.PPP_CHROMIUM_EXECUTABLE });
async function signIn(role) {
  const context = await browser.newContext();
  await network.install(context);
  const page = await context.newPage();
  page.on('pageerror', error => console.error('page error:', error.message));
  page.on('response', async response => { if (response.status() >= 400) console.error('HTTP', response.status(), response.url(), await response.text().catch(() => '')); });
  page.setDefaultTimeout(20000);
  await page.goto('http://localhost:5173/#/login');
  const account = accounts.find(a => a.role === role);
  await page.getByLabel('Email', {exact:true}).fill(account.email);
  await page.locator('input[name="password"]').fill(account.password);
  await page.getByRole('button', {name:'Log in', exact:true}).click();
  const consent = page.locator('dialog.privacy-gate');
  await consent.waitFor();
  await consent.locator('[data-privacy-tick]').check();
  await consent.getByRole('button', {name:'Agree and continue'}).click();
  try { await page.waitForURL(url => !url.hash.startsWith('#/login')); }
  catch (error) { throw new Error(`Login failed: ${(await page.locator('[role=alert], [role=status]').allTextContents()).join(' ')}; button: ${await page.getByRole('button', {name:/Log in/}).first().innerText()}`, { cause: error }); }
  return page;
}
try {
  const teacher = await signIn('main');
  await teacher.goto('http://localhost:5173/#/teacher');
  await teacher.getByLabel('Class name').fill('QA class');
  await teacher.getByRole('button', {name:'Create class'}).click();
  await teacher.locator('[data-join-code]').waitFor();
  const code = (await teacher.locator('[data-join-code]').innerText()).trim();
  assert.match(code, /^[A-F0-9]{10}$/);
  const pupil = await signIn('school');
  await pupil.goto('http://localhost:5173/#/teacher');
  await pupil.getByRole('heading', {name:'That page does not exist'}).waitFor();
  assert.equal(await pupil.getByRole('link', {name:'Teacher terminal'}).count(), 0);
  await pupil.goto('http://localhost:5173/#/join');
  await pupil.getByLabel('Class join code').fill(code);
  await pupil.getByRole('button', {name:'Join class'}).click();
  await pupil.getByRole('heading', {name:'My classes'}).waitFor();
  const share = pupil.getByLabel('Share my Data Hub with my teacher');
  assert.equal(await share.isChecked(), false);
  await share.check();
  await pupil.waitForFunction(() => !document.querySelector('[data-sharing]')?.disabled);
  assert.equal(await share.isChecked(), true, `Sharing failed: ${await pupil.locator('[data-error]').innerText()}`);
  assert.equal((await pupil.evaluate(async () => (await import('/js/data/api.js')).myClasses()))[0].sharing, true);
  await teacher.reload();
  try { await teacher.getByText('Data Hub shared').waitFor(); }
  catch (error) { throw new Error(`Teacher view: ${(await teacher.locator('body').innerText()).slice(0,2000)}`, {cause:error}); }
  await teacher.getByRole('button', {name:'View shared activity'}).click();
  await teacher.getByRole('heading', {name:'Shared revision activity'}).waitFor();
  await teacher.getByLabel('Group name').fill('QA group');
  await teacher.getByRole('button', {name:'Create group'}).click();
  await teacher.getByRole('group', {name:'QA group'}).waitFor();
  await teacher.getByRole('group', {name:'QA group'}).getByRole('checkbox').check();
  await teacher.waitForFunction(() => !document.querySelector('[data-group]')?.disabled);
  await share.uncheck();
  await pupil.waitForFunction(() => !document.querySelector('[data-sharing]')?.disabled);
  await teacher.reload();
  await teacher.getByText('Data Hub private').waitFor();
  assert.equal(await teacher.getByRole('button', {name:'View shared activity'}).count(), 0);
  console.log('ok - class invitation, staff access, and share/revoke');
} finally {
  await browser.close();
  server.kill();
}
