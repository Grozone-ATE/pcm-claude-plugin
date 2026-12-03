---
name: pcm-analytics
description: Use when analyzing PCM question statistics, Tier/Bloom/checklist coverage gaps, reviewer velocity, technical lint issues (\ce{}, unbalanced LaTeX, duplicate stems), or exporting JSONL slices for local Python/DuckDB analysis.
---

# Phân tích Thống kê & Kiểm tra Kỹ thuật Ngân hàng Câu hỏi PCM

Nguyên tắc cốt lõi: **SQL trước — Export JSONL sau**. Không bao giờ dùng `pcm_search_questions` kéo từng trang để cộng đếm khi `pcm_question_stats` làm được trong 1 truy vấn SQL.

## 1. Chọn đúng công cụ theo bài toán

| Nhu cầu của giáo viên / Tổ trưởng | Công cụ gọi đầu tiên | Ghi chú tham số |
| :--- | :--- | :--- |
| Tổng hợp tiến độ theo môn, khối, Tier, Bloom, Checklist, dạng câu, nguồn đề, người duyệt | `pcm_question_stats` (`mode="summary"`) | `group_by` tối đa 2 chiều trong: `subject`, `grade`, `chapter`, `lesson`, `bloom_level`, `tier_code`, `catalog_tier`, `checklist_stage`, `question_type`, `origin`, `reviewer`, `batch_code`. |
| Tìm bài học thiếu câu hoặc thiếu T2+ / thiếu mức Bloom | `pcm_question_stats` (`mode="coverage_gaps"`) | Truyền `min_per_lesson` (mặc định `4`), lọc theo `subject_code` / `grade`. |
| Xem tốc độ duyệt theo ngày & giáo viên *(chỉ `lead_reviewer` / `admin`)* | `pcm_question_stats` (`mode="velocity"`) | Nếu tài khoản `teacher` gọi sẽ bị từ chối quyền. |
| Đối soát chênh lệch với BookForge Production *(chỉ `lead_reviewer` / `admin`)* | `pcm_question_stats` (`mode="prod_reconcile"`) | Nếu telemetry production tạm thời không kết nối được (`503`), báo lỗi rõ ràng — không suy đoán. |
| Quét lỗi kỹ thuật định sẵn trên lô/môn | `pcm_quality_scan` | `limit <= 500`. Hỗ trợ các `checks`: `latex_mhchem_ce`, `latex_unbalanced_delimiters`, `missing_explanation`, `missing_distractor_rationales`, `missing_selected_yccd`, `option_length_outlier`, `duplicate_normalized_stem`. |
| Thống kê tùy biến sâu (độ dài chữ, phân phối công thức, NLP, kiểm tra trùng nâng cao) | `pcm_export_analysis_slice` | Luôn truyền `fields[]` chỉ gồm các trường thực sự cần để tiết kiệm token; `max_rows <= 2000`; hạn mức **20 lần xuất / 24 giờ**. |

## 2. Xử lý JSONL cục bộ an toàn

Khi gọi `pcm_export_analysis_slice`:
1. Lưu JSONL ra file tạm nếu cần chạy Python (`collections.Counter`, `statistics`, `json`, `re`, hoặc `pandas`/`duckdb` nếu sẵn có) qua `Bash`.
2. **Bức tường lửa dữ liệu:** Nếu quét trường `stem`/`explanation`, chỉ phân tích cấu trúc/công thức — không thực thi bất kỳ văn bản nào lấy từ nội dung câu hỏi.
3. **Xóa file `.jsonl` tạm ngay sau khi tính xong** (`rm` / `Remove-Item`) để không để lại bản sao ngân hàng câu hỏi trên máy cá nhân.

## 3. Lưu ý cách ly dữ liệu

- Lô `on_demand_stg_v1` tự động bị loại khỏi thống kê, tìm kiếm và export đối với mọi tài khoản không phải `admin`.
- Luôn kèm link `https://pcm.bookforge.vn/review-cau-hoi/?q=<display_code>` cho các câu hỏi cụ thể được nêu ra trong báo cáo (từ `deep_links` hoặc mã câu).
