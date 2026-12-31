// node render.mjs episodes/x.json  →  out/x/01-0.png ...
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { html } from './template.mjs';
const { chromium } = createRequire(import.meta.url)('playwright');
const ep = JSON.parse(fs.readFileSync(process.argv[2])), out = path.join(import.meta.dirname, 'out', ep.id);
fs.mkdirSync(out, { recursive: true });
for (const f of fs.readdirSync(out)) if (f.endsWith('.png')) fs.unlinkSync(path.join(out, f));
const b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
for (const [i, c] of ep.cards.entries()) for (const s of c.lines.keys()) {
  await p.setContent(html(ep, i, s)); await p.evaluate(() => document.fonts.ready);
  // 본문이 자막과 겹치거나 화면 옆으로 넘치면 알려 준다
  const bad = await p.evaluate(() => { const cap = document.querySelector('.cap').getBoundingClientRect().top, o = []; document.querySelectorAll('.main *,.v *,h1,h2').forEach((e) => { const r = e.getBoundingClientRect(); if (r.bottom > cap || r.right > 1080 || r.left < 0) o.push(e.className || e.tagName); }); return [...new Set(o)]; });
  if (bad.length) console.log(`넘침 ${i + 1}-${s}:`, bad.join(','));
  await p.screenshot({ path: path.join(out, `${String(i + 1).padStart(2, '0')}-${s}.png`) });
}
await b.close();
