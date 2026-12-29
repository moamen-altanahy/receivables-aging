import { bucketTag } from "./badge.js";
import { byId, esc, fmt, money, must, queryString, type Filters } from "./format.js";
import type { AgingResponse } from "./types.js";

export const filters: Filters = { asof: "", terms: "30", state: "", status: "" };

const LOADING_BUCKETS = '<div class="bucket"><div class="l">جارٍ تحميل الشرائح…</div><div class="a">—</div></div>';
const LOADING_ROWS = '<tbody><tr><td colspan="7" class="muted">جارٍ تحميل الفواتير…</td></tr></tbody>';

export type OpenOrder = (id: string) => void;

export async function load(openOrder: OpenOrder): Promise<void> {
  // a cold start is slow and an empty box looks like "no invoices": say what is happening first
  must("#buckets").innerHTML = LOADING_BUCKETS;
  must("#tbl").innerHTML = LOADING_ROWS;

  let data: AgingResponse;
  try {
    const response = await fetch("/api/aging?" + queryString(filters));
    if (!response.ok) throw new Error(String(response.status));
    data = (await response.json()) as AgingResponse;
  } catch {
    must("#buckets").innerHTML = '<div class="bucket"><div class="l">تعذّر تحميل الشرائح</div><div class="a">—</div></div>';
    must("#tbl").innerHTML = '<tbody><tr><td colspan="7" class="muted">تعذّر تحميل الفواتير، أعد المحاولة.</td></tr></tbody>';
    byId("hint").textContent = "لم يصل رد من الخادم.";
    return;
  }

  const s = data.summary;
  const cards: [string, string, string][] = [
    ["فواتير مفتوحة", fmt(s.open), "من " + fmt(s.orders) + " فاتورة"],
    ["المبلغ المفتوح", money(s.open_amount), "متأخر: " + money(s.overdue_amount)],
    ["فواتير متأخرة", fmt(s.overdue_count), "أقدم تأخر " + s.worst_days + " يوم"],
    ["نسبة التسوية", '<span dir="ltr">' + s.collection_rate + "%</span>", "حتى " + data.as_of],
  ];
  must("#kpis").innerHTML = cards
    .map((c) => '<div class="card"><div class="k">' + c[0] + '</div><div class="v">' + c[1] + '</div><div class="s">' + c[2] + "</div></div>")
    .join("");

  must("#buckets").innerHTML = data.buckets
    .map((b) => '<div class="bucket"><div class="l">' + esc(b.label) + '</div><div class="a">' + money(b.amount) + '</div><div class="c">' + fmt(b.count) + " فاتورة</div></div>")
    .join("");

  const head = "<thead><tr><th>الفاتورة</th><th>الولاية</th><th>تاريخ الفاتورة</th><th>الاستحقاق</th><th>المبلغ</th><th>الحالة</th><th>الأولوية</th></tr></thead>";
  const body = data.rows
    .map((r) => {
      return (
        '<tr data-id="' + esc(r.order_id) + '">' +
        '<td data-label="الفاتورة">' + esc(r.order_id.slice(0, 12)) + "</td>" +
        '<td data-label="الولاية">' + esc(r.customer_state) + "</td>" +
        '<td data-label="تاريخ الفاتورة">' + esc(r.purchase_date) + "</td>" +
        '<td data-label="الاستحقاق">' + esc(r.due_date) + "</td>" +
        '<td data-label="المبلغ">' + money(r.amount) + "</td>" +
        '<td data-label="الحالة">' + bucketTag(r) + "</td>" +
        '<td data-label="الأولوية"><span dir="ltr">' + fmt(r.priority) + "</span></td></tr>"
      );
    })
    .join("");
  must("#tbl").innerHTML = head + "<tbody>" + body + "</tbody>";

  byId("hint").textContent =
    "أعلى " + data.rows.length + " فاتورة من " + data.open_total + " فاتورة مفتوحة، مرتّبة بالأولوية. اضغط أي فاتورة لتسجيل متابعة.";

  for (const tr of Array.from(document.querySelectorAll<HTMLTableRowElement>("#tbl tbody tr"))) {
    tr.onclick = () => openOrder(tr.dataset.id ?? "");
  }

  const select = byId<HTMLSelectElement>("state");
  if (select.options.length <= 1) {
    for (const option of data.states) {
      const el = document.createElement("option");
      el.value = option.state;
      el.textContent = option.state;
      select.appendChild(el);
    }
  }
  if (!filters.asof) {
    byId<HTMLInputElement>("asof").value = data.as_of;
    filters.asof = data.as_of;
  }
}
