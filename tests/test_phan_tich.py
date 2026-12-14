"""Kiem thu giai doan phan tich."""
import numpy as np
import pandas as pd
import pytest

from phan_tich_du_lieu.lop_co_so import BangRongError, ThieuCotError
from phan_tich_du_lieu.phan_tich import PhanTich, tong_hop, tra_loi_cau_hoi


def _tao_du_lieu_mau() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "order_id": ["o1", "o2", "o3", "o4", "o5", "o6"],
            "order_purchase_timestamp": [
                "2018-01-01",
                "2018-01-05",
                "2018-02-01",
                "2018-02-10",
                "2018-03-01",
                "2018-03-15",
            ],
            "order_delivered_customer_date": [
                "2018-01-05",  # 4 ngay - dung hen
                "2018-01-20",  # 15 ngay - tre
                "2018-02-06",  # 5 ngay - dung hen
                "2018-02-28",  # 18 ngay - tre
                "2018-03-05",  # 4 ngay - dung hen
                "2018-03-20",  # 5 ngay - dung hen
            ],
            "order_estimated_delivery_date": [
                "2018-01-10",
                "2018-01-15",
                "2018-02-10",
                "2018-02-20",
                "2018-03-10",
                "2018-03-25",
            ],
            "review_score": [5, 1, 5, 2, 4, 5],
        }
    )


def test_tong_hop_tinh_tay_va_nguong() -> None:
    df = _tao_du_lieu_mau()
    bang = tong_hop(df, ky="M", nguong_don_toi_thieu=2)
    assert len(bang) == 3
    assert list(bang["so_don"]) == [2, 2, 2]
    assert list(bang["so_don_tre"]) == [1, 1, 0]
    assert bang.loc[0, "ty_le_giao_tre"] == pytest.approx(0.5)
    assert bang.loc[2, "ty_le_giao_tre"] == pytest.approx(0.0)


def test_tra_loi_cau_hoi_tinh_tay() -> None:
    df = _tao_du_lieu_mau()
    kq = tra_loi_cau_hoi(df)
    assert kq["tong_so_don"] == 6
    assert kq["so_don_tre"] == 2
    assert kq["ty_le_giao_tre"] == pytest.approx(round(2 / 6, 4))
    assert kq["diem_tb_dung_hen"] == pytest.approx(4.75)
    assert kq["diem_tb_giao_tre"] == pytest.approx(1.5)
    assert kq["so_cap_tuong_quan_thoi_gian_va_diem"] == 6

    # Kiem tra he so tuong quan tinh tay bang NumPy
    r_tay = round(float(np.corrcoef([4, 15, 5, 18, 4, 5], [5, 1, 5, 2, 4, 5])[0, 1]), 4)
    assert kq["tuong_quan_thoi_gian_va_diem"] == pytest.approx(r_tay)


def test_cot_toan_nan_va_ngoai_le() -> None:
    df = _tao_du_lieu_mau()
    df["review_score"] = np.nan
    kq = tra_loi_cau_hoi(df)
    assert kq["tuong_quan_thoi_gian_va_diem"] is None
    assert kq["so_cap_tuong_quan_thoi_gian_va_diem"] == 0

    with pytest.raises(BangRongError):
        tong_hop(pd.DataFrame())
    with pytest.raises(ThieuCotError):
        tra_loi_cau_hoi(pd.DataFrame({"order_id": ["o1"]}))


def test_lop_phan_tich() -> None:
    df = _tao_du_lieu_mau()
    bang, tom_tat = PhanTich({"ky_tong_hop": "M", "nguong_don_toi_thieu": 1}).chay(df)
    assert not bang.empty
    assert "ty_le_giao_tre" in tom_tat


def test_tong_hop_theo_quy_va_loc_nguong() -> None:
    df = _tao_du_lieu_mau()
    bang_quy = tong_hop(df, ky="Q", nguong_don_toi_thieu=1)
    assert len(bang_quy) == 1
    assert bang_quy.loc[0, "so_don"] == 6

    bang_loc = tong_hop(df, ky="M", nguong_don_toi_thieu=3)
    assert bang_loc.empty    


def test_dem_don_duy_nhat_va_thieu_ngay() -> None:
    df = _tao_du_lieu_mau()
    dong_trung = df.iloc[[0]].copy()
    dong_thieu = pd.DataFrame(
        {
            "order_id": ["o7"],
            "order_purchase_timestamp": ["2018-04-01"],
            "order_delivered_customer_date": [None],
            "order_estimated_delivery_date": ["2018-04-10"],
            "review_score": [3],
        }
    )
    df_mo_rong = pd.concat([df, dong_trung, dong_thieu], ignore_index=True)
    kq = tra_loi_cau_hoi(df_mo_rong)
    assert kq["tong_so_don"] == 7
    assert kq["so_cap_tuong_quan_thoi_gian_va_diem"] == 7


def test_khoa_ket_qua_va_phuong_thuc_lop() -> None:
    df = _tao_du_lieu_mau()
    pt = PhanTich({"ky_tong_hop": "M", "nguong_don_toi_thieu": 1})
    bang = pt.tong_hop(df)
    tom_tat = pt.tra_loi_cau_hoi(df)

    khoa_bat_buoc = {
        "tong_so_don",
        "so_don_tre",
        "ty_le_giao_tre",
        "ty_le_giao_tre_ky_min",
        "ty_le_giao_tre_ky_max",
        "diem_tb_dung_hen",
        "diem_tv_dung_hen",
        "diem_tb_giao_tre",
        "diem_tv_giao_tre",
        "tuong_quan_thoi_gian_va_diem",
        "so_cap_tuong_quan_thoi_gian_va_diem",
        "tuong_quan_tang_truong_va_tre",
        "so_cap_tuong_quan_tang_truong_va_tre",
    }
    assert not bang.empty
    assert khoa_bat_buoc.issubset(tom_tat.keys())

    
    