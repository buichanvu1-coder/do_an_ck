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

## Quyet dinh lam sach du lieu

| Khuyet tat | Cach xu ly | Ly do | He qua neu chon cach khac |
|---|---|---|---|
| Thieu ngay giao cho khach | <...> | <...> | <...> |
| `order_id` trung o bang danh gia | <...> | <...> | <...> |
| Cot ngay o dang chuoi | <...> | <...> | <...> |
| <Danh muc chua chuan hoa, neu co> | <...> | <...> | <...> |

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