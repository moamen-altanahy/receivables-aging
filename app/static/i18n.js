/* The interface opens in English; Arabic is one click away and is the original text of every string.
   Whole phrases only, and never inside an element marked data-raw: that is what the data says. */
(function(){
  var EN = {
"أعمار الفواتير وأولويات التحصيل": "Invoice ageing and collection priorities",
"سجل فواتير حقيقي: كل فاتورة بتاريخها ومبلغها وحالتها، مقسّمة إلى شرائح أعمار، ومرتّبة بأولوية التحصيل = المبلغ × أيام التأخر.": "A real invoice ledger: every invoice with its date, amount and status, split into ageing buckets and ordered by collection priority = amount × days overdue.",
"حتى تاريخ": "As of",
"مهلة السداد": "Payment terms",
"15 يوم": "15 days",
"30 يوم": "30 days",
"45 يوم": "45 days",
"60 يوم": "60 days",
"كل الولايات": "All states",
"كل الحالات": "All statuses",
"تم الشحن": "Shipped",
"قيد التجهيز": "Processing",
"مفوترة": "Invoiced",
"ملغاة": "Canceled",
"غير متاحة": "Unavailable",
"تنزيل التقرير (CSV)": "Download the report (CSV)",
"أعمار الفواتير": "Invoice ageing",
"متابعات مسجّلة": "Recorded follow-ups",
"فواتير مفتوحة": "Open invoices",
"المبلغ المفتوح": "Open amount",
"فاتورة متأخرة": "Overdue invoices",
"نسبة التسوية": "Settlement rate",
"شرائح الأعمار": "Ageing buckets",
"غير مستحقة بعد": "Not due yet",
"1-30 يوم": "1-30 days",
"31-60 يوم": "31-60 days",
"61-90 يوم": "61-90 days",
"أكثر من 90 يوم": "Over 90 days",
"أولويات التحصيل": "Collection priorities",
"الفاتورة": "Invoice",
"الولاية": "State",
"تاريخ الفاتورة": "Invoice date",
"الاستحقاق": "Due date",
"المبلغ": "Amount",
"الحالة": "Status",
"الأولوية": "Priority",
"أعلى 50 فاتورة من ": "Top 50 invoices of ",
"، مرتّبة بالأولوية. اضغط أي فاتورة لتسجيل متابعة.": ", ordered by priority. Click any invoice to record a follow-up.",
"البيانات:": "Source:",
"تاريخ الفاتورة = تاريخ الشراء في البيانات، وتاريخ الاستحقاق = تاريخ الفاتورة + مهلة السداد، والتسوية = تاريخ التسليم. الأولوية = المبلغ × أيام التأخر.": "Invoice date is the purchase date in the data, the due date is the invoice date plus the payment terms, and settlement is the delivery date. Priority = amount × days overdue.",
"الولاية: ": "State: ",
" · المدينة: ": " · City: ",
" · الحالة: ": " · Status: ",
" · الدفع: ": " · Payment: ",
"تاريخ الفاتورة ": "Invoice date ",
" · الاستحقاق ": " · due ",
" · التسليم لم يسلّم بعد": " · delivery not yet made",
" · أيام التأخر ": " · days overdue ",
"اتصال بالعميل": "Call the customer",
"إرسال تذكير": "Send a reminder",
"إيقاف التنفيذ": "Put on hold",
"تم التحصيل": "Collected",
"شطب": "Write off",
"لا متابعات مسجّلة على هذه الفاتورة.": "No follow-ups recorded on this invoice.",
"ملاحظة على المتابعة (اختياري)": "Note on the follow-up (optional)",
"لا متابعات بعد. افتح فاتورة من جدول الأولويات وسجّل إجراءً.": "No follow-ups yet. Open an invoice from the priorities table and record an action.",
"ريال برازيلي": "Brazilian reais",
"فاتورة": "invoice",
"يوم": "days",
"متأخر: ": "Overdue: ",
"أقدم تأخر ": "oldest overdue ",
"حتى ": "as of ",
"جارٍ تحميل الشرائح…": "Loading the buckets…",
"جارٍ تحميل الفواتير…": "Loading the invoices…",
"تسجيل متابعة": "Record a follow-up",
"حفظ المتابعة": "Save the follow-up",
"تم حفظ المتابعة": "Follow-up saved",
"اختر إجراءً": "Pick an action",
"فواتير متأخرة": "Overdue invoices",
" من ": " of ",
" إلى ": " to ",
"أعلى ": "Top ",
"مفتوحة": "open",
"اضغط أي فاتورة لتسجيل متابعة.": "click any invoice to record a follow-up.",
"مرتّبة بالأولوية.": "ordered by priority.",
"لتسجيل متابعة": "to record a follow-up",
"، إجمالي ": ", totalling ",
"من ": "of ",
"، ": ", ",
"غير مستحقة": "Not due",
"مستحقة": "Due"
};
  var KEYS = Object.keys(EN).sort(function(a,b){ return b.length - a.length; });
  var AR_LETTER = /[\u0621-\u064A]/;
  function tr(s){
    var res = "", i = 0;
    while (i < s.length){
      var hit = null;
      for (var k = 0; k < KEYS.length; k++){
        var key = KEYS[k];
        if (s.startsWith(key, i)){
          var before = i > 0 ? s.charAt(i - 1) : "";
          var after = s.charAt(i + key.length);
          if (!AR_LETTER.test(before) && !AR_LETTER.test(after)){ hit = key; break; }
        }
      }
      if (hit){ res += EN[hit]; i += hit.length; } else { res += s.charAt(i); i++; }
    }
    return res;
  }
  var FLAT = {};
  Object.keys(EN).forEach(function(k){ FLAT[k.replace(/\s+/g, " ").trim()] = EN[k]; });
  function trFlat(s){
    var flat = s.replace(/\s+/g, " ").trim();
    if (FLAT[flat] !== undefined) return FLAT[flat];
    return tr(flat);
  }
  function cookie(n){ var m = document.cookie.match(new RegExp("(?:^|; )" + n + "=([^;]*)")); return m ? decodeURIComponent(m[1]) : ""; }
  var q = new URLSearchParams(location.search).get("lang");
  var LANG = (q || cookie("recv_lang") || "en").toLowerCase();
  if (LANG !== "ar") LANG = "en";
  if (q) document.cookie = "recv_lang=" + LANG + ";path=/;max-age=31536000;samesite=lax";
  window.RECV_LANG = LANG;
  var AR_TITLE = "أعمار الفواتير وأولويات التحصيل";
  var EN_TITLE = "Invoice ageing and collection priorities";

  function translateDom(){
    if (LANG !== "en" || !document.body) return;
    var w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT), n;
    while ((n = w.nextNode())){
      var p = n.parentNode;
      if (!p || p.nodeName === "SCRIPT" || p.nodeName === "STYLE") continue;
      if (p.closest && p.closest("[data-raw]")) continue;
      var t = n.nodeValue;
      if (t && /[\u0600-\u06FF]/.test(t)){
        var wide = /\s{2,}|\\n/.test(t);
        var e = wide ? trFlat(t) : tr(t);
        if (e === t) e = wide ? tr(t) : trFlat(t);
        if (e !== t) n.nodeValue = e;
      }
    }
    var els = document.body.querySelectorAll("*");
    for (var i = 0; i < els.length; i++){
      if (els[i].closest && els[i].closest("[data-raw]")) continue;
      var at = els[i].attributes;
      for (var j = 0; j < at.length; j++){
        var a = at[j];
        if (/^(placeholder|title|aria-label|alt|data-label)$/.test(a.name) && /[\u0600-\u06FF]/.test(a.value)){
          var v = tr(a.value);
          if (v !== a.value) a.value = v;
        }
      }
    }
  }
  var busy = false, timer = null;
  function run(){
    if (LANG !== "en" || busy) return;
    busy = true;
    try { translateDom(); } finally { setTimeout(function(){ busy = false; }, 0); }
  }
  function later(){ if (timer) clearTimeout(timer); timer = setTimeout(run, 20); }
  function paint(){
    document.documentElement.lang = LANG;
    document.documentElement.dir = LANG === "ar" ? "rtl" : "ltr";
    document.title = LANG === "ar" ? AR_TITLE : EN_TITLE;
    var b = document.getElementById("btn-lang");
    if (b){
      b.textContent = LANG === "ar" ? "English" : "العربية";
      b.setAttribute("aria-label", LANG === "ar" ? "Switch the interface to English" : "Switch the interface to Arabic");
    }
  }
  function start(){
    paint();
    var b = document.getElementById("btn-lang");
    if (b) b.addEventListener("click", function(){
      var next = LANG === "ar" ? "en" : "ar";
      document.cookie = "recv_lang=" + next + ";path=/;max-age=31536000;samesite=lax";
      location.href = location.pathname + "?lang=" + next;
    });
    run();
    if (window.MutationObserver) new MutationObserver(later).observe(document.body, {childList:true, subtree:true, characterData:true, attributes:true, attributeFilter:["placeholder","title","aria-label","data-label"]});
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start); else start();
})();
