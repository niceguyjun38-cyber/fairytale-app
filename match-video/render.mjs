// node render.mjs episodes/x.json  →  out/x/01-0.png ...
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { html as tall } from './template.mjs';
import { html as wide } from './wide.mjs';
const { chromium } = createRequire(import.meta.url)('playwright');
const ep = JSON.parse(fs.readFileSync(process.argv[2])), out = path.join(import.meta.dirname, 'out', ep.id);
const 금지 = JSON.parse(fs.readFileSync(path.join(import.meta.dirname, 'banned.json'))).map((w) => new RegExp(w, 'i'));
const 걸림 = []; (function 훑기(v) { if (typeof v === 'string') { const m = 금지.map((r) => v.match(r)?.[0]).filter(Boolean); if (m.length) 걸림.push(`[${m}] ${v.replace(/\n/g, ' ')}`); } else if (v && typeof v === 'object') Object.values(v).forEach(훑기); })(ep);
if (걸림.length) { console.error('금지어가 있어 만들지 않습니다\n' + 걸림.join('\n')); process.exit(1); }
fs.mkdirSync(out, { recursive: true });
for (const f of fs.readdirSync(out)) if (f.endsWith('.png')) fs.unlinkSync(path.join(out, f));
const html = ep.wide ? wide : tall, [VW, VH] = ep.wide ? [1920, 1080] : [1080, 1920];
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: VW, height: VH } });
for (const [i, c] of (ep.scenes || ep.cards).entries()) for (const s of c.lines.keys()) {
  await p.setContent(html(ep, i, s)); await p.evaluate(() => document.fonts.ready);
  // 본문이 자막과 겹치거나 화면 옆으로 넘치면 알려 준다
  const bad = await p.evaluate(() => { const W = innerWidth, cap = (document.querySelector('.cap') || (W > 1080 && document.querySelector('.src')))?.getBoundingClientRect?.().top ?? innerHeight, o = []; document.querySelectorAll('.main *,.v *,.m *,.q *,.t *,h1,h2').forEach((e) => { const r = e.getBoundingClientRect(); if (r.bottom > cap || r.right > W || r.left < 0) o.push(e.className || e.tagName); }); return [...new Set(o)]; });
  if (bad.length) console.log(`넘침 ${i + 1}-${s}:`, bad.join(','));
  await p.screenshot({ path: path.join(out, `${String(i + 1).padStart(2, '0')}-${s}.png`) });
}
await b.close();
