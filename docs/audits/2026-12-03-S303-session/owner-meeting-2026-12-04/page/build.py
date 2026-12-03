"""Build the interactive decision page for the 04/12/2026 meeting from data.py (writes index.html)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from data import DECISIONS, EXTRA_LINKS, GROUPS, META, PR33, QUICK  # noqa: E402
from links import resolve  # noqa: E402
from runbooks import build as build_runbooks  # noqa: E402

for d in DECISIONS:
    links = []
    for s in d["src"]:
        label, url, st = resolve(s)
        links.append({"l": label, "u": url, "s": st})
    for label, url in EXTRA_LINKS.get(d["id"], []):
        links.append({"l": label, "u": url, "s": "ok"})
    d["links"] = links
quick = []
for q in QUICK:
    srcs = []
    for part in (q[3] if isinstance(q[3], list) else str(q[3]).split(" · ")):
        label, url, st = resolve(part.strip())
        srcs.append({"l": label, "u": url, "s": st})
    quick.append({"id": q[0], "t": q[1], "rec": q[2], "src": srcs})

payload = json.dumps({"meta": META, "groups": GROUPS, "decisions": DECISIONS, "quick": quick, "pr33": PR33, "runbooks": build_runbooks()},
                     ensure_ascii=False).replace("<", "\\u003c")

HTML = r"""<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Họp với Ms.Thư 4/12/2026</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@100..125,400..800&display=swap" rel="stylesheet">
<style>
/* VOICE: a technical decision register for one meeting, precise, easy to scan
   IDEA: a printed decision register: each line has the facts on the left and tick boxes on the right
   PICTURE: the live tally and a progress bar in a sticky top bar
   COLOUR and TYPE: white, black, signal red for the recommendation, green for decided; Archivo
   LAYOUT: sticky bar, group tabs, two-column cards above 960px, summary table at the end */
:root{color-scheme:light dark;--bg:light-dark(#fff,#0e0e0e);--ink:light-dark(#111,#ededed);--mute:light-dark(#5b5b5b,#a3a3a3);--line:light-dark(#e2e2e2,#2c2c2c);--soft:light-dark(#f5f5f3,#171717);--red:#e4002b;--ok:light-dark(#0a7a3a,#4cc27a);--okbg:light-dark(#eaf6ef,#10261a);--defbg:light-dark(#fdecef,#2a1015)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 Archivo,system-ui,sans-serif;overflow-x:clip}
a{color:inherit}
.top{position:sticky;top:0;z-index:10;background:var(--bg);border-bottom:1px solid var(--line)}
.topin{max-width:1180px;margin:0 auto;padding:10px max(4vw,16px);display:flex;flex-wrap:wrap;align-items:center;gap:8px 18px}
.topin b.t{font-weight:800;font-stretch:115%;font-size:17px}
.bar{flex:1 1 160px;height:8px;background:var(--soft);border-radius:99px;overflow:hidden;display:flex}
.bar i{display:block;height:100%}.bar .ok{background:var(--ok)}.bar .df{background:var(--red)}
.cnt{font-size:14px;color:var(--mute);white-space:nowrap}
.tabs{max-width:1180px;margin:0 auto;padding:0 max(4vw,16px) 10px;display:flex;gap:6px;overflow-x:auto}
.tabs a{flex:none;font-size:14px;text-decoration:none;border:1px solid var(--line);border-radius:999px;padding:6px 12px;white-space:nowrap}
.tabs a:hover,.tabs a:focus-visible{border-color:var(--ink);outline:none}
header.hero{border-top:10px solid var(--red)}
.wrap{max-width:1180px;margin:0 auto;padding:0 max(4vw,16px)}
.hero .wrap{padding-top:clamp(22px,4vw,40px);padding-bottom:8px}
h1{font-size:clamp(30px,5vw,48px);line-height:1.05;font-weight:800;font-stretch:118%;margin:0 0 6px;text-wrap:balance}
.when{font-weight:600}
.goal{max-width:75ch;color:var(--mute);margin:8px 0 0}
.cols{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.4fr);gap:28px;margin:22px 0 6px}
.cols h2{font-size:14px;margin:0 0 6px;color:var(--mute)}.cols ol,.cols ul{margin:0;padding-left:20px;font-size:15px}.cols li{margin:4px 0}
section{scroll-margin-top:110px}
h2.gh{font-size:24px;font-weight:800;font-stretch:118%;margin:34px 0 14px;padding-top:12px;border-top:3px solid var(--ink)}
.card{border:1px solid var(--line);border-radius:12px;margin:0 0 16px;overflow:hidden;scroll-margin-top:110px}
.card.done{border-color:var(--ok)}.card.defer{border-color:var(--red)}
.ch{display:flex;gap:12px;align-items:flex-start;padding:14px clamp(14px,2.5vw,22px);background:var(--soft)}
.card.done .ch{background:var(--okbg)}.card.defer .ch{background:var(--defbg)}
.ch .id{flex:none;font-weight:800;font-stretch:115%;font-size:15px;padding-top:2px;min-width:34px}
.ch h3{flex:1;font-size:18px;line-height:1.3;margin:0;font-weight:700}
.pill{flex:none;font-size:12px;font-weight:700;border-radius:99px;padding:3px 9px;border:1px solid var(--line);background:var(--bg);white-space:nowrap}
.pill.ok{border-color:var(--ok);color:var(--ok)}.pill.df{border-color:var(--red);color:var(--red)}
.cb{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:0}
.cb>div{padding:14px clamp(14px,2.5vw,22px)}
.cb>.l{border-right:1px solid var(--line)}
.lab{font-size:12.5px;font-weight:700;margin:12px 0 4px;color:var(--mute);letter-spacing:.01em}
.lab:first-child{margin-top:0}
.cb ul{margin:0;padding-left:18px;font-size:15px}.cb li{margin:3px 0}
.why,.unb{margin:0;font-size:15px}
.adv{margin-top:12px;border-left:4px solid var(--ink);padding:6px 10px;font-size:15px;background:var(--soft)}
.opts{display:grid;gap:8px}
.opt{display:grid;grid-template-columns:24px minmax(0,1fr);gap:10px;align-items:start;border:1px solid var(--line);border-radius:9px;padding:10px 12px;cursor:pointer;min-height:44px;background:var(--bg)}
.opt input{width:18px;height:18px;margin:3px 0 0;accent-color:var(--ink)}
.opt.sel{border-color:var(--ink);box-shadow:inset 3px 0 0 var(--ink)}
.opt strong{font-weight:700;font-size:15px}.opt small{display:block;color:var(--mute);font-size:14px}
.pr{flex:none;font-size:11px;font-weight:700;color:var(--red);border:1.5px solid var(--red);border-radius:4px;padding:1px 6px;margin-left:8px;white-space:nowrap}
.links a,.note a{overflow-wrap:anywhere}
.rbk{border:1px solid var(--line);border-radius:8px;margin:0 0 10px;background:#fff}.rbk>summary{cursor:pointer;padding:12px 16px;font-weight:700;font-size:16px;list-style-position:inside}.rbk>summary small{font-weight:400;color:var(--mute);margin-left:8px;font-size:13.5px}.rbk[open]>summary{border-bottom:1px solid var(--line)}.rbody{padding:4px 18px 14px;font-size:15px;line-height:1.55;overflow-wrap:anywhere}.rbody h3{font-size:18px;margin:18px 0 6px}.rbody h4{font-size:16px;margin:14px 0 4px}.rbody h5,.rbody h6{font-size:15px;margin:12px 0 4px}.rbody pre{background:#f4f4f4;padding:8px 10px;overflow-x:auto;font-size:13px}.rbody code{font-size:.92em;background:#f4f4f4;padding:0 3px;border-radius:3px}
.rec{display:inline-block;margin-left:6px;font-size:11.5px;font-weight:700;color:#fff;background:var(--red);border-radius:4px;padding:1px 6px;vertical-align:1px}
.extra{border:1px dashed var(--line);border-radius:8px;padding:8px 10px;margin-top:8px;font-size:14.5px}
textarea{width:100%;min-height:58px;font:16px/1.4 Archivo,system-ui,sans-serif;color:var(--ink);background:var(--bg);border:1px solid var(--line);border-radius:8px;padding:8px 10px;resize:vertical}
textarea:focus-visible,button:focus-visible,.opt:focus-within,a:focus-visible{outline:2px solid var(--red);outline-offset:2px}
.row{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:10px}
button{font:600 15px Archivo,sans-serif;min-height:44px;padding:0 16px;border-radius:8px;border:1px solid var(--ink);background:var(--bg);color:var(--ink);cursor:pointer}
button.on{background:var(--ok);border-color:var(--ok);color:#fff}
button.def.on{background:var(--red);border-color:var(--red);color:#fff}
.saved{font-size:13px;color:var(--mute)}
.links{margin:0;padding-left:18px;font-size:14px}.links a{overflow-wrap:anywhere}
.tag{font-size:11.5px;color:var(--mute)}
.quick{display:grid;gap:10px}
.qi{display:grid;grid-template-columns:44px minmax(0,1.5fr) minmax(0,1fr) minmax(0,1.2fr);gap:12px;align-items:start;border:1px solid var(--line);border-radius:10px;padding:12px 14px;scroll-margin-top:110px}
.qi.done{border-color:var(--ok);background:var(--okbg)}.qi.defer{border-color:var(--red);background:var(--defbg)}
.qi .id{font-weight:800;font-stretch:115%}
.qi .rc{font-size:14.5px}.qi .rc b{display:block;font-size:12.5px;color:var(--mute)}
.qi .ctl .row{margin-top:0}.qi .ctl button{min-height:40px;padding:0 12px;font-size:14px}
.qi .ctl textarea{min-height:44px;margin-top:6px}
table{border-collapse:collapse;width:100%;font-size:14.5px}
th,td{border-bottom:1px solid var(--line);padding:9px 10px;text-align:left;vertical-align:top}
th{font-size:12.5px;color:var(--mute);font-weight:700}
.st-ok{color:var(--ok);font-weight:700}.st-def{color:var(--red);font-weight:700}
.note{font-size:13px;color:var(--mute)}
.sp{display:inline-block;font-size:12px;font-weight:700;border-radius:99px;padding:2px 9px;white-space:nowrap;border:1px solid var(--line)}
.sp.done{background:var(--ok);border-color:var(--ok);color:#fff}.sp.live{border-color:var(--ok);color:var(--ok)}.sp.shipping{border-color:var(--ink)}.sp.next{color:var(--mute)}
.p33 td:first-child{white-space:nowrap;font-weight:700}
.scroll{overflow-x:auto}
footer{padding:28px 0 60px}
@media(max-width:960px){.cb{grid-template-columns:minmax(0,1fr)}.cb>.l{border-right:0;border-bottom:1px solid var(--line)}.cols{grid-template-columns:minmax(0,1fr)}.qi{grid-template-columns:40px minmax(0,1fr)}.qi .rc,.qi .ctl{grid-column:2}}
@media(max-width:600px){table{font-size:13px}.stack thead{display:none}.stack tr{display:grid;padding-block:10px}.stack td{display:flow-root;border:0;padding:3px 0;padding-inline-start:7.5em;text-align:start}.stack td::before{content:attr(data-l);float:inline-start;width:7em;margin-inline-start:-7.5em;font-weight:700;color:var(--mute);white-space:normal}.stack td:empty{display:none}.topin b.t{font-size:15px}}
@media(prefers-reduced-motion:no-preference){.bar i{transition:width .3s}}
</style>
<script>new MutationObserver(()=>{for(const c of document.querySelectorAll('.stack td:not([data-l])')){let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;c.dataset.l=c.closest('table').rows[0].cells[i]?.textContent||''}}).observe(document,{childList:true,subtree:true})</script>
</head><body>
<div class="top"><div class="topin"><b class="t" id="tt"></b><div class="bar" aria-hidden="true"><i class="ok" id="bOk"></i><i class="df" id="bDf"></i></div><span class="cnt" id="cnt" aria-live="polite"></span></div><nav class="tabs" id="nav"></nav></div>
<header class="hero"><div class="wrap">
<h1 id="ttl"></h1><div class="when" id="when"></div><p class="goal" id="goal"></p>
<div class="cols"><div><h2>Chương trình</h2><ol id="agenda"></ol></div><div><h2>Tình trạng trước họp</h2><ul id="before"></ul></div></div>
<p class="note" id="store">Lựa chọn được lưu tự động.</p>
</div></header>
<main class="wrap" id="main"></main>
<footer class="wrap note">Nguồn: link GitHub trỏ tới nhánh mặc định của từng repo; nhãn "lên master cuối phiên" là file nằm trong PR tổng kết S303.</footer>
<script>
{
const D=__DATA__;
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const state={};let db=null;const LS='aa-meet-0412-v2';
const ids=[...D.decisions.map(d=>d.id),...D.quick.map(q=>q.id)];
try{Object.assign(state,JSON.parse(localStorage.getItem(LS)||'{}'))}catch(e){}
const $=id=>document.getElementById(id);
$('ttl').textContent=D.meta.title;$('tt').textContent=D.meta.title;$('when').textContent=D.meta.when;$('goal').textContent=D.meta.goal;
$('agenda').innerHTML=D.meta.agenda.map(a=>`<li>${esc(a)}</li>`).join('');
$('before').innerHTML=D.meta.before.map(a=>`<li>${esc(a)}</li>`).join('');
$('nav').innerHTML='<a href="#pr33">PR-33: đã làm / tiếp theo</a>'+D.groups.map(g=>`<a href="#g-${g[0]}">${esc(g[1])}</a>`).join('')+'<a href="#runbooks">Runbook các app</a><a href="#summary">Tóm tắt</a>';
const link=x=>x.u&&x.u.startsWith('https://')?`<a href="${esc(x.u)}" target="_blank" rel="noopener">${esc(x.l)}</a>${x.s==='session'?' <span class="tag">(lên master cuối phiên)</span>':''}`:esc(x.l);
const card=d=>`<article class="card" id="c-${d.id}">
<div class="ch"><span class="id">${esc(d.id.toUpperCase())}</span><h3>${esc(d.q)}</h3>${d.prio?'<span class="pr">Chốt hôm nay</span>':''}<span class="pill" data-pill="${d.id}">Chưa xử lý</span></div>
<div class="cb"><div class="l">
<div class="lab">HỆ THỐNG HIỆN CÓ</div><ul>${d.now.map(x=>`<li>${esc(x)}</li>`).join('')}</ul>
<div class="lab">LÝ DO CẦN CHỐT</div><p class="why">${esc(d.why)}</p>
<div class="lab">MỞ KHOÁ</div><p class="unb">${esc(d.unblocks)}</p>
${d.advice?`<div class="adv"><b>Tư vấn:</b> ${esc(d.advice)}</div>`:''}
<div class="lab">NGUỒN</div><ul class="links">${d.links.map(x=>`<li>${link(x)}</li>`).join('')}</ul>
</div><div class="r">
<div class="lab">LỰA CHỌN</div><div class="opts" role="radiogroup" aria-label="${esc(d.q)}">
${d.options.map(o=>`<label class="opt"><input type="radio" name="o-${d.id}" value="${esc(o[0])}"><span><strong>${esc(o[0])}. ${esc(o[1])}</strong>${String(d.rec).split(' + ').includes(o[0])?'<span class="rec">Đề xuất</span>':''}${o[2]?`<small>${esc(o[2])}</small>`:''}</span></label>`).join('')}
<label class="opt"><input type="radio" name="o-${d.id}" value="X"><span><strong>Khác</strong><small>Ghi rõ trong ô ghi chú.</small></span></label></div>
${d.extra?`<div class="extra">${esc(d.extra)}</div>`:''}
<div class="lab">GHI CHÚ</div><textarea data-note="${d.id}" placeholder="Ý kiến, con số, người phụ trách, ngày…"></textarea>
<div class="row"><button class="ok" data-st="${d.id}" data-v="ok">Chốt</button><button class="def" data-st="${d.id}" data-v="def">Hoãn</button><span class="saved" data-saved="${d.id}"></span></div>
</div></div></article>`;
const quickHtml=()=>`<div class="quick">${D.quick.map(q=>`<div class="qi" id="c-${q.id}"><span class="id">${esc(q.id)}</span><div>${esc(q.t)}<div class="note" style="margin-top:4px">${q.src.map(link).join(' · ')}</div></div><div class="rc"><b>Đề xuất</b>${esc(q.rec)}</div>
<div class="ctl"><div class="row">${[['ok','Đồng ý'],['X','Sửa'],['def','Hoãn']].map(b=>`<button class="${b[0]==='def'?'def':''}" data-q="${q.id}" data-v="${b[0]}">${b[1]}</button>`).join('')}</div><textarea data-note="${q.id}" placeholder="Ghi chú"></textarea></div></div>`).join('')}</div>`;
const SPL={done:'Done',live:'Live, còn việc nhỏ',shipping:'Đang ship',next:'Kế hoạch'};
const pr33Html=`<section id="pr33"><h2 class="gh">PR-33: đã làm và việc tiếp theo</h2><p class="goal" style="margin:0 0 12px">${esc(D.pr33.intro)}</p><div class="scroll"><table class="stack p33"><thead><tr><th>Issue</th><th>Phần việc</th><th>Trạng thái</th><th>Kết quả / còn lại</th></tr></thead><tbody>${D.pr33.rows.map(r=>`<tr><td><a href="https://linear.app/aa-ecosys/issue/${esc(r[0])}" target="_blank" rel="noopener">${esc(r[0])}</a></td><td>${esc(r[1])}</td><td><span class="sp ${esc(r[2])}">${SPL[r[2]]||esc(r[2])}</span></td><td>${esc(r[3])}</td></tr>`).join('')}</tbody></table></div><p class="note">Jira: <a href="https://adventure-asia.atlassian.net/browse/PR-33" target="_blank" rel="noopener">PR-33</a> · Epic: <a href="https://linear.app/aa-ecosys/issue/AA-1355" target="_blank" rel="noopener">AA-1355</a></p></section>`;
$('main').innerHTML=pr33Html+D.groups.map(g=>`<section id="g-${g[0]}"><h2 class="gh">${esc(g[1])}</h2>${g[0]==='quick'?quickHtml():D.decisions.filter(d=>d.group===g[0]).map(card).join('')}</section>`).join('')+
`<section id="runbooks"><h2 class="gh">Runbook các app (bản tiếng Việt, cập nhật 03/12)</h2><p class="goal" style="margin:0 0 12px">Cách vận hành hằng ngày từng app: màn hình nào, làm việc gì, kiểm gì, gặp lỗi thì làm gì. Mở từng app để đọc; bản gốc tiếng Anh và bản tiếng Việt nằm trong repo (link dưới mỗi mục).</p>${D.runbooks.map(r=>`<details class="rbk"><summary>${esc(r.label)} <small>${esc(r.title)}</small></summary><div class="rbody">${r.html}<p class="note">Nguồn: <a href="${esc(r.url)}" target="_blank" rel="noopener">bản tiếng Việt</a> · <a href="${esc(r.en)}" target="_blank" rel="noopener">bản tiếng Anh</a></p></div></details>`).join('')}</section>`+
`<section id="summary"><h2 class="gh">Tóm tắt quyết định</h2><div class="scroll"><table class="stack" id="sum"><thead><tr><th>#</th><th>Nội dung</th><th>Chọn</th><th>Trạng thái</th><th>Ghi chú</th></tr></thead><tbody></tbody></table></div>
<div class="row"><button id="copy">Copy tóm tắt</button><span class="saved" id="copied"></span></div></section>`;
const optLabel=(id,v)=>{if(!v)return '';const d=D.decisions.find(x=>x.id===id);if(d){if(v==='X')return 'Khác';const o=d.options.find(o=>o[0]===v);return o?`${v}. ${o[1]}`:v}return {ok:'Đồng ý',X:'Sửa',def:'Hoãn'}[v]||v};
const stLabel=s=>s==='ok'?'Đã chốt':s==='def'?'Hoãn':'Chưa xử lý';
function paint(){let ok=0,df=0;
for(const id of ids){const s=state[id]||{};const el=$('c-'+id);if(!el)continue;
el.classList.toggle('done',s.st==='ok');el.classList.toggle('defer',s.st==='def');
for(const r of el.querySelectorAll('input[type=radio]')){r.checked=r.value===s.choice;r.closest('.opt').classList.toggle('sel',r.checked)}
for(const b of el.querySelectorAll('button[data-st]'))b.classList.toggle('on',b.dataset.v===s.st);
for(const b of el.querySelectorAll('button[data-q]'))b.classList.toggle('on',b.dataset.v===s.choice&&!!s.st);
const t=el.querySelector('textarea');if(t&&document.activeElement!==t)t.value=s.note||'';
const pl=el.querySelector('[data-pill]');if(pl){pl.textContent=s.st?`${stLabel(s.st)}${s.choice?' · '+(s.choice==='X'?'Khác':s.choice):''}`:(s.choice?'Đang chọn '+(s.choice==='X'?'Khác':s.choice):'Chưa xử lý');pl.className='pill'+(s.st==='ok'?' ok':s.st==='def'?' df':'')}
const sv=el.querySelector('[data-saved]');if(sv)sv.textContent=s.at?('Lưu '+new Date(s.at).toLocaleTimeString('vi-VN',{hour:'2-digit',minute:'2-digit'})):'';
if(s.st==='ok')ok++;else if(s.st==='def')df++}
const n=ids.length;$('bOk').style.width=(ok/n*100)+'%';$('bDf').style.width=(df/n*100)+'%';
$('cnt').textContent=`${ok} chốt · ${df} hoãn · ${n-ok-df} còn lại / ${n}`;
const rows=[...D.decisions.map(d=>[d.id.toUpperCase(),d.q,d.id]),...D.quick.map(q=>[q.id,q.t,q.id])];
document.querySelector('#sum tbody').innerHTML=rows.map(r=>{const s=state[r[2]]||{};const cls=s.st==='ok'?'st-ok':s.st==='def'?'st-def':'';
return `<tr><td><a href="#c-${esc(r[2])}">${esc(r[0])}</a></td><td>${esc(r[1])}</td><td>${esc(optLabel(r[2],s.choice))}</td><td class="${cls}">${stLabel(s.st)}</td><td>${esc(s.note||'')}</td></tr>`}).join('')}
const timers={};
function save(id){state[id].at=Date.now();try{localStorage.setItem(LS,JSON.stringify(state))}catch(e){}
paint();if(!db)return;clearTimeout(timers[id]);timers[id]=setTimeout(()=>{db.doc('meeting0412/'+id).set(state[id]).catch(()=>{$('store').textContent='Không lưu được lên máy chủ; lựa chọn vẫn giữ trên trình duyệt này.'})},600)}
const S=id=>(state[id]=state[id]||{});
document.addEventListener('change',e=>{const r=e.target;if(r.type==='radio'){const id=r.name.slice(2);S(id).choice=r.value;save(id)}});
document.addEventListener('input',e=>{const t=e.target;if(t.dataset&&t.dataset.note){S(t.dataset.note).note=t.value;save(t.dataset.note)}});
document.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;
if(b.dataset.st){const s=S(b.dataset.st);s.st=s.st===b.dataset.v?'':b.dataset.v;save(b.dataset.st)}
if(b.dataset.q){const s=S(b.dataset.q);const v=b.dataset.v;if(s.choice===v&&s.st){s.choice='';s.st=''}else{s.choice=v;s.st=v==='def'?'def':'ok'}save(b.dataset.q)}
if(b.id==='copy'){const L=[D.meta.title+' — kết quả'];
for(const d of D.decisions){const s=state[d.id]||{};L.push(`${d.id.toUpperCase()} ${d.q}: ${optLabel(d.id,s.choice)||'—'} (${stLabel(s.st)})${s.note?' — '+s.note:''}`)}
for(const q of D.quick){const s=state[q.id]||{};L.push(`${q.id}: ${optLabel(q.id,s.choice)||'—'} (${stLabel(s.st)})${s.note?' — '+s.note:''}`)}
navigator.clipboard.writeText(L.join('\n')).then(()=>{$('copied').textContent='Đã copy.'},()=>{$('copied').textContent='Trình duyệt chặn copy.'})}});
paint();
if(window.claude&&claude.use){claude.use('db').then(async x=>{db=x;if(!db){$('store').textContent='Lựa chọn lưu trên trình duyệt này.';return}
try{const snap=await db.collection('meeting0412').get();
for(const d of snap.docs){const v=d.data();if(v&&(!state[d.id]||(v.at||0)>(state[d.id].at||0)))state[d.id]=Object.assign({},v)}paint();
$('store').textContent='Lựa chọn được lưu tự động lên máy chủ, mở lại trên máy khác vẫn còn.'}catch(e){$('store').textContent='Lựa chọn lưu trên trình duyệt này.'}})}
}
</script></body></html>"""

out = Path(__file__).parent / "index.html"
out.write_text(HTML.replace("__DATA__", payload), encoding="utf-8")
print(out, out.stat().st_size)
