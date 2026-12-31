// 화면 그림 옆에 영어 대본과 한글 번역을 번호로 붙인 대본집(PDF). node script.mjs episodes/x.json
import fs from 'node:fs'; import path from 'node:path'; import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright'), dir = import.meta.dirname, ep = JSON.parse(fs.readFileSync(process.argv[2])), out = path.join(dir, 'out', ep.id);
const pre = fs.readdirSync(path.join(dir, 'fonts')).filter((f) => /pretendard.*(woff2|otf|ttf)$/i.test(f)), esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
const b = await chromium.launch(), small = await b.newPage({ viewport: { width: 760, height: 428 } }), rows = [];
for (const [i, c] of ep.scenes.entries()) {
  const n = String(i + 1).padStart(2, '0'), png = fs.readFileSync(path.join(out, `${n}-${c.lines.length - 1}.png`)).toString('base64');
  await small.setContent(`<body style="margin:0"><img src="data:image/png;base64,${png}" style="width:760px;display:block">`); const jpg = (await small.screenshot({ type: 'jpeg', quality: 82 })).toString('base64');
  rows.push(`<section><img src="data:image/jpeg;base64,${jpg}"><div>${c.lines.map((l, k) => `<p class="k"><b>${i + 1}-${k + 1}</b>${esc(l.ko)}</p><p class="e">${esc(l.say)}</p>`).join('')}</div></section>`);
}
const p = await b.newPage();
await p.setContent(`<meta charset="utf-8"><style>${pre.map((f) => `@font-face{font-family:P;src:url(data:font/woff2;base64,${fs.readFileSync(path.join(dir, 'fonts', f)).toString('base64')});font-weight:${/variable/i.test(f) ? '100 900' : 400}}`).join('')}
body{font:400 11.5pt/1.55 P,sans-serif;color:#14181b;margin:0;word-break:keep-all}h1{font-size:20pt;margin:0 0 2mm}.i{margin:0 0 7mm;color:#4b545a}section{display:grid;grid-template-columns:66mm 1fr;gap:7mm;padding:5mm 0;border-top:.3mm solid #c3c9cc;break-inside:avoid}img{width:100%;border:.2mm solid #d3d8d5}p{margin:0}.k b{display:inline-block;min-width:11mm;font-weight:700}.e{color:#5c666c;font-size:9.5pt;margin:.8mm 0 3.5mm 11mm}.k{padding-left:11mm;text-indent:-11mm}.k b{text-indent:0}</style>
<h1>${ep.id.slice(-5).split("-").map(Number).join("월 ")}일 회차 영상 대본</h1><p class="i">굵은 번호로 고칠 곳을 알려 주세요. 예: “9-2를 이렇게 바꿔 줘”. 검은 글씨가 한글 번역, 회색 글씨가 영상에서 읽는 영어입니다.</p>${rows.join('')}`);
await p.evaluate(() => document.fonts.ready); await p.pdf({ path: path.join(dir, 'out', `${ep.id}-script.pdf`), format: 'A4', margin: { top: '14mm', bottom: '14mm', left: '14mm', right: '14mm' } }); await b.close();
