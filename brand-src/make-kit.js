// Builds the marketing pieces in brand-kit/ (social posts, print files, merch mockups, fonts, read-me)
// and zips the whole kit into assets/night-owl-brand-kit.zip.
// Run from the repo root after export-png.js:  node brand-src/make-kit.js
const { chromium } = require('playwright');
const { execFileSync } = require('child_process');
const fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '..');
const kit = path.join(root, 'brand-kit');
const dir = n => { const d = path.join(kit, n); fs.mkdirSync(d, { recursive: true }); return d; };
const social = dir('social'), print = dir('print'), mockups = dir('mockups'), fonts = dir('fonts');

const b64 = (f, type) => `data:${type};base64,` + fs.readFileSync(f).toString('base64');
const png = (sub, n) => b64(path.join(kit, sub, n + '.png'), 'image/png');
const FONT = b64(path.join(root, 'assets/fonts/BebasNeue-Regular.ttf'), 'font/ttf');
const OWL = png('owl', 'owl-traced');

const PHONE = '682-408-2739';
const SERVICES = [['Jump start', '$60'], ['Lockout', '$85'], ['Tire plug', '$50'], ['Flat tire swap', '$75'], ['Fuel delivery', '$75'], ['Battery replacement', 'By appt']];
const TOWNS = ['South Dallas', 'South Fort Worth', 'Arlington', 'Grand Prairie', 'Midlothian', 'Burleson', 'Alvarado', 'Venus'];
const HOURS = 'Wed–Fri 8 PM–4 AM · Sat 10 PM–5 AM';

const BASE = `@font-face{font-family:B;src:url(${FONT})}*{box-sizing:border-box;margin:0}
body{background:#0b1220;color:#e8ecf2;font-family:B;overflow:hidden;position:relative}
.gold{color:#f6a821}.moon{position:absolute;border-radius:50%;background:#f6a821}.owl{position:absolute}
.sub{color:#f6a821;letter-spacing:.12em}`;

async function shoot(b, name, w, h, scale, css, html, pdf) {
  const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: scale });
  await p.setContent(`<style>${BASE}body{width:${w}px;height:${h}px}${css}</style>${html}`);
  await p.waitForFunction(() => [...document.images].every(i => i.complete) && document.fonts.ready);
  await p.waitForTimeout(200);
  await p.screenshot({ path: name + '.png' });
  if (pdf) await p.pdf({ path: name + '.pdf', width: w / 96 + 'in', height: h / 96 + 'in', printBackground: true, pageRanges: '1' });
  await p.close();
  console.log('wrote', path.relative(root, name));
}

(async () => {
  const b = await chromium.launch();

  // ---------- Social ----------
  // Profile picture: square, works for Facebook, Instagram, Google Business
  await shoot(b, path.join(social, 'profile-picture-1080'), 540, 540, 2, '',
    `<img src="${png('owl', 'owl-mark')}" style="width:540px;display:block">`);

  // Facebook cover
  await shoot(b, path.join(social, 'facebook-cover-1640x624'), 1640, 624, 1,
    `.moon{width:820px;height:820px;right:-120px;top:-98px}.owl{width:760px;right:60px;top:60px}
     .t{position:absolute;left:90px;top:110px}h1{font-size:170px;line-height:.85;font-weight:400}
     .sub{font-size:52px;margin:14px 0 40px}p{font-size:40px;margin-bottom:8px}p.c{font-size:64px;margin-top:18px}`,
    `<div class="moon"></div><img class="owl" src="${OWL}"><div class="t"><h1>NIGHT OWL</h1><div class="sub">ROADSIDE ASSISTANCE</div>
     <p>JUMP STARTS · LOCKOUTS · FLAT TIRES · FUEL</p><p>${HOURS.toUpperCase()}</p><p class="c gold">CALL OR TEXT ${PHONE}</p></div>`);

  // Instagram / Facebook post: the hook
  await shoot(b, path.join(social, 'post-stuck-after-dark-1080'), 540, 540, 2,
    `.moon{width:460px;height:460px;left:40px;top:-150px}.owl{width:470px;left:35px;top:6px}
     .t{position:absolute;left:0;right:0;bottom:34px;text-align:center}h1{font-size:62px;line-height:.92;font-weight:400}
     p{font-size:30px;margin-top:12px}`,
    `<div class="moon"></div><img class="owl" src="${OWL}"><div class="t"><h1>STUCK AFTER DARK?<br><span class="gold">NIGHT OWL'S UP.</span></h1>
     <p>CALL OR TEXT ${PHONE}</p></div>`);

  // Post: prices
  await shoot(b, path.join(social, 'post-prices-1080'), 540, 540, 2,
    `.moon{width:300px;height:300px;right:-80px;top:-90px}.owl{width:260px;right:-12px;top:14px}
     .t{position:absolute;left:44px;top:44px;right:44px}h1{font-size:64px;font-weight:400;line-height:.9}
     ul{list-style:none;padding:0;margin-top:56px}li{display:flex;justify-content:space-between;font-size:27px;padding:2px 0;border-bottom:2px solid #18233b}
     li b{color:#f6a821;font-weight:400}p{font-size:23px;margin-top:12px;line-height:1.2;color:#b4bdcc}`,
    `<div class="moon"></div><img class="owl" src="${OWL}"><div class="t"><h1>FLAT<br>PRICES</h1>
     <ul>${SERVICES.map(s => s[0] === 'Battery replacement' ? ['Battery (non-European)', s[1]] : s).map(s => `<li>${s[0].toUpperCase()}<b>${s[1].toUpperCase()}</b></li>`).join('')}</ul>
     <p>ZELLE, CASH, DEBIT OR CREDIT (+3%)<br>CALL OR TEXT <span class="gold">${PHONE}</span></p></div>`);

  // Post: hours and area
  await shoot(b, path.join(social, 'post-hours-area-1080'), 540, 540, 2,
    `.moon{width:170px;height:170px;right:45px;top:25px}.owl{width:200px;right:30px;top:40px}
     .t{position:absolute;left:44px;top:44px;right:44px}h1{font-size:64px;font-weight:400;line-height:.9}
     .h{font-size:38px;line-height:1.05;margin:26px 0 0}.towns{columns:2;column-gap:18px;font-size:28px;margin-top:30px;line-height:1.3}
     p{font-size:26px;margin-top:18px}`,
    `<div class="moon"></div><img class="owl" src="${OWL}"><div class="t"><h1>WHEN &amp;<br>WHERE</h1>
     <div class="h gold">${HOURS.toUpperCase().replace(" · ", "<br>")}</div><div class="towns">${TOWNS.map(t => t.toUpperCase()).join('<br>')}</div>
     <p>CALL OR TEXT <span class="gold">${PHONE}</span></p></div>`);

  // Story (vertical)
  await shoot(b, path.join(social, 'story-1080x1920'), 540, 960, 2,
    `.moon{width:420px;height:420px;left:60px;top:190px}.owl{width:470px;left:35px;top:222px}
     .top{position:absolute;top:70px;left:0;right:0;text-align:center}.top h1{font-size:84px;font-weight:400;line-height:.9}.top .sub{font-size:28px;margin-top:6px}
     .t{position:absolute;left:0;right:0;bottom:60px;text-align:center}h2{font-size:58px;line-height:.95;font-weight:400}
     p{font-size:30px;margin-top:22px}.c{display:inline-block;margin-top:28px;background:#f6a821;color:#0b1220;font-size:44px;padding:14px 34px;border-radius:999px}`,
    `<div class="top"><h1>NIGHT OWL</h1><div class="sub">ROADSIDE ASSISTANCE</div></div>
     <div class="moon"></div><img class="owl" src="${OWL}">
     <div class="t"><h2>STUCK AFTER DARK?<br><span class="gold">NIGHT OWL'S UP.</span></h2>
     <p>${HOURS.toUpperCase()}</p><div class="c">CALL ${PHONE}</div></div>`);

  fs.copyFileSync(path.join(root, 'assets/og-image.png'), path.join(social, 'link-preview-1200x630.png'));

  // ---------- Print (300 dpi: CSS inches x 96 px, rendered at 3.125x) ----------
  // Business card: 3.5 x 2 in, plus 0.125 in bleed on every side = 3.75 x 2.25 in (360 x 216 px)
  const DPI = 300 / 96;
  await shoot(b, path.join(print, 'business-card-front'), 360, 216, DPI,
    `.moon{width:146px;height:146px;left:28px;top:30px}.owl{width:172px;left:15px;top:46px}
     .t{position:absolute;left:186px;top:52px}h1{font-size:46px;font-weight:400;line-height:.85}.sub{font-size:12.5px;margin-top:3px}
     p{font-size:15px;margin-top:20px;letter-spacing:.02em}p.c{font-size:24px;margin-top:2px}`,
    `<div class="moon"></div><img class="owl" src="${OWL}"><div class="t"><h1>NIGHT OWL</h1><div class="sub">ROADSIDE ASSISTANCE</div>
     <p>CALL OR TEXT</p><p class="c gold">${PHONE}</p></div>`, true);
  await shoot(b, path.join(print, 'business-card-back'), 360, 216, DPI,
    `.t{position:absolute;left:30px;top:28px;right:30px}h2{font-size:20px;font-weight:400;color:#f6a821;letter-spacing:.06em}
     ul{list-style:none;padding:0;columns:2;column-gap:22px;margin-top:6px}li{display:flex;justify-content:space-between;font-size:14px;line-height:1.4}
     li b{color:#f6a821;font-weight:400}.f{position:absolute;left:30px;right:30px;bottom:26px;font-size:12.5px;line-height:1.35;color:#b4bdcc;letter-spacing:.03em}`,
    `<div class="t"><h2>${HOURS.toUpperCase()}</h2><ul>${SERVICES.map(s => `<li>${s[0].toUpperCase()}<b>${s[1].toUpperCase()}</b></li>`).join('')}</ul></div>
     <div class="f">${TOWNS.join(' · ').toUpperCase()}<br><span class="gold">ZELLE, CASH, DEBIT OR CREDIT (3% CREDIT FEE)</span></div>`, true);

  // Flyer: US letter, 8.5 x 11 in (816 x 1056 px)
  await shoot(b, path.join(print, 'flyer-letter'), 816, 1056, DPI,
    `.moon{width:440px;height:440px;left:188px;top:-6px}.owl{width:520px;left:148px;top:24px}
     .hd{position:absolute;top:452px;left:0;right:0;text-align:center}.hd h1{font-size:84px;font-weight:400;line-height:.88}
     .cols{position:absolute;top:632px;left:72px;right:72px;display:grid;grid-template-columns:1.15fr 1fr;gap:54px}
     h3{font-size:30px;font-weight:400;color:#f6a821;letter-spacing:.06em;margin-bottom:6px}
     ul{list-style:none;padding:0}li{display:flex;justify-content:space-between;font-size:24px;padding:2px 0;border-bottom:2px solid #18233b}li b{color:#f6a821;font-weight:400}
     .r p{font-size:23px;line-height:1.15}.r h3+p{margin-bottom:16px}
     .c{position:absolute;left:0;right:0;bottom:74px;text-align:center}.c div{display:inline-block;background:#f6a821;color:#0b1220;font-size:56px;padding:8px 44px;border-radius:999px}
     .fp{position:absolute;left:40px;right:40px;bottom:18px;text-align:center;font-size:15px;line-height:1.3;letter-spacing:.04em;color:#b4bdcc}`,
    `<div class="moon"></div><img class="owl" src="${OWL}">
     <div class="hd"><h1>STUCK AFTER DARK?<br><span class="gold">NIGHT OWL'S UP.</span></h1></div>
     <div class="cols"><div><h3>FLAT PRICES</h3><ul>${SERVICES.map(s => `<li>${s[0].toUpperCase()}<b>${s[1].toUpperCase()}</b></li>`).join('')}</ul></div>
     <div class="r"><h3>HOURS</h3><p>${HOURS.toUpperCase().replace(" · ", "<br>")}</p><h3>AREA</h3><p>${TOWNS.join(', ').toUpperCase()}</p></div></div>
     <div class="c"><div>CALL OR TEXT ${PHONE}</div></div>
     <div class="fp">PARTS EXTRA, ONLY WITH YOUR OK · $20 TRIP FEE ONLY IF NO SERVICE IS DONE<br>BATTERIES: DOMESTIC &amp; ASIAN VEHICLES ONLY · ZELLE, CASH, DEBIT OR CREDIT (3% CREDIT FEE)</div>`, true);

  // ---------- Merch mockups ----------
  const tee = '<svg viewBox="0 0 400 420"><path d="M130 20 C150 40 250 40 270 20 L360 60 L395 150 L330 175 L320 145 L320 410 L80 410 L80 145 L70 175 L5 150 L40 60 Z" fill="#0d0f14" stroke="#2a3040" stroke-width="2"/><path d="M150 26 C170 50 230 50 250 26" fill="none" stroke="#2a3040" stroke-width="3"/></svg>';
  const teeBack = '<svg viewBox="0 0 400 420"><path d="M130 20 C150 30 250 30 270 20 L360 60 L395 150 L330 175 L320 145 L320 410 L80 410 L80 145 L70 175 L5 150 L40 60 Z" fill="#0d0f14" stroke="#2a3040" stroke-width="2"/></svg>';
  const hat = '<svg viewBox="0 0 400 300"><path d="M60 210 C60 90 120 40 200 40 C280 40 340 90 340 210 Z" fill="#0d0f14" stroke="#2a3040" stroke-width="2"/><path d="M200 40 L200 210 M120 70 C140 120 140 170 140 210 M280 70 C260 120 260 170 260 210" stroke="#1f2533" stroke-width="2" fill="none"/><circle cx="200" cy="42" r="7" fill="#1f2533"/><path d="M40 210 C120 196 280 196 360 210 C380 250 300 280 200 278 C100 280 20 250 40 210 Z" fill="#11141b" stroke="#2a3040" stroke-width="2"/></svg>';
  const whiteTee = tee.replace('#0d0f14', '#e9ebef').replace(/#2a3040/g, '#c5cad3');
  await shoot(b, path.join(mockups, 'merch-mockups'), 1600, 900, 2,
    `body{padding:56px 64px}.moon{width:520px;height:520px;right:-150px;top:-260px}
     h1{font-size:96px;font-weight:400;line-height:.9;position:relative}
     .row{display:grid;grid-template-columns:1fr 1fr 1.15fr;gap:28px;margin-top:44px;align-items:end}
     .m{position:relative}.m svg{width:100%;display:block}.m img{position:absolute}
     .cap{font-size:34px;text-align:center;margin-top:18px;letter-spacing:.04em}.cap small{display:block;color:#f6a821;font-size:24px;letter-spacing:.1em}`,
    `<div class="moon"></div><h1>NIGHT OWL <span class="gold">MERCH</span></h1><div class="row">
     <div><div class="m">${tee}<img src="${png('logos', 'badge')}" style="left:57%;top:22%;width:16%"></div><div class="cap">TEE · FRONT<small>LEFT-CHEST BADGE</small></div></div>
     <div><div class="m">${teeBack}<img src="${png('logos', 'logo-stacked-dark-bg')}" style="left:24%;top:16%;width:52%"></div><div class="cap">TEE · BACK<small>FULL-COLOR LOGO</small></div></div>
     <div><div class="m" style="padding-bottom:40px">${hat}<img src="${png('logos', 'logo-1color-gold')}" style="left:35%;top:19%;width:30%"></div><div class="cap">HAT<small>GOLD EMBROIDERY</small></div></div></div>`);
  await shoot(b, path.join(mockups, 'merch-light-shirts'), 1600, 900, 2,
    `body{padding:56px 64px}.moon{width:520px;height:520px;right:-150px;top:-260px}
     h1{font-size:96px;font-weight:400;line-height:.9;position:relative}
     .row{display:grid;grid-template-columns:1fr 1fr 1fr;gap:40px;margin-top:44px;align-items:end}
     .m{position:relative}.m svg{width:100%;display:block}.m img{position:absolute}
     .cap{font-size:34px;text-align:center;margin-top:18px;letter-spacing:.04em}.cap small{display:block;color:#f6a821;font-size:24px;letter-spacing:.1em}`,
    `<div class="moon"></div><h1>LIGHT <span class="gold">SHIRTS</span></h1><div class="row">
     <div><div class="m">${whiteTee}<img src="${png('logos', 'logo-stacked-light-bg')}" style="left:26%;top:20%;width:48%"></div><div class="cap">WHITE TEE<small>FULL-COLOR LOGO</small></div></div>
     <div><div class="m">${whiteTee.replace('#e9ebef', '#b9bec7')}<img src="${png('logos', 'logo-1color-black')}" style="left:26%;top:20%;width:48%"></div><div class="cap">GRAY TEE<small>ONE COLOR: BLACK</small></div></div>
     <div><div class="m">${tee}<img src="${png('logos', 'logo-1color-white')}" style="left:26%;top:20%;width:48%"></div><div class="cap">BLACK TEE<small>ONE COLOR: WHITE</small></div></div></div>`);
  await b.close();

  // ---------- Fonts and read-me ----------
  fs.copyFileSync(path.join(root, 'assets/fonts/BebasNeue-Regular.ttf'), path.join(fonts, 'BebasNeue-Regular.ttf'));
  fs.copyFileSync(path.join(__dirname, 'OFL.txt'), path.join(fonts, 'OFL.txt'));

  // ---------- Zip ----------
  const zip = path.join(root, 'assets/night-owl-brand-kit.zip');
  execFileSync('python3', ['-I', '-c', `
import os, sys, zipfile
src, out = sys.argv[1], sys.argv[2]
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    for d, _, fs in sorted(os.walk(src)):
        for f in sorted(fs):
            p = os.path.join(d, f)
            z.write(p, os.path.join('Night Owl brand kit', os.path.relpath(p, src)))
`, kit, zip]);
  console.log('wrote', path.relative(root, zip), Math.round(fs.statSync(zip).size / 1048576) + ' MB');
})();
