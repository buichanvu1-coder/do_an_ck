# PHÂN TÍCH GIAO HÀNG TRỄ VÀ ĐIỂM ĐÁNH GIÁ TRÊN DỮ LIỆU OLIST

**Báo cáo đồ án cuối kỳ**

**Môn học:** MTH10605 – Python cho Khoa học Dữ liệu
**Lớp:** 24TTH
**Nhóm:** 6

| STT | Họ và tên | MSSV |
|---:|---|---|
| 1 | Bùi Chấn Vũ | 24110274 |
| 2 | Lường Thị Hoài Linh | 24110195 |
| 3 | Ngô Nguyễn Huy Khương | 24110191 |
| 4 | Phạm Ngọc Hải | 24110153 |

**Giảng viên hướng dẫn:** Hà Minh Tuấn
**Trường / Khoa:** Trường Đại học Khoa học Tự nhiên, ĐHQG-HCM – Khoa Toán – Tin học
**Thời điểm nộp:** Tháng 12 năm 2026

\newpage

## MỤC LỤC

1. Câu hỏi phân tích và lý do chọn
   - 1.1 Câu hỏi phân tích
   - 1.2 Lý do chọn đề tài
   - 1.3 Định nghĩa và công thức các chỉ số
2. Dữ liệu
   - 2.1 Nguồn và giấy phép
   - 2.2 Quy mô và cách ghép các nguồn
   - 2.3 Các cột chính phục vụ câu hỏi
3. Khuyết tật của dữ liệu và cách xử lý
   - 3.1 Thứ tự thực hiện
   - 3.2 Từng khuyết tật, cách xử lý và hệ quả
   - 3.3 Số liệu trước và sau làm sạch
4. Thiết kế lớp
   - 4.1 Tổng quan pipeline
   - 4.2 Sơ đồ lớp và vai trò từng lớp
   - 4.3 Kế thừa: `BoNap` → `NapCsv`, `NapJson`
   - 4.4 Quan hệ chứa và quan hệ sử dụng
   - 4.5 Hệ thống ngoại lệ riêng
   - 4.6 Lý do tách lớp
5. Kết quả
   - 5.1 Bảng số liệu tổng hợp
   - 5.2 Bảng theo tháng và quý
   - 5.3 Biểu đồ và diễn giải
   - 5.4 Trả lời câu hỏi phân tích
6. Kiểm chứng
   - 6.1 Tổng quan các ca kiểm thử
   - 6.2 Ba ca biên
   - 6.3 Ca kiểm thử bất biến của `thong_ke_lam_sach`
   - 6.4 Đối chiếu tính tay cho mô-đun phân tích
   - 6.5 Kết quả chạy kiểm thử và chạy trên dữ liệu thật
7. Giới hạn của kết quả
8. Phân công và lịch sử làm việc
   - 8.1 Bảng phân công
   - 8.2 Tiến độ theo tuần
   - 8.3 Công cụ AI hỗ trợ

Phụ lục A. Tái lập kết quả và kiểm tra tính toàn vẹn dữ liệu
Phụ lục B. Danh sách đầy đủ các ca kiểm thử
Phụ lục C. Từ điển dữ liệu đầy đủ

\newpage

## 1. Câu hỏi phân tích và lý do chọn

### 1.1 Câu hỏi phân tích

Theo từng tháng và quý, tỷ lệ đơn giao trễ và điểm đánh giá trung bình/trung vị biến động thế nào; trên toàn bộ kỳ, điểm đánh giá của nhóm giao đúng hẹn khác nhóm giao trễ bao nhiêu (trung bình và trung vị); hệ số tương quan giữa thời gian giao thực tế (tính bằng NumPy) và điểm đánh giá ra sao; và tốc độ tăng trưởng số đơn hàng theo tháng có đi kèm biến động tỷ lệ giao trễ không.

Câu hỏi tách thành bốn vế để trả lời độc lập ở Mục 5.4:

1. Tỷ lệ giao trễ và điểm đánh giá (trung bình, trung vị) biến động thế nào theo tháng và quý.
2. Điểm đánh giá của nhóm giao đúng hẹn khác nhóm giao trễ bao nhiêu trên toàn bộ kỳ.
3. Hệ số tương quan giữa thời gian giao thực tế và điểm đánh giá.
4. Tăng trưởng số đơn theo tháng có đi kèm biến động tỷ lệ giao trễ hay không.

### 1.2 Lý do chọn đề tài

Bộ dữ liệu Olist ghi đồng thời ba loại thông tin cần cho câu hỏi: ngày giao dự kiến báo cho khách, ngày giao thực tế và điểm đánh giá 1–5 do chính khách chấm. Có ngày dự kiến và ngày thực tế thì xác định được đơn nào giao trễ so với cam kết; có điểm đánh giá thì đo được mức hài lòng của khách. Nhờ vậy câu hỏi "giao trễ có đi cùng điểm thấp hơn không" trả lời được bằng số liệu, không cần giả định thêm.

Ngoài ra, đề tài gần gũi với trải nghiệm mua sắm trực tuyến hằng ngày (nhận hàng trễ thường kéo theo đánh giá thấp), đồng thời bộ dữ liệu Olist có kích thước vừa đủ lớn, cần ghép nhiều bảng và chứa các khuyết tật thực tế để nhóm rèn luyện trọn vẹn quy trình từ nạp, làm sạch đến phân tích và kiểm thử tự động.

### 1.3 Định nghĩa và công thức các chỉ số

- **Giao trễ.** Ngày giao thực tế cho khách (`order_delivered_customer_date`) sau ngày giao dự kiến (`order_estimated_delivery_date`), so sánh theo **ngày** sau khi bỏ phần giờ. Ngày dự kiến của Olist luôn là `00:00:00`, nên nếu so cả giờ thì đơn giao trong ngày dự kiến sẽ bị tính nhầm là trễ. Quy tắc này đặt ở tham số `phan_tich.don_vi_tre`.
  `giao_tre = ngày(giao thực tế) > ngày(giao dự kiến)`
- **Thời gian giao thực tế.** Ngày giao cho khách trừ ngày đặt hàng (`order_purchase_timestamp`), tính bằng NumPy, đơn vị ngày (số thực, giữ cả phần giờ).
  `thoi_gian_giao = (giao thực tế − đặt hàng) / 86.400 giây`
- **Kỳ thống kê.** Một đơn thuộc tháng hoặc quý của **ngày đặt hàng**. Kỳ có ít hơn 30 đơn duy nhất bị loại để tránh nhiễu (`phan_tich.nguong_don_toi_thieu`).
- **Tỷ lệ giao trễ.** `ty_le_giao_tre = so_don_tre / so_don` trong kỳ.
- **Tăng trưởng số đơn.** `(số đơn kỳ này − số đơn kỳ trước) / số đơn kỳ trước`, tính trên số đơn duy nhất. Chuỗi kỳ được làm liên tục trước khi tính, nên kỳ đầu tiên và kỳ đứng ngay sau một kỳ bị loại không có giá trị tăng trưởng.
- **Hệ số tương quan.** Hệ số Pearson tính bằng `numpy.corrcoef` sau khi bỏ từng cặp thiếu dữ liệu; trả về `None` khi còn dưới 2 cặp hoặc một biến có độ lệch chuẩn bằng 0.
- **Phạm vi.** Chỉ đơn `delivered` có đủ ngày giao và có điểm đánh giá. Kết quả không nói về đơn huỷ hoặc chưa giao.

Các chỉ số "theo kỳ" trong Mục 5 (khoảng dao động tỷ lệ trễ, tương quan với tăng trưởng) tính theo **tháng** (`phan_tich.ky_tong_hop = M`); bảng tổng hợp có cả tháng và quý (`phan_tich.ky_bang = [M, Q]`).

## 2. Dữ liệu

### 2.1 Nguồn và giấy phép

Bộ dữ liệu *Brazilian E-Commerce Public Dataset by Olist*, tải tại <https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce>. Giấy phép **CC BY-NC-SA 4.0**: dùng phi thương mại, phải ghi nguồn, chia sẻ lại theo cùng giấy phép; phù hợp mục đích học tập. Pipeline dùng ba trong sáu tệp của bộ dữ liệu; ba tệp còn lại (`order_items`, `sellers`, `geolocation`) chỉ dùng ở bước khảo sát trong notebook.

### 2.2 Quy mô và cách ghép các nguồn

**Bảng 1.** Các nguồn dữ liệu đưa vào pipeline

| Nguồn | Tệp | Kích thước | Số dòng × cột | Ghép | Quan hệ |
|---|---|---|---|---|---|
| `don_hang` (bảng chính) | `olist_orders_dataset.csv` | 16,84 MB | 99.441 × 8 | gốc | mỗi dòng một đơn |
| `danh_gia` | `olist_order_reviews_dataset.csv` | 13,78 MB | 99.224 × 7 | theo `order_id` | một–nhiều: một đơn có thể có nhiều đánh giá |
| `khach_hang` | `olist_customers_dataset.csv` | 8,62 MB | 99.441 × 5 | theo `customer_id` | nhiều–một: không làm tăng số dòng |

Hai nguồn đầu (đơn hàng, đánh giá) cung cấp ngày giao, ngày dự kiến và điểm; nguồn thứ ba (khách hàng) bổ sung `customer_state` cho biểu đồ theo bang (Mục 5.3).

Cả hai phép ghép là ghép trái (`merge(..., how="left")`) với tham số `validate` theo quan hệ khai báo trong `cau_hinh.yaml`; sai quan hệ thì chương trình báo `KhoaTrungError` thay vì tạo bảng sai. Kết quả ghi trong nhật ký:

- Ghép `danh_gia` vào `don_hang`: 99.441 → **99.992** dòng, 0 khoá mồ côi.
- Ghép `khach_hang`: 99.992 → **99.992** dòng, 0 khoá mồ côi.

Bảng sau ghép có **99.992 dòng × 18 cột** (8 cột đơn hàng, 6 cột đánh giá không kể khoá, 4 cột khách hàng không kể khoá). Số dòng lớn hơn số đơn (99.441) vì một số đơn có nhiều đánh giá; việc giữ một đánh giá cho mỗi đơn thuộc giai đoạn làm sạch. Giai đoạn nạp không làm sạch gì, nên mọi khuyết tật còn nguyên khi sang giai đoạn sau. Tổng dung lượng sáu tệp thô khoảng 112,6 MB; kiểm tra SHA-256 xem Phụ lục A.

### 2.3 Các cột chính phục vụ câu hỏi

**Bảng 2.** Các cột chính (bảng đầy đủ 18 cột ở Phụ lục C)

| Cột | Nguồn | Kiểu sau làm sạch | Ý nghĩa | Miền giá trị / lưu ý |
|---|---|---|---|---|
| `order_id` | `don_hang`, `danh_gia` | chuỗi | Mã đơn, khoá ghép và khoá khử trùng | Duy nhất ở `don_hang`; lặp ở `danh_gia` |
| `order_status` | `don_hang` | chuỗi | Trạng thái đơn | 8 giá trị trong dữ liệu thô (`delivered`, `shipped`, `canceled`, `unavailable`, `invoiced`, `processing`, `created`, `approved`); sau làm sạch chỉ còn `delivered` |
| `order_purchase_timestamp` | `don_hang` | `datetime64` | Thời điểm đặt hàng, dùng chia tháng/quý và tính thời gian giao | Chuỗi `YYYY-MM-DD HH:MM:SS` ở dữ liệu thô |
| `order_delivered_customer_date` | `don_hang` | `datetime64` | Thời điểm giao thực tế cho khách | Thiếu ở đơn chưa giao hoặc huỷ |
| `order_estimated_delivery_date` | `don_hang` | `datetime64` | Ngày giao dự kiến báo cho khách | Giờ luôn là `00:00:00` |
| `review_id` | `danh_gia` | chuỗi | Mã đánh giá | Làm khoá phụ khi sắp xếp |
| `review_score` | `danh_gia` | số thực | Điểm đánh giá | Số nguyên 1–5 (lưu dạng số thực vì có ô thiếu) |
| `review_answer_timestamp` | `danh_gia` | `datetime64` | Thời điểm khách trả lời khảo sát | Khoá sắp xếp để giữ đánh giá mới nhất |
| `customer_state` | `khach_hang` | chuỗi | Bang của khách (mã 2 chữ cái) | Dùng cho biểu đồ theo bang |

## 3. Khuyết tật của dữ liệu và cách xử lý

### 3.1 Thứ tự thực hiện

Lớp `BoLamSach` (tệp `lam_sach.py`) xử lý theo ba bước trong phương thức `xu_ly`: (1) ép kiểu và chuẩn hoá chuỗi; (2) khử trùng; (3) lọc hợp lệ gồm trạng thái, ô thiếu ở cột bắt buộc và thang điểm. Mọi quy tắc đọc từ mục `lam_sach` của `cau_hinh.yaml`, không viết cứng trong mã. Bước lọc trạng thái chạy trước bước lọc ô thiếu, nên các đơn chưa giao (thiếu ngày giao) đã bị loại ở bước trạng thái.

### 3.2 Từng khuyết tật, cách xử lý và hệ quả

**Bảng 3.** Các khuyết tật theo thứ tự thực thi

| # | Khuyết tật | Cách xử lý | Lý do | Hệ quả nếu chọn cách khác | Số dòng (nhật ký) |
|---|---|---|---|---|---:|
| 1 | Sai kiểu: 7 cột ngày là chuỗi | Ép `datetime` theo `dinh_dang_ngay`, giá trị lỗi thành `NaT` (`errors="coerce"`); nếu cả cột không khớp định dạng thì cảnh báo và thử lại không chỉ định định dạng | Cần trừ ngày và chia kỳ; `coerce` không làm dừng pipeline vì một ô hỏng | Để chuỗi thì không tính được thời gian giao và giao trễ; bỏ `coerce` thì một ô hỏng làm dừng cả pipeline | 0 |
| 2 | Sai kiểu: `review_score` | Ép số (`to_numeric`, `coerce`) | Ô thiếu làm pandas đổi sang số thực; cần kiểu số để lọc thang điểm | Để chuỗi thì so sánh thang điểm sai | không áp dụng |
| 3 | Trùng hoàn toàn | `drop_duplicates()` trên mọi cột | Dòng trùng hoàn toàn không mang thông tin mới | Giữ lại thì đếm đơn và điểm bị phồng | 0 |
| 4 | Trùng khoá: một `order_id` có nhiều đánh giá (do ghép một–nhiều) | Sắp theo `review_answer_timestamp`, rồi `review_id`, rồi `order_id` (sắp ổn định, thiếu mốc thời gian xếp trước), giữ dòng cuối: đánh giá mới nhất; kết quả sắp theo `order_id` | Cần một điểm cho mỗi đơn; đánh giá mới nhất phản ánh ý kiến sau cùng; khoá phụ làm kết quả xác định, không phụ thuộc thứ tự dòng đầu vào | Giữ đánh giá cũ nhất hoặc lấy trung bình thì điểm mỗi đơn đổi; không khử trùng thì tỷ lệ trễ và điểm bị tính lặp | **551** |
| 5 | Danh mục `order_status` chưa chuẩn hoá chữ hoa/thường, khoảng trắng | Cắt khoảng trắng, bỏ dấu, hạ chữ (`BoLamSach.chuan_hoa_chuoi`, `@staticmethod`); `order_id` chỉ cắt khoảng trắng | So khớp `trang_thai_hop_le` chính xác; `order_id` là mã nên không đổi chữ | Không chuẩn hoá thì `Delivered` và `delivered` thành hai nhóm, mất đơn khi lọc | không áp dụng |
| 6 | Đơn không phải `delivered` (huỷ, đang giao, …) | Loại, giữ `trang_thai_hop_le: [delivered]` | Giao trễ chỉ có nghĩa với đơn đã giao; các đơn khác thiếu ngày giao | Giữ lại thì tỷ lệ trễ không tính được, cỡ mẫu và tỷ lệ đổi; kết quả không nói được về đơn huỷ | **2.963** |
| 7 | Thiếu ở cột bắt buộc ngoài điểm (ngày mua, giao, dự kiến) | Loại dòng (`dropna(subset=cot_bat_buoc)`), log số ô thiếu theo từng cột | Thiếu một trong ba ngày thì không xác định được trễ hay thời gian giao; điền giả sẽ bịa dữ liệu | Điền giá trị giả (trung vị, ngày dự kiến) làm sai thời gian giao và tỷ lệ trễ | **8** (thiếu ngày giao) |
| 8 | Thiếu `review_score`: đơn chưa có đánh giá | Loại dòng (`review_score` thuộc `cot_bat_buoc`) | Đơn không có điểm không tham gia được vào điểm trung bình, trung vị, tương quan | Giữ lại thì tỷ lệ trễ và điểm tính trên hai tập đơn khác nhau | **646** |
| 9 | Điểm ngoài thang `[1, 5]` | Loại dòng (`diem_hop_le`) | Điểm ngoài thang là lỗi nhập, không giải thích được | Giữ lại thì điểm trung bình bị kéo lệch | 0 |
| 10 | Thiếu ở cột không bắt buộc (`order_approved_at`, `review_comment_*`, …) | Giữ nguyên `NaN`/`NaT`, không điền | Không dùng trong phân tích; điền là bịa dữ liệu | Điền hoặc loại thì mất dòng vô ích | không áp dụng |

Mục 7 và 8 dùng chung một lệnh `dropna`, nên nhật ký chỉ có một dòng 654 dòng kèm số ô thiếu theo cột; vì 8 + 646 = 654 nên không có dòng nào thiếu cả hai. Hệ quả của mục 8: **tỷ lệ trễ báo cáo là của tập đơn đã giao và đã có đánh giá**, không phải của mọi đơn đã giao.

### 3.3 Số liệu trước và sau làm sạch

Chuỗi số dòng (khớp `nhat_ky.log` và `tom_tat.json`):

| Bước | Số dòng loại | Số dòng còn lại |
|---|---:|---:|
| Sau ghép (`so_dong_tho`) | | 99.992 |
| Khử trùng khoá `order_id` | 551 | 99.441 |
| Lọc trạng thái khác `delivered` | 2.963 | 96.478 |
| Lọc ô thiếu ở cột bắt buộc (8 ngày giao + 646 điểm) | 654 | **95.824** |

Tổng đã loại 551 + 2.963 + 654 = **4.168 dòng**; giữ lại **95,83%** (95.824/99.992). Sau khi khử trùng còn đúng 99.441 dòng, bằng số đơn của `don_hang`, cho thấy mỗi đơn còn một dòng.

Bốn chỉ số `thong_ke_lam_sach` trên dữ liệu thật (đều là hiệu "trước trừ sau"): `gia_tri_thieu` = 13.873; `ban_ghi_trung` = 551; `kieu_sai` = 7 (bảy cột ngày chuyển từ chuỗi sang `datetime`); `danh_muc_chuan_hoa` = 7 (`order_status` từ 8 giá trị còn 1). Chỉ số `gia_tri_thieu` gồm cả các ô thiếu biến mất cùng những dòng bị loại. Chỉ số `danh_muc_chuan_hoa` đến chủ yếu từ bước lọc trạng thái; với dữ liệu Olist, bước chuẩn hoá chữ hoa/thường mang tính phòng ngừa.

## 4. Thiết kế lớp

### 4.1 Tổng quan pipeline

Chương trình gồm bốn giai đoạn chạy một chiều, mỗi giai đoạn đọc kết quả của giai đoạn trước từ đĩa nên chạy riêng được bằng `python chay.py --giai-doan {nap,lam-sach,phan-tich,bieu-do,tat-ca}`:

1. **Nạp:** đọc ba nguồn CSV, ghép theo khoá, ghi `data/interim/du_lieu_ghep.csv`.
2. **Làm sạch:** đọc bảng ghép, làm sạch, ghi `data/processed/du_lieu_sach.csv` và các chỉ số khuyết tật vào `tom_tat.json`.
3. **Phân tích:** đọc bảng sạch, ghi `ket_qua/bang/tong_hop_theo_ky.csv` và các chỉ số trả lời câu hỏi vào `tom_tat.json`.
4. **Biểu đồ:** đọc bảng sạch, lưu năm biểu đồ PNG vào `ket_qua/hinh/`.

![Sơ đồ pipeline bốn giai đoạn](tai_lieu/so_do_pipeline.png)

*Hình 1. Luồng dữ liệu qua bốn giai đoạn; mỗi giai đoạn đọc và ghi tệp trung gian trên đĩa.*

### 4.2 Sơ đồ lớp và vai trò từng lớp

![Sơ đồ lớp của pipeline](tai_lieu/so_do_lop.png)

*Hình 2. Sơ đồ lớp: mũi tên rỗng là kế thừa; hình thoi rỗng là giữ tham chiếu; mũi tên nét đứt là phụ thuộc (tạo ra hoặc gọi).*

**Bảng 4.** Các lớp và vai trò

| Lớp | Tệp | Vai trò |
|---|---|---|
| `BoNap` (lớp trừu tượng) | `lop_co_so.py` | Giao diện chung cho bộ đọc nguồn; phương thức `doc()` là abstract |
| `NapCsv`, `NapJson` | `nap.py` | Kế thừa `BoNap`; đọc CSV hoặc JSON thành DataFrame, kiểm tra tệp rỗng/thiếu cột |
| `GhepBang` | `nap.py` | Ghép trái hai bảng theo khoá và quan hệ khai báo; đếm khoá mồ côi |
| `TrinhNap` | `nap.py` | Đọc `nap.nguon` và `nap.ghep` trong YAML, dựng bộ đọc, ghép từng bước, ghi log |
| `CauHinh` | `cau_hinh.py` | Đọc và kiểm tra `cau_hinh.yaml`; cấp tham số và đường dẫn cho mọi giai đoạn |
| `BoLamSach` | `lam_sach.py` | Ép kiểu, chuẩn hoá chuỗi, khử trùng, lọc hợp lệ, thống kê trước/sau |
| `PhanTich` | `phan_tich.py` | Tổng hợp theo tháng/quý, tính chỉ số trả lời câu hỏi |
| `BieuDo` | `bieu_do.py` | Dựng và lưu năm biểu đồ PNG; màu, kích thước, tên tệp, dpi, ngưỡng đơn đọc từ mục `bieu_do` |
| `QuyTrinh` | `lop_co_so.py` | Điều phối bốn giai đoạn, đọc/ghi tệp trung gian và `tom_tat.json` |
| `LoiDoAn` và bốn lớp con | `lop_co_so.py` | Hệ thống ngoại lệ riêng (Mục 4.5) |
| Hàm công khai | `__init__.py` và từng module | `nap_du_lieu`, `lam_sach`, `thong_ke_lam_sach`, `tong_hop`, `tra_loi_cau_hoi`, `ve_bieu_do`: bọc các lớp nghiệp vụ thành hàm |

### 4.3 Kế thừa: `BoNap` → `NapCsv`, `NapJson`

`BoNap` kế thừa `ABC` và khai báo `doc()` bằng `@abstractmethod`, nên không tạo trực tiếp được đối tượng `BoNap`. Hai lớp con cài đặt `doc()` theo định dạng riêng: `NapCsv` dùng `pd.read_csv`, kiểm tra tệp rỗng, thiếu cột, còn `NapJson` dùng `pd.read_json`, kiểm tra tệp rỗng và không có bản ghi. Phần chung (`duong_dan`, `_so_dong`, `__repr__`) nằm ở lớp cha.

Đa hình thể hiện ở `TrinhNap`: tuỳ trường `loai` (`csv` hoặc `json`) trong YAML, bộ đọc là `NapCsv` hoặc `NapJson`, nhưng đoạn mã sau đó chỉ gọi `doc()` mà không quan tâm lớp cụ thể. Cả ba nguồn Olist hiện đều là CSV nên lần chạy dùng `NapCsv`; `NapJson` được kiểm thử bằng dữ liệu mẫu. Thêm một định dạng mới chỉ cần thêm một lớp con và một nhánh `loai`, không phải sửa `GhepBang` hay các giai đoạn sau.

### 4.4 Quan hệ chứa và quan hệ sử dụng

- **Quan hệ chứa (giữ tham chiếu).** `TrinhNap`, `PhanTich` và `QuyTrinh` nhận một `CauHinh` qua `__init__` và lưu thành thuộc tính (`self.cau_hinh`). Các lớp này không viết cứng tên cột hay đường dẫn mà hỏi `CauHinh`. Riêng `PhanTich` còn gọi `doc_tham_so()` khi khởi tạo và lưu tham số vào `self._tp`, nhờ vậy kiểm thử có thể đổi ngưỡng hoặc đơn vị thời gian mà không sửa mã tính toán.
- **Quan hệ sử dụng (tạo ra rồi dùng).** `TrinhNap` tạo `NapCsv`/`NapJson` theo từng nguồn và tạo một `GhepBang` cho mỗi bước ghép trong phương thức `chay()`; các đối tượng này không là thuộc tính của `TrinhNap`. `BoLamSach` và `BieuDo` chỉ đọc tham số từ cấu hình lúc khởi tạo rồi lưu các giá trị đã kiểm tra, không giữ lại đối tượng `CauHinh`.
- **Tiêm hàm vào `QuyTrinh`.** `QuyTrinh.__init__` nhận sáu hàm công khai (nạp, làm sạch, thống kê, tổng hợp, trả lời câu hỏi, vẽ biểu đồ); `chay.py` import chúng từ gói và truyền vào. Nhờ vậy `QuyTrinh` không biết `TrinhNap`, `BoLamSach`, `PhanTich`, `BieuDo` tồn tại: nó chỉ điều phối thứ tự và đọc/ghi đĩa, và có thể kiểm thử bằng hàm giả.
- **`GhepBang` độc lập.** Khoá và quan hệ được truyền vào `__init__`, `GhepBang` không biết `CauHinh`, nên dùng và kiểm thử riêng được với hai DataFrame nhỏ.

### 4.5 Hệ thống ngoại lệ riêng

![Cây ngoại lệ của đồ án](tai_lieu/so_do_ngoai_le.png)

*Hình 3. `LoiDoAn` kế thừa `Exception` và là gốc của bốn lỗi nghiệp vụ.*

**Bảng 5.** Các ngoại lệ riêng

| Ngoại lệ | Ý nghĩa | Nơi ném chính |
|---|---|---|
| `ThieuCotError` | Bảng thiếu cột bắt buộc | `NapCsv.doc`, `GhepBang.ghep`, `BoLamSach`, `PhanTich`, `BieuDo` |
| `KhoaTrungError` | Khoá sai quan hệ đã khai báo, hoặc phép ghép làm số dòng đổi ngoài dự kiến | `GhepBang.ghep` (bắt `MergeError` của pandas rồi ném lại) |
| `BangRongError` | Bảng rỗng từ đầu hoặc rỗng sau khi lọc | `NapCsv`, `NapJson`, `GhepBang`, `BoLamSach`, `PhanTich`, `BieuDo` |
| `CauHinhError` | YAML thiếu, sai cú pháp hoặc tham số không hợp lệ | `CauHinh`, `GhepBang.__init__`, `TrinhNap`, `BoLamSach`, `BieuDo.__init__`, `doc_tham_so`, `QuyTrinh.chay` |

`chay.py` bắt `LoiDoAn` cùng `FileNotFoundError` và `ValueError` để ghi một dòng lỗi vào nhật ký và trả mã thoát 1; lỗi lập trình thật sự (như `TypeError`) vẫn nổi lên đầy đủ với traceback.

### 4.6 Lý do tách lớp

- **Mỗi lớp một trách nhiệm:** nạp, ghép, làm sạch, phân tích, vẽ và điều phối nằm ở các lớp riêng; sửa quy tắc làm sạch không đụng tới phần vẽ.
- **Quy tắc nằm trong YAML:** tên cột, ngưỡng, đơn vị, quan hệ ghép đọc từ `CauHinh`; thiếu khoá thì báo `CauHinhError` thay vì dùng giá trị mặc định viết cứng.
- **Lỏng ghép giữa các giai đoạn:** các giai đoạn trao đổi qua tệp và hàm công khai nên chạy riêng được và kiểm thử độc lập.
- **Lỗi có tên:** phân biệt được thiếu cột, bảng rỗng, sai khoá, sai cấu hình ngay từ tên ngoại lệ.

## 5. Kết quả

Dữ liệu đầu vào của mọi kết quả là 95.824 đơn sau làm sạch. Mọi con số lấy từ `ket_qua/tom_tat.json` do pipeline sinh ra.

### 5.1 Bảng số liệu tổng hợp

**Bảng 6.** Chỉ số toàn mẫu

| Chỉ số | Giá trị | Phạm vi tính |
|---|---:|---|
| Tổng số đơn | 95.824 | Toàn bộ đơn sau làm sạch |
| Số đơn giao trễ | 6.381 | Ngày giao thực tế sau ngày dự kiến (so theo ngày) |
| Tỷ lệ giao trễ | 6,66% | Toàn bộ đơn sau làm sạch |
| Tỷ lệ giao trễ thấp nhất theo tháng | 0,76% | Tháng có ít nhất 30 đơn |
| Tỷ lệ giao trễ cao nhất theo tháng | 18,65% | Tháng có ít nhất 30 đơn |
| Điểm trung bình / trung vị, nhóm đúng hẹn | 4,29 / 5,0 | Thang 1–5 |
| Điểm trung bình / trung vị, nhóm giao trễ | 2,27 / 1,0 | Thang 1–5 |
| Pearson: thời gian giao thực tế và điểm | −0,334 | 95.824 cặp quan sát theo đơn |
| Pearson: tăng trưởng số đơn và tỷ lệ giao trễ | −0,109 | 19 cặp quan sát theo tháng |

Suy ra từ bảng: nhóm đúng hẹn có 95.824 − 6.381 = 89.443 đơn (93,34%).

### 5.2 Bảng theo tháng và quý

Bảng chi tiết theo kỳ nằm ở `ket_qua/bang/tong_hop_theo_ky.csv` với các cột `loai_ky`, `ky`, `so_don`, `so_don_tre`, `ty_le_giao_tre`, `diem_trung_binh`, `diem_trung_vi`, `thoi_gian_giao_tb`, `tang_truong_so_don` (`loai_ky` là `thang` hoặc `quy`; `ty_le_giao_tre` lưu dạng 0–1; `tang_truong_so_don` là `NaN` ở kỳ đầu và ở kỳ đứng sau kỳ bị loại).

**Bảng 7.** Trích bảng tổng hợp theo kỳ (các tháng tiêu biểu và toàn bộ các quý đủ ngưỡng từ `ket_qua/bang/tong_hop_theo_ky.csv`)

| loai_ky | ky | so_don | so_don_tre | ty_le_giao_tre | diem_trung_binh | diem_trung_vi | thoi_gian_giao_tb | tang_truong_so_don |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| thang | 2016-10 | 262 | 2 | 0,76% | 4,01 | 5,0 | 19,31 | — |
| thang | 2017-11 | 7.237 | 887 | 12,26% | 3,99 | 5,0 | 15,13 | +62,78% |
| thang | 2018-02 | 6.507 | 912 | 14,02% | 3,88 | 5,0 | 16,91 | −7,22% |
| thang | 2018-03 | 6.948 | 1.296 | 18,65% | 3,81 | 5,0 | 16,22 | +6,78% |
| thang | 2018-06 | 6.072 | 71 | 1,17% | 4,31 | 5,0 | 9,24 | −9,67% |
| thang | 2018-08 | 6.330 | 385 | 6,08% | 4,31 | 5,0 | 7,73 | +3,47% |
| quy | 2016Q4 | 263 | 2 | 0,76% | 4,02 | 5,0 | 19,25 | — |
| quy | 2017Q1 | 4.911 | 176 | 3,58% | 4,19 | 5,0 | 12,89 | — |
| quy | 2017Q2 | 8.918 | 338 | 3,79% | 4,21 | 5,0 | 12,43 | +81,59% |
| quy | 2017Q3 | 12.125 | 403 | 3,32% | 4,28 | 5,0 | 11,50 | +35,96% |
| quy | 2017Q4 | 17.144 | 1.467 | 8,56% | 4,08 | 5,0 | 14,33 | +41,39% |
| quy | 2018Q1 | 20.468 | 2.604 | 12,72% | 3,94 | 5,0 | 15,69 | +19,39% |
| quy | 2018Q2 | 19.546 | 805 | 4,12% | 4,25 | 5,0 | 10,75 | −4,50% |
| quy | 2018Q3 | 12.448 | 585 | 4,70% | 4,31 | 5,0 | 8,32 | −36,31% |

### 5.3 Biểu đồ và diễn giải

Các biểu đồ đọc tham số từ `cau_hinh.yaml`, lưu PNG ở DPI 150 vào `ket_qua/hinh/` và không mở cửa sổ `plt.show()`. Hai hình theo tháng (Hình 5 và Hình 6) dùng ngưỡng tối thiểu 30 đơn duy nhất cho một tháng, khớp với bảng tổng hợp.

![Điểm đánh giá theo tình trạng giao](ket_qua/hinh/diem_danh_gia_dung_hen_va_tre.png)

*Hình 4. Điểm đánh giá trung bình và trung vị của nhóm giao đúng hẹn và nhóm giao trễ.*

**Diễn giải Hình 4.** Điểm trung bình của nhóm giao đúng hẹn là 4,29 so với 2,27 của nhóm giao trễ, chênh khoảng 2,02 điểm trên thang 1–5. Trung vị là 5 và 1: vì 1 là điểm thấp nhất, ít nhất một nửa số đơn giao trễ nhận điểm thấp nhất, trong khi ít nhất một nửa số đơn đúng hẹn nhận điểm tối đa. Sự khác biệt vì vậy không chỉ nằm ở vài giá trị cực đoan kéo trung bình mà ở toàn bộ phân bố điểm. Kết luận: trong tập đơn đã giao và có đánh giá, giao trễ đi cùng mức hài lòng thấp hơn rất rõ; đây là so sánh mô tả giữa hai nhóm, chưa chứng minh giao trễ là nguyên nhân duy nhất làm điểm giảm.

![Tỷ lệ giao trễ theo tháng đặt hàng](ket_qua/hinh/ty_le_giao_tre_theo_thang.png)

*Hình 5. Tỷ lệ đơn giao trễ (%) theo tháng đặt hàng, chỉ gồm tháng có ít nhất 30 đơn duy nhất.*

**Diễn giải Hình 5.** Tỷ lệ giao trễ không giữ một mức cố định: trong các tháng đủ ngưỡng, thấp nhất khoảng 0,76% (`2016-10`) và cao nhất khoảng 18,65% (`2018-03`), tức đỉnh cao hơn đáy hơn 24 lần và cao hơn gần ba lần mức chung 6,66%. Một số tháng đầu năm 2018 có đỉnh cao hơn các tháng liền kề. Kết luận: con số 6,66% toàn kỳ che đi sự biến động lớn theo thời gian, nên chất lượng giao hàng cần được theo dõi theo từng tháng. Không nên suy từ một đỉnh đơn lẻ ra xu hướng dài hạn; cần đọc tỷ lệ cùng số đơn của tháng tương ứng trong Bảng 7.

![Tăng trưởng số đơn và tỷ lệ giao trễ](ket_qua/hinh/tang_truong_don_va_ty_le_tre.png)

*Hình 6. Tăng trưởng số đơn theo tháng (%) và tỷ lệ giao trễ (%) trên cùng trục thời gian.*

**Diễn giải Hình 6.** Hai đồ thị con đặt tăng trưởng số đơn và tỷ lệ trễ trên cùng trục tháng. Các tháng đơn tăng mạnh không luôn đi kèm tỷ lệ trễ tăng mạnh; hệ số tương quan giữa hai chỉ số là −0,109 trên 19 tháng có tăng trưởng hợp lệ. Giá trị gần 0 cho thấy trong dữ liệu này tốc độ tăng đơn hầu như không giải thích được biến động tỷ lệ trễ theo một quan hệ tuyến tính; nguyên nhân của các tháng trễ nhiều cần tìm ở yếu tố khác (nhóm không có dữ liệu để kiểm tra trong phạm vi đồ án). Tăng trưởng chỉ tính khi tháng hiện tại và tháng ngay trước đều đủ 30 đơn, nên tháng đầu chuỗi hoặc tháng sau một khoảng thiếu không có giá trị.

![Điểm đánh giá theo số ngày giao trễ](ket_qua/hinh/tuong_quan_thoi_gian_va_diem.png)

*Hình 7. Điểm đánh giá trung bình tại từng mức số ngày giao trễ; kích thước điểm tỷ lệ với số đơn.*

**Diễn giải Hình 7.** Mỗi điểm là điểm trung bình tại một mức số ngày giao trễ; nhóm đúng hẹn nằm ở mốc 0. Hệ số tương quan ghi trên hình xấp xỉ −0,26 giữa số ngày giao trễ của từng đơn và điểm: trễ càng nhiều thì điểm càng thấp, nhưng các mức trễ rất dài có ít đơn nên điểm trung bình dao động mạnh. Cần phân biệt với hệ số −0,334 trong Bảng 6: hệ số đó đo **toàn bộ thời gian giao thực tế** (từ đặt hàng đến nhận hàng), còn Hình 7 đo **số ngày trễ so với ngày hẹn**; hai hệ số đo hai biến khác nhau và không thay thế cho nhau. Vì 93,34% số đơn đúng hẹn cùng dồn ở mốc 0 nên quan hệ tuyến tính trên số ngày trễ bị làm loãng; bình phương của −0,334 xấp xỉ 0,11, tức thời gian giao chỉ giải thích khoảng 11% phương sai của điểm theo mô hình tuyến tính.

![Tỷ lệ giao trễ theo bang của khách hàng](ket_qua/hinh/ty_le_giao_tre_theo_bang.png)

*Hình 8. Tỷ lệ đơn giao trễ (%) theo bang của khách hàng (`customer_state`).*

**Diễn giải Hình 8.** Tỷ lệ trễ khác nhau rõ giữa các bang. Trong lần chạy này, AL có tỷ lệ khoảng 20,81% (82/394 đơn) và MA khoảng 17,13% (122/712 đơn), gấp khoảng 3,1 và 2,6 lần mức chung 6,66%. Hình giúp nhận diện nơi cần xem xét thêm, nhưng không đủ để kết luận nguyên nhân thuộc về hạ tầng giao hàng của bang: quy mô đơn mỗi bang khác nhau, tỷ lệ ở bang ít đơn dao động mạnh hơn, và vị trí khách không mô tả đầy đủ tuyến vận chuyển. Khi so sánh các bang cần trình bày cả tỷ lệ lẫn mẫu số.

### 5.4 Trả lời câu hỏi phân tích

1. **Biến động theo tháng/quý.** Tỷ lệ giao trễ dao động từ 0,76% đến 18,65% giữa các tháng đủ 30 đơn (Hình 5), quanh mức chung 6,66%. Điểm trung bình và trung vị theo từng kỳ có trong Bảng 7.
2. **Đúng hẹn so với giao trễ.** Nhóm đúng hẹn có điểm trung bình/trung vị 4,29/5,0; nhóm giao trễ 2,27/1,0, thấp hơn khoảng 2 điểm ở trung bình và 4 điểm ở trung vị (Hình 4). Phép so sánh này tính trên toàn kỳ, chưa tách riêng từng tháng hay quý.
3. **Tương quan.** Hệ số Pearson giữa thời gian giao thực tế và điểm là −0,334 trên 95.824 cặp: dấu âm, mức yếu đến vừa; thời gian giao càng dài thì điểm có xu hướng thấp hơn.
4. **Tăng trưởng đơn và giao trễ.** Hệ số −0,109 trên 19 tháng gần 0 và dựa trên ít điểm, nên không cho thấy mối liên hệ rõ rệt giữa tăng trưởng đơn và tỷ lệ giao trễ.

## 6. Kiểm chứng

### 6.1 Tổng quan các ca kiểm thử

Dự án có **60 ca kiểm thử tự động** trong bốn tệp `tests/test_*.py`, chạy bằng `pytest -q` từ thư mục gốc kho; cả 60 ca đều đạt. Các test dùng bảng mẫu nhỏ hoặc `tmp_path` để kiểm tra kết quả có thể tính tay, không phụ thuộc dữ liệu Olist thật hay mạng.

| Tệp kiểm thử | Mô-đun | Số ca | Nội dung chính |
|---|---|---:|---|
| `test_nap.py` và `test_bieu_do.py` | `nap.py`, `bieu_do.py` | 30 | Đọc CSV/JSON hợp lệ; tệp thiếu, rỗng, JSON sai định dạng, thiếu cột; giữ nguyên ngày thô; ghép một–nhiều, khoá mồ côi, quan hệ khoá sai; tệp thô đổi byte thì SHA-256 không còn khớp; năm PNG được tạo và không rỗng; bảng rỗng, thiếu cột, thiếu `customer_state` báo lỗi; phân nhóm trễ theo ngày; bỏ tháng dưới ngưỡng; tăng trưởng dùng tháng liền kề; dpi không dưới 150; backend `Agg`; lỗi không ghi được thư mục hình |
| `test_lam_sach.py` | `lam_sach.py` | 17 | Ép ngày, loại trùng, giữ đánh giá mới nhất, chuẩn hoá trạng thái, lọc đơn chưa giao/điểm thiếu/điểm ngoài thang, bốn ca biên, ba ca bất biến, năm ca về `thong_ke_lam_sach` và `chuan_hoa_chuoi` |
| `test_phan_tich.py` | `phan_tich.py` | 13 | Tổng hợp tháng/quý, chỉ số toàn mẫu, tương quan, dữ liệu rỗng/thiếu, cấu hình sai, tính nhất quán `chay()`, tăng trưởng quý, ngưỡng, kỳ thiếu, đơn vị ngày/giờ |

Danh sách đầy đủ từng ca của bốn tệp kiểm thử nằm ở Phụ lục B. Kiểm tra định dạng mã của bốn tệp phần nạp và biểu đồ bằng `ruff` cho kết quả `All checks passed!`.

### 6.2 Ba ca biên

**Bảng 8.** Ba ca biên bắt buộc, kiểm thử ở cả giai đoạn làm sạch và phân tích

| Ca biên | Đầu vào | Kết quả mong đợi | Test (làm sạch) |
|---|---|---|---|
| Bảng rỗng | `pd.DataFrame()` | Ném `BangRongError` | `test_lam_sach_bang_rong_nem_bang_rong_error` |
| Thiếu cột bắt buộc | Bỏ cột `order_purchase_timestamp` (ở phân tích: bảng chỉ có `order_id`) | Ném `ThieuCotError`, thông báo nêu tên cột | `test_lam_sach_thieu_cot_bat_buoc_nem_thieu_cot_error` |
| Cột toàn `NaN` | `review_score` toàn `None` | Ném `BangRongError` (ở làm sạch: `review_score` thuộc `cot_bat_buoc` nên mọi dòng bị loại; ở phân tích: cột không có giá trị để tính chỉ số) | `test_lam_sach_cot_diem_toan_nan_nem_bang_rong_error` |

Ngoài ba ca trên có ca mở rộng `test_lam_sach_loc_het_dong_nem_bang_rong_error`: dữ liệu không rỗng, đủ cột nhưng bị loại hết ở bước lọc (đơn huỷ, thiếu ngày giao); thông báo lỗi chứa chữ "hop le". Ở phần phân tích, ca cột toàn `NaN` còn kiểm tra trường hợp thiếu toàn bộ ngày giao thực tế khiến thời gian giao không tính được.

### 6.3 Ca kiểm thử bất biến của `thong_ke_lam_sach`

Test `test_thong_ke_lam_sach_bat_bien_so_voi_so_tinh_tay` so kết quả hàm với **số tính tay** trên hai bảng nhỏ cố định (bảng trước 5 dòng, bảng sau 4 dòng). Giá trị mong đợi: `{"gia_tri_thieu": 1, "ban_ghi_trung": 1, "kieu_sai": 1, "danh_muc_chuan_hoa": 1}`.

**Bảng 9.** Cách tính tay bốn chỉ số

| Khoá | Cách tính tay | Kết quả |
|---|---|---:|
| `gia_tri_thieu` | Ô thiếu trước: 2 (ngày giao) + 1 (điểm) = 3; sau: 1 (`NaT`) + 1 (điểm) = 2; giảm 1 | 1 |
| `ban_ghi_trung` | Dòng lặp theo `order_id`: trước 1 (`o4`), sau 0 | 1 |
| `kieu_sai` | Cột đổi kiểu: `order_delivered_customer_date` (chuỗi sang `datetime`) | 1 |
| `danh_muc_chuan_hoa` | Giá trị phân biệt của `order_status`: trước 3 (`delivered`, `Delivered`, `canceled`), sau 2 | 1 |

Ngoài ca bất biến này, test `test_thong_ke_lam_sach_tra_dung_bon_khoa` kiểm tra hàm trả đúng bốn khoá với mọi giá trị là `int`, và `test_thong_ke_lam_sach_bang_rong_nem_bang_rong_error` kiểm tra bảng trước rỗng thì ném `BangRongError`. Nhóm bất biến của `lam_sach` còn có ba test kiểm tra hàm không sửa DataFrame đầu vào, gọi hai lần cho cùng kết quả và không phụ thuộc thứ tự dòng đầu vào.

### 6.4 Đối chiếu tính tay cho mô-đun phân tích

Hàm `_tao_du_lieu_mau()` tạo sáu đơn trong quý I/2018; ca `test_tong_hop_tinh_tay_va_nguong` đặt ngưỡng 2 đơn để kiểm tra trường hợp vừa đủ điều kiện (ngưỡng khi chạy dữ liệu Olist vẫn là 30).

**Bảng 10.** Sáu đơn mẫu và giá trị tính tay

| Tháng | Mã đơn | Thời gian giao (ngày) | Điểm | Đơn trễ | Tỷ lệ trễ | Tăng trưởng |
|---|---|---|---|---|---:|---:|
| 01/2018 | o1, o2 | 4, 15 | 5, 1 | o2 | 1/2 = 50% | chưa có kỳ trước |
| 02/2018 | o3, o4 | 5, 18 | 5, 2 | o4 | 1/2 = 50% | 0% |
| 03/2018 | o5, o6 | 4, 5 | 4, 5 | không có | 0/2 = 0% | 0% |

Tháng 1: thời gian giao trung bình (4 + 15)/2 = 9,5 ngày, điểm trung bình (5 + 1)/2 = 3. Toàn mẫu: tỷ lệ trễ 2/6 ≈ 0,3333; bốn đơn đúng hẹn có điểm trung bình (5 + 5 + 4 + 5)/4 = 4,75; hai đơn trễ có điểm trung bình (1 + 2)/2 = 1,5. Chương trình trả đúng các giá trị này. Hai tháng có tăng trưởng hợp lệ đều tăng 0% nên độ lệch chuẩn của biến tăng trưởng bằng 0; chương trình ghi hai cặp quan sát và trả `None` cho hệ số Pearson, đúng quy tắc ở Mục 1.3. Để kiểm tra trường hợp tính được hệ số, một ca riêng dùng bốn tháng có số đơn 2, 3, 3, 6 với ba cặp (1/2, 0), (0, 2/3), (1, 1/2).

### 6.5 Kết quả chạy kiểm thử và chạy trên dữ liệu thật

```text
python -m pytest -q
60 passed in 2.45s
```

Toàn bộ 60 ca kiểm thử trên được chạy và ghi nhận thống nhất trên môi trường **Python 3.13.17** (với `pytest 9.2.0`). Kết quả theo từng phần: `test_lam_sach.py` 17 ca đạt (3,57 s); `test_nap.py` cùng `test_bieu_do.py` 30 ca đạt (2,93 s); `test_phan_tich.py` 13 ca đạt (1,47 s). Các thời gian đo trên máy của từng thành viên nên không cộng lại được.

![Kết quả chạy pytest](tai_lieu/kiem_thu_60_passed.png)

*Hình 9. Kết quả chạy `pytest` cho toàn bộ dự án.*

Ngoài kiểm thử đơn vị, lệnh `python chay.py --giai-doan tat-ca` chạy trên dữ liệu thật hoàn tất với dòng `[xong]`. Nhật ký ghi ba bảng nguồn 99.441, 99.224 và 99.441 dòng; bảng sau ghép 99.992 dòng; bảng sau làm sạch 95.824 dòng; chương trình tạo đủ năm PNG trong `ket_qua/hinh/`. Đây là thử nghiệm tích hợp bổ sung cho các kiểm thử đơn vị.

## 7. Giới hạn của kết quả

- **Tương quan không phải nhân quả.** Các hệ số −0,334, −0,26 và −0,109 chỉ cho biết mức đi cùng nhau của hai biến, không chứng minh giao chậm gây điểm thấp. Chênh lệch điểm giữa hai nhóm (Hình 4) cũng chỉ là so sánh mô tả.
- **Phạm vi đơn.** Mọi kết luận chỉ áp dụng cho đơn đã giao, có đủ ngày giao và có điểm đánh giá (mục 6 và 8 của Bảng 3). Chúng không đại diện cho đơn huỷ, chưa giao, và khách không để lại đánh giá có thể khác nhóm có đánh giá. Tỷ lệ trễ 6,66% là của tập đơn đã giao **và có đánh giá**.
- **Tháng ít đơn và ngưỡng 30.** Bảng tổng hợp, hệ số tương quan và hai biểu đồ theo tháng bỏ kỳ dưới 30 đơn duy nhất; kỳ liền sau kỳ bị bỏ không có tăng trưởng. Các tháng rất ít đơn ở đầu và cuối chuỗi thời gian làm tỷ lệ trễ và tốc độ tăng trưởng nhiễu.
- **Cỡ mẫu của hệ số −0,109.** Chỉ dựa trên 19 tháng và đồ án không làm kiểm định thống kê, nên độ tin cậy thấp; giá trị gần 0 chưa đủ để khái quát.
- **Điểm theo nhóm chỉ tính toàn kỳ.** So sánh điểm đúng hẹn/giao trễ tính trên cả kỳ; bảng tổng hợp theo tháng/quý chưa tách điểm theo hai nhóm này.
- **Hình 7.** Mọi đơn đúng hẹn gộp ở mốc 0 ngày trễ, còn các mức trễ rất dài có ít đơn nên điểm trung bình tại đó dễ dao động.
- **Hình 8.** Tỷ lệ ở bang ít đơn dễ dao động; vị trí khách không mô tả đầy đủ tuyến vận chuyển hay nguyên nhân trễ, nên cần đọc cả mẫu số trước khi so sánh các bang hoặc đề xuất giải pháp.
- **Độ chi tiết thời gian.** Giao trễ tính theo ngày lịch: đơn giao muộn vài giờ trong ngày dự kiến vẫn tính là đúng hẹn.
- **Chọn đánh giá mới nhất.** Với đơn có nhiều đánh giá, chỉ giữ đánh giá mới nhất (551 dòng bị loại); chọn quy tắc khác sẽ đổi điểm của các đơn này.

## 8. Phân công và lịch sử làm việc

### 8.1 Bảng phân công

**Bảng 11.** Phân công theo mô-đun (số commit lấy từ `git shortlog -sn`)

| Thành viên | MSSV | Vai trò / mô-đun phụ trách | Tổng commit cá nhân |
|---|---|---|---:|
| Bùi Chấn Vũ | 24110274 | Trưởng kỹ thuật: `cau_hinh.py`, `lop_co_so.py` (ngoại lệ, `BoNap`, `QuyTrinh`), `chay.py`; mục `chung` và `khao_sat` của `cau_hinh.yaml`; `README.md`, từ điển dữ liệu | **39** *(35 `Bui Chan Vu` + 4 `buichanvu1-coder`)* |
| Phạm Ngọc Hải | 24110153 | `nap.py`, `bieu_do.py`, `test_nap.py`, `test_bieu_do.py`; mục `nap` và `bieu_do` của YAML | **33** *(`PhamNgocHai240306`)* |
| Lường Thị Hoài Linh | 24110195 | `lam_sach.py` (lớp `BoLamSach`), `test_lam_sach.py`; mục `lam_sach` của YAML | **16** *(15 `Luong Thi Hoai Linh` + 1 `Lường Hoài Linh`)* |
| Ngô Nguyễn Huy Khương | 24110191 | `phan_tich.py` (lớp `PhanTich`), `test_phan_tich.py`; mục `phan_tich` của YAML: tổng hợp theo kỳ, tính chỉ số, kiểm thử | **13** *(`huykhuong2345`)* |

*Ghi chú: Một số commit của Bùi Chấn Vũ và Lường Thị Hoài Linh dùng hai tên hiển thị Git khác nhau do cấu hình trên nhiều máy.*

### 8.2 Tiến độ theo tuần

Thống kê commit theo lịch sử Git toàn dự án (từ 23/11/2026 đến 20/12/2026):

| Tuần | Bùi Chấn Vũ | Phạm Ngọc Hải | Lường Thị Hoài Linh | Ngô Nguyễn Huy Khương | Tổng |
|---|---:|---:|---:|---:|---:|
| **Tuần 1** (23–29/11/2026) | 0 | 0 | 0 | 0 | 0 |
| **Tuần 2** (30/11–06/12/2026) | 4 | 0 | 1 | 0 | 5 |
| **Tuần 3** (07–13/12/2026) | 11 | 18 | 11 | 7 | 47 |
| **Tuần 4** (14–20/12/2026) | 19 | 13 | 3 | 4 | 39 |

*Lưu ý: Bảng trên chỉ thống kê commit trên nhánh chính của từng tác giả trong khoảng ngày tương ứng (chưa tính các commit hợp nhất hoặc lệch múi giờ nếu có).*

### 8.3 Công cụ AI hỗ trợ

Nhóm dùng Gemini và Claude (Anthropic) để đề xuất dàn ý và bản nháp mã nguồn, lên kế hoạch đề tài và chỉnh câu chữ cho nội dung báo cáo. Nhóm đọc, chỉnh sửa và chạy lại mã trước khi đưa vào kho; mọi số liệu trong báo cáo lấy từ `ket_qua/tom_tat.json` do pipeline tự sinh ra, không do AI cung cấp. Mỗi thành viên chịu trách nhiệm và giải thích được phần mã đứng tên mình.

\newpage

## Phụ lục A. Tái lập kết quả và kiểm tra tính toàn vẹn dữ liệu

**Chạy lại.** Chạy từ thư mục gốc kho, không cần mạng:

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows; macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python chay.py --giai-doan tat-ca
pytest -q
```

Thư viện ghim `==` trong `requirements.txt`; seed cố định `chung.seed: 2026` trong `cau_hinh.yaml`. Đặt sáu tệp CSV vào `data/raw/` (chỉ đọc, không mở bằng Excel rồi lưu lại). `data/raw/` được nộp kèm trong tệp zip vì tổng dung lượng khoảng 112,6 MB (dưới 200 MB).

**Thời gian chạy** (đo từ `nhat_ky.log`, máy Windows):
- Nạp: **6,1 s**
- Làm sạch: **7,8 s**
- Phân tích: **2,1 s**
- Biểu đồ: **3,9 s** *(15:33:19,177 → 15:33:23,114)*
- Tổng cả bốn giai đoạn: **~20,0 s**
- **Cấu hình máy:** Windows, RAM **16,0 GB** (2133 MHz), đồ hoạ `Intel(R) UHD Graphics 620`, CPU `Intel(R) Core(TM) i5-8365U CPU @ 1.60GHz` (4 nhân, 8 luồng).

**SHA-256 của sáu tệp thô** (khớp mục `nap.sha256` trong `cau_hinh.yaml`):

| Tệp | SHA-256 |
|---|---|
| `olist_customers_dataset.csv` | `983a422239e1712ded753b3bf9ecf47dc73f144d306029dcfa99e70a226883d2` |
| `olist_geolocation_dataset.csv` | `b514f6fc991b9566aeba02aa5d67e2c3630f034b60a0e05aa0d082a3b66d88d6` |
| `olist_order_items_dataset.csv` | `0bc4d068c4fe38cbb01bd90e8746e3c613fe7b4baef75fab7b0e329701c3e279` |
| `olist_order_reviews_dataset.csv` | `012b61c7593e34f51fa614efdf802b9c7056ce6aae5307ddb93236e7cfc797d7` |
| `olist_orders_dataset.csv` | `8df58ef3d2d7e9944010f7beecd9b75367f5588ec6e3c91cec19ae3345ef9ecf` |
| `olist_sellers_dataset.csv` | `1f643d2b950373b85735e7794b20986f528d7a000432e7c6f9bcbb44d0846a0e` |

## Phụ lục B. Danh sách đầy đủ các ca kiểm thử

### B.1 `tests/test_lam_sach.py` (17 ca)

Test dùng quy tắc thật từ mục `lam_sach` của `cau_hinh.yaml` (`CauHinh.mac_dinh()`); dữ liệu mẫu do hàm `_dong()` sinh ra, ngày ở dạng chuỗi như khi đọc từ CSV.

| # | Nhóm | Tên test | Kiểm tra điều gì |
|---:|---|---|---|
| 1 | Ca thường | `test_lam_sach_ep_ngay_thanh_datetime` | Cột ngày được ép sang `datetime64` |
| 2 | Ca thường | `test_lam_sach_loai_dong_trung_hoan_toan` | Dòng trùng hoàn toàn bị loại, còn `o1`, `o2` |
| 3 | Ca thường | `test_lam_sach_giu_danh_gia_moi_nhat_cho_moi_don` | Đơn có 2 đánh giá chỉ giữ đánh giá có `review_answer_timestamp` mới nhất (điểm 5) |
| 4 | Ca thường | `test_lam_sach_chuan_hoa_trang_thai_va_cat_khoang_trang_ma_don` | `"  Delivered "` thành `delivered`; `"  o1 "` thành `o1` |
| 5 | Ca thường | `test_lam_sach_loai_don_chua_giao_diem_thieu_va_diem_ngoai_thang` | Loại đơn huỷ, điểm 7, điểm thiếu; còn `o1`, `o5`; chỉ số đánh lại `[0, 1]` |
| 6 | Ca biên | `test_lam_sach_bang_rong_nem_bang_rong_error` | Bảng rỗng |
| 7 | Ca biên | `test_lam_sach_thieu_cot_bat_buoc_nem_thieu_cot_error` | Thiếu cột bắt buộc |
| 8 | Ca biên (mở rộng) | `test_lam_sach_loc_het_dong_nem_bang_rong_error` | Lọc xong không còn dòng hợp lệ |
| 9 | Ca biên | `test_lam_sach_cot_diem_toan_nan_nem_bang_rong_error` | Cột toàn `NaN` |
| 10 | Bất biến | `test_lam_sach_khong_sua_df_dau_vao` | Không sửa DataFrame đầu vào |
| 11 | Bất biến | `test_lam_sach_goi_hai_lan_cho_cung_ket_qua` | Gọi hai lần cho cùng kết quả |
| 12 | Bất biến | `test_lam_sach_ket_qua_khong_phu_thuoc_thu_tu_dong_dau_vao` | Đảo thứ tự dòng vẫn cùng kết quả |
| 13 | `thong_ke_lam_sach` | `test_thong_ke_lam_sach_tra_dung_bon_khoa` | Đúng 4 khoá, mọi giá trị là `int` |
| 14 | `thong_ke_lam_sach` | `test_thong_ke_lam_sach_bat_bien_so_voi_so_tinh_tay` | So với số tính tay (Mục 6.3) |
| 15 | `thong_ke_lam_sach` | `test_thong_ke_lam_sach_bang_rong_nem_bang_rong_error` | Bảng trước rỗng thì ném `BangRongError` |
| 16 | `chuan_hoa_chuoi` | `test_chuan_hoa_chuoi_bo_dau_ha_chu_cat_khoang_trang` | `"  Đã   Giao "` thành `"da giao"` |
| 17 | `chuan_hoa_chuoi` | `test_chuan_hoa_chuoi_giu_nguyen_nan` | `None`/`NaN` được giữ nguyên |

### B.2 `tests/test_phan_tich.py` (13 ca)

Dùng bảng mẫu nhỏ và `CauHinhGia` để kiểm tra từng quy tắc độc lập với dữ liệu Olist.

| STT | Nội dung | Điều kiện được kiểm tra |
|---:|---|---|
| 1 | Tổng hợp tháng | Ba tháng đều có 2 đơn, số đơn trễ lần lượt là 1, 1 và 0 |
| 2 | Chỉ số toàn mẫu | 2/6 đơn trễ; điểm trung bình hai nhóm là 4,75 và 1,5 |
| 3 | Tương quan theo tháng | Hệ số khớp phép tính từ ba cặp tăng trưởng và tỷ lệ trễ lập trước |
| 4 | Dữ liệu rỗng hoặc thiếu | Đúng ngoại lệ cho bảng rỗng, thiếu cột hoặc cả cột không có dữ liệu |
| 5 | Cấu hình không hợp lệ | Từ chối đơn vị trễ theo tuần và kỳ tổng hợp theo năm |
| 6 | Tính nhất quán | `chay()` trả cùng bảng và từ điển như khi gọi riêng hai phương thức |
| 7 | Phân loại kỳ | Ba dòng tháng và một dòng quý I gồm 6 đơn, 2 đơn trễ |
| 8 | Tăng trưởng quý | Số đơn từ 6 xuống 4 cho tăng trưởng 4/6 − 1 ≈ −33,33% |
| 9 | Lọc theo ngưỡng | Giữ quý đủ ngưỡng khi các tháng bị loại; bảng rỗng khi mọi kỳ bị loại |
| 10 | Thiếu tháng | Không dùng tháng 1 tính tăng trưởng tháng 3 khi thiếu tháng 2 |
| 11 | Tháng dưới ngưỡng | Tháng 2 chỉ có 1 đơn, dưới ngưỡng thử là 2, nên tháng 3 không có tăng trưởng |
| 12 | Đơn vị ngày và giờ | Giao lúc 18 giờ so với hạn 0 giờ cùng ngày: đúng hạn theo ngày, trễ theo giờ |
| 13 | Mã đơn trùng và ngày thiếu | Mẫu có 7 mã đơn duy nhất và 7 cặp thời gian giao – điểm hợp lệ |

### B.3 `tests/test_nap.py` và `tests/test_bieu_do.py` (30 ca)

Kết quả từ `pytest tests/test_nap.py tests/test_bieu_do.py --collect-only -q`:

1. `tests/test_nap.py::test_nap_csv_doc_file_hop_le`
2. `tests/test_nap.py::test_nap_csv_bao_loi_khi_thieu_file`
3. `tests/test_nap.py::test_nap_csv_bao_loi_khi_file_rong`
4. `tests/test_nap.py::test_nap_json_doc_file_hop_le`
5. `tests/test_nap.py::test_nap_json_bao_loi_khi_thieu_file`
6. `tests/test_nap.py::test_nap_json_bao_loi_khi_file_rong`
7. `tests/test_nap.py::test_nap_json_bao_loi_khi_khong_co_ban_ghi`
8. `tests/test_nap.py::test_nap_json_bao_loi_khi_json_sai_dinh_dang`
9. `tests/test_nap.py::test_nap_csv_bao_loi_khi_thieu_cot_bat_buoc`
10. `tests/test_nap.py::test_nap_csv_giu_nguyen_gia_tri_ngay_sai`
11. `tests/test_nap.py::test_ghep_bang_one_to_many_tang_dong_khi_khoa_phai_trung`
12. `tests/test_nap.py::test_ghep_bang_dem_khoa_mo_coi_o_bang_phai`
13. `tests/test_nap.py::test_ghep_bang_bao_loi_khi_khoa_bang_goc_bi_trung`
14. `tests/test_nap.py::test_ghep_bang_bao_loi_khi_khoa_phai_trung_voi_many_to_one`
15. `tests/test_nap.py::test_ghep_bang_bao_loi_khi_thieu_cot_khoa`
16. `tests/test_nap.py::test_ghep_bang_bao_loi_khi_bang_rong`
17. `tests/test_nap.py::test_nap_du_lieu_dung_thu_muc_duoc_truyen`
18. `tests/test_nap.py::test_trinh_nap_kiem_sha256_khi_doc_raw_chinh`
19. `tests/test_bieu_do.py::test_ve_bieu_do_luu_du_nam_tep_png`
20. `tests/test_bieu_do.py::test_ve_bieu_do_bao_loi_khi_bang_rong`
21. `tests/test_bieu_do.py::test_ve_bieu_do_bao_loi_khi_thieu_cot`
22. `tests/test_bieu_do.py::test_phan_nhom_giao_theo_ngay_khong_theo_gio`
23. `tests/test_bieu_do.py::test_bieu_do_yeu_cau_dpi_toi_thieu_150[0]`
24. `tests/test_bieu_do.py::test_bieu_do_yeu_cau_dpi_toi_thieu_150[149]`
25. `tests/test_bieu_do.py::test_bieu_do_yeu_cau_dpi_toi_thieu_150[True]`
26. `tests/test_bieu_do.py::test_ty_le_thang_dem_don_duy_nhat_va_loc_thang_it_don`
27. `tests/test_bieu_do.py::test_ve_bieu_do_thieu_bang_khong_tao_png`
28. `tests/test_bieu_do.py::test_bieu_do_dung_backend_agg`
29. `tests/test_bieu_do.py::test_ve_bieu_do_bao_loi_khi_khong_ghi_duoc`
30. `tests/test_bieu_do.py::test_tang_truong_dung_thang_lien_ke_va_dem_don_duy_nhat`

## Phụ lục C. Từ điển dữ liệu đầy đủ

Tài liệu mô tả mọi cột và khoá mà pipeline đọc hoặc sinh ra, theo thứ tự các giai đoạn `nap` → `lam-sach` → `phan-tich` → `bieu-do`. Tên cột, kiểu và số dòng đối chiếu với mã nguồn (`nap.py`, `lam_sach.py`, `phan_tich.py`, `bieu_do.py`), `ket_qua/nhat_ky.log` và `ket_qua/tom_tat.json`. Những chỗ phụ thuộc `cau_hinh.yaml` được ghi rõ ở mục C.6.

### C.1 Tệp dữ liệu qua từng giai đoạn

| Giai đoạn | Tệp | Số dòng × cột | Ghi chú |
|---|---|---|---|
| Thô | `data/raw/olist_orders_dataset.csv` | 99441 × 8 | Bảng gốc, mỗi dòng một đơn |
| Thô | `data/raw/olist_order_reviews_dataset.csv` | 99224 × 7 | Một đơn có thể có nhiều đánh giá |
| Thô | `data/raw/olist_customers_dataset.csv` | 99441 × 5 | Mỗi `customer_id` một dòng |
| Nạp | `data/interim/du_lieu_ghep.csv` | 99992 × 18 | Ghép trái `danh_gia` (một-nhiều) rồi `khach_hang` (nhiều-một); chưa làm sạch, cột ngày còn là chuỗi |
| Làm sạch | `data/processed/du_lieu_sach.csv` | 95824 × 18 | Chỉ đơn `delivered` có đủ ngày giao và điểm; mỗi `order_id` một dòng; sắp theo `order_id` |
| Phân tích | `ket_qua/bang/<tep_bang_tong_hop>` | một dòng mỗi kỳ | Bảng tổng hợp theo tháng và quý (mục C.4) |
| Phân tích | `ket_qua/tom_tat.json` | — | Chỉ số trả lời câu hỏi (mục C.5) |

Số cột 18 = 8 (đơn hàng) + 6 (đánh giá, trừ khoá `order_id`) + 4 (khách hàng, trừ khoá `customer_id`). Giai đoạn làm sạch không thêm hay bỏ cột.

Tệp CSV không lưu kiểu dữ liệu: mỗi giai đoạn đọc lại bằng `pd.read_csv`, nên cột ngày luôn là chuỗi lúc đọc và được ép lại bằng `pd.to_datetime` ở giai đoạn sau.

### C.2 Cột của bảng ghép và bảng sạch (18 cột)

"Kiểu sau làm sạch" là kiểu trong bộ nhớ ngay sau `BoLamSach.xu_ly`. Định dạng ngày lấy từ `lam_sach.dinh_dang_ngay`.

#### Từ `olist_orders_dataset.csv` (bảng gốc)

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

#### Từ `olist_order_reviews_dataset.csv`

| Cột | Kiểu sau làm sạch | Ý nghĩa | Xử lý trong pipeline |
|---|---|---|---|
| `review_id` | chuỗi | Mã đánh giá | Là khoá phụ khi sắp xếp để chọn một đánh giá cho mỗi đơn |
| `review_score` | số thực | Điểm đánh giá, số nguyên từ 1 đến 5 (lưu dạng `5.0`) | Ép số (`coerce`); bắt buộc (loại 646 đơn không có điểm); loại điểm ngoài `diem_hop_le` (0 dòng) |
| `review_comment_title` | chuỗi | Tiêu đề nhận xét (đa số thiếu) | Giữ nguyên `NaN`, không dùng |
| `review_comment_message` | chuỗi | Nội dung nhận xét (nhiều dòng thiếu) | Giữ nguyên `NaN`, không dùng |
| `review_creation_date` | datetime | Thời điểm gửi khảo sát cho khách | Ép datetime; không dùng trong phân tích |
| `review_answer_timestamp` | datetime | Thời điểm khách trả lời khảo sát | Ép datetime; là khoá sắp xếp chính để giữ đánh giá mới nhất (dòng thiếu mốc này xếp trước nên bị loại trước) |

#### Từ `olist_customers_dataset.csv`

| Cột | Kiểu sau làm sạch | Ý nghĩa | Xử lý trong pipeline |
|---|---|---|---|
| `customer_unique_id` | chuỗi | Mã định danh duy nhất của một người mua (một người có thể có nhiều `customer_id`) | Giữ nguyên, không dùng trong phân tích |
| `customer_zip_code_prefix` | số nguyên | Năm chữ số đầu của mã bưu chính (lưu dạng số nên có thể chỉ hiện 4 chữ số) | Giữ nguyên, không dùng |
| `customer_city` | chuỗi | Thành phố của khách | Giữ nguyên, không dùng |
| `customer_state` | chuỗi | Bang của khách (mã 2 chữ cái) | Giữ nguyên; `bieu_do.py` cắt khoảng trắng và viết hoa khi vẽ biểu đồ theo bang |

### C.3 Cột suy ra khi chạy (không ghi ra đĩa)

#### Trong `phan_tich.py` (`_tao_dac_trung`)

| Cột | Kiểu | Cách tính |
|---|---|---|
| `thoi_gian_giao` | số thực (ngày) | `order_delivered_customer_date − order_purchase_timestamp`, tính bằng NumPy (`timedelta64` chia cho số giây của đơn vị); giữ cả phần giờ; `don_vi_thoi_gian` quy định đơn vị |
| `giao_tre` | logic | `True` khi ngày giao > ngày dự kiến; với `don_vi_tre = ngay` cả hai được `normalize()` về 00:00 trước khi so sánh, nên giao trong ngày dự kiến là đúng hẹn |
| `ngay_mua_dt` | datetime | `order_purchase_timestamp` đã ép datetime, dùng để gán tháng/quý |

#### Trong `bieu_do.py`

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
| `ty_le_tre` | số thực, **đơn vị %** | `so_don_tre / so_don × 100`; khác bảng tổng hợp (mục C.4) lưu dạng 0–1 |
| `tang_truong` | số thực, **đơn vị %** | `(so_don / so_don tháng trước − 1) × 100`; `NaN` khi tháng trước dưới ngưỡng hoặc không có đơn |

Tháng có `so_don` nhỏ hơn `bieu_do.nguong_don_toi_thieu` được đặt `NaN` cho `ty_le_tre` và `tang_truong`, nên đồ thị để trống ở tháng đó.

### C.4 Bảng tổng hợp theo kỳ (`PhanTich.tong_hop`)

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

### C.5 `ket_qua/tom_tat.json`

#### Khoá cấp ngoài

| Khoá | Giai đoạn ghi | Ý nghĩa |
|---|---|---|
| `so_dong_tho` | làm sạch | Số dòng sau ghép, trước làm sạch (99992) |
| `so_dong_sach` | làm sạch, phân tích | Số dòng sau làm sạch (95824) |
| `thong_ke_lam_sach` | làm sạch | Bốn chỉ số khuyết tật |
| `ket_qua` | phân tích | Chỉ số trả lời câu hỏi |

#### `ket_qua`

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

#### `thong_ke_lam_sach`

Cả bốn chỉ số đều là hiệu "trước trừ sau", tính trên bảng ghép (đọc từ `interim`) và bảng sạch.

| Khoá | Cách tính | Lưu ý |
|---|---|---|
| `gia_tri_thieu` | Tổng ô `NaN`/`NaT` trước trừ sau | Gồm cả các ô thiếu biến mất cùng những dòng bị loại |
| `ban_ghi_trung` | Số dòng lặp theo `khoa_trung` trước trừ sau | Ở đây bằng 551 (đánh giá trùng của cùng một đơn) |
| `kieu_sai` | Số cột chung có dtype khác nhau giữa hai bảng | Bằng 7: bảy cột ngày từ chuỗi sang datetime |
| `danh_muc_chuan_hoa` | Tổng mức giảm số giá trị phân biệt trên các cột `cot_danh_muc` | Bằng 7 (8 trạng thái còn 1); gồm cả tác động của việc lọc `delivered` |

### C.6 Đối chiếu với `cau_hinh.yaml`

Đã đối chiếu với `cau_hinh.yaml` của nhóm:

- `lam_sach.cot_bat_buoc` gồm `order_id`, `order_status`, `order_purchase_timestamp`, `order_delivered_customer_date`, `order_estimated_delivery_date`, `review_score`. Nhật ký chỉ liệt kê hai cột có ô thiếu (ngày giao, điểm) vì các cột còn lại không thiếu ở các đơn `delivered`.
- `lam_sach.cot_danh_muc` chỉ có `order_status`, nên các cột chuỗi khác (`customer_city`, `customer_state`, …) giữ nguyên, không bỏ dấu hay hạ chữ.
- `lam_sach.cot_ngay` gồm đúng 7 cột ngày ở mục C.2, khớp `kieu_sai = 7`.
- `lam_sach.dinh_dang_ngay` là `%Y-%m-%d %H:%M:%S`.
- `phan_tich.ky_tong_hop` là `M` (tháng), `ky_bang` là `[M, Q]`, `nguong_don_toi_thieu` là 30.
- Mục `bieu_do` cần đủ: `dpi` (số nguyên từ 150), `nguong_don_toi_thieu` (số nguyên dương, mặc định 1 nếu thiếu; nên đặt 30 để khớp `phan_tich`), `kich_thuoc` (hai số dương), `mau` (`chinh`, `phu`, `trung_tinh`), `ten_tep` (5 khoá `diem`, `ty_le_thang`, `tang_truong`, `tuong_quan`, `ty_le_bang`, mỗi giá trị là tên tệp `.png`). Thiếu hoặc sai thì `BieuDo` báo `CauHinhError`. Khoá `dinh_dang` và `danh_sach` không còn được mã đọc.

## Tài liệu tham khảo

Olist. *Brazilian E-Commerce Public Dataset by Olist.* Kaggle. <https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce>. Giấy phép CC BY-NC-SA 4.0.