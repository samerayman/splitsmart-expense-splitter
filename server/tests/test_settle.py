from app.settle import settle


def test_simple_two_person():
    # A paid 100 for a 50/50 dinner -> B owes A 50.
    transfers = settle({1: 50.0, 2: -50.0})
    assert len(transfers) == 1
    assert transfers[0].frm == 2 and transfers[0].to == 1
    assert transfers[0].amount == 50.0


def test_already_settled():
    assert settle({1: 0.0, 2: 0.0}) == []


def test_conservation_of_money():
    # Whatever the split, total paid out must equal total received.
    balances = {1: 75.0, 2: -25.0, 3: -50.0}
    transfers = settle(balances)
    paid = sum(t.amount for t in transfers)
    assert round(paid, 2) == 75.0
    # Everyone ends at zero after applying the transfers.
    final = dict(balances)
    for t in transfers:
        final[t.frm] += t.amount
        final[t.to] -= t.amount
    assert all(abs(v) < 0.01 for v in final.values())


def test_minimises_transfers():
    # Three debtors, one creditor -> exactly 3 transfers, not more.
    transfers = settle({1: 90.0, 2: -30.0, 3: -30.0, 4: -30.0})
    assert len(transfers) == 3
