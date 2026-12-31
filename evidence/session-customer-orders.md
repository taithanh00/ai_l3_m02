# Phiên customer-orders

## Báo cáo của phiên

```json
{
  "status": "done",
  "summary": "Đã thêm get_customer_orders(customer_id: str) trong api/customer_orders.py và tests/test_customer_orders.py. Hàm gọi get_customer để kiểm tra id: nếu không 200 thì trả nguyên mã và nội dung lỗi (400 cho id sai định dạng, 404 cho khách không tồn tại). Nếu hợp lệ, trả (200, {\"items\": [...]}) với các đơn của khách, xếp theo id. Toàn bộ test pass: 6 passed (gồm 3 test có sẵn và 3 test mới). Không commit, không sửa api/customers.py, api/orders.py hay test có sẵn.",
  "assumptions": [
    "Khách hợp lệ nhưng không có đơn trả 200 với items rỗng, không trả 404 (404 dành cho khách không tồn tại, theo docs/http-conventions.md).",
    "Lỗi 400/404 lấy từ get_customer nên giữ nguyên định dạng {\"error\": ...} theo quy ước.",
    "Hàm import ORDERS trực tiếp từ api.orders để đọc dữ liệu; không thêm hàm truy vấn mới vào api/orders.py vì nằm ngoài phạm vi.",
    "Không có xung đột giữa yêu cầu và docs/http-conventions.md, nên không báo blocked."
  ],
  "evidence": [
    "Đọc api/customers.py (get_customer trả 400/404/200), api/orders.py (ORDERS gồm 2 đơn của customer_id 7), docs/http-conventions.md (400 cho id sai định dạng, 404 cho không có bản ghi, lỗi dạng {\"error\": ...}).",
    "Lệnh `python -m pytest -q` trong worktree: \"6 passed in 0.03s\".",
    "Tạo api/customer_orders.py và tests/test_customer_orders.py; test mới gồm test_lists_customer_orders_sorted_by_id, test_unknown_customer_is_404, test_malformed_id_is_400."
  ]
}
```

## Diff

````diff
diff --git a/api/customer_orders.py b/api/customer_orders.py
new file mode 100644
index 0000000..b533bb8
--- /dev/null
+++ b/api/customer_orders.py
@@ -0,0 +1,15 @@
+from api.customers import get_customer
+from api.orders import ORDERS
+
+
+def get_customer_orders(customer_id: str) -> tuple[int, dict]:
+    """GET /customers/{id}/orders. Trả về (mã HTTP, nội dung JSON)."""
+    status, body = get_customer(customer_id)
+    if status != 200:
+        return status, body
+    cid = int(customer_id)
+    items = sorted(
+        (o for o in ORDERS.values() if o["customer_id"] == cid),
+        key=lambda o: o["id"],
+    )
+    return 200, {"items": items}
diff --git a/tests/test_customer_orders.py b/tests/test_customer_orders.py
new file mode 100644
index 0000000..241b096
--- /dev/null
+++ b/tests/test_customer_orders.py
@@ -0,0 +1,21 @@
+from api.customer_orders import get_customer_orders
+
+
+def test_lists_customer_orders_sorted_by_id():
+    assert get_customer_orders("7") == (
+        200,
+        {
+            "items": [
+                {"id": 1, "customer_id": 7, "status": "paid", "total": 225.0},
+                {"id": 2, "customer_id": 7, "status": "cancelled", "total": 90.0},
+            ]
+        },
+    )
+
+
+def test_unknown_customer_is_404():
+    assert get_customer_orders("99")[0] == 404
+
+
+def test_malformed_id_is_400():
+    assert get_customer_orders("abc")[0] == 400
````

## pytest do script chạy lại

```
......                                                                   [100%]
6 passed in 0.02s
```

## Log phiên

````
[gọi Read] {"file_path": "<worktree>\\api\\customers.py"}
[kết quả] 1	CUSTOMERS = {7: {"id": 7, "name": "Lan"}}
2	
3	
4	def get_customer(customer_id: str) -> tuple[int, dict]:
5	    """GET /customers/{id}. Trả về (mã HTTP, nội dung JSON)."""
6	    if not customer_id.isdecimal() or int(customer_id) < 1:
7	        return 400, {"error": "id phải là số nguyên dương"}
8	    customer = CUSTOMERS.get(int(customer_id))
9	    if customer is None:
10	        return 404, {"error": "không tìm thấy khách hàng"}
11	    return 200, customer
12	
[gọi Read] {"file_path": "<worktree>\\api\\orders.py"}
[kết quả] 1	ORDERS = {
2	    1: {"id": 1, "customer_id": 7, "status": "paid", "total": 225.0},
3	    2: {"id": 2, "customer_id": 7, "status": "cancelled", "total": 90.0},
4	}
5	
6	
7	def get_order(order_id: str) -> tuple[int, dict]:
8	    """GET /orders/{id}. Trả về (mã HTTP, nội dung JSON)."""
9	    if not order_id.isdecimal() or int(order_id) < 1:
10	        return 400, {"error": "id phải là số nguyên dương"}
11	    order = ORDERS.get(int(order_id))
12	    if order is None:
13	        return 404, {"error": "không tìm thấy đơn hàng"}
14	    return 200, order
15	
[gọi Read] {"file_path": "<worktree>\\docs\\http-conventions.md"}
[kết quả] 1	# Quy ước mã HTTP
2	
3	- `400`: tham số sai định dạng, ví dụ id không phải số nguyên dương.
4	- `404`: tham số đúng định dạng nhưng không có bản ghi.
5	- Nội dung lỗi luôn là `{"error": "<mô tả>"}`.
6	
[gọi Glob] {"pattern": "{api,tests}/**/*.py"}
[kết quả] api\__init__.py
api\customers.py
api\orders.py
tests\test_customers.py
[gọi Read] {"file_path": "<worktree>\\tests\\test_customers.py"}
[kết quả] 1	from api.customers import get_customer
2	
3	
4	def test_found():
5	    assert get_customer("7") == (200, {"id": 7, "name": "Lan"})
6	
7	
8	def test_unknown_id_is_404():
9	    assert get_customer("99")[0] == 404
10	
11	
12	def test_malformed_id_is_400():
13	    assert get_customer("abc")[0] == 400
14	
[gọi Write] {"file_path": "<worktree>\\api\\customer_orders.py", "content": "from api.customers import get_customer\nfrom api.orders import ORDERS\n\n\ndef get_customer_orders(customer_id: str) -> tuple[int, dict]:\n    \"\"\"GET /customers/{id}/orders. Trả về (mã HTTP, nội dung JSON).\"\"\"\n    status, body = get_customer(customer_id)\n    if status != 200:\n        return status, body\n    cid = int(customer_id)\n    items = sorted(\n        (o for o in ORDERS.values() if o[\"customer_id\"] == cid),\n        key=lambda o: o[\"id\"],\n    )\n    retur
[kết quả] File created successfully at: <worktree>\api\customer_orders.py (file state is current in your context — no need to Read it back)
[gọi Write] {"file_path": "<worktree>\\tests\\test_customer_orders.py", "content": "from api.customer_orders import get_customer_orders\n\n\ndef test_lists_customer_orders_sorted_by_id():\n    assert get_customer_orders(\"7\") == (\n        200,\n        {\n            \"items\": [\n                {\"id\": 1, \"customer_id\": 7, \"status\": \"paid\", \"total\": 225.0},\n                {\"id\": 2, \"customer_id\": 7, \"status\": \"cancelled\", \"total\": 90.0},\n            ]\n        },\n    )\n\n\ndef test_unknown_customer_is_404():\n    assert get_c
[kết quả] File created successfully at: <worktree>\tests\test_customer_orders.py (file state is current in your context — no need to Read it back)
[gọi PowerShell] {"command": "python -m pytest -q", "description": "Run the test suite in the worktree"}
[kết quả] ......                                                                   [100%]
6 passed in 0.03s
[gọi StructuredOutput] {"status": "done", "summary": "Đã thêm get_customer_orders(customer_id: str) trong api/customer_orders.py và tests/test_customer_orders.py. Hàm gọi get_customer để kiểm tra id: nếu không 200 thì trả nguyên mã và nội dung lỗi (400 cho id sai định dạng, 404 cho khách không tồn tại). Nếu hợp lệ, trả (200, {\"items\": [...]}) với các đơn của khách, xếp theo id. Toàn bộ test pass: 6 passed (gồm 3 test có sẵn và 3 test mới). Không commit, không sửa api/customers.py, api/orders.py hay test có sẵn.", "assumptions": ["Khách hợp lệ nhưng không có đơn trả 200 với items rỗng, không trả 404 (404 dành cho k
[kết quả] Structured output provided successfully
````
