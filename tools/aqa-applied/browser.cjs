const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');
const { allTopics,pickMark,reveal } = require('../browser-results.cjs');

const root=path.resolve(__dirname,'../..');
const base=process.env.AUDIT_URL || 'http://localhost:5297';
const read=file=>JSON.parse(readFileSync(path.join(root,'data',file),'utf8'));
const dir='imports/aqa-applied-scored/';
const fragment=read(dir+'registry-fragment.json');
const fixtures=[
  ['AQA_8132_2025_JUNE_01','02.3'],['AQA_8132_2025_JUNE_02','02.6'],
  ['AQA_8582_2025_JUNE_01','10.2'],['AQA_8582_2025_JUNE_02','06'],
  ['AQA_8585_2025_JUNE_W','02.3'],
  ['AQA_8132_2024_JUNE_01','03.2'],['AQA_8582_2024_JUNE_01','10.2'],['AQA_8585_2024_JUNE_W','04.4'],
];
async function decode(image) {
  await image.scrollIntoViewIfNeeded();
  const handle=await image.elementHandle();
  await image.page().waitForFunction(el=>el.src.startsWith('blob:'),handle);
  await handle.evaluate(el=>el.decode());
  assert(await handle.evaluate(el=>el.naturalWidth>0));
}
async function main() {
  const browser=await chromium.launch({headless:true,...(process.env.CHROME_PATH ? {executablePath:process.env.CHROME_PATH} : {})});
  try {
    const ctx=await browser.newContext({viewport:{width:1440,height:960}});
    await ctx.route('**/data/subjects.json',route=>route.fulfill({json:[...read('subjects.json'),...fragment.subjects]}));
    await ctx.route('**/data/packs/index.json',route=>route.fulfill({json:{
      ...read('packs/index.json'),packs:[...read('packs/index.json').packs,...fragment.packs],
    }}));
    await ctx.route('**/data/reports/index.json',route=>route.fulfill({json:{
      ...read('reports/index.json'),papers:{...read('reports/index.json').papers,...fragment.reports},
    }}));
    await ctx.route(/\/data\/reports\/(?:aqagcsebusiness|aqagcsepe|aqagcsefood)\//,route=>
      route.fulfill({json:read(dir+'reports/'+new URL(route.request().url()).pathname.split('/data/reports/')[1])}));
    const page=await ctx.newPage();
    page.setDefaultTimeout(14000);
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    await page.goto(base);
    await page.evaluate(async ids=>{
      const { enterDemoAccount }=await import('/js/data/demo.js');
      await enterDemoAccount();
      const { setEnrolled }=await import('/js/data/api.js');
      for (const id of ids) await setEnrolled(id,true);
    },fragment.subjects.map(s=>s.subject_id));
    const tested=new Set();
    for (const [pid,label] of fixtures) {
      const entry=fragment.packs.find(p=>p.file.endsWith('/'+pid+'.json'));
      const {papers:[paper],questions}=read('packs/'+entry.file);
      const sid=paper.subject_id;
      const q=questions.find(x=>x.scheme_question_number===label);
      await page.goto(base+'/#/papers?subject='+sid);
      await page.locator(`.paper-card a[href="#/paper/${sid}/${pid}"]`).first().click();
      assert.equal(await page.getByRole('link',{name:'Question paper (PDF)'}).getAttribute('href'),paper.full_paper_pdf_url);
      assert.equal(await page.getByRole('link',{name:'Mark scheme (PDF)'}).getAttribute('href'),paper.full_mark_scheme_pdf_url);
      await page.locator('[data-start="timed"]').waitFor();
      await page.goto(base+`/#/practice?subject=${sid}&mode=picker`);
      await page.locator('[data-reset-filters]').click();
      await allTopics(page);
      await (await reveal(page,'[data-filter="paper"]')).selectOption(pid);
      const card=page.locator(`[data-card="${q.question_id}"]`);
      const next=page.getByRole('navigation',{name:'Question results pages'}).getByRole('button',{name:'Next',exact:true});
      for (let i=0;i<10 && !(await card.count()) && await next.count() && await next.isEnabled();i++) await next.click();
      await card.waitFor();
      if ((await card.locator('[data-open]').getAttribute('aria-expanded'))==='false') await card.locator('[data-open]').click();
      await decode(card.locator('.question-selected-part img').first());
      if (q.context.stem_image_url) {
        const stem=card.locator(`img[data-math-image="${q.context.stem_image_url}"]`).first();
        if (!(await stem.isVisible())) await card.locator('details.question-context summary').first().click();
        await decode(stem);
      }
      await card.locator('[data-scheme]').click();
      await decode(card.locator('.ms img').first());
      assert.equal(await card.locator('[data-markpick]').getAttribute('data-max'),String(q.marks));
      if (fragment.reports[pid]) {
        await card.locator('[data-report]').click();
        const report=read(dir+'reports/'+fragment.reports[pid].file);
        const match=report.sections.find(s=>s.targets.some(t=>t.part===label || (!label.includes('.') && t.q===String(Number(label)))));
        const href=report.source_url+(match ? '#page='+match.pages[0] : '');
        await card.locator(`[data-er-body] a[href="${href}"]`).first().waitFor();
      } else {
        assert.equal(await card.locator('[data-report]').count(),0);
      }
      await card.locator('[data-answer]').fill('Local catalogue replay');
      await pickMark(page,q.marks,card);
      await card.getByText(`Saved ${q.marks}/${q.marks}`,{exact:true}).first().waitFor();
      if (!tested.has(sid)) {
        tested.add(sid);
        await page.goto(base+`/#/practice?subject=${sid}&mode=timed_test`);
        await allTopics(page);
        await page.locator('[data-start-test]').click();
        await page.locator('textarea[data-answer]').first().fill('Local builder replay');
        await page.locator('[data-finish]').first().click();
        await page.getByRole('dialog').getByRole('button',{name:'Finish',exact:true}).click();
        await page.getByRole('heading',{name:'Mark your answers',exact:true}).waitFor();
        await page.getByText('Local builder replay',{exact:true}).first().waitFor();
        await decode(page.locator('.markcard .ms img').first());
        for (const mark of await page.locator('.markcard [data-markpick]').all()) {
          const one=mark.locator('[data-pick="1"]');
          if (await one.count()) await one.click();
          else await mark.locator('[data-pick-range]').fill('1');
        }
        await page.locator('[data-save-results]').click();
        await page.getByRole('heading',{name:'Review',exact:true}).waitFor().catch(async error=>{
          console.error(await page.getByRole('dialog').first().innerText({timeout:2000}).catch(()=>page.locator('main').innerText()));
          throw error;
        });
      }
      for (const width of [320,390,768,1440]) {
        await page.setViewportSize({width,height:960});
        await page.waitForFunction(w=>document.documentElement.scrollWidth<=w,width);
      }
      console.log(pid+' catalogue, source context, picker, exact scheme, report status and marking passed.');
    }
    assert.deepEqual(errors,[]);
  } finally {
    await browser.close();
  }
}
main().catch(error=>{console.error(error);process.exitCode=1;});
