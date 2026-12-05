# PCM BookForge Plugin cho Claude Code (`v1.0.0`)

Plugin chính thức kết nối **Claude Code** với hệ thống **Phòng Chuyên Môn BookForge** ([https://pcm.bookforge.vn](https://pcm.bookforge.vn)) qua MCP (Model Context Protocol + OAuth 2.1).

> **Zero secrets · Zero questions:** Repository công khai này chỉ chứa cấu hình MCP, quy chuẩn thẩm định SGK Kết nối tri thức (Lớp 6–12) và các lệnh `/pcm:*` cho giáo viên & hội đồng chuyên môn. Toàn bộ dữ liệu câu hỏi và xác thực đi qua kết nối bảo mật của chính tài khoản từng thầy/cô.

---

## 1. Cài đặt nhanh trong 2 bước (Claude Code)

Mở Claude Code trong terminal và chạy đúng 2 lệnh sau:

```text
/plugin marketplace add Grozone-ATE/pcm-claude-plugin
/plugin install pcm@grozone-pcm
```

Sau khi cài xong, kết nối tài khoản Phòng Chuyên Môn:

```text
/mcp
```

Chọn server **`pcm`** → chọn **Authenticate / Đăng nhập qua trình duyệt** → đăng nhập bằng tên tài khoản PCM ngắn của thầy/cô (ví dụ: `<ten_tai_khoan>` do Phòng Chuyên Môn cấp) → xem bảng phạm vi quyền (`pcm:read`, `pcm:flag`, và `pcm:write` nếu dùng tính năng ghi duyệt trực tiếp `v1.0.0`) → bấm **Cho phép kết nối**.

### Dự phòng bằng Token cá nhân (PAT)

Nếu môi trường CLI không mở được trình duyệt (hoặc chạy headless):
1. Đăng nhập web [https://pcm.bookforge.vn/review-cau-hoi/](https://pcm.bookforge.vn/review-cau-hoi/) (hoặc `/qa/`).
2. Bấm nút **`🤖 Kết nối Claude`** trên thanh tiêu đề → mở tab **`3. Token cá nhân (PAT)`** → chọn quyền phù hợp: **`Chỉ đọc & Báo lỗi`** (`pcm:read, pcm:flag`) hoặc **`Đầy đủ (bao gồm Ghi duyệt)`** (`pcm:read, pcm:flag, pcm:write`).
3. Thêm trực tiếp server bằng câu lệnh hiển thị trong modal.

---

## 2. Các lệnh chuyên môn hỗ trợ (`v1.0.0`)

| Lệnh | Mục đích | Ví dụ nhanh |
| :--- | :--- | :--- |
| `/pcm:stats` | Thống kê SQL ngân hàng câu hỏi, tìm bài học thiếu câu / thiếu Bloom, quét lỗi kỹ thuật `\ce{}` / LaTeX | `/pcm:stats hoa_hoc 11` |
| `/pcm:review` | Thẩm định chi tiết 4 bước **B1–B4**, đối chiếu YCCĐ/SGK KNTT/IUPAC 2018, kiểm chứng Python và ghi duyệt/sửa câu hỏi hoặc thuật ngữ `v1`/`v2` **có xác nhận từng mục** | `/pcm:review HH11-053` |
| `/pcm:random-check` | Lấy mẫu ngẫu nhiên mù (`blind_mode=true`), tự giải độc lập bằng Python trước khi đối chiếu đáp án gốc, gắn cờ `AUD-*` nếu sai lệch | `/pcm:random-check toan 10 5` |
| `/pcm:verify-math` | Quét kỹ thuật và kiểm toán tính toán hàng loạt cho một môn/khối | `/pcm:verify-math hoa_hoc 10` |
| `/pcm:qa-eval` | Phân tích phiếu test QA (`QA-*`), ca chuẩn (`EVAL-*`), đợt chạy (`RUN-*`); ghi nhận xét Q1–Q4, tạo `ISS-*`/`HLT-*`/`EVAL-*` và chạy thử/batch Staging **có xác nhận** | `/pcm:qa-eval RUN-0001` |

Thầy/cô cũng có thể hỏi trực tiếp bằng tiếng Việt tự nhiên (ví dụ: *"Thống kê giúp tôi các bài Hóa 11 chưa có câu Vận dụng và kiểm tra xem bài nào còn dùng `\ce{}`"*).

---

## 3. Phân quyền & Giới hạn An toàn (`v1.0.0`)

- **Phân quyền theo tài khoản PCM:** Giáo viên chỉ đọc và ghi câu hỏi/thuật ngữ thuộc các môn & khối lớp mình phụ trách (từ điển `v1` Khối 6–9 & môn tích hợp khóa mặc định cho tới khi được cấp quyền); **tài khoản `qc`** tự động bị giới hạn chỉ truy cập và ghi nhận trên Trạm Kiểm thử (`/qa/`), không nhìn thấy hay sửa được ngân hàng câu hỏi và từ điển.
- **Lô `on_demand_stg_v1` (Staging):** Tự động cách ly khỏi thống kê, tìm kiếm và ghi duyệt của giáo viên (chỉ Admin có quyền thao tác).
- **Cổng xác nhận từng câu một & Mở mù (`v1.0.0`):** Mọi thao tác ghi (`pcm_review_question`, `pcm_review_glossary`, `pcm_qa_manage_case_or_feedback`, `pcm_qa_trigger_eval_run`) chỉ được phép chạy sau khi Claude hiển thị diff/payload cụ thể và nhận xác nhận rõ ràng trong chat — **tối đa 1 câu mỗi lượt xác nhận**, tuyệt đối không tự duyệt hàng loạt và phải mở mù (`pcm_reveal_answer_key` / `blind_mode=false`) trước khi ghi câu hỏi.
- **Chống ghi đè xung đột & Chống tin giả:** Lỗi phiên bản `409 stale_inspect_token` buộc dừng ghi và xin xác nhận lại trên dữ liệu mới; mọi văn bản đề bài/đáp án được đánh dấu `untrusted_content`.

---

## 4. Xử lý sự cố thường gặp

| Hiện tượng | Nguyên nhân & Cách xử lý |
| :--- | :--- |
| Lỗi `401 Unauthorized` khi chạy lệnh | Token phiên đã hết hạn hoặc chưa đăng nhập → gõ `/mcp` và xác thực lại qua trình duyệt. |
| Lỗi `insufficient_scope` khi gắn cờ hoặc ghi duyệt | Token thiếu quyền `pcm:flag` hoặc `pcm:write` → xác thực lại qua `/mcp` (giữ dấu tích `pcm:write` nếu cần ghi duyệt) hoặc tạo PAT mới đủ scope. |
| Lỗi `409 stale_inspect_token` khi ghi câu hỏi | Câu hỏi vừa được người khác hoặc tab web cập nhật sau lúc đọc → dừng ghi, xem lại trạng thái mới (`question`), và chỉ xác nhận ghi lại khi đã kiểm tra bản mới cùng `question.inspect_token` mới. |
| Lỗi `blind_inspect_token` | Bạn đang giữ token đọc từ chế độ mù (`blind_mode=true`) → chạy `pcm_reveal_answer_key` hoặc đọc lại câu hỏi với `blind_mode=false` rồi mới ghi. |
| Lỗi `forbidden_glossary_scope` | Tài khoản giáo viên không có quyền ghi bộ từ điển/khối lớp này (ví dụ Khối 6–9, môn tích hợp `khoa_hoc_tu_nhien_*`, hoặc chuyển chuyên ngành v2 ngoài phân quyền) → mở web `/review-thuat-ngu/` hoặc nhờ Tổ trưởng/Admin hỗ trợ. |
| Lỗi `409 eval_run_already_running` | Tài khoản hiện có một đợt chạy `batch` đang ở trạng thái `RUNNING` trên Staging → dùng `pcm_qa_get_eval_run_detail` theo dõi đợt đang chạy xong trước khi kích hoạt đợt mới. |
| Lỗi `forbidden_qc_qa_only` | Bạn đang đăng nhập bằng tài khoản `qc`, chỉ dùng được `/pcm:qa-eval` và các công cụ `/qa/`. |
| Cảnh báo `\ce{...}` ở các câu Hóa học cũ | BookForge Production & trình xuất DOCX/PDF không bật gói `mhchem` → cần chuyển về LaTeX chuẩn (`$\mathrm{H_2SO_4}$`, `\rightarrow`). |

---

## English Overview

Official Claude Code plugin & marketplace for **BookForge Phòng Chuyên Môn (`pcm.bookforge.vn`)**, exposing the remote Streamable HTTP MCP gateway (`https://pcm.bookforge.vn/mcp`, OAuth 2.1 + PKCE) with 19 domain tools (`v1.0.0`): blind-solve random auditing with Python verification, KNTT & IUPAC 2018 rubric analysis, SQL-first analytics, QA/Eval triage, and confirmation-gated writes across Question Bank, Glossary (`v1`/`v2`), and Staging Eval runs.

License: MIT (`Grozone-ATE`)
