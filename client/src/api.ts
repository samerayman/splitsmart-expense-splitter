export interface Member { id: number; name: string; }
export interface Group { id: number; name: string; members: Member[]; }
export interface Expense { id: number; description: string; amount: number; paid_by: number; created_at: string; }
export interface Balance { member_id: number; name: string; net: number; }
export interface Settlement { from: number; to: number; amount: number; }
export interface Summary { balances: Balance[]; settlements: Settlement[]; }

async function json<T>(res: Response): Promise<T> {
  if (!res.ok) throw new Error((await res.json().catch(() => ({}))).detail ?? res.statusText);
  return res.json();
}
const j = (body: unknown) => ({
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(body),
});

export const api = {
  groups: () => fetch("/api/groups").then(json<Group[]>),
  createGroup: (name: string, members: string[]) =>
    fetch("/api/groups", j({ name, members })).then(json<Group>),
  group: (id: number) => fetch(`/api/groups/${id}`).then(json<Group>),
  expenses: (id: number) => fetch(`/api/groups/${id}/expenses`).then(json<Expense[]>),
  addExpense: (id: number, body: { description: string; amount: number; paid_by: number; split_among?: number[] }) =>
    fetch(`/api/groups/${id}/expenses`, j(body)).then(json<Expense>),
  summary: (id: number) => fetch(`/api/groups/${id}/summary`).then(json<Summary>),
};
