<<<<<<< HEAD
import pandas as pd
import pytest

from phan_tich_du_lieu.bieu_do import ve_bieu_do
from phan_tich_du_lieu.lop_co_so import BangRongError, ThieuCotError


def test_ve_bieu_do_luu_du_ba_tep_png(tmp_path):
    bang = pd.DataFrame(
        {
            "order_id": ["A", "B", "C", "D"],
            "review_score": [5, 1, 4, 3],
            "order_purchase_timestamp": [
                "2018-01-01",
                "2018-01-10",
                "2018-02-03",
                "2018-02-15",
            ],
            "order_delivered_customer_date": [
                "2018-01-05",
                "2018-01-12",
                "2018-02-05",
                "2018-02-20",
            ],
            "order_estimated_delivery_date": [
                "2018-01-06",
                "2018-01-11",
                "2018-02-05",
                "2018-02-18",
            ],
        }
    )

    tep_hinh = ve_bieu_do(bang, tmp_path)

    assert len(tep_hinh) == 3
    assert all(tep.is_file() for tep in tep_hinh)
    assert all(tep.stat().st_size > 0 for tep in tep_hinh)


def test_ve_bieu_do_bao_loi_khi_bang_rong(tmp_path):
    with pytest.raises(BangRongError):
        ve_bieu_do(pd.DataFrame(), tmp_path)


def test_ve_bieu_do_bao_loi_khi_thieu_cot(tmp_path):
    bang = pd.DataFrame({"order_id": ["A"]})

    with pytest.raises(ThieuCotError):
        ve_bieu_do(bang, tmp_path)
=======
"""Kiem thu giai doan ve bieu do."""
from pathlib import Path

import pandas as pd
import pytest

from phan_tich_du_lieu.bieu_do import BieuDo, ve_bieu_do
from phan_tich_du_lieu.lop_co_so import BangRongError, ThieuCotError

from phan_tich_du_lieu.bieu_do import _lay_tham_so_hinh


def test_lay_tham_so_hinh_mac_dinh_va_tuy_chinh() -> None:
    dpi_md, kt_md = _lay_tham_so_hinh(None)
    assert dpi_md == 150
    assert kt_md == (8.0, 5.0)

    dpi_tc, kt_tc = _lay_tham_so_hinh({"bieu_do": {"dpi": 200, "kich_thuoc": [10, 6]}})
    assert dpi_tc == 200
    assert kt_tc == (10.0, 6.0)


def test_tao_thu_muc_dau_ra_long_nhau(tmp_path) -> None:
    thu_muc_con = tmp_path / "ket_qua" / "hinh_anh"
    thu_muc_con.mkdir(parents=True, exist_ok=True)
    assert thu_muc_con.exists() and thu_muc_con.is_dir()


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
                "2018-01-05",
                "2018-01-20",
                "2018-02-06",
                "2018-02-28",
                "2018-03-05",
                "2018-03-20",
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


def test_ve_bieu_do_tao_du_4_anh(tmp_path: Path) -> None:
    df = _tao_du_lieu_mau()
    ds = ve_bieu_do(df, thu_muc_hinh=tmp_path)
    assert len(ds) == 4
    for tep in ds:
        assert tep.exists()
        assert tep.stat().st_size > 0


def test_ngoai_le_bieu_do(tmp_path: Path) -> None:
    with pytest.raises(BangRongError):
        ve_bieu_do(pd.DataFrame(), thu_muc_hinh=tmp_path)
    with pytest.raises(ThieuCotError):
        ve_bieu_do(pd.DataFrame({"order_id": ["o1"]}), thu_muc_hinh=tmp_path)


def test_lop_bieu_do(tmp_path: Path) -> None:
    df = _tao_du_lieu_mau()
    ds = BieuDo({"dpi": 100}).chay(df, thu_muc_hinh=tmp_path)
    assert len(ds) == 4
>>>>>>> 3f0a41564f0c3ba1b188b2c101a3c9633f6a1cad
