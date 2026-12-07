// Screenshot each page's #canvas (called by render.py with a JSON list of {page, out, width, scale}).
const { chromium } = require('playwright');
(async () => {
  const jobs = JSON.parse(process.argv[2]);
  const browser = await chromium.launch();
  for (const j of jobs) {
    const page = await browser.newPage({ viewport: { width: j.width, height: 900 }, deviceScaleFactor: j.scale });
    const errors = [];
    page.on('pageerror', e => errors.push(String(e)));
    await page.goto(j.page);
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(200);
    await page.locator('#canvas').screenshot({ path: j.out, omitBackground: true });
    console.log((errors.length ? 'ERROR ' + errors.join('; ') + ' ' : '') + 'wrote ' + j.out);
    await page.close();
  }
  await browser.close();
})();
