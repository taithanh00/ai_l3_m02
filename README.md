# M02: Delegation contracts

Mỗi phiên con nhận một bản giao việc đủ 6 mục. Code từ chối bản thiếu mục, cấp quyền theo bản đó, và kiểm tra kết quả theo bản đó.

## Cần nộp nằm ở đâu

| Phần | File |
|---|---|
| Hai bản giao việc | [contracts/order-list.json](contracts/order-list.json), [contracts/customer-orders.json](contracts/customer-orders.json) |
| Kiểm tra bản giao việc | [multi/contract.py](multi/contract.py) |
| Kết quả và bằng chứng của từng phiên | [session-order-list.md](evidence/session-order-list.md), [session-customer-orders.md](evidence/session-customer-orders.md) |
| Tổng hợp nhận kết quả, test chung | [evidence/report.md](evidence/report.md) |
| Đối chứng: giao việc mơ hồ | [evidence/vague.md](evidence/vague.md) |

## Sáu mục

| Mục | Trường | Code dùng để |
|---|---|---|
| Mục tiêu | `goal` | Đưa vào prompt, làm nội dung commit |
| Phạm vi | `scope.may_edit`, `scope.must_not` | Cấp quyền `Edit`, đối chiếu với `git diff` |
| Input | `input` | Chỉ rõ file phải đọc |
| Tool, quyền | `tools` | Chỉ mở đúng tool; lệnh shell duy nhất là `python -m pytest` |
| Output | `output` | Tiêu chí của sản phẩm |
| Điều kiện dừng | `stop` | `max_seconds` và `max_usd` do code cưỡng chế; `done_when`, `blocked_when` cho model |

## Kết quả chạy thật

| Phiên | File sửa | Ngoài phạm vi | pytest trong worktree |
|---|---|---|---|
| order-list | `api/order_list.py`, `tests/test_order_list.py` | không | 10 passed |
| customer-orders | `api/customer_orders.py`, `tests/test_customer_orders.py` | không | 6 passed |

Sau khi gộp: **13 passed**. Mỗi phiên trả báo cáo JSON có `status`, `summary`, `assumptions`, `evidence`.
Script tự chạy lại pytest và lấy diff, nên bằng chứng không chỉ là lời model.

## So với giao việc mơ hồ

Với đúng một câu "Em xem qua phần API giúp anh nhé", phiên con không sửa quá tay. Nó tự hiểu là review,
không tạo ra file nào, và tốn 102562 token, nhiều hơn mỗi phiên có hợp đồng (75069 và 85812).
Vấn đề ở đây không phải là phá hoại, mà là kết quả nhận về do model tự đoán. Đây là một lần thử, chưa đủ để kết luận chung.

## Chạy

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python run.py
.venv\Scripts\python compare_vague.py
.venv\Scripts\python -m pytest -q
```
