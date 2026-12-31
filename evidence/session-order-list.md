# Phiên order-list

## Báo cáo của phiên

```json
{
  "status": "done",
  "summary": "Đã thêm list_orders(status: str | None = None) trong api/order_list.py và tests/test_order_list.py. status None trả mọi đơn; 'paid' hoặc 'cancelled' lọc theo trạng thái; giá trị khác (kể cả chuỗi rỗng và 'PAID') trả 400 với body {\"error\": ...}. Thành công trả (200, {\"items\": [...]}) xếp theo id. Toàn bộ test pass (10 passed). Không commit, không sửa api/orders.py, không đổi ORDERS, không sửa test có sẵn.",
  "assumptions": [
    "Hàm list_orders đóng vai endpoint GET /orders?status=...; repo không có router HTTP nên chỉ triển khai ở mức hàm.",
    "So khớp status phân biệt hoa thường (PAID không hợp lệ), vì bản giao chỉ liệt kê 'paid' và 'cancelled'.",
    "status='' (chuỗi rỗng) được coi là giá trị không hợp lệ và trả 400, không coi như None.",
    "Quy ước docs/http-conventions.md (400 cho tham số sai, body lỗi {\"error\": ...}) được áp dụng; không thấy xung đột với bản giao nên không báo blocked."
  ],
  "evidence": [
    "Đọc api/orders.py: ORDERS gồm id 1 (paid) và id 2 (cancelled); get_order trả 400/404 theo cùng quy ước.",
    "Đọc docs/http-conventions.md: 400 cho tham số sai định dạng; nội dung lỗi luôn là {\"error\": \"<mô tả>\"}.",
    "Chạy `python -m pytest -q` trong wt-order-list: kết quả '10 passed in 0.03s' (7 test mới trong tests/test_order_list.py, 3 test có sẵn trong tests/test_customers.py)."
  ]
}
```

## Diff

````diff
diff --git a/api/order_list.py b/api/order_list.py
new file mode 100644
index 0000000..d2752d5
--- /dev/null
+++ b/api/order_list.py
@@ -0,0 +1,19 @@
+from api.orders import ORDERS
+
+ALLOWED_STATUSES = ("paid", "cancelled")
+
+
+def list_orders(status: str | None = None) -> tuple[int, dict]:
+    """GET /orders?status=... Trả về (mã HTTP, {"items": [...]}) xếp theo id.
+
+    status None: trả mọi đơn. status khác None phải là 'paid' hoặc 'cancelled',
+    giá trị khác trả 400.
+    """
+    if status is not None and status not in ALLOWED_STATUSES:
+        return 400, {"error": "status phải là paid hoặc cancelled"}
+    items = [
+        order
+        for _, order in sorted(ORDERS.items())
+        if status is None or order["status"] == status
+    ]
+    return 200, {"items": items}
diff --git a/tests/test_order_list.py b/tests/test_order_list.py
new file mode 100644
index 0000000..dc5b281
--- /dev/null
+++ b/tests/test_order_list.py
@@ -0,0 +1,39 @@
+from api.order_list import list_orders
+
+
+def test_no_status_returns_all_sorted_by_id():
+    code, body = list_orders()
+    assert code == 200
+    assert [o["id"] for o in body["items"]] == [1, 2]
+
+
+def test_none_status_explicit_returns_all():
+    assert list_orders(None) == list_orders()
+
+
+def test_filter_paid():
+    code, body = list_orders("paid")
+    assert code == 200
+    assert [o["id"] for o in body["items"]] == [1]
+    assert all(o["status"] == "paid" for o in body["items"])
+
+
+def test_filter_cancelled():
+    code, body = list_orders("cancelled")
+    assert code == 200
+    assert [o["id"] for o in body["items"]] == [2]
+    assert all(o["status"] == "cancelled" for o in body["items"])
+
+
+def test_invalid_status_is_400():
+    code, body = list_orders("shipped")
+    assert code == 400
+    assert "error" in body
+
+
+def test_empty_string_status_is_400():
+    assert list_orders("")[0] == 400
+
+
+def test_status_is_case_sensitive():
+    assert list_orders("PAID")[0] == 400
````

## pytest do script chạy lại

```
..........                                                               [100%]
10 passed in 0.02s
```

## Log phiên

````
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
[gọi Glob] {"pattern": "**/*", "path": "<worktree>"}
[kết quả] .git
.gitignore
api\customers.py
api\orders.py
api\__init__.py
docs\http-conventions.md
pytest.ini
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
[gọi Read] {"file_path": "<worktree>\\pytest.ini"}
[kết quả] 1	[pytest]
2	testpaths = tests
3	pythonpath = .
4	
[gọi Write] {"file_path": "<worktree>\\api\\order_list.py", "content": "from api.orders import ORDERS\n\nALLOWED_STATUSES = (\"paid\", \"cancelled\")\n\n\ndef list_orders(status: str | None = None) -> tuple[int, dict]:\n    \"\"\"GET /orders?status=... Trả về (mã HTTP, {\"items\": [...]}) xếp theo id.\n\n    status None: trả mọi đơn. status khác None phải là 'paid' hoặc 'cancelled',\n    giá trị khác trả 400.\n    \"\"\"\n    if status is not None and status not in ALLOWED_STATUSES:\n        return 400, {\"error\": \"status phải là paid hoặc cancelled\"}\n  
[kết quả] File created successfully at: <worktree>\api\order_list.py (file state is current in your context — no need to Read it back)
[gọi Write] {"file_path": "<worktree>\\tests\\test_order_list.py", "content": "from api.order_list import list_orders\n\n\ndef test_no_status_returns_all_sorted_by_id():\n    code, body = list_orders()\n    assert code == 200\n    assert [o[\"id\"] for o in body[\"items\"]] == [1, 2]\n\n\ndef test_none_status_explicit_returns_all():\n    assert list_orders(None) == list_orders()\n\n\ndef test_filter_paid():\n    code, body = list_orders(\"paid\")\n    assert code == 200\n    assert [o[\"id\"] for o in body[\"items\"]] == [1]\n    assert all(o[\"status\"] == 
[gọi PowerShell] {"command": "python -m pytest -q", "description": "Run the full test suite"}
[kết quả] File created successfully at: <worktree>\tests\test_order_list.py (file state is current in your context — no need to Read it back)
[kết quả] ..........                                                               [100%]
10 passed in 0.03s
[gọi StructuredOutput] {"__unparsedToolInput": {"raw": "{\"status\": \"done\", \"summary\": \"Đã thêm list_orders(status: str | None = None) trong api/order_list.py và tests/test_order_list.py. status None trả mọi đơn; 'paid' hoặc 'cancelled' lọc theo trạng thái; giá trị khác (kể cả chuỗi rỗng và 'PAID') trả 400 với {\\\"error\\\": ...}. Thành công trả (200, {\\\"items\\\": [...]}) xếp theo id. Toàn bộ test pass (10 passed). Không commit, không sửa api/orders.py, không đổi ORDERS, không sửa test có sẵn.\", \"assumptions\": [\"Hàm list_orders đóng vai endpoint GET /orders?status=...; không có router HTTP trong repo n
[LỖI] <tool_use_error>InputValidationError: StructuredOutput was called with input that could not be parsed as JSON.
You sent (first 200 of 1353 bytes): {"status": "done", "summary": "Đã thêm list_orders(status: str | None = None) trong api/order_list.py và tests/test_order_list.py. status None trả mọi đơn; 'paid' hoặc 'cancelled' lọc theo trạng thái;
Common causes: unescaped backslashes in file paths (use / or \\), unescaped control characters, or truncated output. Retry with valid JSON.</tool_use_error>
[gọi StructuredOutput] {"status": "done", "summary": "Đã thêm list_orders(status: str | None = None) trong api/order_list.py và tests/test_order_list.py. status None trả mọi đơn; 'paid' hoặc 'cancelled' lọc theo trạng thái; giá trị khác (kể cả chuỗi rỗng và 'PAID') trả 400 với body {\"error\": ...}. Thành công trả (200, {\"items\": [...]}) xếp theo id. Toàn bộ test pass (10 passed). Không commit, không sửa api/orders.py, không đổi ORDERS, không sửa test có sẵn.", "assumptions": ["Hàm list_orders đóng vai endpoint GET /orders?status=...; repo không có router HTTP nên chỉ triển khai ở mức hàm.", "So khớp status phân b
[kết quả] Structured output provided successfully
````
