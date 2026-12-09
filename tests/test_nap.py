import pandas as pd
import pytest

from phan_tich_du_lieu.nap import NapCsv
from phan_tich_du_lieu.lop_co_so import BangRongError


def test_nap_csv_doc_file_hop_le(tmp_path):
    tep = tmp_path / "don_hang.csv"
    tep.write_text(
        "order_id,review_score\nA,5\nB,3\n",
        encoding="utf-8",
    )

    bo_nap = NapCsv(tep)
    ket_qua = bo_nap.doc()

    mong_doi = pd.DataFrame(
        {"order_id": ["A", "B"], "review_score": [5, 3]}
    )
    pd.testing.assert_frame_equal(ket_qua, mong_doi)
    assert "so_dong=2" in repr(bo_nap)


def test_nap_csv_bao_loi_khi_thieu_file(tmp_path):
    bo_nap = NapCsv(tmp_path / "khong_co.csv")

    with pytest.raises(FileNotFoundError):
        bo_nap.doc()


def test_nap_csv_bao_loi_khi_file_rong(tmp_path):
    tep = tmp_path / "rong.csv"
    tep.write_text("", encoding="utf-8")

    bo_nap = NapCsv(tep)

    with pytest.raises(BangRongError):
        bo_nap.doc()
