"""Kiem thu giai doan lam sach (lam_sach, thong_ke_lam_sach, BoLamSach).

Cac test doc quy tac that tu muc lam_sach cua cau_hinh.yaml (CauHinh.mac_dinh()),
nen ten cot trong du lieu mau dung ten cot that cua Olist.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import pytest  # noqa: E402

from phan_tich_du_lieu import lam_sach, thong_ke_lam_sach  # noqa: E402
from phan_tich_du_lieu.lam_sach import BoLamSach  # noqa: E402
from phan_tich_du_lieu.lop_co_so import BangRongError, ThieuCotError  # noqa: E402

GIAO = "2018-01-09 10:00:00"


def _dong(
    ma_don: str,
    trang_thai: str = "delivered",
    diem: float | None = 5,
    ma_danh_gia: str = "r1",
    tra_loi: str = "2018-01-10 10:00:00",
    giao: str | None = GIAO,
) -> dict:
    """Tao mot dong du lieu hop nhat (ngay o dang chuoi nhu khi doc tu CSV)."""
    return {
        "order_id": ma_don,
        "order_status": trang_thai,
        "order_purchase_timestamp": "2018-01-02 08:00:00",
        "order_approved_at": "2018-01-02 09:00:00",
        "order_delivered_carrier_date": "2018-01-03 08:00:00",
        "order_delivered_customer_date": giao,
        "order_estimated_delivery_date": "2018-01-12 00:00:00",
        "review_id": ma_danh_gia,
        "review_score": diem,
        "review_creation_date": "2018-01-09 00:00:00",
        "review_answer_timestamp": tra_loi,
    }


def _bang(*dong: dict) -> pd.DataFrame:
    return pd.DataFrame(list(dong))


# ---------- lam_sach: ca thuong ----------


def test_lam_sach_ep_ngay_thanh_datetime():
    ket_qua = lam_sach(_bang(_dong("o1"), _dong("o2", ma_danh_gia="r2")))
    for cot in ("order_purchase_timestamp", "order_delivered_customer_date"):
        assert pd.api.types.is_datetime64_any_dtype(ket_qua[cot])


def test_lam_sach_loai_dong_trung_hoan_toan():
    ket_qua = lam_sach(_bang(_dong("o1"), _dong("o1"), _dong("o2", ma_danh_gia="r2")))
    assert list(ket_qua["order_id"]) == ["o1", "o2"]


def test_lam_sach_giu_danh_gia_moi_nhat_cho_moi_don():
    cu = _dong("o1", diem=1, ma_danh_gia="r1", tra_loi="2018-01-10 10:00:00")
    moi = _dong("o1", diem=5, ma_danh_gia="r2", tra_loi="2018-01-12 10:00:00")
    ket_qua = lam_sach(_bang(moi, cu, _dong("o2", ma_danh_gia="r3")))
    assert len(ket_qua) == 2
    assert ket_qua.loc[ket_qua["order_id"] == "o1", "review_score"].iloc[0] == 5


def test_lam_sach_chuan_hoa_trang_thai_va_cat_khoang_trang_ma_don():
    ket_qua = lam_sach(_bang(_dong("  o1 ", trang_thai="  Delivered ")))
    assert list(ket_qua["order_status"]) == ["delivered"]
    assert list(ket_qua["order_id"]) == ["o1"]


def test_lam_sach_loai_don_chua_giao_diem_thieu_va_diem_ngoai_thang():
    ket_qua = lam_sach(
        _bang(
            _dong("o1"),
            _dong("o2", trang_thai="canceled", giao=None, ma_danh_gia="r2"),
            _dong("o3", diem=7, ma_danh_gia="r3"),
            _dong("o4", diem=None, ma_danh_gia="r4"),
            _dong("o5", ma_danh_gia="r5"),
        )
    )
    assert list(ket_qua["order_id"]) == ["o1", "o5"]
    assert list(ket_qua.index) == [0, 1]


# ---------- lam_sach: ca bien (ba ca bat buoc cua de) ----------


def test_lam_sach_bang_rong_nem_bang_rong_error():
    with pytest.raises(BangRongError):
        lam_sach(pd.DataFrame())


def test_lam_sach_thieu_cot_bat_buoc_nem_thieu_cot_error():
    df = _bang(_dong("o1")).drop(columns=["order_purchase_timestamp"])
    with pytest.raises(ThieuCotError, match="order_purchase_timestamp"):
        lam_sach(df)


def test_lam_sach_loc_het_dong_nem_bang_rong_error():
    df = _bang(_dong("o1", trang_thai="canceled", giao=None))
    with pytest.raises(BangRongError, match="hop le"):
        lam_sach(df)


def test_lam_sach_cot_diem_toan_nan_nem_bang_rong_error():
    df = _bang(_dong("o1", diem=None), _dong("o2", diem=None, ma_danh_gia="r2"))
    with pytest.raises(BangRongError):
        lam_sach(df)


# ---------- lam_sach: dieu kien 3 cua de ----------


def test_lam_sach_khong_sua_df_dau_vao():
    df = _bang(_dong("o1"), _dong("o1", ma_danh_gia="r2"), _dong("o2", ma_danh_gia="r3"))
    ban_sao = df.copy(deep=True)
    lam_sach(df)
    pd.testing.assert_frame_equal(df, ban_sao)


def test_lam_sach_goi_hai_lan_cho_cung_ket_qua():
    df = _bang(
        _dong("o1", diem=1, ma_danh_gia="r1"),
        _dong("o1", diem=5, ma_danh_gia="r2", tra_loi="2018-01-12 10:00:00"),
        _dong("o2", trang_thai=" Delivered", ma_danh_gia="r3"),
    )
    pd.testing.assert_frame_equal(lam_sach(df), lam_sach(df))


def test_lam_sach_ket_qua_khong_phu_thuoc_thu_tu_dong_dau_vao():
    df = _bang(
        _dong("o3", ma_danh_gia="r3"),
        _dong("o1", diem=1, ma_danh_gia="r1"),
        _dong("o1", diem=5, ma_danh_gia="r2", tra_loi="2018-01-12 10:00:00"),
        _dong("o2", ma_danh_gia="r4"),
    )
    dao = df.iloc[::-1].reset_index(drop=True)
    pd.testing.assert_frame_equal(lam_sach(df), lam_sach(dao))


# ---------- thong_ke_lam_sach ----------


def _bang_truoc_tinh_tay() -> pd.DataFrame:
    """Bang truoc 5 dong theo muc 6.4 cua ho so (doi ten cot sang ten that)."""
    return pd.DataFrame(
        {
            "order_id": ["o1", "o2", "o3", "o4", "o4"],
            "order_status": ["delivered", "Delivered", "delivered", "canceled", "canceled"],
            "order_delivered_customer_date": [
                "2018-01-05 10:00:00",
                "2018-01-09 10:00:00",
                "2018-02-01 10:00:00",
                None,
                None,
            ],
            "review_score": [5, 3, np.nan, 1, 1],
        }
    )


def _bang_sau_tinh_tay() -> pd.DataFrame:
    """Bang sau 4 dong: bo dong trung, ha chu trang thai, ep ngay thanh datetime."""
    return pd.DataFrame(
        {
            "order_id": ["o1", "o2", "o3", "o4"],
            "order_status": ["delivered", "delivered", "delivered", "canceled"],
            "order_delivered_customer_date": pd.to_datetime(
                ["2018-01-05 10:00:00", "2018-01-09 10:00:00", "2018-02-01 10:00:00", None]
            ),
            "review_score": [5.0, 3.0, np.nan, 1.0],
        }
    )


def test_thong_ke_lam_sach_tra_dung_bon_khoa():
    ket_qua = thong_ke_lam_sach(_bang_truoc_tinh_tay(), _bang_sau_tinh_tay())
    assert set(ket_qua) == {"gia_tri_thieu", "ban_ghi_trung", "kieu_sai", "danh_muc_chuan_hoa"}
    assert all(isinstance(gia_tri, int) for gia_tri in ket_qua.values())


def test_thong_ke_lam_sach_bat_bien_so_voi_so_tinh_tay():
    # o NaN truoc: 2 (ngay giao) + 1 (diem) = 3; sau: 1 (NaT) + 1 (diem) = 2 -> 1
    # dong lap theo order_id: truoc 1 (o4), sau 0 -> 1
    # dtype doi: order_delivered_customer_date (chuoi -> datetime) -> 1
    # gia tri phan biet order_status: truoc 3 (delivered, Delivered, canceled), sau 2 -> 1
    mong_doi = {"gia_tri_thieu": 1, "ban_ghi_trung": 1, "kieu_sai": 1, "danh_muc_chuan_hoa": 1}
    assert thong_ke_lam_sach(_bang_truoc_tinh_tay(), _bang_sau_tinh_tay()) == mong_doi


def test_thong_ke_lam_sach_bang_rong_nem_bang_rong_error():
    with pytest.raises(BangRongError):
        thong_ke_lam_sach(pd.DataFrame(), _bang_sau_tinh_tay())


# ---------- BoLamSach.chuan_hoa_chuoi (staticmethod) ----------


def test_chuan_hoa_chuoi_bo_dau_ha_chu_cat_khoang_trang():
    assert BoLamSach.chuan_hoa_chuoi("  Đã   Giao ") == "da giao"


def test_chuan_hoa_chuoi_giu_nguyen_nan():
    assert pd.isna(BoLamSach.chuan_hoa_chuoi(None))