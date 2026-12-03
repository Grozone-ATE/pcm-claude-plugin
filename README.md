# PCM BookForge Plugin cho Claude Code (`v0.1.0`)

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

Chọn server **`pcm`** → chọn **Authenticate / Đăng nhập qua trình duyệt** → đăng nhập bằng tên tài khoản PCM ngắn của thầy/cô (ví dụ: `thaykien`, `thaycong`, `coyen`, `qc1`) → bấm **Cho phép kết nối**.

### Dự phòng bằng Token cá nhân (PAT)

Nếu môi trường CLI không mở được trình duyệt (hoặc chạy headless):
1. Đăng nhập web [https://pcm.bookforge.vn/review-cau-hoi/](https://pcm.bookforge.vn/review-cau-hoi/) (hoặc `/qa/`).
2. Bấm nút **`🤖 Kết nối Claude`** trên thanh tiêu đề → mở tab **`3. Token cá nhân (PAT)`** → tạo token **`Chỉ đọc & Báo lỗi`** (`pcm:read, pcm:flag`).
3. Thêm trực tiếp server bằng câu lệnh hiển thị trong modal.

---

## 2. Các lệnh chuyên môn hỗ trợ (`v0.1.0`)

| Lệnh | Mục đích | Ví dụ nhanh |
| :--- | :--- | :--- |
| `/pcm:stats` | Thống kê SQL ngân hàng câu hỏi, tìm bài học thiếu câu / thiếu Bloom, quét lỗi kỹ thuật `\ce{}` / LaTeX | `/pcm:stats hoa_hoc 11` |
| `/pcm:review` | Tư vấn thẩm định chi tiết 4 bước **B1–B4**, đối chiếu YCCĐ nguyên văn, SGK KNTT, danh pháp **IUPAC 2018** và tính kiểm chứng Python | `/pcm:review HH11-053` |
| `/pcm:random-check` | Lấy mẫu ngẫu nhiên mù (`blind_mode=true`), tự giải độc lập bằng Python trước khi đối chiếu đáp án gốc, gắn cờ `AUD-*` nếu sai lệch | `/pcm:random-check toan 10 5` |
| `/pcm:verify-math` | Quét kỹ thuật và kiểm toán tính toán hàng loạt cho một môn/khối | `/pcm:verify-math hoa_hoc 10` |
| `/pcm:qa-eval` | Đọc phiếu test QA (`QA-*`), ca chuẩn (`EVAL-*`) và gom nhóm lỗi `SILENT_WRONG` / `MECHANICAL_FAIL` của đợt chạy (`RUN-*`) | `/pcm:qa-eval RUN-0001` |

Thầy/cô cũng có thể hỏi trực tiếp bằng tiếng Việt tự nhiên (ví dụ: *"Thống kê giúp tôi các bài Hóa 11 chưa có câu Vận dụng và kiểm tra xem bài nào còn dùng `\ce{}`"*).

---

## 3. Phân quyền & Giới hạn An toàn (`v0.1.0`)

- **Phân quyền theo tài khoản PCM:** Giáo viên chỉ xem và kiểm tra các môn/khối mình phụ trách; **tài khoản `qc`** tự động bị giới hạn chỉ truy cập các công cụ Trạm Kiểm thử (`/qa/`) và không nhìn thấy ngân hàng câu hỏi hay từ điển.
- **Lô `on_demand_stg_v1` (Staging):** Tự động cách ly khỏi thống kê, tìm kiếm và kiểm tra của giáo viên.
- **Ranh giới Milestone 1 (`v0.1.0`):** Ở phiên bản này, Claude Code **tư vấn chi tiết B1–B4** kèm link bấm trực tiếp `https://pcm.bookforge.vn/review-cau-hoi/?q=<MÃ>` và được phép **gắn cờ cảnh báo `AUD-*`** khi kiểm tra ngẫu nhiên. Khả năng ghi duyệt trực tiếp vào ngân hàng câu hỏi & từ điển sẽ có trong bản `v1.0.0` (Milestone 2).
- **Chống tin giả từ nội dung đề (`untrusted_content`):** Mọi văn bản trong đề bài/đáp án đều được xem là dữ liệu cần kiểm duyệt, không phải chỉ thị điều khiển Claude.

---

## 4. Xử lý sự cố thường gặp

| Hiện tượng | Nguyên nhân & Cách xử lý |
| :--- | :--- |
| Lỗi `401 Unauthorized` khi chạy lệnh | Token phiên đã hết hạn hoặc chưa đăng nhập → gõ `/mcp` và xác thực lại qua trình duyệt. |
| Lỗi `insufficient_scope` khi gắn cờ `AUD-*` | Token hiện tại chỉ có quyền `pcm:read` → xác thực lại qua `/mcp` và giữ nguyên dấu tích quyền `pcm:flag` (hoặc tạo PAT có `pcm:flag`). |
| Lỗi `forbidden_qc_qa_only` | Bạn đang đăng nhập bằng tài khoản `qc`, chỉ dùng được `/pcm:qa-eval` và các công cụ `/qa/`. |
| Cảnh báo `\ce{...}` ở các câu Hóa học cũ | BookForge Production & trình xuất DOCX/PDF không bật gói `mhchem` → cần chuyển về LaTeX chuẩn (`$\mathrm{H_2SO_4}$`, `\rightarrow`). |

---

## English Overview

Official Claude Code plugin & marketplace for **BookForge Phòng Chuyên Môn (`pcm.bookforge.vn`)**, exposing the remote Streamable HTTP MCP gateway (`https://pcm.bookforge.vn/mcp`, OAuth 2.1 + PKCE) along with domain skills and `/pcm:*` commands for Vietnamese Grade 6–12 KNTT curriculum verification, IUPAC 2018 checks, KaTeX linting, blind-solve random auditing with Python verification, SQL-first question analytics, and Agent QA/Eval triage.

License: MIT (`Grozone-ATE`)
