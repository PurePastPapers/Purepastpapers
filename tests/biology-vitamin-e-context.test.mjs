import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {readFileSync} from 'node:fs';
import {test} from 'node:test';
import {createRequire} from 'node:module';
import {startTestServer} from './helpers/server.mjs';
let chromium;
try { ({chromium}=createRequire(import.meta.url)('playwright')); } catch {}

const paperId = 'EDX_8BN0_2019_JUNE_02';
const readData = path => JSON.parse(readFileSync(new URL('../data/' + path, import.meta.url)));

test('AS Biology June 2019 paper 2 Q6(c) shows the required study before the six-mark prompt', () => {
  const pack = readData(`packs/biology/${paperId}.json`);
  const partB = pack.questions.find(q => q.question_id === paperId + '_Q06_U02');
  const partC = pack.questions.find(q => q.question_id === paperId + '_Q06_U03');
  assert.equal(partC.marks, 6);
  assert.equal(partC.part_label, '(c)');
  assert.deepEqual(partC.provenance.context_regions.at(-1), partB.provenance.source_regions[0]);
  const {image_url, label, source} = partC.context.figures[0];
  assert.equal(source, 'question_paper');
  const [, slug, key, file] = image_url.split('/');
  const image = readData(`${slug}-assets/${key}.json`).assets[file];
  const data = Buffer.from(image.base64, 'base64');
  assert.equal(data.toString('ascii', 8, 12), 'WEBP');
  assert.equal(createHash('sha256').update(data).digest('hex'), image.sha256);
  assert.match(label, /graphs A–C/u);
});

test('the live renderer places the rat-study figure above the prompt', {skip: !chromium && 'Playwright is unavailable',timeout:30_000}, async t => {
  const pack = readData(`packs/biology/${paperId}.json`);
  const partB = pack.questions.find(q => q.question_id === paperId + '_Q06_U02');
  const partC = pack.questions.find(q => q.question_id === paperId + '_Q06_U03');
  const {image_url,label} = partC.context.figures[0];
  const {server,base} = await startTestServer();
  t.after(()=>server.kill());
  const browser=await chromium.launch({executablePath:process.env.PPP_TEST_CHROMIUM});
  t.after(()=>browser.close());
  const page=await browser.newPage({viewport:{width:820,height:1180}});
  await page.goto(base);
  const rendered=await page.evaluate(async question=>{
    const {questionBody}=await import('/js/ui/question-view.js');
    const area=document.createElement('article');
    area.style.maxWidth='720px';
    area.innerHTML=String(questionBody(question));
    document.body.replaceChildren(area);
    (await import('/js/data/source-images.js')).observeSourceImages(area);
    return area.innerHTML;
  },partC);
  const crop=page.locator(`img[data-math-image="${image_url}"]`);
  await crop.evaluate(async img=>{if (!img.complete || !img.naturalWidth) await new Promise((resolve,reject)=>{img.addEventListener('load',resolve,{once:true});img.addEventListener('error',reject,{once:true});});});
  assert.ok(await crop.evaluate(img => img.naturalWidth > 600));
  const context = rendered.indexOf('data-question-required-context');
  const graph = rendered.indexOf(image_url);
  const prompt = rendered.indexOf('data-question-prompt');
  assert.ok(context >= 0 && context < graph && graph < prompt);
  assert.match(label, /graphs A–C/u);
  assert.ok(rendered.includes('Show full question for context'));
  assert.ok(!rendered.includes(partB.content.question_image_url), 'does not require a separate answer to (b)');
});
