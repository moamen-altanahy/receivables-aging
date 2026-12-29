import { byId, esc, money, must, queryString, type Filters } from "./format.js";
import type { ErrorBody, OrderResponse } from "./types.js";

const ACTIONS: [string, string][] = [
  ["call", "اتصال بالعميل"],
  ["email", "إرسال تذكير"],
  ["hold", "إيقاف التنفيذ"],
  ["paid", "تم التحصيل"],
  ["writeoff", "شطب"],
];

export function toast(message: string): void {
  const el = document.querySelector("#toast div");
  if (!(el instanceof HTMLElement)) return;
  el.textContent = message;
  el.classList.add("on");
  setTimeout(() => el.classList.remove("on"), 2600);
}

function historyHtml(response: OrderResponse): string {
  if (!response.followups.length) return '<p class="muted">لا متابعات مسجّلة على هذه الفاتورة.</p>';
  return response.followups
    .map((n) => {
      const when = esc(n.created_at.slice(0, 16).replace("T", " "));
      return '<div class="note"><b>' + esc(n.action_label) + "</b> — " + esc(n.note ?? "") + " <span class='muted' dir='ltr'>" + when + "</span></div>";
    })
    .join("");
}

async function save(orderId: string, action: string): Promise<void> {
  const note = byId<HTMLTextAreaElement>("fnote").value;
  const response = await fetch("/api/followups", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ order_id: orderId, action, note }),
  });
  const body = (await response.json()) as ErrorBody;
  if (!response.ok) {
    const detail = Array.isArray(body.detail) ? body.detail.join(" · ") : body.detail ?? "تعذر الحفظ";
    toast(detail);
    return;
  }
  toast("تم تسجيل المتابعة");
  await openOrder(orderId, filters);
}

let filters: Filters = { asof: "", terms: "30", state: "", status: "" };

export function setFilters(next: Filters): void {
  filters = next;
}

export async function openOrder(id: string, current: Filters = filters): Promise<void> {
  const response = await fetch("/api/order/" + encodeURIComponent(id) + "?" + queryString(current));
  const data = (await response.json()) as OrderResponse;
  const order = data.order;

  const el = byId("detail");
  el.classList.remove("hide");
  el.innerHTML =
    "<h3>فاتورة " + esc(order.order_id) + "</h3>" +
    '<div class="muted">الولاية: ' + esc(order.customer_state) + " · المدينة: " + esc(order.customer_city) +
    " · الحالة: " + esc(order.status) + " · الدفع: " + esc(order.payment_type) + "</div>" +
    '<div class="muted">تاريخ الفاتورة ' + esc(order.purchase_date) + " · الاستحقاق " + esc(order.due_date) +
    " · التسليم " + (esc(order.delivered_date) || "لم يسلّم بعد") + " · المبلغ " + money(order.amount) +
    " · أيام التأخر " + order.days_overdue + "</div>" +
    '<div class="acts">' + ACTIONS.map(([act, label]) => `<button data-act="${act}">${label}</button>`).join("") + "</div>" +
    '<textarea id="fnote" placeholder="ملاحظة على المتابعة (اختياري)"></textarea>' +
    '<div id="fhist" style="margin-top:10px">' + historyHtml(data) + "</div>";

  for (const button of Array.from(el.querySelectorAll<HTMLButtonElement>(".acts button"))) {
    button.onclick = () => {
      const action = button.dataset.act ?? "";
      void save(order.order_id, action);
    };
  }
  el.scrollIntoView({ behavior: "smooth", block: "start" });
}
