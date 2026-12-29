/** The aging dashboard's entry point: filters, tabs, the invoice panel and the CSV button. */
import { loadActions } from "./actions.js";
import { filters, load } from "./aging.js";
import { byId, must } from "./format.js";
import { openOrder, setFilters } from "./order.js";
import type { Health } from "./types.js";

type Tab = "aging" | "actions";

let tab: Tab = "aging";

function selectTab(next: Tab): void {
  tab = next;
  for (const button of Array.from(document.querySelectorAll<HTMLButtonElement>(".tabs button"))) {
    button.classList.toggle("on", button.dataset.tab === next);
  }
  must("#tab-aging").classList.toggle("hide", tab !== "aging");
  must("#tab-actions").classList.toggle("hide", tab !== "actions");
  if (tab === "actions") void loadActions();
}

function wire(): void {
  setFilters(filters);

  for (const button of Array.from(document.querySelectorAll<HTMLButtonElement>(".tabs button"))) {
    button.onclick = () => selectTab((button.dataset.tab as Tab) ?? "aging");
  }

  byId<HTMLInputElement>("asof").onchange = (event) => {
    filters.asof = (event.target as HTMLInputElement).value;
    void load(openOrder);
  };
  byId<HTMLSelectElement>("terms").onchange = (event) => {
    filters.terms = (event.target as HTMLSelectElement).value;
    void load(openOrder);
  };
  byId<HTMLSelectElement>("state").onchange = (event) => {
    filters.state = (event.target as HTMLSelectElement).value;
    void load(openOrder);
  };
  byId<HTMLSelectElement>("status").onchange = (event) => {
    filters.status = (event.target as HTMLSelectElement).value;
    void load(openOrder);
  };

  byId("dl").onclick = () => {
    const params = new URLSearchParams({
      as_of: byId<HTMLInputElement>("asof").value,
      terms: byId<HTMLSelectElement>("terms").value,
      state: byId<HTMLSelectElement>("state").value,
      status: byId<HTMLSelectElement>("status").value,
    });
    location.href = "/api/aging.csv?" + params.toString();
  };

  void fetch("/api/health")
    .then((r) => r.json() as Promise<Health>)
    .then((h) => {
      byId("src").textContent =
        "Olist Brazilian e-commerce public dataset — " + h.orders.toLocaleString() +
        " فاتورة من " + h.first_day + " إلى " + h.last_day + "، إجمالي " + h.total.toLocaleString() + " ريال برازيلي";
    })
    .catch(() => {
      /* the footer keeps its static text when health does not answer */
    });

  void load(openOrder);
}

document.addEventListener("DOMContentLoaded", wire);
