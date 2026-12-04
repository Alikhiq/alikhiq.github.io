// Rasterise SVG/HTML files with headless Chromium.
// usage: node render.js jobs.json   where jobs = [{in, out, width, height, scale, bg}]
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const jobs = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
  const browser = await chromium.launch();
  for (const j of jobs) {
    const page = await browser.newPage({
      viewport: { width: Math.round(j.width), height: Math.round(j.height) },
      deviceScaleFactor: j.scale || 1,
    });
    const abs = 'file://' + path.resolve(j.in);
    if (j.in.endsWith('.svg')) {
      const bg = j.bg || 'transparent';
      const raw = fs.readFileSync(j.in, 'utf8').replace(/ width="[\d.]+" height="[\d.]+"/, ' width="100%" height="100%"');
      await page.setContent(`<html><body style="margin:0;background:${bg};width:${j.width}px;height:${j.height}px">${raw}</body></html>`);
    } else {
      await page.goto(abs);
    }
    await page.waitForLoadState('networkidle');
    await page.evaluate(() => document.fonts && document.fonts.ready);
    await page.screenshot({ path: j.out, omitBackground: !j.bg, type: j.out.endsWith('.jpg') ? 'jpeg' : 'png',
      ...(j.out.endsWith('.jpg') ? { quality: 88 } : {}), fullPage: !!j.fullPage });
    await page.close();
  }
  await browser.close();
})();
