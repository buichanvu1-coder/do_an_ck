"""Kiem thu giai doan ve bieu do."""
from pathlib import Path

import pandas as pd
import pytest

from phan_tich_du_lieu.bieu_do import BieuDo, ve_bieu_do
from phan_tich_du_lieu.lop_co_so import BangRongError, ThieuCotError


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