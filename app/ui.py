PAGE = """<!doctype html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>أعمار الفواتير وأولويات التحصيل</title>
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
<script>document.getElementById("dl").onclick=function(){var p=new URLSearchParams({as_of:document.getElementById("asof").value,terms:document.getElementById("terms").value,state:document.getElementById("state").value,status:document.getElementById("status").value});location.href="/api/aging.csv?"+p.toString();};</script>
<div id="toast"><div></div></div>
<script>
var state = { asof: "", terms: 30, state: "", status: "", tab: "aging" };
function fmt(n) { return (n || 0).toLocaleString("en-US", { maximumFractionDigits: 0 }); }
function money(n) { return '<span dir="ltr">R$ ' + fmt(n) + "</span>"; }
function esc(s) { return String(s == null ? "" : s).replace(/[&<>"]/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]; }); }
function toast(m) { var t = document.querySelector("#toast div"); t.textContent = m; t.classList.add("on"); setTimeout(function () { t.classList.remove("on"); }, 2600); }
function qs() {
  var p = new URLSearchParams();
  if (state.asof) p.set("as_of", state.asof);
  p.set("terms", state.terms);
  if (state.state) p.set("state", state.state);
  if (state.status) p.set("status", state.status);
  return p.toString();
}
function bucketTag(r) {
  if (r.settled) return '<span class="tag t-ok">مسددة</span>';
  if (r.days_overdue <= 0) return '<span class="tag t-ok">غير مستحقة</span>';
  if (r.days_overdue > 60) return '<span class="tag t-over">' + r.days_overdue + " يوم</span>";
  return '<span class="tag t-mid">' + r.days_overdue + " يوم</span>";
}

async function load() {
  // a cold start is slow and an empty box looks like "no invoices": say what is happening first
  document.querySelector("#buckets").innerHTML = '<div class="bucket"><div class="l">جارٍ تحميل الشرائح…</div><div class="a">—</div></div>';
  document.querySelector("#tbl").innerHTML = '<tbody><tr><td colspan="7" class="muted">جارٍ تحميل الفواتير…</td></tr></tbody>';
  var d;
  try {
    d = await (await fetch("/api/aging?" + qs())).json();
  } catch (e) {
    document.querySelector("#buckets").innerHTML = '<div class="bucket"><div class="l">تعذّر تحميل الشرائح</div><div class="a">—</div></div>';
    document.querySelector("#tbl").innerHTML = '<tbody><tr><td colspan="7" class="muted">تعذّر تحميل الفواتير، أعد المحاولة.</td></tr></tbody>';
    document.querySelector("#hint").textContent = "لم يصل رد من الخادم.";
    return;
  }
  var s = d.summary;
  document.querySelector("#kpis").innerHTML = [
    ["فواتير مفتوحة", fmt(s.open), "من " + fmt(s.orders) + " فاتورة"],
    ["المبلغ المفتوح", money(s.open_amount), "متأخر: " + money(s.overdue_amount)],
    ["فواتير متأخرة", fmt(s.overdue_count), "أقدم تأخر " + s.worst_days + " يوم"],
    ["نسبة التسوية", '<span dir="ltr">' + s.collection_rate + "%</span>", "حتى " + d.as_of]
  ].map(function (r) { return '<div class="card"><div class="k">' + r[0] + '</div><div class="v">' + r[1] + '</div><div class="s">' + r[2] + "</div></div>"; }).join("");
  document.querySelector("#buckets").innerHTML = d.buckets.map(function (b) {
    return '<div class="bucket"><div class="l">' + esc(b.label) + '</div><div class="a">' + money(b.amount) + '</div><div class="c">' + fmt(b.count) + " فاتورة</div></div>";
  }).join("");
  document.querySelector("#tbl").innerHTML =
    "<thead><tr><th>الفاتورة</th><th>الولاية</th><th>تاريخ الفاتورة</th><th>الاستحقاق</th><th>المبلغ</th><th>الحالة</th><th>الأولوية</th></tr></thead><tbody>" +
    d.rows.map(function (r) {
      return '<tr data-id="' + esc(r.order_id) + '">' +
        '<td data-label="الفاتورة">' + esc(r.order_id.slice(0, 12)) + '</td>' +
        '<td data-label="الولاية">' + esc(r.customer_state) + '</td>' +
        '<td data-label="تاريخ الفاتورة">' + esc(r.purchase_date) + '</td>' +
        '<td data-label="الاستحقاق">' + esc(r.due_date) + '</td>' +
        '<td data-label="المبلغ">' + money(r.amount) + '</td>' +
        '<td data-label="الحالة">' + bucketTag(r) + '</td>' +
        '<td data-label="الأولوية">' + '<span dir="ltr">' + fmt(r.priority) + '</span></td></tr>';
    }).join("") + "</tbody>";
  document.querySelector("#hint").textContent = "أعلى " + d.rows.length + " فاتورة من " + d.open_total + " فاتورة مفتوحة، مرتّبة بالأولوية. اضغط أي فاتورة لتسجيل متابعة.";
  Array.prototype.forEach.call(document.querySelectorAll("#tbl tbody tr"), function (tr) {
    tr.onclick = function () { openOrder(tr.dataset.id); };
  });
  var sel = document.querySelector("#state");
  if (sel.options.length <= 1) {
    d.states.forEach(function (s2) { var o = document.createElement("option"); o.value = s2.state; o.textContent = s2.state; sel.appendChild(o); });
  }
  if (!state.asof) { document.querySelector("#asof").value = d.as_of; state.asof = d.as_of; }
}

async function openOrder(id) {
  var d = await (await fetch("/api/order/" + encodeURIComponent(id) + "?" + qs())).json();
  var o = d.order;
  var el = document.querySelector("#detail");
  el.classList.remove("hide");
  el.innerHTML = "<h3>فاتورة " + esc(o.order_id) + "</h3>" +
    '<div class="muted">الولاية: ' + esc(o.customer_state) + " · المدينة: " + esc(o.customer_city) +
    " · الحالة: " + esc(o.status) + " · الدفع: " + esc(o.payment_type) + "</div>" +
    '<div class="muted">تاريخ الفاتورة ' + esc(o.purchase_date) + " · الاستحقاق " + esc(o.due_date) +
    " · التسليم " + (esc(o.delivered_date) || "لم يسلّم بعد") + " · المبلغ " + money(o.amount) +
    " · أيام التأخر " + o.days_overdue + "</div>" +
    '<div class="acts">' +
    '<button data-act="call">اتصال بالعميل</button>' +
    '<button data-act="email">إرسال تذكير</button>' +
    '<button data-act="hold">إيقاف التنفيذ</button>' +
    '<button data-act="paid">تم التحصيل</button>' +
    '<button data-act="writeoff">شطب</button></div>' +
    '<textarea id="fnote" placeholder="ملاحظة على المتابعة (اختياري)"></textarea>' +
    '<div id="fhist" style="margin-top:10px">' + (d.followups.length ? d.followups.map(function (n) {
      return '<div class="note"><b>' + esc(n.action_label) + "</b> — " + esc(n.note || "") + " <span class='muted' dir='ltr'>" + esc(n.created_at.slice(0, 16).replace("T", " ")) + "</span></div>";
    }).join("") : '<p class="muted">لا متابعات مسجّلة على هذه الفاتورة.</p>') + "</div>";
  Array.prototype.forEach.call(el.querySelectorAll(".acts button"), function (b) {
    b.onclick = async function () {
      var r = await fetch("/api/followups", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ order_id: o.order_id, action: b.dataset.act, note: document.querySelector("#fnote").value })
      });
      var res = await r.json();
      if (!r.ok) { toast((res.detail || ["تعذر الحفظ"]).join(" · ")); return; }
      toast("تم تسجيل المتابعة"); openOrder(o.order_id);
    };
  });
  el.scrollIntoView({ behavior: "smooth", block: "start" });
}

async function loadActions() {
  var d = await (await fetch("/api/followups")).json();
  document.querySelector("#actions").innerHTML = d.rows.length
    ? d.rows.map(function (r) {
        return '<div class="panel"><b>' + esc(r.action_label) + "</b> · " + esc(r.order_id) +
          ' <span class="muted">' + esc(r.customer_state || "") + " · " + money(r.amount) + "</span>" +
          '<div class="note">' + esc(r.note || "") + "</div></div>";
      }).join("")
    : '<div class="panel muted">لا متابعات بعد. افتح فاتورة من جدول الأولويات وسجّل إجراءً.</div>';
}

document.querySelectorAll(".tabs button").forEach(function (b) {
  b.onclick = function () {
    document.querySelectorAll(".tabs button").forEach(function (x) { x.classList.remove("on"); });
    b.classList.add("on");
    state.tab = b.dataset.tab;
    document.querySelector("#tab-aging").classList.toggle("hide", state.tab !== "aging");
    document.querySelector("#tab-actions").classList.toggle("hide", state.tab !== "actions");
    if (state.tab === "actions") loadActions();
  };
});
document.querySelector("#asof").onchange = function (e) { state.asof = e.target.value; load(); };
document.querySelector("#terms").onchange = function (e) { state.terms = e.target.value; load(); };
document.querySelector("#state").onchange = function (e) { state.state = e.target.value; load(); };
document.querySelector("#status").onchange = function (e) { state.status = e.target.value; load(); };

fetch("/api/health").then(function (r) { return r.json(); }).then(function (h) {
  document.querySelector("#src").textContent = "Olist Brazilian e-commerce public dataset — " + h.orders.toLocaleString() +
    " فاتورة من " + h.first_day + " إلى " + h.last_day + "، إجمالي " + h.total.toLocaleString() + " ريال برازيلي";
});
load();
</script>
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
PAGE = PAGE.replace('</body>', UPGRADE_BADGE + '</body>')
