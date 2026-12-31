// 카드 틀. 경기마다 바뀌는 것은 episodes/*.json 뿐이고, 색은 두 팀의 색에서 가져온다.
import fs from 'node:fs';
import path from 'node:path';
const dir = import.meta.dirname;
const b64 = (f) => fs.readFileSync(path.join(dir, f)).toString('base64');
const esc = (s) => String(s).replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' })[c]).replace(/\n/g, '<br>');
const css = () => `
@font-face{font-family:Head;src:url(data:font/woff2;base64,${b64('fonts/BlackHanSans.woff2')});unicode-range:U+1100-11FF,U+3130-318F,U+AC00-D7AF}
@font-face{font-family:Head;src:url(data:font/woff2;base64,${b64('fonts/BlackHanSans-latin.woff2')});unicode-range:U+0000-00FF}
@font-face{font-family:Body;font-weight:100 900;src:url(data:font/woff2;base64,${b64('fonts/PretendardVariable.woff2')})}
*{box-sizing:border-box;margin:0}
body{width:1080px;height:1920px;background:#f3f5f2;color:#14181b;font:500 40px/1.4 Body;word-break:keep-all;position:relative;overflow:hidden}
.top{position:absolute;left:72px;right:72px;top:132px;display:flex;align-items:center;gap:18px;font-size:34px;font-weight:600}
.top .pg{margin-left:auto;font-variant-numeric:tabular-nums;color:#5d666c}
.logo{display:grid;place-items:center;flex:none}.logo img{width:100%;height:100%;object-fit:contain}
.logo.none{border-radius:50%;background:var(--c);color:#fff;font-family:Head}
h1{font:400 128px/1.08 Head;letter-spacing:-.02em;position:absolute;left:72px;right:72px;top:236px}
.sub{position:absolute;left:72px;top:548px;font-size:40px;color:#4b545a;font-weight:600}
.main{position:absolute;left:72px;right:72px;top:640px}
.cap{position:absolute;left:0;right:0;top:1392px;text-align:center;font-weight:700;font-size:50px;line-height:1.34;letter-spacing:-.02em}
.cap span{display:inline-block;background:#14181b;color:#fff;padding:20px 38px 22px}
.src{position:absolute;left:72px;top:1600px;font-size:28px;color:#6b747a}
.num{font-family:Head;font-weight:400;letter-spacing:-.02em}
.off{visibility:hidden}
.foot{display:flex;align-items:baseline;gap:28px;border-top:6px solid #14181b;padding-top:22px}
.foot .num{font-size:88px;line-height:1}.foot span{font-size:38px;font-weight:600;color:#4b545a}`;
const logo = (t, px) => { const f = path.join(dir, 'logos', `${t.espn}.png`);
  return fs.existsSync(f) ? `<div class="logo" style="width:${px}px;height:${px}px"><img src="data:image/png;base64,${fs.readFileSync(f).toString('base64')}"></div>`
    : `<div class="logo none" style="--c:${t.color};width:${px}px;height:${px}px;font-size:${px * .3}px">${t.abbr}</div>`; };
export function html(ep, ci, step) {
  const c = ep.cards[ci], col = (s) => (s === 'home' || s === 'away' ? ep[s].color : '#14181b'), on = (n) => (step >= n ? '' : 'off');
  const foot = c.foot ? `<div class="foot ${on(1)}"><b class="num">${esc(c.foot.big)}</b><span>${esc(c.foot.small)}</span></div>` : '';
  const V = {
    // 첫 장: 날짜와 대진이 가장 크고, 그 아래 부제가 작게 온다
    cover: () => { const names = [ep.home.name, 'vs ' + ep.away.name], fs1 = Math.min(150, Math.floor(936 / Math.max(...names.map((n) => n.length)) * 1.12));
      return `<style>.half{position:absolute;top:0;height:740px;width:540px}.pitch{position:absolute;left:0;top:0}
      .disc{position:absolute;top:276px;width:360px;height:360px;border-radius:50%;background:#fff;display:grid;place-items:center}
      .cap{top:1450px}.meta{position:absolute;width:540px;top:168px;text-align:center;color:#fff;font-size:42px;font-weight:700}
      .big{position:absolute;left:0;right:0;top:784px;height:584px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
      .big h1{position:static;line-height:1.1;white-space:nowrap}.big h2{font:700 60px/1.3 Body;letter-spacing:-.03em;margin-top:34px;color:#3d464c}</style>
      <div class="half" style="left:0;background:${ep.home.color}"></div><div class="half" style="left:540px;background:${ep.away.color}"></div>
      <svg class="pitch" width="1080" height="740" fill="none" stroke="#fff" stroke-opacity=".38" stroke-width="5"><path d="M540 0V740"/><circle cx="540" cy="456" r="230"/><path d="M0 200H130V712H0M1080 200H950V712H1080"/></svg>
      <p class="meta" style="left:0">${esc(ep.league)}</p><p class="meta" style="left:540px">${esc(ep.time)}</p>
      <div class="disc" style="left:90px">${logo(ep.home, 256)}</div><div class="disc" style="right:90px">${logo(ep.away, 256)}</div>
      <div class="big"><h1 style="font-size:150px">${esc(ep.date)}</h1><h1 style="font-size:${fs1}px">${names.map(esc).join('<br>')}</h1><h2>${esc(c.title)}</h2></div>`; },
    dots: () => `<style>.r{margin-bottom:38px}.r p{display:flex;align-items:baseline;justify-content:space-between;font-weight:700;font-size:42px}.r .num{font-size:108px;line-height:1}
      .d{display:grid;grid-template-columns:repeat(24,1fr);gap:9px;margin-top:14px}.d i{aspect-ratio:1;border-radius:50%}</style>` +
      c.rows.map((r) => `<div class="r"><p>${esc(r.label)}<b class="num" style="color:${col(r.side)}">${r.n}</b></p><div class="d">${`<i style="background:${col(r.side)}"></i>`.repeat(r.n)}</div></div>`).join('') + foot,
    goals: () => `<style>.g{display:grid;grid-template-columns:repeat(4,1fr);gap:26px 40px;padding:0 30px}.g i{aspect-ratio:1;border-radius:50%;border:7px solid ${ep.home.color}}.g i.m{background:${ep.home.color}}
      .mk{margin:22px 30px 34px;font-weight:700;font-size:42px;color:${ep.home.color}}.o{display:grid;grid-template-columns:1fr 1fr;border-top:6px solid #14181b;padding-top:20px}.o b{font-size:72px;line-height:1.1;display:block}.o span{font-size:36px;font-weight:600;color:#4b545a}</style>
      <div class="g">${Array.from({ length: c.total }, (_, i) => `<i class="${i < c.marked ? 'm' : ''}"></i>`).join('')}</div><p class="mk">${esc(c.markedLabel)}</p>
      <div class="o ${on(1)}">${c.out.map((o) => `<div><b class="num">${esc(o.name)} 결장</b><span>${esc(o.why)}</span></div>`).join('')}</div>`,
    mirror: () => `<style>.hd{display:flex;justify-content:space-between;font-weight:700;font-size:42px;margin-bottom:26px}.mr{margin-bottom:44px}.mr p{display:flex;justify-content:space-between;align-items:center;font-weight:700;font-size:44px}.mr .num{font-size:136px;line-height:1}
      .bar{display:flex;gap:8px;height:52px;margin-top:10px}.bar i{display:block}</style><div class="hd"><span style="color:${col(c.side)}">${esc(c.left)}</span><span>${esc(c.right)}</span></div>` +
      c.rows.map((r) => `<div class="mr"><p><b class="num" style="color:${col(c.side)}">${r.a}</b>${esc(r.label)}<b class="num">${r.b}</b></p><div class="bar"><i style="flex:${r.a};background:${col(c.side)}"></i><i style="flex:${r.b};background:#14181b"></i></div></div>`).join('') + foot,
    notes: () => `<style>.n{border-top:6px solid #14181b;padding:28px 0 46px}.n h2{font:400 76px/1.15 Head;letter-spacing:-.02em}.n p{font-size:42px;font-weight:600;color:#4b545a;margin-top:12px}.sc{display:flex;gap:44px;margin-top:16px;font-size:60px;color:${col(c.side)}}</style>` +
      c.items.map((x, i) => `<div class="n ${on(i)}"><h2>${esc(x.h)}</h2><p>${esc(x.p)}</p>${x.scores ? `<div class="sc num">${x.scores.map((s) => `<span>${esc(s)}</span>`).join('')}</div>` : ''}</div>`).join(''),
    timeline: () => { const m = Math.max(...c.bins); return `<style>.t{display:grid;grid-template-columns:repeat(6,1fr);gap:16px;align-items:end;height:600px;border-bottom:6px solid #14181b}.t div{text-align:center}.t b{font-size:72px;line-height:1.1;display:block}.t i{display:block}.x{display:grid;grid-template-columns:repeat(6,1fr);gap:16px;text-align:center;font-size:34px;font-weight:600;margin-top:14px;color:#4b545a}</style>
      <div class="t">${c.bins.map((n, i) => `<div><b class="num" style="color:${i === c.hot ? col(c.side) : '#7d868c'}">${n}</b><i style="height:${n / m * 500}px;background:${i === c.hot ? col(c.side) : '#c3c9cc'}"></i></div>`).join('')}</div><div class="x">${['1-15', '16-30', '31-45', '46-60', '61-75', '76-끝'].map((s) => `<span>${s}</span>`).join('')}</div>`; },
    verdict: () => { const k = col(c.pick), n = [ep.home.short + ' 승', '무승부', ep.away.short + ' 승'], hot = { home: 0, draw: 1, away: 2 }[c.pick], [a, b] = c.score.split('-');
      return `<style>body{background:${k};color:#fff}.top .pg,.src{color:#fff}.v{position:absolute;left:72px;right:72px;top:430px}.s{display:grid;grid-template-columns:200px 1fr 200px;align-items:center}.s .logo{background:#fff;border-radius:50%;color:#14181b}.s .logo img{width:74%;height:74%}.s b{font-size:290px;line-height:1;text-align:center;display:block}
      .pb{margin-top:70px}.pb div{display:grid;grid-template-columns:270px 1fr;align-items:center;margin-bottom:22px;font-weight:700;font-size:44px}.pb i{display:flex;align-items:center;height:84px;background:#ffffff40;font:400 60px/1 Head;padding-left:20px;color:#fff}.pb i.h{background:#fff;color:${k}}.nt{font-size:44px;font-weight:700;margin-top:34px}.cap span{background:#fff;color:#14181b}</style>
      <h1 style="top:230px">${esc(c.title)}</h1><div class="v"><div class="s">${logo(ep.home, 200)}<b class="num">${step ? `${a}:${b}` : "?"}</b>${logo(ep.away, 200)}</div>
      <div class="pb">${c.p.map((p, i) => `<div>${n[i]}<i class="${i === hot ? 'h' : ''}" style="width:${p / Math.max(...c.p) * 100}%">${p}%</i></div>`).join('')}</div><p class="nt ${on(1)}">${esc(c.note)}</p></div>`; },
  };
  const inner = V[c.type](), full = c.type === 'cover' || c.type === 'verdict';
  return `<!doctype html><html lang="ko"><meta charset="utf-8"><style>${css()}</style><body>` + (full ? inner : `<h1>${esc(c.title)}</h1>${c.sub ? `<p class="sub">${esc(c.sub)}</p>` : ''}<div class="main" ${c.sub ? '' : 'style="top:580px"'}>${inner}</div>`) +
    (c.type === 'cover' ? '' : `<div class="top">${c.type === 'verdict' ? '' : logo(ep.home, 56) + logo(ep.away, 56)}<span>${esc(ep.home.short)} 대 ${esc(ep.away.short)}</span><span class="pg">${ci + 1} / ${ep.cards.length}</span></div>`) +
    `<p class="cap"><span>${esc(c.lines[step].cap)}</span></p>${full ? '' : `<p class="src">${esc(c.source || ep.source)}</p>`}</body></html>`;
}
