# Hướng dẫn nhanh: Kết nối Claude Code với Phòng Chuyên Môn (`pcm.bookforge.vn`)

Kết nối **Claude Code** với hệ thống Phòng Chuyên Môn để thống kê ngân hàng câu hỏi, kiểm tra ngẫu nhiên mù bằng Python, rà soát SGK/YCCĐ/IUPAC, và duyệt câu hỏi/thuật ngữ/QA an toàn theo đúng phân quyền tài khoản của thầy/cô.

---

## Cách 1 — Nhờ Claude Code tự cài giúp (Khuyên dùng)

Mở Claude Code và **dán nguyên đoạn dưới đây**, Claude sẽ tự chạy lệnh cài plugin và hướng dẫn thầy/cô các bước bấm còn lại:

```text
Hãy giúp tôi cài đặt và kiểm tra kết nối Phòng Chuyên Môn BookForge (pcm.bookforge.vn):
1. Chạy lần lượt 3 lệnh shell sau bằng công cụ của bạn:
   claude plugin marketplace add Grozone-ATE/pcm-claude-plugin
   claude plugin install pcm@grozone-pcm
   claude plugin list
2. Sau khi thấy plugin pcm@grozone-pcm đã cài xong, hãy nhắc tôi bằng tiếng Việt:
   - Đóng và mở lại Claude Code 1 lần để nạp lệnh mới.
   - Gõ /mcp -> chọn "pcm" -> đăng nhập trình duyệt bằng tên tài khoản PCM ngắn của tôi -> bấm "Cho phép kết nối".
   - Để test an toàn trước, giữ mặc định quyền pcm:read + pcm:flag (chỉ tích thêm pcm:write khi tôi muốn thử ghi duyệt từng câu có xác nhận).
3. Khi tôi báo đã đăng nhập xong, gọi `pcm_whoami` để xác nhận tài khoản và hướng dẫn tôi thử thống kê môn tôi phụ trách cùng 1 lượt kiểm tra ngẫu nhiên 3 câu.
```

---

## Cách 2 — Tự gõ 3 lệnh trực tiếp trong Claude Code

1. Thêm kho plugin PCM:
   `/plugin marketplace add Grozone-ATE/pcm-claude-plugin`
2. Cài đặt plugin *(thoát và mở lại Claude Code 1 lần nếu `/mcp` chưa hiện mục `pcm`)*:
   `/plugin install pcm@grozone-pcm`
3. Kết nối tài khoản PCM:
   `/mcp` → chọn **`pcm`** → **Authenticate** → đăng nhập bằng tên tài khoản ngắn của thầy/cô (vd: `<ten_tai_khoan>` do Phòng Chuyên Môn cấp) → bấm **Cho phép kết nối**.
   - Khuyên dùng lần đầu: giữ **`pcm:read` + `pcm:flag`** để test an toàn.
   - Khi muốn thử ghi duyệt trực tiếp có xác nhận: tích thêm **`pcm:write`**.

---

## Kịch bản test nhanh (5 phút)

Thử lần lượt từ chế độ chỉ đọc an toàn nhất đến ghi có xác nhận:

1. **Kiểm tra kết nối:** Gõ *"Kiểm tra tài khoản PCM của tôi"* (`pcm_whoami`).
2. **Thống kê & quét lỗi kỹ thuật (chỉ đọc):** `/pcm:stats hoa_hoc 11` *(thay bằng môn & khối của thầy/cô)*.
3. **Kiểm tra ngẫu nhiên mù (tự giải Python trước khi xem đáp án):** `/pcm:random-check toan 10 3`
4. **Thẩm định 1 câu & thử ghi có xác nhận *(nếu đã cấp `pcm:write`)*:** `/pcm:review HH11-053`
5. **Dành cho QC / test Agent Staging (`/qa/`):** `/pcm:qa-eval`

---

## 3 nguyên tắc an toàn

- **Đúng quyền như trên web:** Tài khoản nào chỉ thấy & thao tác đúng môn/khối được phân công; tài khoản `qc` chỉ thao tác trên `/qa/`.
- **Không tự ý sửa/duyệt hàng loạt:** Trước mọi thay đổi thật, Claude luôn hiện bảng đối chiếu và **chờ thầy/cô xác nhận từng câu một**.
- **Ngắt kết nối / Dùng Token (PAT) khi cần:** Mở `https://pcm.bookforge.vn/review-cau-hoi/` (hoặc `/qa/`) → bấm **`🤖 Kết nối Claude`** trên góc phải.

---

## Phản hồi nhanh gửi lại team sau khi test

1. Bước cài đặt và đăng nhập `/mcp` có mượt không?
2. Kết quả thống kê, kiểm tra ngẫu nhiên mù / đối chiếu YCCĐ có chính xác không?
3. Có lỗi nào xuất hiện hoặc điểm nào thấy khó thao tác không?
