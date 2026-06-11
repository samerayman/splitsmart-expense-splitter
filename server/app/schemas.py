from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class MemberIn(BaseModel):
    name: str = Field(min_length=1)


class MemberOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str


class GroupIn(BaseModel):
    name: str = Field(min_length=1)
    members: list[str] = Field(default_factory=list)


class GroupOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    members: list[MemberOut]


class ExpenseIn(BaseModel):
    description: str = Field(min_length=1)
    amount: float = Field(gt=0)
    paid_by: int
    # If empty, the expense is split equally among ALL group members.
    split_among: list[int] = Field(default_factory=list)


class ExpenseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    description: str
    amount: float
    paid_by: int
    created_at: datetime


class Balance(BaseModel):
    member_id: int
    name: str
    net: float  # positive = is owed money, negative = owes money


class Settlement(BaseModel):
    frm: int = Field(serialization_alias="from")
    to: int
    amount: float


class GroupSummary(BaseModel):
    balances: list[Balance]
    settlements: list[Settlement]
