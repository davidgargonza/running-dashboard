// Captura build/og-<id>.html a site/<path>/og.png (1200x630), una por carrera de data/carreras.json. Requiere playwright.
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs');
(async () => {
  const root = path.resolve(__dirname, '..'), cfg = JSON.parse(fs.readFileSync(path.join(root, 'data/carreras.json'), 'utf8'));
  const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1200, height: 630 }, deviceScaleFactor: 1 });
  for (const c of cfg.carreras) {
    const out = path.join(root, 'site', c.path, 'og.png'); fs.mkdirSync(path.dirname(out), { recursive: true });
    await p.goto('file://' + path.join(root, 'build', `og-${c.id}.html`)); await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: out }); console.log(path.relative(root, out));
  }
  await b.close();
})();
