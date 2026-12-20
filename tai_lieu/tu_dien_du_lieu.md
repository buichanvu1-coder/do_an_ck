# Từ điển dữ liệu

Tài liệu mô tả mọi cột và khoá mà pipeline đọc hoặc sinh ra, theo thứ tự các giai đoạn `nap` → `lam-sach` → `phan-tich` → `bieu-do`. Tên cột, kiểu và số dòng đối chiếu với mã nguồn (`nap.py`, `lam_sach.py`, `phan_tich.py`, `bieu_do.py`), `ket_qua/nhat_ky.log` và `ket_qua/tom_tat.json`. Những chỗ phụ thuộc `cau_hinh.yaml` được ghi rõ ở mục 6.

## 1. Tệp dữ liệu qua từng giai đoạn

| Giai đoạn | Tệp | Số dòng × cột | Ghi chú |
|---|---|---|---|
| Thô | `data/raw/olist_orders_dataset.csv` | 99441 × 8 | Bảng gốc, mỗi dòng một đơn |
| Thô | `data/raw/olist_order_reviews_dataset.csv` | 99224 × 7 | Một đơn có thể có nhiều đánh giá |
| Thô | `data/raw/olist_customers_dataset.csv` | 99441 × 5 | Mỗi `customer_id` một dòng |
| Nạp | `data/interim/du_lieu_ghep.csv` | 99992 × 18 | Ghép trái `danh_gia` (một-nhiều) rồi `khach_hang` (nhiều-một); chưa làm sạch, cột ngày còn là chuỗi |
| Làm sạch | `data/processed/du_lieu_sach.csv` | 95824 × 18 | Chỉ đơn `delivered` có đủ ngày giao và điểm; mỗi `order_id` một dòng; sắp theo `order_id` |
| Phân tích | `ket_qua/bang/<tep_bang_tong_hop>` | một dòng mỗi kỳ | Bảng tổng hợp theo tháng và quý (mục 4) |
| Phân tích | `ket_qua/tom_tat.json` | — | Chỉ số trả lời câu hỏi (mục 5) |

Số cột 18 = 8 (đơn hàng) + 6 (đánh giá, trừ khoá `order_id`) + 4 (khách hàng, trừ khoá `customer_id`). Giai đoạn làm sạch không thêm hay bỏ cột.

Tệp CSV không lưu kiểu dữ liệu: mỗi giai đoạn đọc lại bằng `pd.read_csv`, nên cột ngày luôn là chuỗi lúc đọc và được ép lại bằng `pd.to_datetime` ở giai đoạn sau.

## 2. Cột của bảng ghép và bảng sạch (18 cột)

"Kiểu sau làm sạch" là kiểu trong bộ nhớ ngay sau `BoLamSach.xu_ly`. Định dạng ngày lấy từ `lam_sach.dinh_dang_ngay`.

### 2.1 Từ `olist_orders_dataset.csv` (bảng gốc)

| Cột | Kiểu sau làm sạch | Ý nghĩa | Xử lý trong pipeline |
|---|---|---|---|
| `order_id` | chuỗi | Mã đơn hàng, khoá của phép ghép `danh_gia` | Chỉ cắt khoảng trắng (không hạ chữ, không bỏ dấu). Là khoá khử trùng: mỗi đơn còn đúng một dòng |
| `customer_id` | chuỗi | Mã khách hàng theo từng đơn, khoá của phép ghép `khach_hang` | Giữ nguyên |
| `order_status` | chuỗi | Trạng thái đơn (8 giá trị trong dữ liệu thô) | Cắt khoảng trắng, bỏ dấu, hạ chữ; chỉ giữ `delivered` (loại 2963 dòng) |
| `order_purchase_timestamp` | datetime | Thời điểm khách đặt hàng | Ép datetime; bắt buộc; dùng để chia tháng/quý và tính thời gian giao |
| `order_approved_at` | datetime | Thời điểm thanh toán được duyệt | Ép datetime; không bắt buộc, giữ `NaT`, không dùng trong phân tích |
| `order_delivered_carrier_date` | datetime | Thời điểm giao cho đơn vị vận chuyển | Ép datetime; không bắt buộc, giữ `NaT`, không dùng trong phân tích |
| `order_delivered_customer_date` | datetime | Thời điểm giao thực tế cho khách | Ép datetime; bắt buộc (loại 8 dòng `delivered` thiếu cột này) |
| `order_estimated_delivery_date` | datetime | Ngày giao dự kiến báo cho khách (luôn `00:00:00`) | Ép datetime; bắt buộc; so với ngày giao theo **ngày** để xác định giao trễ |

### 2.2 Từ `olist_order_reviews_dataset.csv`

| Cột | Kiểu sau làm sạch | Ý nghĩa | Xử lý trong pipeline |
|---|---|---|---|
| `review_id` | chuỗi | Mã đánh giá | Là khoá phụ khi sắp xếp để chọn một đánh giá cho mỗi đơn |
| `review_score` | số thực | Điểm đánh giá, số nguyên từ 1 đến 5 (lưu dạng `5.0`) | Ép số (`coerce`); bắt buộc (loại 646 đơn không có điểm); loại điểm ngoài `diem_hop_le` (0 dòng) |
| `review_comment_title` | chuỗi | Tiêu đề nhận xét (đa số thiếu) | Giữ nguyên `NaN`, không dùng |
| `review_comment_message` | chuỗi | Nội dung nhận xét (nhiều dòng thiếu) | Giữ nguyên `NaN`, không dùng |
| `review_creation_date` | datetime | Thời điểm gửi khảo sát cho khách | Ép datetime; không dùng trong phân tích |
| `review_answer_timestamp` | datetime | Thời điểm khách trả lời khảo sát | Ép datetime; là khoá sắp xếp chính để giữ đánh giá mới nhất (dòng thiếu mốc này xếp trước nên bị loại trước) |

### 2.3 Từ `olist_customers_dataset.csv`

| Cột | Kiểu sau làm sạch | Ý nghĩa | Xử lý trong pipeline |
|---|---|---|---|
| `customer_unique_id` | chuỗi | Mã định danh duy nhất của một người mua (một người có thể có nhiều `customer_id`) | Giữ nguyên, không dùng trong phân tích |
| `customer_zip_code_prefix` | số nguyên | Năm chữ số đầu của mã bưu chính (lưu dạng số nên có thể chỉ hiện 4 chữ số) | Giữ nguyên, không dùng |
| `customer_city` | chuỗi | Thành phố của khách | Giữ nguyên, không dùng |
| `customer_state` | chuỗi | Bang của khách (mã 2 chữ cái) | Giữ nguyên; `bieu_do.py` cắt khoảng trắng và viết hoa khi vẽ biểu đồ theo bang |

## 3. Cột suy ra khi chạy (không ghi ra đĩa)

### 3.1 Trong `phan_tich.py` (`_tao_dac_trung`)

| Cột | Kiểu | Cách tính |
|---|---|---|
| `thoi_gian_giao` | số thực (ngày) | `order_delivered_customer_date − order_purchase_timestamp`, tính bằng NumPy (`timedelta64` chia cho số giây của đơn vị); giữ cả phần giờ; `don_vi_thoi_gian` quy định đơn vị |
| `giao_tre` | logic | `True` khi ngày giao > ngày dự kiến; với `don_vi_tre = ngay` cả hai được `normalize()` về 00:00 trước khi so sánh, nên giao trong ngày dự kiến là đúng hẹn |
| `ngay_mua_dt` | datetime | `order_purchase_timestamp` đã ép datetime, dùng để gán tháng/quý |

### 3.2 Trong `bieu_do.py`

| Cột | Kiểu | Cách tính |
|---|---|---|
| `so_ngay_tre` | số nguyên ≥ 0 | (ngày giao − ngày dự kiến) tính theo ngày, đơn giao sớm cắt về 0 |
| `tinh_trang_giao` | chuỗi | `Dung han` khi `so_ngay_tre = 0`, `Tre` khi `so_ngay_tre > 0` |
| `ngay_dat_hang` | datetime | `order_purchase_timestamp` ép datetime, dùng để gom theo tháng |
| `don_tre` | logic | `so_ngay_tre > 0` |

Thống kê theo tháng liên tục (`_thong_ke_theo_thang`), tính trên đơn duy nhất và dùng cho hai biểu đồ theo tháng:

| Cột | Kiểu | Cách tính |
|---|---|---|
| `so_don` | số nguyên | Số `order_id` duy nhất trong tháng; tháng không có đơn là 0 |
| `so_don_tre` | số nguyên | Số đơn có `don_tre = True` |
| `ty_le_tre` | số thực, **đơn vị %** | `so_don_tre / so_don × 100`; khác bảng tổng hợp (mục 4) lưu dạng 0–1 |
| `tang_truong` | số thực, **đơn vị %** | `(so_don / so_don tháng trước − 1) × 100`; `NaN` khi tháng trước dưới ngưỡng hoặc không có đơn |

Tháng có `so_don` nhỏ hơn `bieu_do.nguong_don_toi_thieu` được đặt `NaN` cho `ty_le_tre` và `tang_truong`, nên đồ thị để trống ở tháng đó.

## 4. Bảng tổng hợp theo kỳ (`PhanTich.tong_hop`)

Mỗi dòng là một kỳ. Kỳ có ít hơn `nguong_don_toi_thieu` (30) đơn duy nhất bị loại. Các dòng theo thứ tự trong `phan_tich.ky_bang` (mặc định tháng trước, quý sau).

| Cột | Kiểu | Ý nghĩa |
|---|---|---|
| `loai_ky` | chuỗi | `thang` hoặc `quy` |
| `ky` | chuỗi | Nhãn kỳ theo `pandas.Period`: `YYYY-MM` cho tháng, `YYYYQn` cho quý (ví dụ `2018Q1`) |
| `so_don` | số nguyên | Số `order_id` duy nhất trong kỳ (theo ngày đặt hàng) |
| `so_don_tre` | số nguyên | Số đơn có `giao_tre = True` |
| `ty_le_giao_tre` | số thực 0–1 | `so_don_tre / so_don`; `0.0666` nghĩa là 6,66%, không phải phần trăm |
| `diem_trung_binh` | số thực | Trung bình `review_score` của các đơn trong kỳ |
| `diem_trung_vi` | số thực | Trung vị `review_score` của các đơn trong kỳ |
| `thoi_gian_giao_tb` | số thực (ngày) | Trung bình `thoi_gian_giao` |
| `tang_truong_so_don` | số thực | `(so_don − so_don kỳ trước) / so_don kỳ trước`, `0.10` là +10%. `NaN` ở kỳ đầu và ở kỳ đứng sau một kỳ bị loại hoặc không có đơn |

Bảng này chưa tách điểm theo nhóm đúng hẹn / giao trễ; việc so sánh hai nhóm nằm ở `tom_tat.json` và tính trên toàn bộ kỳ.

## 5. `ket_qua/tom_tat.json`

### 5.1 Khoá cấp ngoài

| Khoá | Giai đoạn ghi | Ý nghĩa |
|---|---|---|
| `so_dong_tho` | làm sạch | Số dòng sau ghép, trước làm sạch (99992) |
| `so_dong_sach` | làm sạch, phân tích | Số dòng sau làm sạch (95824) |
| `thong_ke_lam_sach` | làm sạch | Bốn chỉ số khuyết tật (mục 5.3) |
| `ket_qua` | phân tích | Chỉ số trả lời câu hỏi (mục 5.2) |

### 5.2 `ket_qua`

| Khoá | Kiểu | Ý nghĩa |
|---|---|---|
| `tong_so_don` | số nguyên | Số `order_id` duy nhất đưa vào phân tích |
| `so_don_tre` | số nguyên | Số đơn giao trễ |
| `ty_le_giao_tre` | số thực 0–1 | Tỷ lệ giao trễ toàn bộ |
| `ty_le_giao_tre_ky_min`, `ty_le_giao_tre_ky_max` | số thực 0–1 | Tỷ lệ trễ thấp nhất / cao nhất trong các kỳ của bảng `ky_tong_hop` (tháng) |
| `diem_tb_dung_hen`, `diem_tv_dung_hen` | số thực | Điểm trung bình / trung vị của nhóm giao đúng hẹn |
| `diem_tb_giao_tre`, `diem_tv_giao_tre` | số thực | Điểm trung bình / trung vị của nhóm giao trễ |
| `tuong_quan_thoi_gian_va_diem` | số thực hoặc `null` | Hệ số Pearson (NumPy) giữa `thoi_gian_giao` và `review_score`, làm tròn 4 chữ số |
| `so_cap_tuong_quan_thoi_gian_va_diem` | số nguyên | Số cặp quan sát dùng tính hệ số trên |
| `tuong_quan_tang_truong_va_tre` | số thực hoặc `null` | Hệ số Pearson giữa `tang_truong_so_don` và `ty_le_giao_tre` theo tháng |
| `so_cap_tuong_quan_tang_truong_va_tre` | số nguyên | Số tháng có đủ cả hai giá trị (19) |

Hai hệ số tương quan là `null` khi có dưới 2 cặp hợp lệ hoặc một biến có độ lệch chuẩn bằng 0.

### 5.3 `thong_ke_lam_sach`

Cả bốn chỉ số đều là hiệu "trước trừ sau", tính trên bảng ghép (đọc từ `interim`) và bảng sạch.

| Khoá | Cách tính | Lưu ý |
|---|---|---|
| `gia_tri_thieu` | Tổng ô `NaN`/`NaT` trước trừ sau | Gồm cả các ô thiếu biến mất cùng những dòng bị loại |
| `ban_ghi_trung` | Số dòng lặp theo `khoa_trung` trước trừ sau | Ở đây bằng 551 (đánh giá trùng của cùng một đơn) |
| `kieu_sai` | Số cột chung có dtype khác nhau giữa hai bảng | Bằng 7: bảy cột ngày từ chuỗi sang datetime |
| `danh_muc_chuan_hoa` | Tổng mức giảm số giá trị phân biệt trên các cột `cot_danh_muc` | Bằng 7 (8 trạng thái còn 1); gồm cả tác động của việc lọc `delivered` |

## 6. Đối chiếu với `cau_hinh.yaml`

Đã đối chiếu với `cau_hinh.yaml` của nhóm:

- `lam_sach.cot_bat_buoc` gồm `order_id`, `order_status`, `order_purchase_timestamp`, `order_delivered_customer_date`, `order_estimated_delivery_date`, `review_score`. Nhật ký chỉ liệt kê hai cột có ô thiếu (ngày giao, điểm) vì các cột còn lại không thiếu ở các đơn `delivered`.
- `lam_sach.cot_danh_muc` chỉ có `order_status`, nên các cột chuỗi khác (`customer_city`, `customer_state`, …) giữ nguyên, không bỏ dấu hay hạ chữ.
- `lam_sach.cot_ngay` gồm đúng 7 cột ngày ở mục 2, khớp `kieu_sai = 7`.
- `lam_sach.dinh_dang_ngay` là `%Y-%m-%d %H:%M:%S`.
- `phan_tich.ky_tong_hop` là `M` (tháng), `ky_bang` là `[M, Q]`, `nguong_don_toi_thieu` là 30.
- Mục `bieu_do` cần đủ: `dpi` (số nguyên từ 150), `nguong_don_toi_thieu` (số nguyên dương, mặc định 1 nếu thiếu; nên đặt 30 để khớp `phan_tich`), `kich_thuoc` (hai số dương), `mau` (`chinh`, `phu`, `trung_tinh`), `ten_tep` (5 khoá `diem`, `ty_le_thang`, `tang_truong`, `tuong_quan`, `ty_le_bang`, mỗi giá trị là tên tệp `.png`). Thiếu hoặc sai thì `BieuDo` báo `CauHinhError`. Khoá `dinh_dang` và `danh_sach` không còn được mã đọc.