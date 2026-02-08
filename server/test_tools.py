from server.init_db import init_db
from server.tools import (
    find_books,
    create_order,
    restock_book,
    update_price,
    order_status,
    inventory_summary,
)

def main():
    init_db()

    print("\nScenario A: find_books (title contains 'Clean')")
    print(find_books({"q": "Clean", "by": "title"}))

    print("\nScenario B: restock_book isbn=002 qty=10")
    print(restock_book({"isbn": "002", "qty": 10}))

    print("\nScenario C: update_price isbn=002 price=33.5")
    print(update_price({"isbn": "002", "price": 33.5}))

    print("\nScenario D: create_order customer_id=2 buys 3 of isbn=000")
    order_res = create_order({"customer_id": 2, "items": [{"isbn": "000", "qty": 3}]})
    print(order_res)

    print("\nScenario E: order_status for the new order")
    new_order_id = order_res["order_id"]
    print(order_status({"order_id": new_order_id}))

    print("\nScenario F: inventory_summary (low stock)")
    print(inventory_summary())

if __name__ == "__main__":
    main()