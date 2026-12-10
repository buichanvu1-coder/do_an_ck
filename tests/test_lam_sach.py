"""Kiem thu don vi cho mo-dun lam_sach."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

# pylint: disable=wrong-import-position
from phan_tich_du_lieu.lam_sach import (
    BoLamSach,
    lam_sach,
    thong_ke_lam_sach,
)
from phan_tich_du_lieu.lop_co_so import BangRongError, ThieuCotError

TEP_MAU = Path(__file__).resolve().parent / "du_lieu_mau" / "mau_lam_sach.csv"


def _doc_df_mau() -> pd.DataFrame:
    """Doc bang du lieu mau co san khuyet tat tu tests/du_lieu_mau."""
    return pd.read_csv(TEP_MAU)


def test_lam_sach_khu_trung_va_ep_kieu() -> None:
    """Giu danh gia moi nhat theo review_answer_timestamp va ep dung kieu ngay."""
    df_tho = _doc_df_mau()
    df_sach = lam_sach(df_tho)

    assert len(df_sach) == 3
    assert df_sach["order_id"].is_unique
    assert list(df_sach["order_id"]) == ["o4", "o1", "o3"]
    diem_o1 = int(df_sach.loc[df_sach["order_id"]
                  == "o1", "review_score"].iloc[0])
    assert diem_o1 == 5
    assert set(df_sach["order_status"].unique()) == {"delivered"}
    assert pd.api.types.is_datetime64_any_dtype(
        df_sach["order_delivered_customer_date"]
    )


def test_lam_sach_khong_sua_df_dau_vao() -> None:
    """Dam bao lam_sach khong lam thay doi DataFrame dau vao."""
    df_tho = _doc_df_mau()
    ban_sao = df_tho.copy(deep=True)

    lam_sach(df_tho)

    pd.testing.assert_frame_equal(df_tho, ban_sao)


def test_lam_sach_goi_hai_lan_cho_cung_ket_qua() -> None:
    """Dam bao goi lam_sach hai lan lien tiep tra ve ket qua giong nhau."""
    df_tho = _doc_df_mau()

    lan_1 = lam_sach(df_tho)
    lan_2 = lam_sach(df_tho)

    pd.testing.assert_frame_equal(lan_1, lan_2)


def test_lam_sach_bang_rong_nem_loi() -> None:
    """Ca bien bang rong hoac sau khi loc khong con dong hop le."""
    with pytest.raises(BangRongError, match="rong"):
        lam_sach(pd.DataFrame())

    df_chi_co_don_huy = _doc_df_mau().iloc[[2]].copy()
    with pytest.raises(BangRongError, match="Khong con dong"):
        lam_sach(df_chi_co_don_huy)


def test_lam_sach_thieu_cot_nem_loi() -> None:
    """Ca bien thieu cot bat buoc phai nem ThieuCotError."""
    with pytest.raises(ThieuCotError, match="thieu cac cot bat buoc"):
        lam_sach(pd.DataFrame({"order_id": ["o1"]}))


def test_chuan_hoa_chuoi_bo_dau_ha_chu() -> None:
    """Kiem tra staticmethod chuan_hoa_chuoi bo dau tieng Viet va ha chu."""
    ket_qua = BoLamSach.chuan_hoa_chuoi("  Đơn Hàng Đã Giao  ")
    assert ket_qua == "don hang da giao"


def test_thong_ke_lam_sach_khop_so_tinh_tay() -> None:
    """Kiem thu bat bien: so sanh ket qua thong_ke_lam_sach voi so tinh tay."""
    df_tho = _doc_df_mau()
    df_sach = lam_sach(df_tho)
    tk = thong_ke_lam_sach(df_tho, df_sach)

    # Tinh tay tren mau_lam_sach.csv (6 dong -> 3 dong):
    # - gia_tri_thieu: 3 o NaN o truoc (o2 thieu ngay giao, 2 dong o4 thieu review_creation)
    #   tru 1 o NaT con lai o sau (dong o4) = 2
    # - ban_ghi_trung: 2 ban ghi trung order_id (1 o1 + 1 o4) - 0 = 2
    # - kieu_sai: 5 cot thoi gian doi tu object/str sang datetime64 = 5
    # - danh_muc_chuan_hoa: order_status giam tu 4 gia tri xuong 1 = 3
    ky_vong = {
        "gia_tri_thieu": 2,
        "ban_ghi_trung": 2,
        "kieu_sai": 5,
        "danh_muc_chuan_hoa": 3,
    }
    assert tk == ky_vong
    for val in tk.values():
        assert isinstance(val, int)


def test_thong_ke_lam_sach_bang_rong() -> None:
    """Kiem tra ca bien bang rong cho thong_ke_lam_sach."""
    with pytest.raises(BangRongError, match="rong"):
        thong_ke_lam_sach(pd.DataFrame(), pd.DataFrame())
