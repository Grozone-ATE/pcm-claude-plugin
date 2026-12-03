# Bảng Tham Chiếu Chuẩn Hóa PCM BookForge

Dùng bảng này khi tra cứu mã môn, tiền tố `display_code`, mức độ nhận thức Bloom và trạng thái Tier/Checklist. **Tuyệt đối không tự bịa mã mới.**

## 1. 12 Môn học chuẩn & tiền tố `display_code`

| `subject_code` | Bí danh chấp nhận | Tên hiển thị | Tiền tố `display_code` |
| :--- | :--- | :--- | :---: |
| `toan` | — | Toán | `TO` (`TO10-001`) |
| `vat_ly` | `vat_li` | Vật lí | `VL` (`VL11-001`) |
| `hoa_hoc` | — | Hóa học | `HH` (`HH10-089`) |
| `sinh_hoc` | — | Sinh học | `SH` (`SH12-001`) |
| `tin_hoc` | — | Tin học | `TH` (`TH10-001`) |
| `lich_su` | — | Lịch sử | `LS` (`LS10-001`) |
| `dia_ly` | `dia_li` | Địa lí | `DL` (`DL10-001`) |
| `gdktpl` | — | Giáo dục Kinh tế và Pháp luật | `KT` (`KT10-001`) |
| `cong_nghe` | — | Công nghệ | `CN` (`CN10-001`) |
| `gdqpan` | `gdqp_an` | Giáo dục Quốc phòng và An ninh | `QP` (`QP10-001`) |
| `ngu_van` | — | Ngữ văn | `NV` (`NV10-001`) |
| `tieng_anh` | — | Tiếng Anh | `TA` (`TA10-001`) |

## 2. Thang Bloom 6 mức độ chuẩn hóa

| `bloom_level` | Nhãn tiếng Việt | Tiêu chí nhận diện nhanh |
| :--- | :--- | :--- |
| `nhan_biet` | Biết (Nhận biết) | Nhớ lại khái niệm, định nghĩa, công thức, sự kiện nguyên bản SGK. |
| `thong_hieu` | Hiểu (Thông hiểu) | Giải thích, so sánh, phân loại, chuyển đổi biểu diễn đơn giản. |
| `van_dung` | Vận dụng | Áp dụng công thức/quy tắc vào bài toán hoặc tình huống quen thuộc mới số liệu. |
| `phan_tich` | Phân tích | Tách thành phần, xác định quan hệ nhân–quả, phối hợp nhiều bước suy luận/tính toán. |
| `danh_gia` | Đánh giá | Phản biện, nhận định tính đúng/sai có căn cứ, chọn phương án tối ưu giữa nhiều tiêu chí. |
| `sang_tao` | Sáng tạo | Tổng hợp đa chiều để thiết kế phương án, mô hình hóa bài toán mới lạ. |

> **Cảnh báo:** `van_dung_cao` đã bị loại bỏ vĩnh viễn. Nếu thấy nhãn cũ hoặc lệch rõ ràng giữa câu hỏi với `bloom_level`, ghi rõ mức đúng trong đề xuất B2 (hoặc gắn cờ `bloom_mismatch`).

## 3. Cấp độ duyệt chuyên môn (PCM Tier, Catalog Tier & Checklist Stage)

| PCM `tier_code` | Khía cạnh đã đạt | Ý nghĩa trong Ngân hàng BookForge (`catalog_tier`) |
| :--- | :--- | :--- |
| `T0` | Chưa duyệt B1 hoặc bị từ chối | `T0 · Chưa duyệt` (`B0` hoặc `REJECTED`) |
| `T1` | B1 · Khung kiến thức (đúng Chương/Bài KNTT) | `T1 · Chuẩn hóa PCM (T1–T3)` |
| `T2` | B1 + B2 · Mức độ nhận thức Bloom | `T1 · Chuẩn hóa PCM (T1–T3)` |
| `T3` | B1 + B2 + B3 · Yêu cầu cần đạt (YCCĐ) | `T1 · Chuẩn hóa PCM (T1–T3)` |
| `T4` | B1–B4 · Nội dung chuyên môn (đề dẫn, 4 đáp án, lời giải) | `T2 · Đã duyệt Chuyên môn` *(hoặc `T3 · Hội đồng Thẩm định` khi đủ 2 chuyên gia độc lập + Chủ tịch Hội đồng)* |

- `on_demand_stg_v1`: lô dữ liệu Staging bị cách ly; chỉ tài khoản `admin` mới nhìn thấy khi cần đối soát nội bộ.

## 4. Liên kết trực tiếp (Deep-links)

- Câu hỏi: `https://pcm.bookforge.vn/review-cau-hoi/?q=<display_code>`
- Thuật ngữ: `https://pcm.bookforge.vn/review-thuat-ngu/?ver=<v1|v2>&q=<code_hoac_tu>`
- Phiếu test QA: `https://pcm.bookforge.vn/qa/#<ticket_code>`
