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
const phase = Number(process.env.PPP_TEACHER_PHASE || 4);
assert.ok([2, 3, 4].includes(phase), 'PPP_TEACHER_PHASE must be 2, 3, or 4');
const server = spawn(process.execPath, ['tools/serve.mjs'], { stdio: ['ignore', 'pipe', 'inherit'] });
await once(server.stdout, 'data');
const browser = await chromium.launch({ executablePath: process.env.PPP_CHROMIUM_EXECUTABLE });
async function signIn(role) {
  const context = await browser.newContext({viewport:{width:390,height:844}, colorScheme:'dark'});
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
  assert.equal(await teacher.evaluate(() => document.documentElement.dataset.theme), 'dark');
  await teacher.goto('http://localhost:5173/#/teacher');
  await teacher.getByLabel('Class name').fill('QA class');
  await teacher.getByRole('button', {name:'Create class'}).click();
  await teacher.locator('[data-join-code]').waitFor();
  const code = (await teacher.locator('[data-join-code]').innerText()).trim();
  assert.match(code, /^[A-F0-9]{10}$/);
  const classUrl = teacher.url();
  const ordinary = await signIn('lookalike');
  await ordinary.goto('http://localhost:5173/#/');
  assert.equal(await ordinary.getByRole('link', {name:'Teacher terminal'}).count(), 0);
  assert.equal(await ordinary.getByRole('link', {name:'My classes'}).count(), 0);
  assert.equal(await ordinary.getByRole('link', {name:'Homework', exact:true}).count(), 0);
  await ordinary.goto('http://localhost:5173/#/hub');
  await ordinary.getByRole('heading', {name:'Data Hub', exact:true}).waitFor();
  assert.equal(await ordinary.getByRole('link', {name:'Teacher terminal'}).count(), 0);
  assert.equal(await ordinary.getByRole('link', {name:'My classes'}).count(), 0);
  assert.equal(await ordinary.getByRole('link', {name:'Homework', exact:true}).count(), 0);
  await ordinary.goto('http://localhost:5173/#/homework');
  await ordinary.getByRole('heading', {name:'That page does not exist'}).waitFor();
  console.log('ok - ordinary account has no teacher or homework entry points');
  await ordinary.context().close();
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
  // Set a fixed built test for the group, then complete it as the pupil.
  await teacher.getByRole('link', {name:'Set homework', exact:true}).click();
  await teacher.getByLabel('Title', {exact:true}).fill('QA group homework');
  try { await teacher.locator('select[name=subject]').selectOption({label:'GCSE History'}); }
  catch (error) { throw new Error(`Composer: ${(await teacher.locator('body').innerText()).slice(0,2000)}`, {cause:error}); }
  await teacher.locator('select[name=kind]').selectOption('test');
  await teacher.getByLabel('Test length in minutes').fill('5');
  await teacher.getByRole('button', {name:'Build test'}).click();
  await teacher.getByText(/Every pupil receives this selection/).waitFor();
  await teacher.locator('select[name=target]').selectOption({label:'Group: QA group'});
  await teacher.getByLabel('Due date and time').fill('2030-01-01T12:00');
  await teacher.getByRole('button', {name:'Set homework', exact:true}).click();
  await teacher.getByText('QA group homework', {exact:true}).waitFor();
  await pupil.goto('http://localhost:5173/#/homework');
  await pupil.getByRole('heading', {name:'QA group homework'}).waitFor();
  await pupil.getByRole('link', {name:'Open homework'}).click();
  await pupil.locator('[data-part]').first().waitFor();
  const inkPart = pupil.locator('[data-part]').first();
  await inkPart.getByText('Handwritten answer', {exact:true}).click();
  const inkArea = inkPart.locator('.ink-editor__canvas').first();
  const box = await inkArea.boundingBox();
  assert.ok(box, 'handwriting area is visible');
  await pupil.mouse.move(box.x + 20, box.y + 20);
  await pupil.mouse.down();
  await pupil.mouse.move(box.x + 80, box.y + 60, {steps: 5});
  await pupil.mouse.up();
  let verifiedLockedInk = false;
  while (await pupil.locator('[data-reveal]').count()) {
    const id = await pupil.locator('[data-reveal]').first().getAttribute('data-reveal');
    const part = pupil.locator('[data-part]').filter({has:pupil.locator(`[data-answer="${id}"]`)});
    await part.locator('[data-answer]').fill('Synthetic pupil answer');
    await part.locator('[data-reveal]').click();
    await part.locator('[data-answer][readonly]').waitFor();
    if (!verifiedLockedInk) {
      await part.getByText('Handwritten answer (saved)', {exact:true}).click();
      await part.locator('.ink-editor__canvas').first().waitFor();
      assert.equal(await part.getByRole('button', {name:'Clear answer'}).count(), 0, 'saved handwriting has no editing controls');
      verifiedLockedInk = true;
    }
    await part.locator('[data-mark]').fill('0');
  }
  await pupil.locator('[data-submit]').click();
  await pupil.getByText(/^Submitted /).waitFor();
  await teacher.reload();
  await teacher.getByRole('link', {name:'QA group homework', exact:true}).click();
  await teacher.getByText(/Self-marked total|Self-marked:/).first().waitFor();
  if (phase >= 4) {
  await teacher.getByRole('link', {name:'Review answers'}).click();
  await teacher.getByText('Synthetic pupil answer').first().waitFor();
  await teacher.getByText('Handwritten answer', {exact:true}).first().waitFor();
  const review = teacher.locator('[data-review-form]').first();
  await review.locator('[name=mark]').fill('0');
  await review.locator('[name=feedback]').fill('Synthetic feedback');
  await review.getByRole('button', {name:'Save teacher review'}).click();
  await review.getByText('Teacher review saved. The pupil can see it.').waitFor();
  await pupil.reload();
  await pupil.getByText('Synthetic feedback', {exact:true}).waitFor();
  console.log('ok - humanities review, handwritten answer and pupil feedback on mobile dark mode');
  }
  await teacher.goto(classUrl);
  await teacher.getByRole('link', {name:'Set homework', exact:true}).click();
  await teacher.getByLabel('Title', {exact:true}).fill('QA individual homework');
  await teacher.locator('select[name=subject]').selectOption({label:'GCSE Mathematics'});
  await teacher.locator('select[name=kind]').selectOption('test');
  await teacher.getByLabel('Test length in minutes').fill('5');
  await teacher.getByRole('button', {name:'Build test'}).click();
  await teacher.getByText(/Every pupil receives this selection/).waitFor();
  await teacher.locator('select[name=target]').selectOption({label:'Pupil: Student'});
  await teacher.getByLabel('Due date and time').fill('2030-01-01T12:00');
  await teacher.getByRole('button', {name:'Set homework', exact:true}).click();
  await teacher.getByText('QA individual homework', {exact:true}).waitFor();
  await pupil.goto('http://localhost:5173/#/homework');
  await pupil.getByRole('heading', {name:'QA individual homework'}).waitFor();
  console.log('ok - group homework assigned and submitted');

  if (phase >= 3) {
    // Pick a real specification point with multiple eligible, disjoint units.
    const fixture = await teacher.evaluate(async () => {
      const {getSubjects, getBundle, specIndex} = await import('/js/data/content-repository.js');
      const {personalisedCandidates} = await import('/js/engine/homework-personalised.js');
      const subject = (await getSubjects()).find(s => s.level === 'GCSE' && s.subject === 'Mathematics');
      const bundle = await getBundle(subject.subject_id);
      for (const point of specIndex.subjectNodes(subject.subject_id).filter(n => n.type === 'point' || (n.type === 'topic' && !n.children.length))) {
        const candidates = personalisedCandidates({bundle, specIndex, specPoints:[point.id]});
        if (candidates.length < 2) continue;
        const first = candidates[0], ids = first.part_ids || [first.question_id];
        if (candidates.some(q => (q.part_ids || [q.question_id]).every(id => !ids.includes(id)))) {
          return {subject:subject.subject_id, point:point.id, ids, maxMarks:ids.map(id => bundle.questionsById.get(id).marks || 1)};
        }
      }
      throw new Error('No specification point has two disjoint eligible questions');
    });
    await pupil.evaluate(async fixture => {
      const api = await import('/js/data/api.js');
      await api.mergeProgress({question_attempts:fixture.ids.map((id, i) => ({attempt_id:`qa-mistake-${i}`, question_id:id, subject_id:fixture.subject, marks_awarded:0, max_marks:fixture.maxMarks[i], timestamp:'2026-01-01T00:00:00Z'}))});
    }, fixture);
    for (const [kind, title] of [['topic','QA unseen practice'], ['mistakes','QA mistakes practice']]) {
      await teacher.goto(classUrl);
      await teacher.getByRole('link', {name:'Set personalised homework'}).click();
      await teacher.locator('[name=title]').fill(title);
      await teacher.locator('[name=subject]').selectOption(fixture.subject);
      await teacher.locator('[name=kind]').selectOption(kind);
      const point = teacher.locator('[name=point]').filter({hasNot:teacher.locator(':disabled')});
      await point.first().waitFor();
      await teacher.locator('[name=point]').evaluateAll((nodes, id) => {
        const input = nodes.find(node => node.value === id);
        if (!input) throw new Error('Expected specification point is missing');
        input.click();
      }, fixture.point);
      await teacher.locator('[name=count]').fill('1');
      await teacher.locator('[name=due]').fill('2030-01-01T12:00');
      await teacher.getByRole('button', {name:'Set homework', exact:true}).click();
      await teacher.getByText(title, {exact:true}).waitFor();
      await pupil.goto('http://localhost:5173/#/homework');
      await pupil.reload();
      const assignment = pupil.locator('article').filter({has:pupil.getByRole('heading', {name:title})});
      await assignment.getByRole('link', {name:'Open homework'}).click();
      await pupil.locator('[data-part]').first().waitFor();
      const ids = await pupil.locator('[data-part]').evaluateAll(nodes => nodes.map(node => node.dataset.part));
      if (kind === 'topic') assert.ok(ids.every(id => !fixture.ids.includes(id)), 'unseen homework excludes completed questions');
      else assert.ok(ids.some(id => fixture.ids.includes(id)), 'mistakes homework contains a seeded lost-mark question');
    }
    console.log('ok - personalised unseen and mistakes selection uses synthetic pupil progress');
  }

} finally {
  await browser.close();
  server.kill();
}
