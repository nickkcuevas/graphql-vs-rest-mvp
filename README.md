# GraphQL vs REST MVP (Python / FastAPI)

Small demo used by the article:

- REST endpoints with fixed response shapes
- GraphQL endpoint with client-selected fields

## Run

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

App runs at: `http://127.0.0.1:8000`

## REST examples

- `GET /api/v1/users`
- `GET /api/v1/orders`
- `GET /api/v1/orders/101`

## GraphQL examples

Open GraphQL playground:
- `http://127.0.0.1:8000/graphql`

Example query:

```graphql
query {
  orders(status: "paid") {
    id
    totalCents
    status
  }
}
```

Role-aware query example:

```graphql
query {
  orderViewForRole(orderId: 101, role: "operator") {
    id
    status
    internalNote
  }
}
```

For `operator`, `internalNote` is hidden (null). For `admin`, it is returned.
