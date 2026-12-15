# Từ điển dữ liệu: Olist, giao trễ và điểm đánh giá

Tệp này mô tả mọi cột mà pipeline dùng hoặc sinh ra. Tên cột giữ nguyên như trong dữ liệu gốc (tiếng Anh) hoặc theo mã nguồn (tiếng Việt không dấu).

## 1. Nguồn và bảng hợp nhất

| Nguồn | Tệp trong `data/raw/` | Shape (số dòng × cột) | Vai trò |
|---|---|---|---|
| `don_hang` | `olist_orders_dataset.csv` | 99441 × 8 | Bảng chính, mỗi dòng một đơn hàng |
| `danh_gia` | `olist_order_reviews_dataset.csv` | 99224 × 7 | Bảng tra cứu, điểm đánh giá của khách |

- Hai nguồn được ghép bằng `merge(on="order_id", how="left", validate="one_to_many")`. `order_id` là duy nhất ở `don_hang` nhưng có thể lặp ở `danh_gia`, nên bảng ghép có số dòng lớn hơn hoặc bằng 99441.
- Số dòng chính xác sau ghép (`so_dong_tho`) lấy từ `ket_qua/tom_tat.json` hoặc `ket_qua/nhat_ky.log`, không ghi tay ở đây.
- Bảng hợp nhất có **14 cột**: 8 cột của `don_hang` và 6 cột của `danh_gia` (cột khoá `order_id` dùng chung).
- Giai đoạn `nap` không làm sạch gì, nên các khuyết tật vẫn còn nguyên trong bảng hợp nhất.

## 2. Cột của bảng hợp nhất

Định dạng ngày giờ gốc là chuỗi `YYYY-MM-DD HH:MM:SS`. Tệp CSV trung gian và đã xử lý lưu ngày dạng chuỗi, mỗi giai đoạn sau ép lại về `datetime` khi cần.

| Cột | Nguồn | Kiểu gốc | Kiểu sau `lam_sach` | Ý nghĩa | Khuyết tật / lưu ý | Cách xử lý |
|---|---|---|---|---|---|---|
| `order_id` | cả hai | chuỗi | chuỗi | Mã đơn hàng, khoá ghép | Lặp ở `danh_gia` (một đơn có thể có nhiều đánh giá), nên lặp ở bảng ghép | Cắt khoảng trắng thừa; mỗi `order_id` giữ một dòng có `review_answer_timestamp` mới nhất |
| `customer_id` | `don_hang` | chuỗi | chuỗi | Mã khách gắn với đơn (không phải mã khách duy nhất) | Không dùng trong phân tích | Giữ nguyên |
| `order_status` | `don_hang` | chuỗi | chuỗi | Trạng thái đơn: `delivered`, `shipped`, `canceled`, `unavailable`, `invoiced`, `processing`, `created`, `approved` | Danh mục, có thể chưa chuẩn hoá chữ hoa/thường, khoảng trắng | Cắt khoảng trắng, hạ chữ; chỉ giữ `delivered` (`trang_thai_hop_le`) |
| `order_purchase_timestamp` | `don_hang` | chuỗi ngày giờ | `datetime64` | Thời điểm khách đặt hàng, dùng chia kỳ tháng/quý | Sai kiểu (chuỗi) | Ép `datetime` (`errors="coerce"`); cột bắt buộc, dòng thiếu bị loại |
| `order_approved_at` | `don_hang` | chuỗi ngày giờ | `datetime64` | Thời điểm thanh toán được duyệt | Sai kiểu; có thể thiếu | Ép `datetime`; không bắt buộc, giữ `NaT` |
| `order_delivered_carrier_date` | `don_hang` | chuỗi ngày giờ | `datetime64` | Thời điểm giao cho đơn vị vận chuyển | Sai kiểu; thiếu ở đơn chưa gửi | Ép `datetime`; không bắt buộc, giữ `NaT` |
| `order_delivered_customer_date` | `don_hang` | chuỗi ngày giờ | `datetime64` | Thời điểm giao thực tế cho khách | Sai kiểu; thiếu ở đơn chưa giao hoặc đã huỷ | Ép `datetime`; cột bắt buộc, dòng thiếu bị loại |
| `order_estimated_delivery_date` | `don_hang` | chuỗi ngày giờ | `datetime64` | Ngày giao dự kiến báo cho khách | Sai kiểu; phần giờ thường là `00:00:00` (xem mục 6) | Ép `datetime`; cột bắt buộc |
| `review_id` | `danh_gia` | chuỗi | chuỗi | Mã đánh giá | Có thể lặp; không dùng trong phân tích | Giữ nguyên |
| `review_score` | `danh_gia` | số nguyên 1 đến 5 | số thực | Điểm đánh giá (1 thấp nhất, 5 cao nhất) | Thiếu ở đơn không có đánh giá, nên pandas đổi sang số thực | Ép số; cột bắt buộc; loại điểm ngoài `[1, 5]` (`diem_hop_le`) |
| `review_comment_title` | `danh_gia` | chuỗi | chuỗi | Tiêu đề nhận xét | Thiếu rất nhiều; không dùng | Giữ nguyên, không điền |
| `review_comment_message` | `danh_gia` | chuỗi | chuỗi | Nội dung nhận xét | Thiếu nhiều; không dùng | Giữ nguyên, không điền |
| `review_creation_date` | `danh_gia` | chuỗi ngày giờ | `datetime64` | Ngày gửi khảo sát đánh giá | Sai kiểu | Ép `datetime` |
| `review_answer_timestamp` | `danh_gia` | chuỗi ngày giờ | `datetime64` | Thời điểm khách trả lời khảo sát | Sai kiểu; dùng làm khoá sắp xếp khi khử trùng | Ép `datetime`; giữ dòng mới nhất |

Quy tắc làm sạch đọc từ mục `lam_sach` của `cau_hinh.yaml`. Lý do và hệ quả của từng quyết định nằm ở bảng "Quyết định làm sạch" trong `README.md`.

## 3. Cột dẫn xuất (giai đoạn `phan_tich`)

Các cột này chỉ tồn tại trong bộ nhớ khi phân tích, không ghi ra `data/processed/`.

| Cột | Kiểu | Công thức | Ý nghĩa |
|---|---|---|---|
| `thoi_gian_giao_ngay` | số thực (ngày) | (`order_delivered_customer_date` trừ `order_purchase_timestamp`) tính bằng NumPy, chia 86400 | Thời gian giao thực tế, đơn vị ngày |
| `giao_tre` | logic | `order_delivered_customer_date` > `order_estimated_delivery_date` | Cờ đơn giao trễ (đúng hẹn là `False`) |
| `ngay_mua_dt` | `datetime64` | `order_purchase_timestamp` ép kiểu | Dùng để chia kỳ |
| `ky` | chuỗi | Kỳ của `ngay_mua_dt`, dạng `2017-11` (tháng) hoặc `2017Q4` (quý) | Nhãn kỳ tổng hợp |

## 4. Bảng tổng hợp theo kỳ (`ket_qua/bang/tong_hop_theo_ky.csv`)

Mỗi dòng là một kỳ.

| Cột | Đơn vị | Ý nghĩa |
|---|---|---|
| `ky` | | Nhãn kỳ (tháng hoặc quý) |
| `so_don` | đơn | Số đơn duy nhất (`order_id`) trong kỳ |
| `so_don_tre` | đơn | Số đơn giao trễ |
| `ty_le_giao_tre` | tỷ lệ 0 đến 1 | `so_don_tre` / số dòng trong kỳ |
| `diem_trung_binh` | điểm 1 đến 5 | Trung bình `review_score` |
| `diem_trung_vi` | điểm 1 đến 5 | Trung vị `review_score` |
| `thoi_gian_giao_tb` | ngày | Trung bình `thoi_gian_giao_ngay` |
| `tang_truong_so_don` | tỷ lệ (0,1 là 10%) | (`so_don` kỳ này / `so_don` kỳ trước) trừ 1; kỳ đầu là `NaN` |

## 5. Tệp `ket_qua/tom_tat.json`

Số liệu trong báo cáo và slide chỉ lấy từ tệp này.

| Khoá | Ý nghĩa |
|---|---|
| `so_dong_tho` | Số dòng sau ghép, trước làm sạch |
| `so_dong_sach` | Số dòng sau làm sạch |
| `thong_ke_lam_sach` | Bốn chỉ số `gia_tri_thieu`, `ban_ghi_trung`, `kieu_sai`, `danh_muc_chuan_hoa` do `thong_ke_lam_sach` tính (định nghĩa trong docstring của hàm) |
| `ket_qua.tong_so_don` | Số đơn duy nhất đưa vào phân tích |
| `ket_qua.so_don_tre` | Số đơn giao trễ |
| `ket_qua.ty_le_giao_tre` | Tỷ lệ giao trễ toàn bộ (0 đến 1) |
| `ket_qua.ty_le_giao_tre_ky_min`, `ket_qua.ty_le_giao_tre_ky_max` | Tỷ lệ giao trễ thấp nhất và cao nhất theo kỳ |
| `ket_qua.diem_tb_dung_hen`, `ket_qua.diem_tv_dung_hen` | Điểm trung bình và trung vị nhóm đúng hẹn |
| `ket_qua.diem_tb_giao_tre`, `ket_qua.diem_tv_giao_tre` | Điểm trung bình và trung vị nhóm giao trễ |
| `ket_qua.tuong_quan_thoi_gian_va_diem` | Hệ số tương quan Pearson giữa `thoi_gian_giao_ngay` và `review_score` (`null` nếu không tính được) |
| `ket_qua.so_cap_tuong_quan_thoi_gian_va_diem` | Số cặp quan sát dùng cho hệ số trên |
| `ket_qua.tuong_quan_tang_truong_va_tre` | Hệ số tương quan giữa `tang_truong_so_don` và `ty_le_giao_tre` theo kỳ |
| `ket_qua.so_cap_tuong_quan_tang_truong_va_tre` | Số kỳ dùng cho hệ số trên |

## 6. Giả định và giới hạn

- Phạm vi: chỉ đơn `delivered` có đủ ngày giao và điểm đánh giá, nên kết quả không nói về đơn huỷ hoặc chưa giao.
- Giao trễ hiện so sánh cả giờ. Ngày giao dự kiến của Olist thường là `00:00:00`, nên đơn giao trong ngày dự kiến nhưng sau 0 giờ có thể bị tính là trễ. Nhóm cần chốt cách tính theo ngày hay theo giờ và ghi vào `README.md`.
- Tương quan không phải nhân quả: hệ số giữa thời gian giao và điểm chỉ cho biết mức đi cùng nhau, không chứng minh giao chậm gây điểm thấp.
- Các tháng rất ít đơn (cuối năm 2016, đầu năm 2017) làm tỷ lệ trễ và tốc độ tăng trưởng nhiễu; cần nêu ngưỡng số đơn tối thiểu mỗi kỳ đã dùng.