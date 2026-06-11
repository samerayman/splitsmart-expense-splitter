import os

# Use an isolated in-memory-ish test DB before importing the app.
os.environ["DATABASE_URL"] = "sqlite:///./test_splitsmart.db"

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402

client = TestClient(app)


def test_full_flow():
    # Create a group with three members.
    g = client.post("/api/groups", json={"name": "Trip", "members": ["Ann", "Bob", "Cy"]})
    assert g.status_code == 201
    group = g.json()
    ann, bob, cy = (m["id"] for m in group["members"])

    # Ann pays 90 for a dinner split equally three ways.
    e = client.post(
        f"/api/groups/{group['id']}/expenses",
        json={"description": "Dinner", "amount": 90, "paid_by": ann},
    )
    assert e.status_code == 201

    summary = client.get(f"/api/groups/{group['id']}/summary").json()
    nets = {b["member_id"]: b["net"] for b in summary["balances"]}
    assert nets[ann] == 60.0      # paid 90, owes 30
    assert nets[bob] == -30.0
    assert nets[cy] == -30.0

    # Bob and Cy should each owe Ann 30.
    assert len(summary["settlements"]) == 2
    assert all(s["to"] == ann and s["amount"] == 30.0 for s in summary["settlements"])


def test_rejects_non_member_payer():
    g = client.post("/api/groups", json={"name": "Solo", "members": ["Only"]}).json()
    r = client.post(
        f"/api/groups/{g['id']}/expenses",
        json={"description": "x", "amount": 10, "paid_by": 9999},
    )
    assert r.status_code == 400
