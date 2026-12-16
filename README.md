# Phan tich giao hang tre va diem danh gia tren du lieu Olist

Mon MTH10605 - Nhom 6 - Lop 24TTH. Thanh vien: Bùi Chấn Vũ - 24110274, Lường Thị Hoài Linh - 24110219, Ngô Nguyễn Huy Khương - 24110191, Phạm Ngọc Hải - 24110153.

## Cau hoi phan tich

Giua cac nhom trang thai dung hen so voi giao tre theo tung quy/thang, ty le don giao tre
va diem danh gia trung binh/trung vi bien dong the nao; he so tuong quan giua thoi gian giao
thuc te (tinh bang NumPy) va diem danh gia ra sao; va toc do tang truong so don hang theo thang
co di kem bien dong ty le giao tre khong.

Dinh nghia dung trong bao cao: "giao tre" la <giao thuc te > giao du kien, tinh theo ngay/gio>;
"thoi gian giao thuc te" la <ngay giao cho khach - ngay mua>.

## Nguon du lieu

- Bo du lieu: Brazilian E-Commerce Public Dataset by Olist (<link tai ve>), giay phep <...>.
- Hai nguon duoc ghep: `olist_orders_dataset.csv` va `olist_order_reviews_dataset.csv`,
  khoa ghep `order_id`, quan he mot-nhieu.
- Dung luong va so dong: <...> MB; <...> dong sau ghep (truoc lam sach).
- Dinh nghia `so_dong_tho` trong `tom_tat.json`: so dong sau ghep, truoc lam sach.
- Dat 6 tep CSV vao `data/raw/` (chi doc, khong mo bang Excel roi luu lai). Kiem tra SHA-256:

| Tep | SHA-256 |
|---|---|
| olist_orders_dataset.csv | <...> |
| olist_order_reviews_dataset.csv | <...> |
## Cach chay

Yeu cau Python 3.11. Chay tu thu muc goc cua kho, khong can mang.

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows; macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python chay.py --giai-doan tat-ca # chay toan bo pipeline
pytest -q                         # chay kiem thu
```

Chay tung giai doan: `python chay.py --giai-doan {nap,lam-sach,phan-tich,bieu-do}`.
Tham so nam trong `cau_hinh.yaml` (chon tep khac bang `--cau-hinh`).
Thoi gian chay: <...> giay tren <may>.

## Cau truc thu muc

```text
do_an_ck/
├── README.md
├── PHAN_CONG.md
├── requirements.txt
├── cau_hinh.yaml
├── chay.py
├── data/{raw,external,interim,processed}/
├── src/<ten_goi>/{__init__,cau_hinh,lop_co_so,nap,lam_sach,phan_tich,bieu_do}.py
├── tests/
├── notebooks/1.0-khao-sat-ban-dau.ipynb
├── ket_qua/{hinh/,bang/,tom_tat.json,nhat_ky.log}
└── tai_lieu/tu_dien_du_lieu.md
```

`data/interim/`, `data/processed/` va `ket_qua/` do ma sinh ra; xoa di roi chay lai se tai tao du.

## Danh sach lop

| Lop | Tep | Vai tro |
|---|---|---|
| LoiDoAn, ThieuCotError, KhoaTrungError, BangRongError, CauHinhError | lop_co_so.py | Ngoai le rieng; chay.py bat LoiDoAn de in thong bao gon |
| CauHinh | cau_hinh.py | Doc va kiem tra cau_hinh.yaml, cung cap tham so va duong dan |
| BoNap, NapCsv, NapJson | lop_co_so.py / nap.py | Doc mot nguon du lieu tho |
| TrinhNap, GhepBang | nap.py | Dung cac nguon va ghep theo khoa, ghi log so dong |
| BoLamSach | lam_sach.py | Xu ly thieu, trung, sai kieu, danh muc |
| PhanTich | phan_tich.py | Tong hop theo ky, tuong quan, tang truong |
| BieuDo | bieu_do.py | Dung va luu bieu do PNG |
| QuyTrinh | lop_co_so.py | Dieu phoi cac giai doan, doc/ghi interim va processed |

## Quyết định làm sạch

> Dán bảng này vào mục tương ứng của `README.md`. Cột "Số dòng" điền từ `ket_qua/nhat_ky.log` sau khi chạy `python chay.py --giai-doan lam-sach` trên dữ liệu thật (không ghi số đoán).

Thứ tự thực hiện trong `BoLamSach.xu_ly`: ép kiểu và chuẩn hoá chuỗi, khử trùng, lọc hợp lệ (trạng thái, thiếu, thang điểm).

| # | Khuyết tật | Cách xử lý | Lý do | Hệ quả nếu chọn cách khác | Số dòng (log) |
|---|---|---|---|---|---|
| 1 | Sai kiểu: 7 cột ngày là chuỗi | Ép `datetime` theo `dinh_dang_ngay`, giá trị lỗi thành `NaT` (`errors="coerce"`), log số giá trị lỗi | Cần trừ ngày và chia kỳ; `coerce` không làm pipeline dừng vì một ô hỏng | Nếu để chuỗi thì không tính được thời gian giao và giao trễ; nếu bỏ `coerce` thì một ô hỏng làm dừng cả pipeline | |
| 2 | Sai kiểu: `review_score` | Ép số (`to_numeric`, `coerce`) | Điểm thiếu làm pandas đổi sang số thực; cần kiểu số để lọc thang điểm | Nếu để chuỗi thì so sánh thang điểm sai | |
| 3 | Trùng hoàn toàn | `drop_duplicates()` trên mọi cột | Dòng trùng hoàn toàn không mang thông tin mới | Giữ lại thì đếm đơn và điểm bị phồng | |
| 4 | Trùng khoá: một `order_id` có nhiều đánh giá (do ghép `one_to_many`) | Sắp theo `review_answer_timestamp`, rồi `review_id`, rồi `order_id` (sắp ổn định, thiếu mốc thời gian xếp trước), giữ dòng cuối: đánh giá mới nhất | Câu hỏi cần một điểm cho mỗi đơn; đánh giá mới nhất phản ánh ý kiến sau cùng; khoá phụ làm kết quả xác định, không phụ thuộc thứ tự dòng đầu vào | Giữ đánh giá cũ nhất hoặc trung bình các đánh giá thì điểm mỗi đơn đổi; không khử trùng thì tỷ lệ trễ và điểm bị tính lặp | |
| 5 | Danh mục `order_status` chưa chuẩn hoá chữ hoa/thường, khoảng trắng | Cắt khoảng trắng, bỏ dấu, hạ chữ (`BoLamSach.chuan_hoa_chuoi`, `@staticmethod`); `order_id` chỉ cắt khoảng trắng | Để so khớp `trang_thai_hop_le` chính xác; `order_id` là mã nên không đổi chữ | Không chuẩn hoá thì `Delivered` và `delivered` bị coi là hai nhóm, mất đơn khi lọc | |
| 6 | Đơn không phải `delivered` (huỷ, đang giao, ...) | Loại, giữ `trang_thai_hop_le: [delivered]` | Giao trễ chỉ có nghĩa với đơn đã giao; các đơn khác thiếu ngày giao | Giữ lại thì thiếu ngày giao, tỷ lệ trễ không tính được, cỡ mẫu và tỷ lệ đổi; kết quả không nói được về đơn huỷ | |
| 7 | Thiếu ở cột bắt buộc (ngày mua, giao, dự kiến) | Loại dòng (`dropna(subset=cot_bat_buoc)`); log số ô thiếu theo từng cột | Thiếu một trong ba ngày thì không xác định được trễ hay thời gian giao; không điền vì điền giả sẽ bịa dữ liệu | Điền giá trị giả (trung vị, ngày dự kiến) làm sai thời gian giao và tỷ lệ trễ | |
| 8 | Thiếu `review_score`: đơn chưa có đánh giá | Loại dòng (vì `review_score` nằm trong `cot_bat_buoc`) | Câu hỏi 2 cần điểm cho từng đơn; đơn không có điểm không tham gia được vào điểm TB, trung vị, tương quan | Giữ lại thì tỷ lệ trễ tính trên nhiều đơn hơn nhưng điểm tính trên ít đơn hơn: hai chỉ số không cùng tập đơn. Hệ quả: tỷ lệ trễ báo cáo là của tập đơn **đã giao và đã có đánh giá**, không phải toàn bộ đơn giao | |
| 9 | Điểm ngoài thang `[1, 5]` | Loại dòng (`diem_hop_le`) | Điểm ngoài thang là lỗi nhập, không giải thích được | Giữ lại thì điểm TB bị kéo lệch | |
| 10 | Thiếu ở cột không bắt buộc (`order_approved_at`, `review_comment_*`, ...) | Giữ nguyên `NaN`/`NaT`, không điền | Không dùng trong phân tích; điền là bịa dữ liệu | Điền hoặc loại thì mất dòng vô ích | |

**Lưu ý đọc nhật ký:** bước lọc trạng thái chạy trước bước lọc thiếu, nên số dòng "bị loại vì trạng thái" (mục 6) gồm cả phần lớn các dòng thiếu ngày giao; số dòng "thiếu cột bắt buộc" (mục 7, 8) chỉ là phần còn lại sau khi đã lọc trạng thái.

**Lưu ý `thong_ke_lam_sach`:** `gia_tri_thieu` và `danh_muc_chuan_hoa` tính trên hai bảng nên gồm cả tác động của việc loại dòng (ví dụ `order_status` có khoảng 8 giá trị trước làm sạch và chỉ còn `delivered` sau đó, nên `danh_muc_chuan_hoa` xấp xỉ 7). Định nghĩa đầy đủ nằm trong docstring của hàm.

## Ket qua chinh

Moi con so lay tu `ket_qua/tom_tat.json`, khong go tay.

- Ty le don giao tre: <...>; bien dong theo thang: <...>
- Diem danh gia trung binh / trung vi: giao dung hen <...> / <...>; giao tre <...> / <...>
- He so tuong quan giua thoi gian giao thuc te va diem danh gia: <...>
- Tuong quan giua tang truong so don theo thang va ty le giao tre: <...>

Bieu do: xem `ket_qua/hinh/`. Han che: <tuong quan khong phai nhan qua; ...>.

## Moi truong

- Python 3.15.0; thu vien ghim `==` trong `requirements.txt`.
- Kiem tra ma: ruff, do dai dong toi da 100 (cai ngoai venv du an).
- Seed co dinh trong `cau_hinh.yaml`.
- Nguon tham khao ma/y tuong ben ngoai (neu co): <...>