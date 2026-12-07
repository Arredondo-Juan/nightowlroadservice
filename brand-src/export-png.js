// Renders PNG versions of every logo + the social preview image + apple touch icon.
// Run from repo root (needs Playwright):  node brand-src/export-png.js
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '..');
const brand = path.join(root, 'assets/brand');
(async () => {
  const b = await chromium.launch();
  fs.mkdirSync(path.join(brand, 'png'), { recursive: true });
  for (const f of fs.readdirSync(brand).filter(f => f.endsWith('.svg') && f !== 'favicon.svg' && f !== 'owl-moon.svg')) {
    const svg = fs.readFileSync(path.join(brand, f), 'utf8');
    const [, w, h] = svg.match(/viewBox="0 0 (\d+) (\d+)"/).map(Number);
    const scale = 3000 / Math.max(w, h);
    const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: scale });
    await p.goto('file://' + path.join(brand, f));
    await p.screenshot({ path: path.join(brand, 'png', f.replace('.svg', '.png')), omitBackground: true });
    await p.close();
  }
  // apple touch icon
  let p = await b.newPage({ viewport: { width: 180, height: 180 } });
  await p.setContent(`<body style="margin:0;background:#0b1220"><img src="data:image/svg+xml;base64,${fs.readFileSync(path.join(brand, 'owl-moon.svg')).toString('base64')}" style="width:180px;height:180px"></body>`);
  await p.waitForTimeout(100);
  await p.screenshot({ path: path.join(root, 'assets/apple-touch-icon.png') });
  // social preview (1200x630)
  p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  const b64 = n => 'data:image/svg+xml;base64,' + fs.readFileSync(path.join(brand, n)).toString('base64');
  const font = 'data:font/ttf;base64,' + fs.readFileSync(path.join(root, 'assets/fonts/BebasNeue-Regular.ttf')).toString('base64');
  await p.setContent(`<style>@font-face{font-family:B;src:url(${font})}body{margin:0;width:1200px;height:630px;background:radial-gradient(circle at 78% 50%,#1b2640,#0b1220 60%);display:flex;align-items:center;gap:40px;padding:0 70px;box-sizing:border-box;font-family:B;color:#e8ecf2}
    h1{font-size:120px;line-height:.9;margin:0;font-weight:400}h2{color:#f6a821;font-size:46px;margin:6px 0 30px;font-weight:400;letter-spacing:.08em}p{font-size:58px;margin:0;color:#f6a821}</style>
    <div style="flex:1"><h1>NIGHT OWL</h1><h2>ROADSIDE ASSISTANCE</h2><p style="color:#e8ecf2;font-size:38px;margin-bottom:10px">JUMP STARTS · LOCKOUTS · TIRES · FUEL</p><p>CALL OR TEXT 682-408-2739</p></div>
    <img src="${b64('owl-moon.svg')}" style="width:430px">`);
  await p.waitForTimeout(300);
  await p.screenshot({ path: path.join(root, 'assets/og-image.png') });
  await b.close();
  console.log('done');
})();
