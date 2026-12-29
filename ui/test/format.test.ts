import assert from "node:assert/strict";
import { test } from "node:test";

import { bucketTag } from "../src/badge.js";
import { esc, fmt, money, queryString } from "../src/format.js";
import type { AgingRow } from "../src/types.js";

const row = (over: Partial<AgingRow> = {}): AgingRow => ({
  order_id: "abc",
  customer_state: "SP",
  purchase_date: "2018-01-01",
  due_date: "2018-02-01",
  amount: 100,
  settled: false,
  days_overdue: 0,
  priority: 1,
  ...over,
});

test("fmt and money print the numbers the page prints", () => {
  assert.equal(fmt(12345), "12,345");
  assert.equal(fmt(null), "0");
  assert.equal(money(1234.6), '<span dir="ltr">R$ 1,235</span>');
});

test("esc closes the four characters that would break the markup", () => {
  assert.equal(esc('<a href="x">&'), "&lt;a href=&quot;x&quot;&gt;&amp;");
});

test("queryString carries only the filters that are set", () => {
  assert.equal(queryString({ asof: "2018-05-01", terms: "30", state: "SP", status: "" }), "as_of=2018-05-01&terms=30&state=SP");
  assert.equal(queryString({ asof: "", terms: "15", state: "", status: "open" }), "terms=15&status=open");
});

test("bucketTag separates settled, not due, mid and over", () => {
  assert.match(bucketTag(row({ settled: true })), /مسددة/);
  assert.match(bucketTag(row({ days_overdue: 0 })), /غير مستحقة/);
  assert.match(bucketTag(row({ days_overdue: 30 })), /t-mid/);
  assert.match(bucketTag(row({ days_overdue: 90 })), /t-over/);
});
