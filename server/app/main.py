from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from . import models, schemas
from .database import Base, engine, get_db
from .settle import settle

Base.metadata.create_all(bind=engine)

app = FastAPI(title="SplitSmart API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health():
    return {"ok": True}


# --- Groups -----------------------------------------------------------------

@app.post("/api/groups", response_model=schemas.GroupOut, status_code=201)
def create_group(payload: schemas.GroupIn, db: Session = Depends(get_db)):
    group = models.Group(name=payload.name)
    group.members = [models.Member(name=n) for n in payload.members]
    db.add(group)
    db.commit()
    db.refresh(group)
    return group


@app.get("/api/groups", response_model=list[schemas.GroupOut])
def list_groups(db: Session = Depends(get_db)):
    return db.query(models.Group).all()


@app.get("/api/groups/{group_id}", response_model=schemas.GroupOut)
def get_group(group_id: int, db: Session = Depends(get_db)):
    group = db.get(models.Group, group_id)
    if not group:
        raise HTTPException(404, "Group not found")
    return group


# --- Expenses ---------------------------------------------------------------

@app.get("/api/groups/{group_id}/expenses", response_model=list[schemas.ExpenseOut])
def list_expenses(group_id: int, db: Session = Depends(get_db)):
    return (
        db.query(models.Expense)
        .filter(models.Expense.group_id == group_id)
        .order_by(models.Expense.created_at.desc())
        .all()
    )


@app.post("/api/groups/{group_id}/expenses", response_model=schemas.ExpenseOut, status_code=201)
def add_expense(group_id: int, payload: schemas.ExpenseIn, db: Session = Depends(get_db)):
    group = db.get(models.Group, group_id)
    if not group:
        raise HTTPException(404, "Group not found")

    member_ids = {m.id for m in group.members}
    if payload.paid_by not in member_ids:
        raise HTTPException(400, "Payer is not a member of this group")

    participants = payload.split_among or list(member_ids)
    if not set(participants).issubset(member_ids):
        raise HTTPException(400, "split_among contains non-members")

    # Equal split, with any rounding remainder absorbed by the first participant.
    share = round(payload.amount / len(participants), 2)
    shares = [models.ExpenseShare(member_id=m, amount=share) for m in participants]
    drift = round(payload.amount - share * len(participants), 2)
    if drift:
        shares[0].amount = round(shares[0].amount + drift, 2)

    expense = models.Expense(
        description=payload.description,
        amount=payload.amount,
        paid_by=payload.paid_by,
        group_id=group_id,
        shares=shares,
    )
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


# --- Balances & settlement --------------------------------------------------

@app.get("/api/groups/{group_id}/summary", response_model=schemas.GroupSummary)
def group_summary(group_id: int, db: Session = Depends(get_db)):
    group = db.get(models.Group, group_id)
    if not group:
        raise HTTPException(404, "Group not found")

    net: dict[int, float] = {m.id: 0.0 for m in group.members}
    names = {m.id: m.name for m in group.members}

    for expense in group.expenses:
        net[expense.paid_by] = round(net[expense.paid_by] + expense.amount, 2)
        for s in expense.shares:
            net[s.member_id] = round(net[s.member_id] - s.amount, 2)

    balances = [schemas.Balance(member_id=mid, name=names[mid], net=val) for mid, val in net.items()]
    settlements = [
        schemas.Settlement(frm=t.frm, to=t.to, amount=t.amount) for t in settle(net)
    ]
    return schemas.GroupSummary(balances=balances, settlements=settlements)
