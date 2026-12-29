/** The aging dashboard's entry point: filters, tabs, the invoice panel and the CSV button. */
import { loadActions } from "./actions.js";
import { filters, load } from "./aging.js";
import { byId, must } from "./format.js";
import { openOrder, setFilters } from "./order.js";
let tab = "aging";
function selectTab(next) {
    tab = next;
    for (const button of Array.from(document.querySelectorAll(".tabs button"))) {
        button.classList.toggle("on", button.dataset.tab === next);
    }
    must("#tab-aging").classList.toggle("hide", tab !== "aging");
    must("#tab-actions").classList.toggle("hide", tab !== "actions");
    if (tab === "actions")
        void loadActions();
}
function wire() {
    setFilters(filters);
    for (const button of Array.from(document.querySelectorAll(".tabs button"))) {
        button.onclick = () => selectTab(button.dataset.tab ?? "aging");
    }
    byId("asof").onchange = (event) => {
        filters.asof = event.target.value;
        void load(openOrder);
    };
    byId("terms").onchange = (event) => {
        filters.terms = event.target.value;
        void load(openOrder);
    };
    byId("state").onchange = (event) => {
        filters.state = event.target.value;
        void load(openOrder);
    };
    byId("status").onchange = (event) => {
        filters.status = event.target.value;
        void load(openOrder);
    };
    byId("dl").onclick = () => {
        const params = new URLSearchParams({
            as_of: byId("asof").value,
            terms: byId("terms").value,
            state: byId("state").value,
            status: byId("status").value,
        });
        location.href = "/api/aging.csv?" + params.toString();
    };
    void fetch("/api/health")
        .then((r) => r.json())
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
