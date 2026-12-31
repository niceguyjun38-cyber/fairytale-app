// 긴 영상 섬네일(1280x720). node thumb.mjs episodes/en-….json  →  channel/thumb-<날짜>.png
import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright'), dir = import.meta.dirname, ep = JSON.parse(fs.readFileSync(process.argv[2]));
const b64 = (f) => fs.readFileSync(path.join(dir, f)).toString('base64');
const half = (t, away) => { const w = `<div class="w"><img src="data:image/png;base64,${b64(`logos/${t.espn}.png`)}"></div>`, n = `<b>${t.short}</b>`; return `<div class="s" style="background:${t.color};color:${t.on || '#fff'};justify-content:${away ? 'flex-start' : 'flex-end'}">${away ? n + w : w + n}</div>`; };
const html = `<!doctype html><meta charset="utf-8"><style>@font-face{font-family:Head;src:url(data:font/woff2;base64,${b64('fonts/BarlowCondensed-800.woff2')})}
*{margin:0;box-sizing:border-box}body{width:1280px;height:720px;background:#f3f5f2;color:#14181b;font-family:Head;overflow:hidden;position:relative;text-transform:uppercase;letter-spacing:-.012em}
.h{position:absolute;left:36px;right:36px;top:0;height:182px;display:flex;align-items:center;justify-content:space-between;font-size:158px;line-height:1;white-space:nowrap}.h i{font-style:normal;color:#0b6b3f}
.g{position:absolute;left:0;right:0;top:182px;bottom:0;display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.c{display:grid;grid-template-rows:1fr 1fr}.s{display:flex;flex-direction:column;align-items:center;gap:8px;padding:8px 0}.s b{font-weight:400;font-size:84px;line-height:1;white-space:nowrap}
.w{background:#fff;border-radius:50%;width:160px;height:160px;display:grid;place-items:center}.w img{width:122px;height:122px;object-fit:contain}</style>
<div class="h"><span>${ep.scenes[0].date.replace('January', 'Jan')}</span><i>Who wins?</i></div><div class="g">${ep.matches.map((m) => `<div class="c">${half(m.home)}${half(m.away, true)}</div>`).join('')}</div>`;
const out = path.join(dir, 'channel', `thumb-${ep.id.slice(3)}.png`), b = await chromium.launch(), p = await b.newPage({ viewport: { width: 1280, height: 720 } });
await p.setContent(html); await p.evaluate(() => document.fonts.ready); await p.screenshot({ path: out }); await b.close(); console.log(out);
