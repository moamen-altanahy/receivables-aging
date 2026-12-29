import type { AgingRow } from "./types.js";

/** The status tag on a row: settled, not due yet, or how many days late. */
export function bucketTag(row: AgingRow): string {
  if (row.settled) return '<span class="tag t-ok">مسددة</span>';
  if (row.days_overdue <= 0) return '<span class="tag t-ok">غير مستحقة</span>';
  if (row.days_overdue > 60) return '<span class="tag t-over">' + row.days_overdue + " يوم</span>";
  return '<span class="tag t-mid">' + row.days_overdue + " يوم</span>";
}
