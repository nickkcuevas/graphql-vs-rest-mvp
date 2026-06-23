from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import strawberry
from fastapi import FastAPI, HTTPException
from strawberry.fastapi import GraphQLRouter


@dataclass
class User:
    id: int
    name: str
    role: str


@dataclass
class Order:
    id: int
    user_id: int
    total_cents: int
    status: str
    created_at: str
    internal_note: Optional[str] = None


USERS = [
    User(id=1, name="Ana", role="admin"),
    User(id=2, name="Luis", role="operator"),
]

ORDERS = [
    Order(
        id=101,
        user_id=1,
        total_cents=12500,
        status="paid",
        created_at="2026-06-10T10:00:00Z",
        internal_note="priority customer",
    ),
    Order(
        id=102,
        user_id=2,
        total_cents=5600,
        status="pending",
        created_at="2026-06-10T10:05:00Z",
    ),
]


# -----------------------------
# REST shape (fixed responses)
# -----------------------------
app = FastAPI(title="GraphQL vs REST MVP")


@app.get("/api/v1/users")
def list_users():
    return [user.__dict__ for user in USERS]


@app.get("/api/v1/orders")
def list_orders():
    return [order.__dict__ for order in ORDERS]


@app.get("/api/v1/orders/{order_id}")
def get_order(order_id: int):
    for order in ORDERS:
        if order.id == order_id:
            return order.__dict__
    raise HTTPException(status_code=404, detail="Order not found")


# ------------------------------------
# GraphQL shape (client selects fields)
# ------------------------------------
@strawberry.type
class UserType:
    id: int
    name: str
    role: str


@strawberry.type
class OrderType:
    id: int
    user_id: int
    total_cents: int
    status: str
    created_at: str
    internal_note: Optional[str]


def _get_user(user_id: int) -> Optional[User]:
    return next((u for u in USERS if u.id == user_id), None)


def _get_order(order_id: int) -> Optional[Order]:
    return next((o for o in ORDERS if o.id == order_id), None)


@strawberry.type
class Query:
    @strawberry.field
    def users(self) -> list[UserType]:
        return [UserType(**u.__dict__) for u in USERS]

    @strawberry.field
    def orders(self, status: Optional[str] = None) -> list[OrderType]:
        filtered = ORDERS if status is None else [o for o in ORDERS if o.status == status]
        return [OrderType(**o.__dict__) for o in filtered]

    @strawberry.field
    def order(self, order_id: int) -> Optional[OrderType]:
        order = _get_order(order_id)
        return None if order is None else OrderType(**order.__dict__)

    @strawberry.field
    def order_view_for_role(self, order_id: int, role: str) -> Optional[OrderType]:
        """
        Example of role-aware projection pressure:
        admin can see internal_note, operator cannot.
        """
        order = _get_order(order_id)
        if order is None:
            return None

        if role != "admin":
            return OrderType(
                id=order.id,
                user_id=order.user_id,
                total_cents=order.total_cents,
                status=order.status,
                created_at=order.created_at,
                internal_note=None,
            )
        return OrderType(**order.__dict__)


schema = strawberry.Schema(query=Query)
graphql_app = GraphQLRouter(schema)
app.include_router(graphql_app, prefix="/graphql")
