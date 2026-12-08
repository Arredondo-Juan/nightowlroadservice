// Renders the raster files from the SVG logos:
//   brand-kit/logos/*.png, brand-kit/owl/*.png   3000px print PNGs (transparent), next to each SVG
//   assets/brand-preview/*.webp                   small previews for the brand kit page
//   assets/web/*               light images the website loads
//   assets/og-image.png, assets/apple-touch-icon.png
// Run from the repo root after build.py (needs Playwright and Pillow):  node brand-src/export-png.js
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '..');
const kit = path.join(root, 'brand-kit');
const preview = path.join(root, 'assets/brand-preview');
const owlDir = path.join(kit, 'owl'), logoDir = path.join(kit, 'logos');
const web = path.join(root, 'assets/web');
const tmp = path.join(__dirname, '.trace-tmp');

async function render(b, file, out, longSide, bg) {
  const svg = fs.readFileSync(file, 'utf8');
  const [, w, h] = svg.match(/viewBox="0 0 (\d+) (\d+)"/).map(Number);
  const scale = longSide / Math.max(w, h);
  const p = await b.newPage({ viewport: { width: Math.round(w * scale), height: Math.round(h * scale) } });
  const data = 'data:image/svg+xml;base64,' + Buffer.from(svg).toString('base64');
  await p.setContent(`<body style="margin:0;background:${bg || 'transparent'}"><img src="${data}" style="width:100vw;height:100vh;display:block"></body>`);
  await p.waitForFunction(() => document.images[0].complete);
  await p.screenshot({ path: out, omitBackground: !bg });
  await p.close();
}
// PNG -> WebP (or resized PNG) with Pillow
function convert(src, dest, width) {
  execFileSync('python3', ['-I', '-c', `
import sys
from PIL import Image
im = Image.open(sys.argv[1]); w = int(sys.argv[3])
if w and im.width != w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
d = sys.argv[2]
im.save(d, quality=86, method=6) if d.endswith('.webp') else im.save(d, optimize=True)
`, src, dest, String(width || 0)]);
}

(async () => {
  const b = await chromium.launch();
  for (const d of [preview, web, tmp]) fs.mkdirSync(d, { recursive: true });

  for (const dir of [logoDir, owlDir]) {
    for (const f of fs.readdirSync(dir).filter(f => f.endsWith('.svg'))) {
      const png = path.join(dir, f.replace('.svg', '.png'));
      await render(b, path.join(dir, f), png, 3000);
      convert(png, path.join(preview, f.replace('.svg', '.webp')), 720);
    }
  }

  // Website images
  const big = path.join(tmp, 'owl-2400.png');
  await render(b, path.join(owlDir, 'owl-traced.svg'), big, 2400);
  convert(big, path.join(web, 'owl.webp'), 1400);
  convert(big, path.join(web, 'owl-small.webp'), 640);
  const hz = path.join(tmp, 'hz.png');
  await render(b, path.join(logoDir, 'logo-horizontal-dark-bg.svg'), hz, 1200);
  convert(hz, path.join(web, 'logo-header.webp'), 400);
  const head = path.join(tmp, 'head.png');
  await render(b, path.join(owlDir, 'owl-head.svg'), head, 512);
  convert(head, path.join(web, 'favicon-32.png'), 32);
  convert(head, path.join(web, 'favicon-192.png'), 192);
  await render(b, path.join(owlDir, 'owl-head.svg'), path.join(root, 'assets/apple-touch-icon.png'), 180, '#0b1220');

  // Social preview (1200x630)
  const p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  const owl = 'data:image/webp;base64,' + fs.readFileSync(path.join(web, 'owl.webp')).toString('base64');
  const font = 'data:font/ttf;base64,' + fs.readFileSync(path.join(root, 'assets/fonts/BebasNeue-Regular.ttf')).toString('base64');
  await p.setContent(`<style>@font-face{font-family:B;src:url(${font})}body{margin:0;width:1200px;height:630px;background:#0b1220;overflow:hidden;position:relative;font-family:B;color:#e8ecf2}
    .moon{position:absolute;width:560px;height:560px;border-radius:50%;background:#f6a821;right:40px;top:35px}
    .owl{position:absolute;width:640px;right:0;top:85px}
    .t{position:absolute;left:64px;top:120px}
    h1{font-size:128px;line-height:.9;margin:0;font-weight:400}h2{color:#f6a821;font-size:44px;margin:8px 0 34px;font-weight:400;letter-spacing:.08em}
    p{font-size:40px;margin:0 0 6px}p.c{color:#f6a821;font-size:56px}</style>
    <div class="moon"></div><img class="owl" src="${owl}">
    <div class="t"><h1>NIGHT OWL</h1><h2>ROADSIDE ASSISTANCE</h2><p>JUMP STARTS · LOCKOUTS · TIRES · FUEL</p><p class="c">CALL OR TEXT 682-408-2739</p></div>`);
  await p.waitForTimeout(300);
  await p.screenshot({ path: path.join(root, 'assets/og-image.png') });
  await b.close();
  console.log('done');
})();
