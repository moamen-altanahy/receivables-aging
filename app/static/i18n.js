"use strict";
/**
 * The interface's language. English is the default; Arabic is one click away and is the
 * original text of every string. Translation is whole phrase only, and never inside an
 * element marked data-raw: that is what the data says, not what the interface says.
 */
(function () {
    const EN = {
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
    const KEYS = Object.keys(EN).sort(function (a, b) { return b.length - a.length; });
    const FLAT = {};
    Object.keys(EN).forEach(function (k) {
        const value = EN[k];
        if (value !== undefined)
            FLAT[k.replace(/\s+/g, " ").trim()] = value;
    });
    const AR_LETTER = /[\u0621-\u064A]/;
    function tr(input) {
        let res = "";
        let i = 0;
        while (i < input.length) {
            let hit = null;
            for (let k = 0; k < KEYS.length; k++) {
                const key = KEYS[k];
                if (key === undefined || !input.startsWith(key, i))
                    continue;
                const before = i > 0 ? input.charAt(i - 1) : "";
                const after = input.charAt(i + key.length);
                if (!AR_LETTER.test(before) && !AR_LETTER.test(after)) {
                    hit = key;
                    break;
                }
            }
            if (hit !== null) {
                res += EN[hit] ?? hit;
                i += hit.length;
            }
            else {
                res += input.charAt(i);
                i++;
            }
        }
        return res;
    }
    function trFlat(input) {
        const flat = input.replace(/\s+/g, " ").trim();
        const exact = FLAT[flat];
        return exact !== undefined ? exact : tr(flat);
    }
    function cookie(name) {
        const m = document.cookie.match(new RegExp("(?:^|; )" + name + "=([^;]*)"));
        return m && m[1] !== undefined ? decodeURIComponent(m[1]) : "";
    }
    const q = new URLSearchParams(location.search).get("lang");
    let LANG = (q || cookie("recv_lang") || "en").toLowerCase();
    if (LANG !== "ar")
        LANG = "en";
    if (q)
        document.cookie = "recv_lang=" + LANG + ";path=/;max-age=31536000;samesite=lax";
    const AR_TITLE = "أعمار الفواتير وأولويات التحصيل";
    const EN_TITLE = "Invoice ageing and collection priorities";
    function translateDom() {
        if (LANG !== "en" || !document.body)
            return;
        const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
        let n = w.nextNode();
        while (n !== null) {
            const p = n.parentNode;
            const t = n.nodeValue;
            if (p && p.nodeName !== "SCRIPT" && p.nodeName !== "STYLE" && !(p.closest && p.closest("[data-raw]")) && t && /[\u0600-\u06FF]/.test(t)) {
                const wide = /\s{2,}|\n/.test(t);
                let e = wide ? trFlat(t) : tr(t);
                if (e === t)
                    e = wide ? tr(t) : trFlat(t);
                if (e !== t)
                    n.nodeValue = e;
            }
            n = w.nextNode();
        }
        const els = document.body.querySelectorAll("*");
        for (let i = 0; i < els.length; i++) {
            const el = els[i];
            if (!el || (el.closest && el.closest("[data-raw]")))
                continue;
            const at = el.attributes;
            for (let j = 0; j < at.length; j++) {
                const a = at[j];
                if (!a)
                    continue;
                if (/^(placeholder|title|aria-label|alt|data-label)$/.test(a.name) && /[\u0600-\u06FF]/.test(a.value)) {
                    const v = tr(a.value);
                    if (v !== a.value)
                        a.value = v;
                }
            }
        }
    }
    /**
     * Arabic counts in Arabic-Indic digits, including the labels the server writes into the page
     * ("15 يوم", "1-30 يوم"), which never pass through the number formatter. Figures the formatter
     * already produced are Arabic-Indic and are left alone; text the data owns is skipped.
     */
    const AR_DIGITS = "٠١٢٣٤٥٦٧٨٩";
    function arabicDigits() {
        if (LANG !== "ar" || !document.body)
            return;
        const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
        let n = w.nextNode();
        while (n !== null) {
            const p = n.parentNode;
            const t = n.nodeValue;
            if (t && /[0-9]/.test(t) && p && p.nodeName !== "SCRIPT" && p.nodeName !== "STYLE" && p.nodeName !== "INPUT" && p.nodeName !== "TEXTAREA" && !(p.closest && p.closest("[data-raw]"))) {
                n.nodeValue = t.replace(/[0-9]/g, (d) => AR_DIGITS.charAt(+d));
            }
            n = w.nextNode();
        }
    }
    let busy = false;
    let timer;
    function run() {
        if (LANG !== "en") {
            arabicDigits();
            return;
        }
        if (busy)
            return;
        busy = true;
        try {
            translateDom();
        }
        finally {
            setTimeout(function () { busy = false; }, 0);
        }
    }
    function later() {
        if (timer !== undefined)
            clearTimeout(timer);
        timer = window.setTimeout(run, 20);
    }
    function paint() {
        window.__numLocale = LANG === "ar" ? "ar-EG" : "en-US";
        document.documentElement.lang = LANG;
        document.documentElement.dir = LANG === "ar" ? "rtl" : "ltr";
        document.title = LANG === "ar" ? AR_TITLE : EN_TITLE;
        const b = document.getElementById("btn-lang");
        if (b) {
            b.textContent = LANG === "ar" ? "English" : "العربية";
            b.setAttribute("aria-label", LANG === "ar" ? "Switch the interface to English" : "Switch the interface to Arabic");
        }
    }
    function start() {
        paint();
        const b = document.getElementById("btn-lang");
        if (b)
            b.addEventListener("click", function () {
                const next = LANG === "ar" ? "en" : "ar";
                document.cookie = "recv_lang=" + next + ";path=/;max-age=31536000;samesite=lax";
                location.href = location.pathname + "?lang=" + next;
            });
        run();
        if (window.MutationObserver) {
            new MutationObserver(later).observe(document.body, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ["placeholder", "title", "aria-label", "data-label"] });
        }
    }
    if (document.readyState === "loading")
        document.addEventListener("DOMContentLoaded", start);
    else
        start();
})();
