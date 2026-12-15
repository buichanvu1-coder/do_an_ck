import hashlib
import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from phan_tich_du_lieu.cau_hinh import CauHinh
from phan_tich_du_lieu.lop_co_so import (
    BangRongError,
    CauHinhError,
    KhoaTrungError,
    ThieuCotError,
)
from phan_tich_du_lieu.nap import GhepBang, NapCsv, NapJson, TrinhNap, nap_du_lieu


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


def test_nap_json_doc_file_hop_le(tmp_path):
    tep = tmp_path / "don_hang.json"
    tep.write_text(
        '[{"order_id":"A","review_score":5},'
        '{"order_id":"B","review_score":3}]',
        encoding="utf-8",
    )

    bo_nap = NapJson(tep)
    ket_qua = bo_nap.doc()

    mong_doi = pd.DataFrame(
        {"order_id": ["A", "B"], "review_score": [5, 3]}
    )
    pd.testing.assert_frame_equal(ket_qua, mong_doi)
    assert "so_dong=2" in repr(bo_nap)


def test_nap_json_bao_loi_khi_thieu_file(tmp_path):
    bo_nap = NapJson(tmp_path / "khong_co.json")

    with pytest.raises(FileNotFoundError):
        bo_nap.doc()


def test_nap_json_bao_loi_khi_file_rong(tmp_path):
    tep = tmp_path / "rong.json"
    tep.write_text("", encoding="utf-8")

    bo_nap = NapJson(tep)

    with pytest.raises(BangRongError):
        bo_nap.doc()


def test_nap_json_bao_loi_khi_khong_co_ban_ghi(tmp_path):
    tep = tmp_path / "khong_co_ban_ghi.json"
    tep.write_text("[]", encoding="utf-8")

    bo_nap = NapJson(tep)

    with pytest.raises(BangRongError):
        bo_nap.doc()


def test_nap_json_bao_loi_khi_json_sai_dinh_dang(tmp_path):
    tep = tmp_path / "sai_dinh_dang.json"
    tep.write_text("{json sai", encoding="utf-8")

    bo_nap = NapJson(tep)

    with pytest.raises(ValueError):
        bo_nap.doc()


def test_nap_csv_bao_loi_khi_thieu_cot_bat_buoc(tmp_path):
    tep = tmp_path / "thieu_cot.csv"
    tep.write_text("review_score\n5\n", encoding="utf-8")

    bo_nap = NapCsv(tep, cot_bat_buoc=["order_id"])

    with pytest.raises(ThieuCotError):
        bo_nap.doc()


def test_nap_csv_giu_nguyen_gia_tri_ngay_sai(tmp_path):
    tep = tmp_path / "don_hang.csv"
    tep.write_text(
        "order_id,ngay\nA,2026-12-10\nB,ngay_sai\n",
        encoding="utf-8",
    )

    bo_nap = NapCsv(tep)
    ket_qua = bo_nap.doc()

    assert ket_qua["ngay"].tolist() == ["2026-12-10", "ngay_sai"]


def test_ghep_bang_one_to_many_tang_dong_khi_khoa_phai_trung():
    bang_goc = pd.DataFrame(
        {
            "order_id": ["A", "B"],
            "order_status": ["delivered", "canceled"],
        }
    )
    bang_phai = pd.DataFrame(
        {
            "order_id": ["A", "A", "B"],
            "review_score": [5, 4, 3],
        }
    )
    bo_ghep = GhepBang(khoa=("order_id",), quan_he="one_to_many")

    ket_qua = bo_ghep.ghep(bang_goc, bang_phai)

    mong_doi = pd.DataFrame(
        {
            "order_id": ["A", "A", "B"],
            "order_status": ["delivered", "delivered", "canceled"],
            "review_score": [5, 4, 3],
        }
    )
    pd.testing.assert_frame_equal(ket_qua, mong_doi)
    assert len(ket_qua) > len(bang_goc)
    assert len(ket_qua) == 3
    assert bo_ghep.so_khoa_mo_coi == 0


def test_ghep_bang_dem_khoa_mo_coi_o_bang_phai():
    bang_goc = pd.DataFrame({"order_id": ["A", "B"]})
    bang_phai = pd.DataFrame(
        {
            "order_id": ["A", "B", "KHONG_CO"],
            "review_score": [5, 4, 3],
        }
    )
    bo_ghep = GhepBang(khoa=("order_id",), quan_he="one_to_many")

    ket_qua = bo_ghep.ghep(bang_goc, bang_phai)

    assert len(ket_qua) == len(bang_goc)
    assert bo_ghep.so_khoa_mo_coi == 1


def test_ghep_bang_bao_loi_khi_khoa_bang_goc_bi_trung():
    bang_goc = pd.DataFrame({"order_id": ["A", "A"]})
    bang_phai = pd.DataFrame({"order_id": ["A"], "review_score": [5]})
    bo_ghep = GhepBang(khoa=("order_id",), quan_he="one_to_many")

    with pytest.raises(KhoaTrungError):
        bo_ghep.ghep(bang_goc, bang_phai)


def test_ghep_bang_bao_loi_khi_khoa_phai_trung_voi_many_to_one():
    bang_goc = pd.DataFrame({"order_id": ["A", "B"]})
    bang_phai = pd.DataFrame(
        {
            "order_id": ["A", "A", "B"],
            "review_score": [5, 4, 3],
        }
    )
    bo_ghep = GhepBang(khoa=("order_id",), quan_he="many_to_one")

    with pytest.raises(KhoaTrungError):
        bo_ghep.ghep(bang_goc, bang_phai)


def test_ghep_bang_bao_loi_khi_thieu_cot_khoa():
    bang_goc = pd.DataFrame({"ma_don": ["A"]})
    bang_phai = pd.DataFrame({"order_id": ["A"], "review_score": [5]})
    bo_ghep = GhepBang(khoa=("order_id",), quan_he="one_to_many")

    with pytest.raises(ThieuCotError):
        bo_ghep.ghep(bang_goc, bang_phai)


def test_ghep_bang_bao_loi_khi_bang_rong():
    bang_goc = pd.DataFrame(columns=["order_id"])
    bang_phai = pd.DataFrame({"order_id": ["A"], "review_score": [5]})
    bo_ghep = GhepBang(khoa=("order_id",), quan_he="one_to_many")

    with pytest.raises(BangRongError):
        bo_ghep.ghep(bang_goc, bang_phai)


def test_nap_du_lieu_dung_thu_muc_duoc_truyen(tmp_path, caplog):
    (tmp_path / "olist_orders_dataset.csv").write_text(
        "order_id,order_status,order_purchase_timestamp,customer_id\n"
        "A,delivered,2017-01-01 10:00:00,C1\n"
        "B,shipped,2017-01-02 11:00:00,C2\n",
        encoding="utf-8",
    )
    (tmp_path / "olist_order_reviews_dataset.csv").write_text(
        "order_id,review_score\nA,5\nA,4\nB,3\n",
        encoding="utf-8",
    )
    (tmp_path / "olist_customers_dataset.csv").write_text(
        "customer_id,customer_state\nC1,SP\nC2,RJ\n",
        encoding="utf-8",
    )

    caplog.set_level("INFO", logger="phan_tich_du_lieu.nap")
    ket_qua = nap_du_lieu(tmp_path)

    mong_doi = pd.DataFrame(
        {
            "order_id": ["A", "A", "B"],
            "order_status": ["delivered", "delivered", "shipped"],
            "order_purchase_timestamp": [
                "2017-01-01 10:00:00",
                "2017-01-01 10:00:00",
                "2017-01-02 11:00:00",
            ],
            "customer_id": ["C1", "C1", "C2"],
            "review_score": [5, 4, 3],
            "customer_state": ["SP", "SP", "RJ"],
        }
    )
    pd.testing.assert_frame_equal(ket_qua, mong_doi)
    assert isinstance(ket_qua.loc[0, "order_purchase_timestamp"], str)
    assert "NapCsv(tep='olist_orders_dataset.csv', so_dong=2)" in caplog.text
    assert "trai=2, phai=3, ket_qua=3; khoa_mo_coi_phai=0" in caplog.text


def test_trinh_nap_kiem_sha256_khi_doc_raw_chinh(tmp_path):
    thu_muc_raw = tmp_path / "data" / "raw"
    thu_muc_raw.mkdir(parents=True)
    tep = thu_muc_raw / "don_hang.csv"
    tep.write_text("order_id\nA\n", encoding="utf-8")
    ma_bam = hashlib.sha256(tep.read_bytes()).hexdigest()
    cau_hinh = CauHinh(
        {
            "chung": {
                "thu_muc_tho": "data/raw",
                "thu_muc_trung_gian": "data/interim",
                "thu_muc_xu_ly": "data/processed",
                "thu_muc_ket_qua": "ket_qua",
                "seed": 2026,
            },
            "nap": {
                "nguon": [{"ten": "don_hang", "loai": "csv", "tep": "don_hang.csv"}],
                "ghep": {"goc": "don_hang", "buoc": []},
                "sha256": {"don_hang.csv": ma_bam},
            },
            "lam_sach": {},
            "phan_tich": {},
            "bieu_do": {},
        },
        tmp_path,
    )
    trinh_nap = TrinhNap(thu_muc_raw, cau_hinh)

    assert trinh_nap.chay()["order_id"].tolist() == ["A"]

    tep.write_text("order_id\nB\n", encoding="utf-8")
    with pytest.raises(CauHinhError, match="SHA-256 khong khop"):
        trinh_nap.chay()
