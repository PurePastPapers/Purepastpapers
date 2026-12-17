// Screenshot each .item of a preview page: node shoot.cjs page.html outDir id [id ...]
const { chromium } = require('playwright');
(async () => {
  const [page, outDir, ...ids] = process.argv.slice(2);
  const browser = await chromium.launch();
  const tab = await browser.newPage({ viewport: { width: 820, height: 900 }, deviceScaleFactor: 1 });
  await tab.goto('file://' + page);
  await tab.waitForLoadState('load');
  for (const id of ids) {
    const el = await tab.$(`[id="${id}"]`);
    if (el) await el.screenshot({ path: `${outDir}/${id}.png` });
  }
  await browser.close();
  console.log(`${ids.length} screenshot(s) in ${outDir}`);
})();
