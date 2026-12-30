/** Formatting and DOM helpers, kept free of the panels so they can be unit tested. */

export interface Filters {
  asof: string;
  terms: string;
  state: string;
  status: string;
}

/**
 * Digits follow the language: English reads Western digits, Arabic reads Arabic-Indic ones.
 * The language provider sets this once, so every amount on the screen changes with the switch
 * instead of keeping the other language's numerals.
 */
// The language module is served as a plain script and this one as a module, so the chosen
// locale travels on the window rather than through an import.
const numberLocale = (): string => (globalThis as any).__numLocale || "en-US";

export function fmt(value: number | null | undefined): string {
  return (value || 0).toLocaleString(numberLocale(), { maximumFractionDigits: 0 });
}

export function money(value: number | null | undefined): string {
  return '<span dir="ltr">R$ ' + fmt(value) + "</span>";
}

const ESCAPES: Record<string, string> = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" };

export function esc(value: unknown): string {
  return String(value == null ? "" : value).replace(/[&<>"]/g, (c) => ESCAPES[c] ?? c);
}

/** The query the panels send, built from the filter bar. */
export function queryString(filters: Filters): string {
  const p = new URLSearchParams();
  if (filters.asof) p.set("as_of", filters.asof);
  p.set("terms", filters.terms);
  if (filters.state) p.set("state", filters.state);
  if (filters.status) p.set("status", filters.status);
  return p.toString();
}

export function byId<T extends HTMLElement>(id: string): T {
  const el = document.getElementById(id);
  if (!el) throw new Error(`the page has no #${id}`);
  return el as T;
}

export function must<T extends Element>(selector: string): T {
  const el = document.querySelector(selector);
  if (!el) throw new Error(`the page has no ${selector}`);
  return el as T;
}
