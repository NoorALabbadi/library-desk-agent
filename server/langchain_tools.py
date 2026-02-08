from typing import Any, Dict, List, Optional
from langchain_core.tools import tool
from .storage import save_tool_call
from . import tools as db_tools


def _log(session_id: str, name: str, args: Dict[str, Any], result: Any) -> Any:
    save_tool_call(session_id, name, args, result)
    return result


def build_tools(session_id: str):
    @tool
    def find_books(q: str, by: str = "title") -> List[Dict[str, Any]]:
        """
        Find books by title or author. Args: q (query), by ('title' or 'author').
        """
        args = {"q": q, "by": by}
        result = db_tools.find_books(args)
        return _log(session_id, "find_books", args, result)

    @tool
    def create_order(customer_id: int, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Create an order for a customer. Args: customer_id, items=[{isbn, qty}]. Reduces stock.
        """
        args = {"customer_id": customer_id, "items": items}
        result = db_tools.create_order(args)
        return _log(session_id, "create_order", args, result)

    @tool
    def restock_book(isbn: str, qty: int) -> Dict[str, Any]:
        """
        Restock a book by ISBN. Args: isbn, qty.
        """
        args = {"isbn": isbn, "qty": qty}
        result = db_tools.restock_book(args)
        return _log(session_id, "restock_book", args, result)

    @tool
    def update_price(isbn: str, price: float) -> Dict[str, Any]:
        """
        Update price for a book. Args: isbn, price.
        """
        args = {"isbn": isbn, "price": price}
        result = db_tools.update_price(args)
        return _log(session_id, "update_price", args, result)

    @tool
    def order_status(order_id: int) -> Dict[str, Any]:
        """
        Get order details and status. Args: order_id.
        """
        args = {"order_id": order_id}
        result = db_tools.order_status(args)
        return _log(session_id, "order_status", args, result)

    @tool
    def inventory_summary() -> Dict[str, Any]:
        """
        Get inventory summary and low-stock list.
        """
        args = {}
        result = db_tools.inventory_summary(args)
        return _log(session_id, "inventory_summary", args, result)

    return [find_books, create_order, restock_book, update_price, order_status, inventory_summary]