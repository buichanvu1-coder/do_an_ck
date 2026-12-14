import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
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
