// 채널 이미지: 프로필, 배너, 첫 영상 섬네일 → channel/
import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright'), dir = import.meta.dirname, b64 = (f) => fs.readFileSync(path.join(dir, f)).toString('base64');
const G = '#0b6b3f', P = '#f3f5f2', K = '#14181b';
const base = `<meta charset="utf-8"><style>@font-face{font-family:Head;src:url(data:font/woff2;base64,${b64('fonts/BarlowCondensed-800.woff2')})}@font-face{font-family:Body;src:url(data:font/woff2;base64,${b64('fonts/Barlow-600.woff2')})}*{margin:0;box-sizing:border-box}body{overflow:hidden;position:relative;font-family:Body}.h{font-family:Head;letter-spacing:-.012em;line-height:.9}</style>`;
// 고리(골문·O)와 고리를 뚫고 나간 공 하나
const mark = (px) => `<svg width="${px}" height="${px}" viewBox="0 0 100 100" style="display:block"><circle cx="46" cy="54" r="24" fill="none" stroke="${P}" stroke-width="13"/><circle cx="67" cy="33" r="15.5" fill="${G}"/><circle cx="70" cy="30" r="10.5" fill="${P}"/></svg>`;
const logo = `<img src="data:image/png;base64,${b64('logos/384.png')}" style="width:250px;height:250px">`;
const art = [
  ['profile.png', 800, 800, `<body style="background:${G}">${mark(800)}`],
  ['banner.png', 2560, 1440, `<body style="background:${G}"><svg width="2560" height="1440" style="position:absolute" fill="none" stroke="${P}" stroke-opacity=".22" stroke-width="7"><path d="M1280 0V400M1280 1040V1440"/><path d="M0 290H380V1150H0M2560 290H2180V1150H2560"/><path d="M930 400A470 470 0 0 1 1630 400M930 1040A470 470 0 0 0 1630 1040"/></svg>
    <div style="position:absolute;left:507px;top:508px;width:1546px;height:423px;display:flex;align-items:center;justify-content:center;gap:20px;color:${P}">${mark(400)}<div><div class="h" style="font-size:220px">OUTSHOT FC</div><p style="font-size:54px;margin-top:26px">The Premier League behind the scorelines</p></div></div>`],
  ['thumb-palace.png', 1280, 720, `<body style="background:${P};color:${K}"><div style="position:absolute;right:0;top:0;width:400px;height:720px;background:#1B458F;display:grid;place-items:center"><div style="width:330px;height:330px;border-radius:50%;background:#fff;display:grid;place-items:center">${logo}</div></div>
    <div style="position:absolute;left:56px;top:52px"><div class="h" style="font-size:176px">UNBEATEN?</div><div class="h" style="font-size:360px;margin-top:22px;white-space:nowrap"><span style="color:#1B458F">27</span><span style="font-size:150px;margin:0 30px">v</span>72</div><p style="font-size:62px;margin-top:12px">shots in four games</p></div>`],
];
const b = await chromium.launch(), p = await b.newPage();
for (const [f, w, h, html] of art) { await p.setViewportSize({ width: w, height: h }); await p.setContent(base + html); await p.evaluate(() => document.fonts.ready); await p.screenshot({ path: path.join(dir, 'channel', f) }); }
// 실제로 보이는 크기에서 확인용
await p.setViewportSize({ width: 1500, height: 900 }); const im = (f) => `data:image/png;base64,${b64('channel/' + f)}`;
await p.setContent(`<body style="margin:20px;background:#fff"><img src="${im('banner.png')}" width="800"><div style="display:inline-block;margin-left:20px;vertical-align:top"><img src="${im('profile.png')}" width="300" style="border-radius:50%"><img src="${im('profile.png')}" width="98" style="border-radius:50%"><img src="${im('profile.png')}" width="36" style="border-radius:50%"></div><br><img src="${im('thumb-palace.png')}" width="640"><img src="${im('thumb-palace.png')}" width="246" style="margin-left:20px">`);
if (process.argv[2]) await p.screenshot({ path: process.argv[2] });
await b.close();
