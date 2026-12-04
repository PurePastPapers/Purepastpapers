const assert = require('node:assert/strict');
const { readFileSync } = require('node:fs');
const path = require('node:path');
const { chromium } = require('playwright');

const root = path.resolve(__dirname, '../..');
const base = process.env.AUDIT_URL || 'http://localhost:5291';
const read = file => JSON.parse(readFileSync(path.join(root, 'data', file), 'utf8'));

async function main() {
  const additions = read('imports/gcse-applied/registry-fragment.json').subjects;
  const baseline = read('subjects.json');
  const browser = await chromium.launch({
    headless:true, ...(process.env.CHROME_PATH ? {executablePath:process.env.CHROME_PATH} : {}),
  });
  try {
    const context = await browser.newContext({viewport:{width:1440,height:960}});
    await context.route('**/data/subjects.json',route => route.fulfill({json:[...baseline,...additions]}));
    const page = await context.newPage();
    page.setDefaultTimeout(12000);
    const errors = [];
    page.on('pageerror',error => errors.push(error.message));
    await page.goto(base);
    await page.evaluate(async ids => {
      const { enterDemoAccount } = await import('/js/data/demo.js');
      const { setEnrolled } = await import('/js/data/api.js');
      await enterDemoAccount();
      for (const id of ids) await setEnrolled(id,true);
    }, additions.map(subject => subject.subject_id));

    let checked = 0;
    for (const subject of additions) {
      const sid = subject.subject_id;
      const path = '/#/papers?subject='+encodeURIComponent(sid);
      const papers = read(`papers/${sid}.json`);
      for (const mode of ['picker','timed_test']) {
        await page.goto(base+'/#/practice?subject='+encodeURIComponent(sid)+'&mode='+mode);
        await page.getByRole('heading',{name:'Questions coming soon'}).waitFor();
        const catalogue = page.getByRole('link',{name:'Papers and resources',exact:true});
        assert.equal(await catalogue.getAttribute('href'),path.slice(1));
        assert.equal(await page.locator('[data-start-test], [data-card], [data-group]').count(),0);
      }
      await page.getByRole('link',{name:'Papers and resources',exact:true}).click();
      const card = page.locator('.paper-card a[href="#/paper/'+sid+'/'+papers.at(-1).paper_id+'"]').first();
      await card.waitFor();
      for (const paper of papers) {
        await page.goto(base+'/#/paper/'+sid+'/'+paper.paper_id);
        assert.equal(await page.getByRole('link',{name:'Question paper (PDF)'}).getAttribute('href'),paper.full_paper_pdf_url);
        assert.equal(await page.getByRole('link',{name:'Mark scheme (PDF)'}).getAttribute('href'),paper.full_mark_scheme_pdf_url);
        if (paper.examiner_report_url) {
          const report = page.getByRole('link',{name:/examiner.s report/i}).first();
          assert.equal(await report.getAttribute('href'),paper.examiner_report_url);
        }
        for (const source of paper.assessment_resources || []) {
          assert.equal(await page.getByRole('link',{name:source.label,exact:true}).getAttribute('href'),source.url);
        }
        assert.equal(await page.locator('[data-start="timed"], [data-start="untimed"]').count(),0);
        checked++;
      }
      for (const width of [320,390,768,1440]) {
        await page.setViewportSize({width,height:960});
        await page.waitForFunction(w => document.documentElement.scrollWidth <= w,width);
      }
      console.log(sid+`: ${papers.length} resource rows rendered with verified links`);
    }
    assert.deepEqual(errors,[]);
    console.log(`${checked} source-only learner routes checked.`);
  } finally {
    await browser.close();
  }
}

main().catch(error => { console.error(error); process.exitCode=1; });
