"""Kiem thu don vi cho mo-dun lam_sach."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from phan_tich_du_lieu.lam_sach import lam_sach, thong_ke_lam_sach
from phan_tich_du_lieu.lop_co_so import BangRongError, ThieuCotError


def _tao_df_mau() -> pd.DataFrame:
    """Tao bang du lieu mau co dong trung, dong thieu va dong hop le."""
    return pd.DataFrame(
        {
            "order_id": ["o1", "o1", "o2", "o3"],
            "order_status": ["Delivered ", "delivered", "canceled", "delivered"],
            "order_purchase_timestamp": [
                "2018-01-01 10:00:00",
                "2018-01-01 10:00:00",
                "2018-01-02 10:00:00",
                "2018-01-03 10:00:00",
            ],
            "order_delivered_customer_date": [
                "2018-01-05 10:00:00",
                "2018-01-05 10:00:00",
                None,
                "2018-01-07 10:00:00",
            ],
            "order_estimated_delivery_date": [
                "2018-01-10 00:00:00",
                "2018-01-10 00:00:00",
                "2018-01-10 00:00:00",
                "2018-01-06 00:00:00",
            ],
            "review_creation_date": [
                "2018-01-06 08:00:00",
                "2018-01-08 08:00:00",
                "2018-01-09 08:00:00",
                "2018-01-08 08:00:00",
            ],
            "review_score": [3, 5, 1, 2],
        }
    )


def test_lam_sach_bat_bien_va_khu_trung() -> None:
    """Dam bao khong con trung order_id, giu danh gia moi nhat va loc dung."""
    df_tho = _tao_df_mau()
    df_sach = lam_sach(df_tho)

    assert len(df_sach) == 2
    assert df_sach["order_id"].is_unique
    diem_o1 = int(df_sach.loc[df_sach["order_id"] == "o1", "review_score"].iloc[0])
    assert diem_o1 == 5
    assert df_sach.isna().sum().sum() == 0


def test_lam_sach_khong_sua_df_dau_vao() -> None:
    """Dam bao lam_sach khong lam thay doi DataFrame dau vao."""
    df_tho = _tao_df_mau()
    ban_sao = df_tho.copy(deep=True)

    lam_sach(df_tho)

    pd.testing.assert_frame_equal(df_tho, ban_sao)


def test_lam_sach_goi_hai_lan_cho_cung_ket_qua() -> None:
    """Dam bao goi lam_sach hai lan lien tiep tra ve ket qua giong nhau."""
    df_tho = _tao_df_mau()

    lan_1 = lam_sach(df_tho)
    lan_2 = lam_sach(df_tho)

    pd.testing.assert_frame_equal(lan_1, lan_2)


def test_lam_sach_nem_loi_khi_rong_hoac_thieu_cot() -> None:
    """Dam bao nem dung ngoai le khi du lieu dau vao vi pham."""
    with pytest.raises(BangRongError):
        lam_sach(pd.DataFrame())

    with pytest.raises(ThieuCotError):
        lam_sach(pd.DataFrame({"order_id": ["o1"]}))


def test_thong_ke_lam_sach_du_4_khoa() -> None:
    """Kiem tra thong_ke_lam_sach tra ve du 4 khoa va gia tri so nguyen."""
    df_tho = _tao_df_mau()
    df_sach = lam_sach(df_tho)
    tk = thong_ke_lam_sach(df_tho, df_sach)

    expected_keys = {
        "gia_tri_thieu",
        "ban_ghi_trung",
        "kieu_sai",
        "danh_muc_chuan_hoa",
    }
    assert set(tk.keys()) == expected_keys
    for val in tk.values():
        assert isinstance(val, int)


def test_thong_ke_lam_sach_bang_rong() -> None:
    """Kiem tra ca bien bang rong cho thong_ke_lam_sach."""
    with pytest.raises(BangRongError):
        thong_ke_lam_sach(pd.DataFrame(), pd.DataFrame())
