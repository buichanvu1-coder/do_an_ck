import sys
from pathlib import Path

import matplotlib
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from phan_tich_du_lieu.bieu_do import BieuDo, ve_bieu_do
from phan_tich_du_lieu.lop_co_so import BangRongError, ThieuCotError


def test_ve_bieu_do_luu_du_nam_tep_png(tmp_path):
    bang = pd.DataFrame(
        {
            "order_id": ["A", "B", "C", "D"],
            "review_score": [5, 1, 4, 3],
            "customer_state": ["SP", "SP", "RJ", "RJ"],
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

    bang = pd.concat(
        [bang.assign(order_id=bang["order_id"] + f"_{lan}") for lan in range(15)],
        ignore_index=True,
    )
    tep_hinh = ve_bieu_do(bang, tmp_path)

    assert [tep.name for tep in tep_hinh] == [
        "diem_trung_binh_theo_tinh_trang_giao.png",
        "ty_le_giao_tre_theo_thang.png",
        "tang_truong_don_va_ty_le_tre.png",
        "tuong_quan_thoi_gian_va_diem.png",
        "ty_le_giao_tre_theo_bang.png",
    ]
    assert all(tep.is_file() for tep in tep_hinh)
    assert all(tep.stat().st_size > 0 for tep in tep_hinh)


def test_ve_bieu_do_bao_loi_khi_bang_rong(tmp_path):
    with pytest.raises(BangRongError):
        ve_bieu_do(pd.DataFrame(), tmp_path)


def test_ve_bieu_do_bao_loi_khi_thieu_cot(tmp_path):
    bang = pd.DataFrame({"order_id": ["A"]})

    with pytest.raises(ThieuCotError):
        ve_bieu_do(bang, tmp_path)


def test_phan_nhom_giao_theo_ngay_khong_theo_gio():
    bang = pd.DataFrame(
        {
            "order_id": ["A", "B"],
            "review_score": [5, 2],
            "order_purchase_timestamp": [
                "2018-01-01 09:00:00",
                "2018-01-02 09:00:00",
            ],
            "order_delivered_customer_date": [
                "2018-01-05 18:00:00",
                "2018-01-07 00:01:00",
            ],
            "order_estimated_delivery_date": [
                "2018-01-05 00:00:00",
                "2018-01-05 00:00:00",
            ],
        }
    )

    ket_qua = BieuDo()._tao_nhom_giao(bang)

    assert ket_qua["so_ngay_tre"].tolist() == [0, 2]
    assert ket_qua["tinh_trang_giao"].tolist() == ["Dung han", "Tre"]


@pytest.mark.parametrize("dpi", [0, 149, True])
def test_bieu_do_yeu_cau_dpi_toi_thieu_150(dpi):
    with pytest.raises(ValueError):
        BieuDo(dpi=dpi)


def test_ty_le_thang_dem_don_duy_nhat_va_loc_thang_it_don():
    bang = pd.DataFrame(
        {
            "order_id": ["A", "A", "B", "C", "D", "E"],
            "review_score": [5, 4, 1, 5, 2, 2],
            "order_purchase_timestamp": [
                "2018-01-01", "2018-01-01", "2018-01-02",
                "2018-02-01", "2018-02-02", "2018-03-01",
            ],
            "order_delivered_customer_date": [
                "2018-01-04", "2018-01-04", "2018-01-07",
                "2018-02-04", "2018-02-07", "2018-03-07",
            ],
            "order_estimated_delivery_date": [
                "2018-01-05", "2018-01-05", "2018-01-05",
                "2018-02-05", "2018-02-05", "2018-03-05",
            ],
        }
    )

    ty_le = BieuDo(nguong_don_toi_thieu=2)._tinh_ty_le_tre_theo_thang(bang)

    assert [str(thang) for thang in ty_le.index] == [
        "2018-01", "2018-02", "2018-03"
    ]
    assert ty_le.iloc[:2].tolist() == [50.0, 50.0]
    assert pd.isna(ty_le.iloc[2])


def test_ve_bieu_do_thieu_bang_khong_tao_png(tmp_path):
    bang = pd.DataFrame(
        {
            "order_id": ["A"],
            "review_score": [5],
            "order_purchase_timestamp": ["2018-01-01"],
            "order_delivered_customer_date": ["2018-01-05"],
            "order_estimated_delivery_date": ["2018-01-06"],
        }
    )
    thu_muc_hinh = tmp_path / "hinh"

    with pytest.raises(ThieuCotError, match="customer_state"):
        ve_bieu_do(bang, thu_muc_hinh)

    assert not thu_muc_hinh.exists()


def test_bieu_do_dung_backend_agg() -> None:
    assert matplotlib.get_backend().lower() == "agg"


def test_ve_bieu_do_bao_loi_khi_khong_ghi_duoc(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    bang = pd.DataFrame(
        {
            "order_id": ["A"],
            "review_score": [5],
            "customer_state": ["SP"],
            "order_purchase_timestamp": ["2018-01-01"],
            "order_delivered_customer_date": ["2018-01-05"],
            "order_estimated_delivery_date": ["2018-01-06"],
        }
    )
    thu_muc_hinh = tmp_path / "hinh"
    mkdir_goc = Path.mkdir

    def tu_choi_tao_thu_muc(self: Path, *args, **kwargs) -> None:
        if self == thu_muc_hinh:
            raise PermissionError("Khong ghi duoc thu muc anh")
        mkdir_goc(self, *args, **kwargs)

    monkeypatch.setattr(Path, "mkdir", tu_choi_tao_thu_muc)

    with pytest.raises(PermissionError, match="Khong ghi duoc"):
        ve_bieu_do(bang, thu_muc_hinh)

    assert not thu_muc_hinh.exists()


def test_tang_truong_dung_thang_lien_ke_va_dem_don_duy_nhat():
    ngay_mua = [
        "2018-01-01", "2018-01-01", "2018-01-02",
        "2018-02-01", "2018-02-02", "2018-02-03",
        "2018-04-01", "2018-04-02",
    ]
    ngay = pd.to_datetime(ngay_mua)
    bang = pd.DataFrame(
        {
            "order_id": ["A", "A", "B", "C", "D", "E", "F", "G"],
            "review_score": [5] * len(ngay_mua),
            "order_purchase_timestamp": ngay_mua,
            "order_delivered_customer_date": (ngay + pd.Timedelta(days=5)).astype(str),
            "order_estimated_delivery_date": (ngay + pd.Timedelta(days=4)).astype(str),
        }
    )

    ket_qua = BieuDo(nguong_don_toi_thieu=2)._tinh_tang_truong_va_ty_le_tre(bang)

    assert [str(thang) for thang in ket_qua.index] == [
        "2018-01", "2018-02", "2018-03", "2018-04"
    ]
    assert ket_qua["so_don"].tolist() == [2, 3, 0, 2]
    assert pd.isna(ket_qua.loc["2018-03", "ty_le_tre"])
    assert ket_qua.loc["2018-02", "tang_truong"] == pytest.approx(50)
    assert pd.isna(ket_qua.loc["2018-04", "tang_truong"])
