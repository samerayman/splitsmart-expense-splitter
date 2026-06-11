"""Debt simplification.

Given each member's net balance (what they paid minus what they owe), produce a
short list of "X pays Y" transactions that settles everyone up.

This is a greedy minimisation: repeatedly match the biggest debtor with the
biggest creditor. It does not guarantee the theoretical minimum number of
transfers (that problem is NP-hard), but it is simple, fast, and produces
near-optimal results that are easy to explain in an interview.
"""

from dataclasses import dataclass

CENTS = 0.01  # ignore sub-cent residue from float division


@dataclass
class Transfer:
    frm: int
    to: int
    amount: float


def settle(balances: dict[int, float]) -> list[Transfer]:
    # Split members into those owed money (creditors) and those who owe (debtors).
    creditors = sorted(
        ([m, bal] for m, bal in balances.items() if bal > CENTS),
        key=lambda x: x[1],
        reverse=True,
    )
    debtors = sorted(
        ([m, -bal] for m, bal in balances.items() if bal < -CENTS),
        key=lambda x: x[1],
        reverse=True,
    )

    transfers: list[Transfer] = []
    i = j = 0
    while i < len(debtors) and j < len(creditors):
        debtor, owed = debtors[i]
        creditor, due = creditors[j]
        pay = round(min(owed, due), 2)

        if pay > 0:
            transfers.append(Transfer(frm=debtor, to=creditor, amount=pay))

        debtors[i][1] = round(owed - pay, 2)
        creditors[j][1] = round(due - pay, 2)

        if debtors[i][1] <= CENTS:
            i += 1
        if creditors[j][1] <= CENTS:
            j += 1

    return transfers
