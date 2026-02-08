import json
from datetime import datetime
from typing import Any, Dict, List, Literal
from .db import fetch_all, fetch_one, execute, get_conn

FindBy = Literal["title", "author"]


def _now_iso() -> str:
    return datetime.utcnow().isoformat(timespec="seconds") + "Z"


def find_books(payload: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    find_books({ q, by: "title" | "author" }) -> list of matches
    """
    q = (payload.get("q") or "").strip()
    by: FindBy = payload.get("by", "title")
    if by not in ("title", "author"):
        raise ValueError("by must be 'title' or 'author'")

    if not q:
        return []

    col = "title" if by == "title" else "author"
    rows = fetch_all(
        f"SELECT isbn, title, author, price, stock FROM books WHERE {col} LIKE ? ORDER BY title ASC",
        (f"%{q}%",),
    )
    return [dict(r) for r in rows]


def restock_book(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    restock_book({ isbn, qty }) -> updated stock
    """
    isbn = (payload.get("isbn") or "").strip()
    qty = int(payload.get("qty") or 0)
    if not isbn or qty <= 0:
        raise ValueError("isbn required and qty must be > 0")

    with get_conn() as conn:
        book = conn.execute("SELECT stock, title FROM books WHERE isbn = ?", (isbn,)).fetchone()
        if not book:
            raise ValueError("book not found")

        conn.execute("UPDATE books SET stock = stock + ? WHERE isbn = ?", (qty, isbn))
        updated = conn.execute("SELECT isbn, title, stock FROM books WHERE isbn = ?", (isbn,)).fetchone()

    return dict(updated)


def update_price(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    update_price({ isbn, price }) -> updated price
    """
    isbn = (payload.get("isbn") or "").strip()
    price = float(payload.get("price") or 0)
    if not isbn or price <= 0:
        raise ValueError("isbn required and price must be > 0")

    with get_conn() as conn:
        book = conn.execute("SELECT title FROM books WHERE isbn = ?", (isbn,)).fetchone()
        if not book:
            raise ValueError("book not found")

        conn.execute("UPDATE books SET price = ? WHERE isbn = ?", (price, isbn))
        updated = conn.execute("SELECT isbn, title, price FROM books WHERE isbn = ?", (isbn,)).fetchone()

    return dict(updated)


def create_order(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    create_order({ customer_id, items: [{ isbn, qty }] }) -> new order_id and reduce stock
    """
    customer_id = int(payload.get("customer_id") or 0)
    items = payload.get("items") or []

    if customer_id <= 0:
        raise ValueError("customer_id must be provided")

    if not isinstance(items, list) or len(items) == 0:
        raise ValueError("items must be a non-empty list")

    # Validate items
    norm_items: List[Dict[str, Any]] = []
    for it in items:
        isbn = (it.get("isbn") or "").strip()
        qty = int(it.get("qty") or 0)
        if not isbn or qty <= 0:
            raise ValueError("each item must include isbn and qty > 0")
        norm_items.append({"isbn": isbn, "qty": qty})

    with get_conn() as conn:
        # Validate customer
        cust = conn.execute("SELECT id, name FROM customers WHERE id = ?", (customer_id,)).fetchone()
        if not cust:
            raise ValueError("customer not found")

        # Check stock + get prices
        priced_items = []
        for it in norm_items:
            book = conn.execute(
                "SELECT isbn, title, price, stock FROM books WHERE isbn = ?",
                (it["isbn"],),
            ).fetchone()
            if not book:
                raise ValueError(f"book not found: {it['isbn']}")
            if book["stock"] < it["qty"]:
                raise ValueError(f"insufficient stock for {book['title']} (have {book['stock']}, need {it['qty']})")

            priced_items.append(
                {
                    "isbn": book["isbn"],
                    "title": book["title"],
                    "qty": it["qty"],
                    "price_each": float(book["price"]),
                    "line_total": float(book["price"]) * it["qty"],
                    "stock_before": int(book["stock"]),
                    "stock_after": int(book["stock"]) - it["qty"],
                }
            )

        # Create order
        order_id = conn.execute(
            "INSERT INTO orders (customer_id, status, created_at) VALUES (?, ?, ?)",
            (customer_id, "created", _now_iso()),
        ).lastrowid

        # Insert items & reduce stock
        for it in priced_items:
            conn.execute(
                "INSERT INTO order_items (order_id, isbn, qty, price_each) VALUES (?, ?, ?, ?)",
                (order_id, it["isbn"], it["qty"], it["price_each"]),
            )
            conn.execute("UPDATE books SET stock = stock - ? WHERE isbn = ?", (it["qty"], it["isbn"]))

        # Fetch updated stock
        updated_rows = conn.execute(
            "SELECT isbn, title, stock FROM books WHERE isbn IN ({})".format(
                ",".join(["?"] * len(priced_items))
            ),
            tuple([x["isbn"] for x in priced_items]),
        ).fetchall()

    total = sum(x["line_total"] for x in priced_items)
    return {
        "order_id": order_id,
        "customer": {"id": cust["id"], "name": cust["name"]},
        "items": priced_items,
        "total": round(total, 2),
        "updated_stock": [dict(r) for r in updated_rows],
    }


def order_status(payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    order_status({ order_id }) -> order details + items
    """
    order_id = int(payload.get("order_id") or 0)
    if order_id <= 0:
        raise ValueError("order_id must be provided")

    with get_conn() as conn:
        order = conn.execute(
            """
            SELECT o.id, o.customer_id, o.status, o.created_at, c.name AS customer_name, c.email AS customer_email
            FROM orders o
            JOIN customers c ON c.id = o.customer_id
            WHERE o.id = ?
            """,
            (order_id,),
        ).fetchone()

        if not order:
            raise ValueError("order not found")

        items = conn.execute(
            """
            SELECT oi.isbn, b.title, b.author, oi.qty, oi.price_each
            FROM order_items oi
            JOIN books b ON b.isbn = oi.isbn
            WHERE oi.order_id = ?
            """,
            (order_id,),
        ).fetchall()

    total = sum(float(i["price_each"]) * int(i["qty"]) for i in items)
    return {
        "order": dict(order),
        "items": [dict(i) for i in items],
        "total": round(total, 2),
    }


def inventory_summary(_: Dict[str, Any] | None = None) -> Dict[str, Any]:
    rows = fetch_all("SELECT isbn, title, author, price, stock FROM books ORDER BY stock ASC, title ASC")
    books = [dict(r) for r in rows]

    total_titles = len(books)
    total_units = sum(int(b["stock"]) for b in books)
    low_stock = [b for b in books if int(b["stock"]) <= 3]

    return {
        "summary": {
            "total_titles": total_titles,
            "total_units_in_stock": total_units,
            "low_stock_count": len(low_stock),
        },
        "low_stock_titles": [{"isbn": b["isbn"], "title": b["title"], "stock": b["stock"]} for b in low_stock],
        "books": books,
    }