// Records the live 3D portfolio frame by frame on a virtual clock (smooth 30fps even with software GL).
// Needs a local server at the repo root: python3 -m http.server 8123
// Usage: node reels/tools/capture.mjs <outdir>
import { createRequire } from 'module';
import { mkdirSync } from 'fs';
const require = createRequire(import.meta.url);
const { chromium } = require('playwright');
const OUT = process.argv[2] || 'frames'; 
const FPS = 30, DT = 1000 / FPS;
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const page = await browser.newPage({ viewport: { width: 540, height: 960 }, deviceScaleFactor: 2 });
page.on('pageerror', e => console.error('pageerror', e));
await page.addInitScript(() => {
  let virt = null, q = [];
  const realNow = performance.now.bind(performance), realRAF = window.requestAnimationFrame.bind(window);
  performance.now = () => virt === null ? realNow() : virt;
  window.requestAnimationFrame = (cb) => {
    if (virt !== null) { q.push(cb); return 0; }
    return realRAF((t) => { if (virt === null) cb(t); else q.push(cb); });
  };
  window.__cap = {
    freeze() { virt = realNow(); },
    step(ms) { virt += ms; const c = q; q = []; for (const f of c) f(virt); },
    thaw() { virt = null; const c = q; q = []; for (const f of c) realRAF(f); },
  };
  // clean footage: no buttons, hints or brochure hand
  addEventListener('DOMContentLoaded', () => {
    const s = document.createElement('style');
    s.textContent = '#card,#snd,#hint,#pad,#bar,#label,#offer,#index,.ui{display:none!important} #view .info,#vx,#prev,#next{display:none!important}';
    document.head.appendChild(s);
  });
});
let n = 0;
async function shoot(dir, secs, each) {
  mkdirSync(`${OUT}/${dir}`, { recursive: true });
  const frames = Math.round(secs * FPS);
  for (let f = 0; f < frames; f++) {
    if (each) await page.evaluate(each, f);
    await page.evaluate((ms) => window.__cap.step(ms), DT);
    await page.screenshot({ path: `${OUT}/${dir}/${String(f).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 92 });
    if (++n % 30 === 0) console.log(dir, f + 1, '/', frames);
  }
}
await page.goto('http://localhost:8123/');
await page.waitForFunction(() => window.__portfolio?.mode === 'outside', null, { timeout: 180000 });
await page.evaluate(() => window.__cap.freeze());
const only = process.env.ONLY || 'outside,inside,viewer';
if (only.includes('outside')) await shoot('outside', +(process.env.OUT_SECS || 11));
// in through the door (real time: the build and the fades), then back on the virtual clock
await page.evaluate(() => { window.__cap.thaw(); window.__portfolio.enter(); });
await page.waitForFunction(() => window.__portfolio.mode === 'inside', null, { timeout: 180000 });
await page.waitForFunction(() => window.__portfolio.visitors?.list.length >= 6, null, { timeout: 90000 }).catch(() => {});
await page.waitForTimeout(1500);
await page.evaluate(() => window.__cap.freeze());
if (only.includes('inside')) {
  const stops = JSON.parse(process.env.STOPS || '[5,10,13,2,23,40]');
  for (const [k, i] of stops.entries()) {
    await page.evaluate((i) => window.__portfolio.goToWork(i), i);
    await shoot(`inside-${k}-w${i}`, 3.4);
  }
}
if (only.includes('viewer')) {
  for (const i of JSON.parse(process.env.VIEW || '[5,13,0]')) {
    await page.evaluate((i) => window.__portfolio.openView(i), i);
    await shoot(`viewer-w${i}`, 2.5, (f) => window.__portfolio && document.querySelector('#view')?.dispatchEvent(new PointerEvent('pointermove', { clientX: 270 + 120 * Math.sin(f / 25), clientY: 480 + 80 * Math.cos(f / 31) })));
    await page.keyboard.press('Escape');
  }
}
await browser.close();
