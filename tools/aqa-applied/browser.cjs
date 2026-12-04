const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');
const { allTopics,pickMark,reveal } = require('../browser-results.cjs');
const { linkGroups } = require('../../js/engine/linked-parts.js');

const root=path.resolve(__dirname,'../..');
const base=process.env.AUDIT_URL || 'http://localhost:5297';
const read=file=>JSON.parse(readFileSync(path.join(root,'data',file),'utf8'));
const dir='imports/aqa-applied-scored/';
const fragment=read(dir+'registry-fragment.json');
const fixtures=[
  ['AQA_8132_2025_JUNE_01','02.3'],['AQA_8132_2025_JUNE_02','03.8'],
  ['AQA_8582_2025_JUNE_01','10.2'],['AQA_8582_2025_JUNE_02','06'],
  ['AQA_8585_2025_JUNE_W','02.1'],
  ['AQA_8132_2024_JUNE_01','03.2'],['AQA_8582_2024_JUNE_01','10.2'],['AQA_8585_2024_JUNE_W','04.4'],
  ['AQA_8132_2023_JUNE_02','02.3'],['AQA_8582_2023_JUNE_01','10.3'],['AQA_8585_2023_JUNE_W','04.1'],
  ['AQA_8132_2022_JUNE_01','02.2'],['AQA_8132_2022_JUNE_02','01.11'],['AQA_8582_2022_JUNE_01','07.3'],['AQA_8585_2022_JUNE_W','04.5'],
];
for (const pack of fragment.packs) {
  const {papers:[paper],questions}=read('packs/'+pack.file);
  if (fixtures.some(([pid])=>pid===paper.paper_id)) continue;
  const dependedOn=new Set(questions.flatMap(q=>q.depends_on_question_ids));
  const question=questions.find(q=>!q.depends_on_question_ids.length && !dependedOn.has(q.question_id));
  fixtures.push([paper.paper_id,question.scheme_question_number]);
}
async function decode(image) {
  await image.scrollIntoViewIfNeeded();
  const deadline=Date.now()+10000;
  while (Date.now()<deadline) {
    // Practice can redraw the card and retire its Blob URL while the image is loading.
    const decoded=await image.evaluate(async el=>{
      if (!el.src.startsWith('blob:') || !el.complete || !el.naturalWidth) return false;
      try {
        await el.decode();
        return el.isConnected;
      } catch {
        return false;
      }
    }).catch(()=>false);
    if (decoded) return;
    await new Promise(resolve=>setTimeout(resolve,80));
  }
  assert.fail('Visible official crop did not decode: '+image);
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
      const byId=new Map(questions.map(q=>[q.question_id,q]));
      linkGroups(byId);
      const q=[...byId.values()].find(x=>x.scheme_question_number===label);
      const group=q.linked_group;
      const parts=group ? group.question_ids.map(id=>byId.get(id)) : [q];
      await page.goto(base+'/#/papers?subject='+sid);
      await page.locator(`.paper-card a[href="#/paper/${sid}/${pid}"]`).first().click();
      assert.equal(await page.getByRole('link',{name:'Question paper (PDF)'}).getAttribute('href'),paper.full_paper_pdf_url);
      assert.equal(await page.getByRole('link',{name:'Mark scheme (PDF)'}).getAttribute('href'),paper.full_mark_scheme_pdf_url);
      if (paper.coverage_status==='partial') {
        await page.getByText('92 of 100 marks',{exact:false}).first().waitFor();
        assert.equal(await page.locator('[data-start="timed"]').count(),0);
        assert(!questions.some(candidate=>candidate.scheme_question_number==='03.5'));
      } else await page.locator('[data-start="timed"]').waitFor();
      await page.goto(base+`/#/practice?subject=${sid}&mode=picker`);
      await page.locator('[data-reset-filters]').click();
      await allTopics(page);
      await (await reveal(page,'[data-filter="paper"]')).selectOption(pid);
      const card=page.locator(group ? `[data-group="${group.id}"]` : `[data-card="${q.question_id}"]`);
      const next=page.getByRole('navigation',{name:'Question results pages'}).getByRole('button',{name:'Next',exact:true});
      for (let i=0;i<10 && !(await card.count()) && await next.count() && await next.isEnabled();i++) await next.click();
      await card.waitFor();
      if ((await card.locator('[data-open]').getAttribute('aria-expanded'))==='false') await card.locator('[data-open]').click();
      const partScope=part=>group
        ? card.locator('.qgroup__part').filter({has:page.locator(`[data-answer="${part.question_id}"]`)})
        : card;
      if (group) {
        assert.deepEqual(await card.locator('textarea[data-answer]').evaluateAll(nodes=>nodes.map(n=>n.dataset.answer)),
          parts.map(p=>p.question_id));
        assert.equal(await partScope(q).locator('.qgroup__uses').count(),1);
      }
      await decode(group
        ? partScope(q).locator(`img[data-math-image="${q.content.question_image_url}"]`).first()
        : card.locator('.question-selected-part img').first());
      if (q.context.stem_image_url) {
        const stem=card.locator(`img[data-math-image="${q.context.stem_image_url}"]`).first();
        if (!(await stem.isVisible())) await card.locator('details.question-context summary').first().click();
        await decode(stem);
      }
      if (q.provenance.case_regions.E) {
        const itemE=q.context.official_resources.find(resource=>resource.label.startsWith('Official case study Item E'));
        await card.locator(`a[href="${itemE.url}"]`).first().waitFor();
      }
      await card.locator('[data-scheme]').click();
      for (const part of parts) {
        const scope=partScope(part);
        await decode(scope.locator(`img[data-math-image="${part.content.mark_scheme_image_url}"]`).first());
        assert.equal(await scope.locator('[data-markpick]').getAttribute('data-max'),String(part.marks));
      }
      if (fragment.reports[pid]) {
        await card.locator('[data-report]').click();
        const report=read(dir+'reports/'+fragment.reports[pid].file);
        const match=report.sections.find(s=>s.targets.some(t=>t.part===label || (!label.includes('.') && t.q===String(Number(label)))));
        const href=report.source_url+(match ? '#page='+match.pages[0] : '');
        await card.locator(`[data-er-body] a[href="${href}"]`).first().waitFor();
      } else {
        assert.equal(await card.locator('[data-report]').count(),0);
      }
      for (const part of parts) {
        const scope=partScope(part);
        await scope.locator('textarea[data-answer]').fill('Local catalogue replay');
        await pickMark(page,part.marks,scope);
      }
      const total=parts.reduce((sum,part)=>sum+part.marks,0);
      await card.getByText(`Saved ${total}/${total}`,{exact:true}).first().waitFor();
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
