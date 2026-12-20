# Phân tích giao hàng trễ và điểm đánh giá trên dữ liệu Olist

Môn MTH10605 - Nhóm 6 - Lớp 24TTH. Thành viên: Bùi Chấn Vũ - 24110274, Lường Thị Hoài Linh - 24110195, Ngô Nguyễn Huy Khương - 24110191, Phạm Ngọc Hải - 24110153.

## Câu hỏi phân tích

Theo từng tháng và quý, tỷ lệ đơn giao trễ và điểm đánh giá trung bình/trung vị biến động thế nào; trên toàn bộ kỳ, điểm đánh giá của nhóm giao đúng hẹn khác nhóm giao trễ bao nhiêu (trung bình và trung vị); hệ số tương quan giữa thời gian giao thực tế (tính bằng NumPy) và điểm đánh giá ra sao; và tốc độ tăng trưởng số đơn hàng theo tháng có đi kèm biến động tỷ lệ giao trễ không.

Định nghĩa dùng trong báo cáo:

- **Giao trễ:** ngày giao thực tế cho khách (`order_delivered_customer_date`) sau ngày giao dự kiến (`order_estimated_delivery_date`), so sánh theo **ngày** (bỏ phần giờ). Lý do: ngày dự kiến của Olist luôn là `00:00:00`, nên so cả giờ sẽ tính nhầm đơn giao trong ngày dự kiến là trễ. Tham số `phan_tich.don_vi_tre` trong `cau_hinh.yaml`.
- **Thời gian giao thực tế:** ngày giao cho khách trừ ngày đặt hàng (`order_purchase_timestamp`), tính bằng NumPy, đơn vị ngày (số thực). Khác với giao trễ, phép trừ này giữ cả phần giờ (tham số `phan_tich.don_vi_thoi_gian`).
- **Phạm vi:** chỉ đơn `delivered` có đủ ngày giao và có điểm đánh giá; kết quả không nói về đơn huỷ hoặc chưa giao (xem mục "Quyết định làm sạch").
- **Kỳ phân tích:** tháng và quý; kỳ có ít hơn 30 đơn duy nhất bị loại để tránh nhiễu (`phan_tich.nguong_don_toi_thieu`).
- **Tăng trưởng số đơn:** thay đổi tương đối của số đơn duy nhất so với kỳ liền trước, `(số đơn kỳ này − số đơn kỳ trước) / số đơn kỳ trước`. Chuỗi kỳ được làm liên tục trước khi tính, nên kỳ đầu tiên và kỳ đứng ngay sau một kỳ bị loại (dưới ngưỡng hoặc không có đơn) đều không có tăng trưởng (NaN). Các số theo kỳ trong mục "Kết quả chính" (khoảng dao động tỷ lệ trễ, tương quan với tăng trưởng) tính theo **tháng** (`phan_tich.ky_tong_hop`).

## Nguồn dữ liệu

- **Bộ dữ liệu:** Brazilian E-Commerce Public Dataset by Olist, tải tại <https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce>, giấy phép CC BY-NC-SA 4.0 (dùng phi thương mại, ghi nguồn; phù hợp mục đích học tập).
- **Tải nhanh thư mục `data/` của nhóm (Google Drive):** <https://drive.google.com/drive/folders/1WdTwu_8aHfo5p_Fqtvl8TcvOvrYXiAu4?usp=sharing> *(đầy đủ 6 tệp CSV thô đã kiểm tra khớp SHA-256 trong `cau_hinh.yaml`, tải về giải nén/đặt vào đúng cấu trúc `data/` để chạy lại pipeline).*
- **Ba nguồn được ghép bằng `merge` theo khoá có tên** (không dùng `concat(axis=1)`):

| Nguồn | Tệp | Kích thước | Số dòng × cột | Ghép | Quan hệ |
|---|---|---|---|---|---|
| `don_hang` (bảng chính) | `olist_orders_dataset.csv` | 16,84 MB | 99441 × 8 | gốc | mỗi dòng một đơn |
| `danh_gia` | `olist_order_reviews_dataset.csv` | 13,78 MB | 99224 × 7 | theo `order_id` | một-nhiều: một đơn có thể có nhiều đánh giá |
| `khach_hang` | `olist_customers_dataset.csv` | 8,62 MB | 99441 × 5 | theo `customer_id` | nhiều-một: không làm tăng số dòng |

- Chọn một-nhiều ở bước ghép `danh_gia` vì `order_id` lặp trong bảng đánh giá. Số dòng sau ghép vì thế lớn hơn số đơn; việc giữ một đánh giá cho mỗi đơn do giai đoạn làm sạch đảm nhiệm. Phép ghép là `left join` với `validate` theo quan hệ khai báo trong YAML (sai quan hệ thì báo `KhoaTrungError`). Số dòng từng bảng nguồn được log lúc nạp; mỗi lần ghép log thêm số dòng bảng gốc trước và sau ghép cùng số khoá mồ côi (số dòng bảng phải có khoá rỗng hoặc không tồn tại trong bảng gốc).
- Số dòng sau ghép (trước làm sạch, khoá `so_dong_tho` trong `tom_tat.json`): 99992 dòng. Ghép `danh_gia` làm số dòng tăng từ 99441 lên 99992 (khoá mồ côi = 0); ghép `khach_hang` giữ nguyên 99992 dòng (khoá mồ côi = 0).
- Tổng dung lượng 6 tệp thô khoảng 112,6 MB (dưới 200 MB), nên `data/raw/` được nộp kèm trong tệp zip. Chỉ ba nguồn ở trên được đưa vào pipeline; ba tệp còn lại (`order_items`, `sellers`, `geolocation`) chỉ dùng ở bước khảo sát trong notebook.
- Đặt 6 tệp CSV vào `data/raw/` (chỉ đọc, không mở bằng Excel rồi lưu lại). Kiểm tra SHA-256, giá trị phải khớp mục `nap.sha256` trong `cau_hinh.yaml`:

| Tệp | SHA-256 |
|---|---|
| olist_customers_dataset.csv | 983a422239e1712ded753b3bf9ecf47dc73f144d306029dcfa99e70a226883d2 |
| olist_geolocation_dataset.csv | b514f6fc991b9566aeba02aa5d67e2c3630f034b60a0e05aa0d082a3b66d88d6 |
| olist_order_items_dataset.csv | 0bc4d068c4fe38cbb01bd90e8746e3c613fe7b4baef75fab7b0e329701c3e279 |
| olist_order_reviews_dataset.csv | 012b61c7593e34f51fa614efdf802b9c7056ce6aae5307ddb93236e7cfc797d7 |
| olist_orders_dataset.csv | 8df58ef3d2d7e9944010f7beecd9b75367f5588ec6e3c91cec19ae3345ef9ecf |
| olist_sellers_dataset.csv | 1f643d2b950373b85735e7794b20986f528d7a000432e7c6f9bcbb44d0846a0e |

Cách kiểm tra:

```powershell
Get-FileHash data\raw\*.csv -Algorithm SHA256          # Windows PowerShell
```

```bash
sha256sum data/raw/*.csv                               # macOS / Linux / Git Bash
```

## Cách chạy

Yêu cầu Python 3.11. Chạy từ thư mục gốc của kho, không cần mạng.

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows; macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python chay.py --giai-doan tat-ca # chạy toàn bộ pipeline
pytest -q                         # chạy kiểm thử
```

Chạy từng giai đoạn: `python chay.py --giai-doan {nap,lam-sach,phan-tich,bieu-do}`. Mỗi giai đoạn đọc kết quả của giai đoạn trước từ đĩa nên chạy riêng được.
Tham số nằm trong `cau_hinh.yaml` (chọn tệp khác bằng `--cau-hinh`).
Thời gian chạy (đo từ `nhat_ky.log`): nạp 6,1 s, làm sạch 7,8 s, phân tích 2,1 s (ba giai đoạn đầu khoảng 16,1 s); giai đoạn biểu đồ 3,9 s (toàn bộ pipeline khoảng 20,0 s); máy i5-8365U / RAM 16 GB / Windows 10.

## Cấu trúc thư mục

```text
do_an_ck/
├── README.md
├── PHAN_CONG.md
├── requirements.txt
├── cau_hinh.yaml
├── chay.py
├── data/{raw,external,interim,processed}/
├── src/phan_tich_du_lieu/{__init__,cau_hinh,lop_co_so,nap,lam_sach,phan_tich,bieu_do}.py
├── tests/{test_nap,test_lam_sach,test_phan_tich,test_bieu_do}.py, du_lieu_mau/
├── notebooks/1.0-khao-sat-ban-dau.ipynb
├── ket_qua/{hinh/,bang/,tom_tat.json,nhat_ky.log}
└── tai_lieu/{tu_dien_du_lieu.md,so_do_lop.md,so_do_lop.png,so_do_ngoai_le.png}
```

`data/interim/`, `data/processed/` và `ket_qua/` do mã sinh ra; xoá đi rồi chạy lại sẽ tái tạo đủ. Mô tả từng cột nằm ở `tai_lieu/tu_dien_du_lieu.md`; sơ đồ lớp và giải thích OOP nằm ở `tai_lieu/so_do_lop.md`.

## Danh sách lớp

| Lớp | Tệp | Vai trò |
|---|---|---|
| LoiDoAn, ThieuCotError, KhoaTrungError, BangRongError, CauHinhError | lop_co_so.py | Ngoại lệ riêng; chay.py bắt LoiDoAn để in thông báo gọn |
| CauHinh | cau_hinh.py | Đọc và kiểm tra cau_hinh.yaml, cung cấp tham số và đường dẫn |
| BoNap, NapCsv, NapJson | lop_co_so.py / nap.py | Đọc một nguồn dữ liệu thô; `BoNap` là lớp trừu tượng (`doc()` abstract), `NapCsv` và `NapJson` kế thừa và cài đặt `doc()` |
| TrinhNap, GhepBang | nap.py | Dựng các nguồn và ghép theo khoá, ghi log số dòng |
| BoLamSach | lam_sach.py | Xử lý thiếu, trùng, sai kiểu, danh mục; thống kê trước/sau làm sạch |
| PhanTich | phan_tich.py | Tổng hợp theo kỳ, tương quan, tăng trưởng |
| BieuDo | bieu_do.py | Dựng và lưu biểu đồ PNG |
| QuyTrinh | lop_co_so.py | Điều phối các giai đoạn, đọc/ghi interim và processed; nhận sáu hàm xử lý qua `__init__` nên không gọi trực tiếp các lớp nghiệp vụ |
| Hàm công khai | `__init__.py` và từng module | `nap_du_lieu`, `lam_sach`, `thong_ke_lam_sach`, `tong_hop`, `tra_loi_cau_hoi`, `ve_bieu_do`: bọc `TrinhNap`, `BoLamSach`, `PhanTich`, `BieuDo` thành hàm để đưa cho `QuyTrinh` |

## Quyết định làm sạch

Thứ tự thực hiện trong `BoLamSach.xu_ly`: ép kiểu và chuẩn hoá chuỗi, khử trùng, lọc hợp lệ (trạng thái, thiếu, thang điểm). Quy tắc đọc từ mục `lam_sach` của `cau_hinh.yaml`.

| # | Khuyết tật | Cách xử lý | Lý do | Hệ quả nếu chọn cách khác | Số dòng (log) |
|---|---|---|---|---|---|
| 1 | Sai kiểu: 7 cột ngày là chuỗi | Ép `datetime` theo `dinh_dang_ngay`, giá trị lỗi thành `NaT` (`errors="coerce"`), log số giá trị lỗi; nếu cả cột không khớp định dạng thì cảnh báo và thử lại không chỉ định định dạng | Cần trừ ngày và chia kỳ; `coerce` không làm pipeline dừng vì một ô hỏng | Nếu để chuỗi thì không tính được thời gian giao và giao trễ; nếu bỏ `coerce` thì một ô hỏng làm dừng cả pipeline | 0 (không có giá trị ngày nào thành `NaT`) |
| 2 | Sai kiểu: `review_score` | Ép số (`to_numeric`, `coerce`) | Điểm thiếu làm pandas đổi sang số thực; cần kiểu số để lọc thang điểm | Nếu để chuỗi thì so sánh thang điểm sai | không áp dụng |
| 3 | Trùng hoàn toàn | `drop_duplicates()` trên mọi cột | Dòng trùng hoàn toàn không mang thông tin mới | Giữ lại thì đếm đơn và điểm bị phồng | 0 |
| 4 | Trùng khoá: một `order_id` có nhiều đánh giá (do ghép một-nhiều) | Sắp theo `review_answer_timestamp`, rồi `review_id`, rồi `order_id` (sắp ổn định, thiếu mốc thời gian xếp trước), giữ dòng cuối: đánh giá mới nhất; bảng kết quả được sắp theo `order_id` và đánh lại chỉ số | Câu hỏi cần một điểm cho mỗi đơn; đánh giá mới nhất phản ánh ý kiến sau cùng; khoá phụ làm kết quả xác định, không phụ thuộc thứ tự dòng đầu vào | Giữ đánh giá cũ nhất hoặc trung bình các đánh giá thì điểm mỗi đơn đổi; không khử trùng thì tỷ lệ trễ và điểm bị tính lặp | 551 |
| 5 | Danh mục `order_status` chưa chuẩn hoá chữ hoa/thường, khoảng trắng | Cắt khoảng trắng, bỏ dấu, hạ chữ (`BoLamSach.chuan_hoa_chuoi`, `@staticmethod`); `order_id` chỉ cắt khoảng trắng | Để so khớp `trang_thai_hop_le` chính xác; `order_id` là mã nên không đổi chữ | Không chuẩn hoá thì `Delivered` và `delivered` bị coi là hai nhóm, mất đơn khi lọc | không áp dụng |
| 6 | Đơn không phải `delivered` (huỷ, đang giao, ...) | Loại, giữ `trang_thai_hop_le: [delivered]` | Giao trễ chỉ có nghĩa với đơn đã giao; các đơn khác thiếu ngày giao | Giữ lại thì thiếu ngày giao, tỷ lệ trễ không tính được, cỡ mẫu và tỷ lệ đổi; kết quả không nói được về đơn huỷ | 2963 |
| 7 | Thiếu ở cột bắt buộc ngoài điểm (ngày mua, giao, dự kiến) | Loại dòng (`dropna(subset=cot_bat_buoc)`); log số ô thiếu theo từng cột | Thiếu một trong ba ngày thì không xác định được trễ hay thời gian giao; không điền vì điền giả sẽ bịa dữ liệu | Điền giá trị giả (trung vị, ngày dự kiến) làm sai thời gian giao và tỷ lệ trễ | 8 (thiếu ngày giao, còn lại sau khi đã lọc trạng thái) |
| 8 | Thiếu `review_score`: đơn chưa có đánh giá | Loại dòng (vì `review_score` nằm trong `cot_bat_buoc`) | Câu hỏi cần điểm cho từng đơn; đơn không có điểm không tham gia được vào điểm TB, trung vị, tương quan | Giữ lại thì tỷ lệ trễ tính trên nhiều đơn hơn nhưng điểm tính trên ít đơn hơn: hai chỉ số không cùng tập đơn. Hệ quả: tỷ lệ trễ báo cáo là của tập đơn **đã giao và đã có đánh giá**, không phải toàn bộ đơn giao | 646 |
| 9 | Điểm ngoài thang `[1, 5]` | Loại dòng (`diem_hop_le`) | Điểm ngoài thang là lỗi nhập, không giải thích được | Giữ lại thì điểm TB bị kéo lệch | 0 |
| 10 | Thiếu ở cột không bắt buộc (`order_approved_at`, `review_comment_*`, ...) | Giữ nguyên `NaN`/`NaT`, không điền | Không dùng trong phân tích; điền là bịa dữ liệu | Điền hoặc loại thì mất dòng vô ích | không áp dụng |

**Tổng hợp:** 99992 dòng sau ghép còn 95824 dòng sạch (giữ 95,83%); đã loại 551 (trùng khoá) + 2963 (trạng thái) + 654 (thiếu: 8 ngày giao, 646 điểm) = 4168 dòng. Sau khi khử trùng còn đúng 99441 dòng, bằng số đơn của bảng `don_hang`.

**Lưu ý đọc nhật ký:** bước lọc trạng thái chạy trước bước lọc thiếu, nên các đơn chưa giao (thiếu ngày giao) đã bị loại ở mục 6; vì vậy chỉ còn 8 dòng `delivered` thiếu ngày giao ở mục 7. Mục 8 (646 dòng) là các đơn đã giao nhưng khách không để lại điểm đánh giá. Mục 7 và 8 dùng chung một lệnh `dropna(subset=cot_bat_buoc)` nên nhật ký chỉ có một dòng 654 dòng kèm số ô thiếu theo từng cột; 8 + 646 = 654 nên không có dòng nào thiếu cả hai.

**Lưu ý `thong_ke_lam_sach`:** kết quả trên dữ liệu thật là `gia_tri_thieu` = 13873, `ban_ghi_trung` = 551, `kieu_sai` = 7, `danh_muc_chuan_hoa` = 7. `kieu_sai` là 7 cột ngày được ép kiểu. `danh_muc_chuan_hoa` = 7 khớp với 8 trạng thái đơn trước làm sạch và 1 trạng thái (`delivered`) sau đó, nên con số này đến từ bước lọc trạng thái; với dữ liệu Olist, bước chuẩn hoá chữ hoa/thường chủ yếu mang tính phòng ngừa. `gia_tri_thieu` cũng gồm cả các ô thiếu biến mất cùng các dòng bị loại. Định nghĩa đầy đủ nằm trong docstring của hàm.

## Kết quả chính

Mọi con số lấy từ `ket_qua/tom_tat.json`, không gõ tay.

- Số đơn đưa vào phân tích: 95824 đơn, trong đó 6381 đơn giao trễ. Tỷ lệ đơn giao trễ toàn bộ là 6,66%; theo tháng dao động từ 0,76% đến 18,65%.
- Điểm đánh giá trung bình / trung vị: nhóm giao đúng hẹn 4,29 / 5,0; nhóm giao trễ 2,27 / 1,0. Nhóm giao trễ thấp hơn khoảng 2 điểm ở trung bình và 4 điểm ở trung vị.
- Hệ số tương quan Pearson giữa thời gian giao thực tế và điểm đánh giá: −0,334 (trên 95824 cặp quan sát). Dấu âm: thời gian giao càng dài thì điểm có xu hướng thấp hơn, ở mức yếu đến vừa.
- Hệ số tương quan giữa tăng trưởng số đơn theo tháng và tỷ lệ giao trễ: −0,109 (trên 19 tháng có tăng trưởng hợp lệ). Giá trị gần 0 và chỉ dựa trên 19 điểm, nên không cho thấy mối liên hệ rõ rệt giữa tăng trưởng đơn và tỷ lệ giao trễ.

Biểu đồ (5 tệp PNG trong `ket_qua/hinh/`):

| Tệp | Nội dung |
|---|---|
| `diem_trung_binh_theo_tinh_trang_giao.png` | Điểm trung bình: đúng hẹn so với trễ |
| `ty_le_giao_tre_theo_thang.png` | Tỷ lệ đơn giao trễ theo tháng đặt hàng |
| `so_don_hang_theo_thang.png` | Số đơn duy nhất theo tháng đặt hàng |
| `so_don_theo_nhom_ngay_tre.png` | Số đơn theo nhóm: đúng hẹn, trễ 1-3, 4-7, trên 7 ngày |
| `ty_le_giao_tre_theo_bang.png` | Tỷ lệ trễ theo bang của khách (`customer_state`) |

Các biểu đồ tự tính lại cột giao trễ theo ngày và không áp ngưỡng 30 đơn của bảng tổng hợp.

Hạn chế:

- Tương quan không phải nhân quả: hệ số chỉ cho biết mức đi cùng nhau, không chứng minh giao chậm gây điểm thấp.
- Kết quả chỉ áp dụng cho đơn đã giao và có đánh giá (mục 6 và 8 của bảng trên); khách không để lại đánh giá có thể khác nhóm có đánh giá.
- Các tháng rất ít đơn (cuối năm 2016, đầu năm 2017) làm tỷ lệ trễ và tốc độ tăng trưởng nhiễu; bảng tổng hợp và các hệ số tương quan bỏ kỳ có dưới 30 đơn duy nhất, còn biểu đồ theo tháng vẽ mọi tháng có đơn (không áp ngưỡng này).
- So sánh điểm giữa nhóm đúng hẹn và nhóm giao trễ chỉ tính trên toàn bộ kỳ; bảng tổng hợp theo tháng/quý chưa tách điểm theo hai nhóm này.
- Hệ số tương quan giữa tăng trưởng đơn và tỷ lệ trễ chỉ dựa trên 19 tháng nên độ tin cậy thấp; đồ án không làm kiểm định thống kê.
- Giao trễ tính theo ngày, nên đơn giao muộn vài giờ trong ngày dự kiến vẫn tính là đúng hẹn.

## Môi trường

- Python 3.11.x; thư viện ghim `==` trong `requirements.txt`.
- Kiểm tra mã: ruff, độ dài dòng tối đa 100 (cài ngoài venv dự án).
- Seed cố định trong `cau_hinh.yaml` (`chung.seed: 2026`).
- Nguồn tham khảo bên ngoài: dữ liệu Olist trên Kaggle (liên kết ở mục "Nguồn dữ liệu").
- Công cụ AI hỗ trợ: nhóm dùng Gemini và Claude (Anthropic) để đề xuất dàn ý và bản nháp mã nguồn, lên kế hoạch đề tài, và chỉnh câu chữ cho nội dung báo cáo. Nhóm đọc, chỉnh sửa và chạy lại mã trước khi đưa vào kho; mọi số liệu trong báo cáo lấy từ `ket_qua/tom_tat.json` do pipeline tự sinh ra, không do AI cung cấp. Mỗi thành viên chịu trách nhiệm và giải thích được phần mã đứng tên mình.