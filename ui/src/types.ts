/** The shapes /api/aging, /api/order/{id}, /api/followups and /api/health actually return. */

export interface Summary {
  open: number;
  orders: number;
  open_amount: number;
  overdue_amount: number;
  overdue_count: number;
  worst_days: number;
  collection_rate: number;
}

export interface Bucket {
  label: string;
  amount: number;
  count: number;
}

export interface AgingRow {
  order_id: string;
  customer_state: string;
  purchase_date: string;
  due_date: string;
  amount: number;
  settled: boolean;
  days_overdue: number;
  priority: number;
}

export interface StateOption {
  state: string;
}

export interface AgingResponse {
  as_of: string;
  summary: Summary;
  buckets: Bucket[];
  rows: AgingRow[];
  states: StateOption[];
  open_total: number;
}

export interface Order {
  order_id: string;
  customer_state: string;
  customer_city: string;
  status: string;
  payment_type: string;
  purchase_date: string;
  due_date: string;
  delivered_date: string | null;
  amount: number;
  days_overdue: number;
}

export interface FollowUp {
  action_label: string;
  note: string | null;
  created_at: string;
}

export interface OrderResponse {
  order: Order;
  followups: FollowUp[];
}

export interface ActionRow {
  action_label: string;
  order_id: string;
  customer_state: string | null;
  amount: number;
  note: string | null;
}

export interface ActionsResponse {
  rows: ActionRow[];
}

export interface Health {
  orders: number;
  first_day: string;
  last_day: string;
  total: number;
}

/** What a refused write answers with. */
export interface ErrorBody {
  detail?: string | string[];
}
