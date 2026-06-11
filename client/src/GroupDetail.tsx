import { useEffect, useState } from "react";
import { api, type Expense, type Group, type Summary } from "./api";

export function GroupDetail({ groupId, onBack }: { groupId: number; onBack: () => void }) {
  const [group, setGroup] = useState<Group | null>(null);
  const [expenses, setExpenses] = useState<Expense[]>([]);
  const [summary, setSummary] = useState<Summary | null>(null);
  const [error, setError] = useState("");

  // New-expense form state.
  const [desc, setDesc] = useState("");
  const [amount, setAmount] = useState("");
  const [paidBy, setPaidBy] = useState<number | null>(null);
  const [among, setAmong] = useState<number[]>([]);

  async function load() {
    const g = await api.group(groupId);
    setGroup(g);
    if (paidBy === null && g.members[0]) setPaidBy(g.members[0].id);
    setExpenses(await api.expenses(groupId));
    setSummary(await api.summary(groupId));
  }
  useEffect(() => { load().catch((e) => setError(e.message)); }, [groupId]);

  const name = (id: number) => group?.members.find((m) => m.id === id)?.name ?? "?";

  async function addExpense(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    try {
      await api.addExpense(groupId, {
        description: desc,
        amount: parseFloat(amount),
        paid_by: paidBy!,
        split_among: among.length ? among : undefined,
      });
      setDesc(""); setAmount(""); setAmong([]);
      load();
    } catch (e) { setError((e as Error).message); }
  }

  function toggle(id: number) {
    setAmong((a) => (a.includes(id) ? a.filter((x) => x !== id) : [...a, id]));
  }

  if (!group) return <p className="muted">Loading…</p>;

  return (
    <div>
      <a className="back" onClick={onBack}>← all groups</a>
      <h1>{group.name}</h1>
      <p className="muted">{group.members.map((m) => m.name).join(", ")}</p>

      <div className="card">
        <h3>Add expense</h3>
        <form onSubmit={addExpense}>
          <div className="row">
            <input placeholder="Description" value={desc} onChange={(e) => setDesc(e.target.value)} required />
            <input placeholder="Amount" type="number" step="0.01" min="0.01" value={amount}
                   onChange={(e) => setAmount(e.target.value)} required style={{ width: 110 }} />
            <select value={paidBy ?? ""} onChange={(e) => setPaidBy(Number(e.target.value))}>
              {group.members.map((m) => <option key={m.id} value={m.id}>paid by {m.name}</option>)}
            </select>
            <button type="submit">Add</button>
          </div>
          <div className="row" style={{ marginTop: 10 }}>
            <span className="muted">Split among:</span>
            {group.members.map((m) => (
              <span key={m.id} className={"chip" + (among.length === 0 || among.includes(m.id) ? " on" : "")}
                    onClick={() => toggle(m.id)}>{m.name}</span>
            ))}
            <span className="muted" style={{ fontSize: 12 }}>(none selected = everyone)</span>
          </div>
        </form>
        {error && <p className="error">{error}</p>}
      </div>

      <div className="card">
        <h3>Who owes whom</h3>
        {summary?.settlements.length === 0 && <p className="muted">All settled up! 🎉</p>}
        {summary?.settlements.map((s, i) => (
          <div className="settle" key={i}>
            <span className="neg">{name(s.from)}</span> pays{" "}
            <span className="pos">{name(s.to)}</span>{" "}
            <strong>€{s.amount.toFixed(2)}</strong>
          </div>
        ))}

        <table style={{ marginTop: 12 }}>
          <thead><tr><th>Member</th><th>Net balance</th></tr></thead>
          <tbody>
            {summary?.balances.map((b) => (
              <tr key={b.member_id}>
                <td>{b.name}</td>
                <td className={b.net >= 0 ? "pos" : "neg"}>
                  {b.net >= 0 ? "+" : ""}€{b.net.toFixed(2)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="card">
        <h3>Expenses</h3>
        <table>
          <tbody>
            {expenses.map((x) => (
              <tr key={x.id}>
                <td>{x.description}</td>
                <td className="muted">paid by {name(x.paid_by)}</td>
                <td style={{ textAlign: "right" }}>€{x.amount.toFixed(2)}</td>
              </tr>
            ))}
            {expenses.length === 0 && <tr><td className="muted">No expenses yet.</td></tr>}
          </tbody>
        </table>
      </div>
    </div>
  );
}
