PAGE = """<!doctype html>
<html lang="en" dir="ltr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%230f766e'/%3E%3Ctext x='16' y='22' font-size='17' font-family='Arial' font-weight='700' text-anchor='middle' fill='white'%3EM%3C/text%3E%3C/svg%3E">
<title>Invoice ageing and collection priorities</title>
<style>
  :root { --ink:#1a1320; --muted:#6b6072; --line:#e6e0ea; --bg:#f7f5f9; --card:#fff; --brand:#6b2d8f; --brand2:#8b46b5; --warn:#b23a2a; --good:#1a7f4b; --amber:#a9761a; }
  * { box-sizing:border-box; }
  body { margin:0; font-family:"Segoe UI",Tahoma,"Noto Naskh Arabic",system-ui,sans-serif; background:var(--bg); color:var(--ink); }
  header { background:linear-gradient(135deg,var(--brand),var(--brand2)); color:#fff; padding:18px 16px 14px; }
  header h1 { margin:0; font-size:20px; }
  header p { margin:6px 0 0; font-size:12.5px; opacity:.92; line-height:1.6; }
  main { padding:14px; max-width:1100px; margin:0 auto; }
  .bar { display:flex; gap:8px; align-items:center; flex-wrap:wrap; margin-bottom:12px; }
  select, input, button { font-family:inherit; font-size:14px; }
  select, input[type=date], input[type=search] { padding:9px 10px; border:1px solid var(--line); border-radius:10px; background:#fff; color:var(--ink); }
  button { padding:9px 14px; border-radius:10px; border:1px solid var(--brand); background:var(--brand); color:#fff; cursor:pointer; }
  button.ghost { background:#fff; color:var(--brand); }
  .grid { display:grid; grid-template-columns:repeat(2,1fr); gap:10px; margin-bottom:12px; }
  @media (min-width:760px) { .grid { grid-template-columns:repeat(4,1fr); } }
  .card { background:var(--card); border:1px solid var(--line); border-radius:14px; padding:12px; }
  .card .k { font-size:11.5px; color:var(--muted); }
  .card .v { font-size:19px; font-weight:700; margin-top:6px; }
  .card .s { font-size:11.5px; color:var(--muted); margin-top:4px; }
  h2 { font-size:15px; margin:14px 0 8px; }
  table { width:100%; border-collapse:collapse; background:#fff; border:1px solid var(--line); border-radius:12px; overflow:hidden; font-size:13px; }
  th, td { padding:9px 10px; text-align:right; border-bottom:1px solid var(--line); white-space:nowrap; }
  th { background:#f1ecf6; font-size:12px; color:var(--muted); font-weight:600; }
  tbody tr { cursor:pointer; }
  tbody tr:hover { background:#faf7fd; }
  .scroll { overflow-x:auto; }
  .tag { display:inline-block; padding:2px 8px; border-radius:999px; font-size:11px; }
  .t-over { background:#fdeceb; color:var(--warn); }
  .t-mid { background:#fbf3e2; color:var(--amber); }
  .t-ok { background:#e9f7ef; color:var(--good); }
  .muted { color:var(--muted); font-size:12.5px; line-height:1.7; }
  .buckets { display:grid; grid-template-columns:repeat(2,1fr); gap:8px; }
  @media (min-width:760px) { .buckets { grid-template-columns:repeat(5,1fr); } }
  .bucket { background:#fff; border:1px solid var(--line); border-radius:12px; padding:10px; }
  .bucket .l { font-size:11.5px; color:var(--muted); }
  .bucket .a { font-size:16px; font-weight:700; margin-top:4px; }
  .bucket .c { font-size:11px; color:var(--muted); margin-top:2px; }
  .panel { background:#fff; border:1px solid var(--line); border-radius:14px; padding:12px; margin-bottom:12px; }
  .panel h3 { margin:0 0 8px; font-size:15px; }
  .acts { display:flex; gap:6px; flex-wrap:wrap; margin:8px 0; }
  .acts button { background:#fff; color:var(--brand); border:1px solid var(--line); font-size:13px; padding:7px 10px; }
  textarea { width:100%; min-height:60px; padding:9px; border:1px solid var(--line); border-radius:10px; font-family:inherit; font-size:14px; }
  .tabs { display:flex; gap:6px; margin-bottom:12px; overflow-x:auto; }
  .tabs button { background:#fff; color:var(--muted); border:1px solid var(--line); white-space:nowrap; }
  .tabs button.on { background:var(--brand); color:#fff; border-color:var(--brand); }
  .hide { display:none; }
  .note { border-bottom:1px dashed var(--line); padding:7px 0; font-size:13px; }
  footer { padding:18px 14px 28px; text-align:center; color:var(--muted); font-size:11.5px; line-height:1.8; }
  #toast { position:fixed; inset-inline:0; bottom:16px; display:flex; justify-content:center; pointer-events:none; z-index:9; }
  #toast div { background:#1a1320; color:#fff; padding:10px 16px; border-radius:10px; font-size:13px; opacity:0; transition:opacity .2s; }
  #toast div.on { opacity:.95; }
  html[dir="ltr"] th, html[dir="ltr"] td { text-align:left; }
  .langswitch { background:rgba(255,255,255,.2); color:#fff; border:1px solid rgba(255,255,255,.45); border-radius:999px; padding:6px 12px; font-size:12.5px; cursor:pointer; }
  .langswitch:hover { background:rgba(255,255,255,.32); }
  @media (max-width:640px) {
    #tbl thead { display:none; }
    #tbl, #tbl tbody, #tbl tr, #tbl td { display:block; width:100%; }
    #tbl tr { border:1px solid var(--line); border-radius:12px; margin-bottom:8px; background:#fff; padding:8px 10px; }
    #tbl td { border:none; padding:4px 0; white-space:normal; display:flex; justify-content:space-between; gap:10px; align-items:center; }
    #tbl td::before { content:attr(data-label); color:var(--muted); font-size:11.5px; }
    #tbl td:first-child { font-weight:700; font-size:14px; border-bottom:1px solid var(--line); padding-bottom:6px; margin-bottom:4px; }
    #tbl td:first-child::before { content:""; }
  }
</style>
</head>
<body>
<header>
  <button class="langswitch" id="btn-lang" type="button" aria-label="Switch the interface language">العربية</button>
  <h1>أعمار الفواتير وأولويات التحصيل</h1>
  <p>سجل فواتير حقيقي: كل فاتورة بتاريخها ومبلغها وحالتها، مقسّمة إلى شرائح أعمار، ومرتّبة بأولوية التحصيل = المبلغ × أيام التأخر.</p>
</header>
<main>
  <div class="bar">
    <label class="muted">حتى تاريخ</label><input type="date" id="asof">
    <label class="muted">مهلة السداد</label>
    <select id="terms"><option value="15">15 يوم</option><option value="30" selected>30 يوم</option><option value="45">45 يوم</option><option value="60">60 يوم</option></select>
    <select id="state"><option value="">كل الولايات</option></select>
    <select id="status">
      <option value="">كل الحالات</option>
      <option value="shipped">تم الشحن</option>
      <option value="processing">قيد التجهيز</option>
      <option value="invoiced">مفوترة</option>
      <option value="canceled">ملغاة</option>
      <option value="unavailable">غير متاحة</option>
    </select>
    <button class="ghost" type="button" id="dl">تنزيل التقرير (CSV)</button>
  </div>

  <div class="tabs">
    <button data-tab="aging" class="on">أعمار الفواتير</button>
    <button data-tab="actions">متابعات مسجّلة</button>
  </div>

  <div id="tab-aging">
    <section class="grid" id="kpis"></section>
    <h2>شرائح الأعمار</h2>
    <div class="buckets" id="buckets"><div class="bucket"><div class="l">جارٍ تحميل الشرائح…</div><div class="a">—</div></div></div>
    <h2>أولويات التحصيل</h2>
    <div id="detail" class="panel hide"></div>
    <div class="scroll"><table id="tbl"><tbody><tr><td colspan="7" class="muted">جارٍ تحميل الفواتير…</td></tr></tbody></table></div>
    <p class="muted" id="hint"></p>
  </div>

  <div id="tab-actions" class="hide">
    <div id="actions"></div>
  </div>
</main>
<footer>
  البيانات: <span id="src">…</span><br>
  تاريخ الفاتورة = تاريخ الشراء في البيانات، وتاريخ الاستحقاق = تاريخ الفاتورة + مهلة السداد، والتسوية = تاريخ التسليم. الأولوية = المبلغ × أيام التأخر.
</footer>
<script src='/static/i18n.js'></script>
<script type='module' src='/static/app.js'></script>
</body>
</html>
"""


# In-app changelog badge shown in the running product.
UPGRADE_BADGE = r'''<style id="upgrade-badge-pad">body{padding-bottom:56px}</style><script id="upgrade-badge">(function(){
if (window.__upgradeBadgeLoaded) return; window.__upgradeBadgeLoaded = true;
var CFG = {"title": "What changed in this app", "sub": "Upgraded on four axes. Everything below is running in the app you are looking at.", "axes": [{"title": "Error handling", "points": ["An empty orders table used to break the whole report with a 500; the default report date now falls back to today and the page loads.", "Every response carries X-Request-ID, and a request that brings its own id gets it back.", "An unknown ?section= is a 400 that lists the sections that exist."]}, {"title": "Permissions and security", "points": ["Security headers on every response: nosniff, frame-deny, referrer-policy, permissions-policy, HSTS.", "Writing a follow-up is limited to 20 an hour per client; the next one answers 429 with Retry-After."]}, {"title": "Performance with larger data", "points": ["?section= returns one part of the response instead of building all of it.", "Responses over 600 bytes are gzipped.", "The open-item list stays capped and reports the true total."]}, {"title": "Reliable tests", "points": ["The health contract, the headers, the request id echo, the validation cases and the rate limit are covered by tests that run on every push; the count on the badge is read from the status endpoint, never typed."]}], "meta": "Checked on the live URL after the deploy."};
var host = document.createElement('div');
host.setAttribute('data-upgrade-badge','1');
host.style.cssText = 'position:fixed;z-index:2147483000;inset-inline-start:12px;bottom:12px;';
var root = host.attachShadow({mode:'open'});
var css = ''
+'*{box-sizing:border-box;font-family:inherit}'
+'.pill{display:inline-flex;align-items:center;gap:6px;background:#0f766e;color:#fff;border:0;border-radius:999px;padding:7px 12px;font:600 12px/1 "Segoe UI",Tahoma,Arial,sans-serif;cursor:pointer;box-shadow:0 2px 10px rgba(0,0,0,.18);opacity:.92}'
+'.pill:hover,.pill:focus-visible{opacity:1;outline:2px solid #fff;outline-offset:2px}'
+'.pill .dot{width:6px;height:6px;border-radius:50%;background:#5eead4}'
+'.wrap{position:fixed;inset:0;background:rgba(10,20,25,.45);display:none}'
+'.wrap[data-open="1"]{display:block}'
+'.panel{position:fixed;inset-inline:0;bottom:0;max-height:78vh;overflow:auto;background:#fff;color:#14232b;border-radius:14px 14px 0 0;padding:16px 16px calc(16px + env(safe-area-inset-bottom));box-shadow:0 -6px 30px rgba(0,0,0,.25);font:14px/1.6 "Segoe UI",Tahoma,Arial,sans-serif;direction:ltr;text-align:left}'
+'.panel h4{margin:0 0 2px;font-size:15px}'
+'.panel .sub{color:#52636d;font-size:12px;margin:0 0 10px}'
+'.panel .axis{border-top:1px solid #e6edf1;padding:9px 0 4px}'
+'.panel .axis b{display:block;font-size:13px;color:#0f766e;margin-bottom:2px}'
+'.panel ul{margin:2px 0 0;padding-inline-start:18px;font-size:12.5px;color:#243642}'
+'.panel li{margin:2px 0}'
+'.panel .close{position:absolute;inset-inline-end:12px;top:12px;background:#eef3f6;border:0;border-radius:8px;width:30px;height:30px;font-size:16px;line-height:1;cursor:pointer;color:#14232b}'
+'.panel .meta{margin-top:10px;font-size:11.5px;color:#52636d}'
+'@media(min-width:640px){.panel{inset-inline:auto;inset-inline-start:50%;transform:translateX(-50%);width:min(560px,92vw);border-radius:14px;bottom:16px}}';
var style = document.createElement('style'); style.textContent = css;
var btn = document.createElement('button');
btn.className='pill'; btn.type='button';
btn.setAttribute('aria-haspopup','dialog');
btn.innerHTML = '<span class="dot"></span>v3 &middot; <span id="testcount">tests</span> &middot; what changed';
// the count comes from the status endpoint, which CI writes from the real run: a typed number is how
// a badge ends up disagreeing with the app, the repo and a CV
fetch('/api/status', {cache:'no-store'}).then(function(r){ return r.json(); }).then(function(d){
  var t = (d && d.tests && d.tests.total) || (d && d.ci && d.ci.tests && d.ci.tests.total);
  // the badge lives in this component's shadow root, so document.getElementById cannot see it
  var el = btn.querySelector('#testcount');
  if (el && typeof t === 'number') el.textContent = t + ' tests';
}).catch(function(){});
var wrap = document.createElement('div'); wrap.className='wrap';
var panel = document.createElement('div'); panel.className='panel'; panel.setAttribute('role','dialog'); panel.setAttribute('aria-modal','true');
var axes = CFG.axes.map(function(a){ return '<div class="axis"><b>'+a.title+'</b><ul>'+a.points.map(function(p){return '<li>'+p+'</li>';}).join('')+'</ul></div>'; }).join('');
panel.innerHTML = '<button class="close" aria-label="Close">&times;</button><h4>'+CFG.title+'</h4><p class="sub">'+CFG.sub+'</p>'+axes+'<p class="meta">'+CFG.meta+'</p>';
wrap.appendChild(panel); root.appendChild(style); root.appendChild(btn); root.appendChild(wrap);
function open(){ wrap.setAttribute('data-open','1'); panel.querySelector('.close').focus(); }
function close(){ wrap.removeAttribute('data-open'); btn.focus(); }
btn.addEventListener('click', open);
panel.querySelector('.close').addEventListener('click', close);
wrap.addEventListener('click', function(e){ if (e.target === wrap) close(); });
document.addEventListener('keydown', function(e){ if (e.key === 'Escape' && wrap.getAttribute('data-open') === '1') close(); });
(document.body || document.documentElement).appendChild(host);
})();</script>'''
FOOTER_BADGE = r"""<div id="footer-badge" hidden style="text-align:center;font-size:12px;line-height:1.5;color:#52636d;padding:16px 12px 20px;font-family:'Segoe UI',Tahoma,Arial,sans-serif"></div>
<script id="footer-badge-script">(function(){var e=document.getElementById('footer-badge');if(!e)return;
function put(s){if(!s)return false;var t=s.tests&&typeof s.tests.total==='number'?s.tests.total:null;var c=s.coverage?(s.coverage.lines!=null?s.coverage.lines:s.coverage.statements):null;if(t==null&&c==null)return false;var p=[];if(t!=null)p.push(t+' tests');if(c!=null)p.push(c+'% coverage');e.textContent=p.join(' \u00b7 ');e.hidden=false;return true;}
fetch('/status.json',{cache:'no-store'}).then(function(r){if(!r.ok)throw 0;return r.json();}).then(function(s){if(put(s))return;throw 0;}).catch(function(){fetch('/api/status',{cache:'no-store'}).then(function(r){return r.ok?r.json():null;}).then(function(s){put(s);}).catch(function(){});});})();</script>"""
PAGE = PAGE.replace('</body>', UPGRADE_BADGE + '</body>')
PAGE = PAGE.replace('</body>', FOOTER_BADGE + '</body>')
