import { useEffect, useState } from "react";
import { api, type Group } from "./api";
import { GroupDetail } from "./GroupDetail";

export default function App() {
  const [groups, setGroups] = useState<Group[]>([]);
  const [selected, setSelected] = useState<number | null>(null);
  const [name, setName] = useState("");
  const [members, setMembers] = useState("");
  const [error, setError] = useState("");

  const refresh = () => api.groups().then(setGroups).catch((e) => setError(e.message));
  useEffect(() => { refresh(); }, []);

  async function create(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    const names = members.split(",").map((s) => s.trim()).filter(Boolean);
    if (!name.trim() || names.length < 2) {
      setError("Enter a group name and at least 2 members (comma-separated).");
      return;
    }
    try {
      const g = await api.createGroup(name.trim(), names);
      setName(""); setMembers("");
      await refresh();
      setSelected(g.id);
    } catch (e) { setError((e as Error).message); }
  }

  return (
    <div className="wrap">
      {selected === null ? (
        <>
          <h1>💸 SplitSmart</h1>
          <p className="muted">Track shared expenses and settle up with the fewest payments.</p>

          <div className="card">
            <h3>New group</h3>
            <form onSubmit={create}>
              <div className="row">
                <input placeholder="Group name (e.g. Berlin Trip)" value={name} onChange={(e) => setName(e.target.value)} />
                <input placeholder="Members: Ann, Bob, Cy" value={members} onChange={(e) => setMembers(e.target.value)} style={{ flex: 1, minWidth: 220 }} />
                <button type="submit">Create</button>
              </div>
            </form>
            {error && <p className="error">{error}</p>}
          </div>

          <div className="card">
            <h3>Your groups</h3>
            {groups.length === 0 && <p className="muted">No groups yet.</p>}
            {groups.map((g) => (
              <div key={g.id} className="row" style={{ justifyContent: "space-between", padding: "8px 0", borderBottom: "1px solid var(--line)" }}>
                <span>{g.name} <span className="muted">· {g.members.length} members</span></span>
                <button className="ghost" onClick={() => setSelected(g.id)}>Open</button>
              </div>
            ))}
          </div>
        </>
      ) : (
        <GroupDetail groupId={selected} onBack={() => { setSelected(null); refresh(); }} />
      )}
    </div>
  );
}
