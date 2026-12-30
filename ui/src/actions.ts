import { esc, money, must } from "./format.js";
import type { ActionsResponse } from "./types.js";

/** The follow-ups tab: what has been recorded across every invoice. */
export async function loadActions(): Promise<void> {
  const response = await fetch("/api/followups");
  const data = (await response.json()) as ActionsResponse;
  must("#actions").innerHTML = data.rows.length
    ? data.rows
        .map(
          (r) =>
            '<div class="panel"><b>' + esc(r.action_label) + "</b> · " + esc(r.order_id) +
            ' <span class="muted">' + esc(r.customer_state ?? "") + " · " + money(r.amount) + "</span>" +
            // data-raw: the note is what the collector wrote, so the language switch leaves it alone
            '<div class="note" data-raw>' + esc(r.note ?? "") + "</div></div>",
        )
        .join("")
    : '<div class="panel muted">لا متابعات بعد. افتح فاتورة من جدول الأولويات وسجّل إجراءً.</div>';
}
