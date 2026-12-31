ORDERS = {
    1: {"id": 1, "customer_id": 7, "status": "paid", "total": 225.0},
    2: {"id": 2, "customer_id": 7, "status": "cancelled", "total": 90.0},
}


def get_order(order_id: str) -> tuple[int, dict]:
    """GET /orders/{id}. Trả về (mã HTTP, nội dung JSON)."""
    if not order_id.isdecimal() or int(order_id) < 1:
        return 400, {"error": "id phải là số nguyên dương"}
    order = ORDERS.get(int(order_id))
    if order is None:
        return 404, {"error": "không tìm thấy đơn hàng"}
    return 200, order
