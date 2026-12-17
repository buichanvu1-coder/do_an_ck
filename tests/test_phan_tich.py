"""Kiem thu giai doan phan tich."""
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from phan_tich_du_lieu.lop_co_so import BangRongError, CauHinhError, ThieuCotError
from phan_tich_du_lieu.phan_tich import PhanTich, chuan_bi_dac_trung


class CauHinhGia:
    """CauHinh toi thieu cho test: chi can phuong thuc lay(muc, khoa)."""

    def __init__(self, **ghi_de: Any) -> None:
        phan_tich: dict[str, Any] = {
            "cot_ma_don": "order_id",
            "cot_ngay_mua": "order_purchase_timestamp",
            "cot_ngay_giao": "order_delivered_customer_date",
            "cot_ngay_du_kien": "order_estimated_delivery_date",
            "cot_diem": "review_score",
            "don_vi_thoi_gian": "ngay",
            "don_vi_tre": "ngay",
            "ky_tong_hop": "M",
            "ky_bang": ["M", "Q"],
            "nguong_don_toi_thieu": 1,
        }
        phan_tich.update(ghi_de)
        self._muc = {"phan_tich": phan_tich}

    def lay(self, muc: str, khoa: str) -> Any:
        return self._muc[muc][khoa]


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


def _tao_don(thang_so_don_tre: list[tuple[str, int, int]]) -> pd.DataFrame:
    """Sinh don theo (ngay_mua, so_don, so_don_tre); du kien = mua + 10 ngay."""
    dong = []
    for ngay_mua, so_don, so_tre in thang_so_don_tre:
        mua = pd.Timestamp(ngay_mua)
        for i in range(so_don):
            tre = i < so_tre
            du_kien = mua + pd.Timedelta(days=10)
            giao = du_kien + pd.Timedelta(days=2 if tre else -2)
            ngay = lambda t: t.strftime("%Y-%m-%d")  # noqa: E731 - cung dinh dang voi du lieu mau
            dong.append((f"{ngay_mua}-{i}", ngay(mua), ngay(giao), ngay(du_kien), 3))
    return pd.DataFrame(
        dong,
        columns=[
            "order_id",
            "order_purchase_timestamp",
            "order_delivered_customer_date",
            "order_estimated_delivery_date",
            "review_score",
        ],
    )


def test_tong_hop_tinh_tay_va_nguong() -> None:
    bang = PhanTich(CauHinhGia(ky_bang=["M"], nguong_don_toi_thieu=2)).tong_hop(
        _tao_du_lieu_mau()
    )
    assert len(bang) == 3
    assert set(bang["loai_ky"]) == {"thang"}
    assert list(bang["ky"]) == ["2018-01", "2018-02", "2018-03"]
    assert list(bang["so_don"]) == [2, 2, 2]
    assert list(bang["so_don_tre"]) == [1, 1, 0]
    assert bang.loc[0, "ty_le_giao_tre"] == pytest.approx(0.5)
    assert bang.loc[2, "ty_le_giao_tre"] == pytest.approx(0.0)
    assert bang.loc[0, "diem_trung_binh"] == pytest.approx(3.0)
    assert bang.loc[0, "thoi_gian_giao_tb"] == pytest.approx(9.5)
    assert np.isnan(bang.loc[0, "tang_truong_so_don"])
    assert bang.loc[1, "tang_truong_so_don"] == pytest.approx(0.0)


def test_tra_loi_cau_hoi_tinh_tay() -> None:
    kq = PhanTich(CauHinhGia()).tra_loi_cau_hoi(_tao_du_lieu_mau())
    assert kq["tong_so_don"] == 6
    assert kq["so_don_tre"] == 2
    assert kq["ty_le_giao_tre"] == pytest.approx(round(2 / 6, 4))
    assert kq["ty_le_giao_tre_ky_min"] == pytest.approx(0.0)
    assert kq["ty_le_giao_tre_ky_max"] == pytest.approx(0.5)
    assert kq["diem_tb_dung_hen"] == pytest.approx(4.75)
    assert kq["diem_tb_giao_tre"] == pytest.approx(1.5)
    assert kq["so_cap_tuong_quan_thoi_gian_va_diem"] == 6

    # Tuong quan tinh tay bang NumPy
    r_tay = round(float(np.corrcoef([4, 15, 5, 18, 4, 5], [5, 1, 5, 2, 4, 5])[0, 1]), 4)
    assert kq["tuong_quan_thoi_gian_va_diem"] == pytest.approx(r_tay)

    # Tang truong deu bang 0 (do lech chuan 0) -> None, nhung van dem du 2 cap
    assert kq["tuong_quan_tang_truong_va_tre"] is None
    assert kq["so_cap_tuong_quan_tang_truong_va_tre"] == 2


def test_tuong_quan_tang_truong_va_tre_tinh_tay() -> None:
    df = _tao_don(
        [("2018-01-05", 2, 1), ("2018-02-05", 3, 0), ("2018-03-05", 3, 2), ("2018-04-05", 6, 3)]
    )
    kq = PhanTich(CauHinhGia()).tra_loi_cau_hoi(df)
    tang_truong = [3 / 2 - 1, 3 / 3 - 1, 6 / 3 - 1]  # thang 2, 3, 4
    ty_le_tre = [0 / 3, 2 / 3, 3 / 6]
    r_tay = round(float(np.corrcoef(tang_truong, ty_le_tre)[0, 1]), 4)
    assert kq["so_cap_tuong_quan_tang_truong_va_tre"] == 3
    assert kq["tuong_quan_tang_truong_va_tre"] == pytest.approx(r_tay)


def test_cot_toan_nan_va_ngoai_le() -> None:
    pt = PhanTich(CauHinhGia())
    df = _tao_du_lieu_mau()
    df["review_score"] = np.nan
    with pytest.raises(BangRongError):
        pt.tra_loi_cau_hoi(df)

    df_khong_giao = _tao_du_lieu_mau()
    df_khong_giao["order_delivered_customer_date"] = None
    with pytest.raises(BangRongError):
        pt.tra_loi_cau_hoi(df_khong_giao)

    with pytest.raises(BangRongError):
        pt.tong_hop(pd.DataFrame())
    with pytest.raises(BangRongError):
        pt.tra_loi_cau_hoi(pd.DataFrame())
    with pytest.raises(ThieuCotError):
        pt.tra_loi_cau_hoi(pd.DataFrame({"order_id": ["o1"]}))
    with pytest.raises(ThieuCotError):
        pt.tong_hop(pd.DataFrame({"order_id": ["o1"]}))


def test_cau_hinh_khong_hop_le() -> None:
    with pytest.raises(CauHinhError):
        PhanTich(CauHinhGia(don_vi_tre="tuan"))
    with pytest.raises(CauHinhError):
        PhanTich(CauHinhGia(ky_bang=["M", "Y"]))


def test_chay_khop_hai_ham_cong_khai() -> None:
    pt = PhanTich(CauHinhGia())
    df = _tao_du_lieu_mau()
    bang, tom_tat = pt.chay(df)
    pd.testing.assert_frame_equal(bang, pt.tong_hop(df))
    assert tom_tat == pt.tra_loi_cau_hoi(df)
    assert "ty_le_giao_tre" in tom_tat


def test_tong_hop_co_bang_quy_va_loai_ky() -> None:
    bang = PhanTich(CauHinhGia()).tong_hop(_tao_du_lieu_mau())
    thang = bang[bang["loai_ky"] == "thang"]
    quy = bang[bang["loai_ky"] == "quy"]
    assert len(thang) == 3
    assert len(quy) == 1
    assert quy.iloc[0]["ky"] == "2018Q1"
    assert quy.iloc[0]["so_don"] == 6
    assert quy.iloc[0]["so_don_tre"] == 2


def test_tang_truong_quy() -> None:
    df = _tao_du_lieu_mau()
    df_q2 = _tao_don([("2018-04-05", 4, 0)])
    bang = PhanTich(CauHinhGia(ky_bang=["Q"])).tong_hop(pd.concat([df, df_q2], ignore_index=True))
    assert list(bang["ky"]) == ["2018Q1", "2018Q2"]
    assert bang.loc[1, "tang_truong_so_don"] == pytest.approx(4 / 6 - 1)


def test_loc_nguong_so_don() -> None:
    bang = PhanTich(CauHinhGia(nguong_don_toi_thieu=3)).tong_hop(_tao_du_lieu_mau())
    assert list(bang["loai_ky"]) == ["quy"]  # thang deu 2 don bi loai, quy 6 don con lai

    bang_rong = PhanTich(CauHinhGia(nguong_don_toi_thieu=30)).tong_hop(_tao_du_lieu_mau())
    assert bang_rong.empty
    kq = PhanTich(CauHinhGia(nguong_don_toi_thieu=30)).tra_loi_cau_hoi(_tao_du_lieu_mau())
    assert kq["ty_le_giao_tre_ky_min"] is None
    assert kq["tuong_quan_tang_truong_va_tre"] is None


def test_thang_thieu_khong_so_sanh_nham_thang() -> None:
    df = _tao_don([("2018-01-05", 2, 0), ("2018-03-05", 4, 0)])
    bang = PhanTich(CauHinhGia(ky_bang=["M"])).tong_hop(df)
    assert list(bang["ky"]) == ["2018-01", "2018-03"]
    assert bang["tang_truong_so_don"].isna().all()


def test_thang_duoi_nguong_khong_lam_moc_tang_truong() -> None:
    df = _tao_don([("2018-01-05", 2, 0), ("2018-02-05", 1, 0), ("2018-03-05", 4, 0)])
    bang = PhanTich(CauHinhGia(ky_bang=["M"], nguong_don_toi_thieu=2)).tong_hop(df)
    assert list(bang["ky"]) == ["2018-01", "2018-03"]
    assert bang["tang_truong_so_don"].isna().all()


def test_don_vi_tre_theo_ngay_hay_gio() -> None:
    df = pd.DataFrame(
        {
            "order_id": ["o1"],
            "order_purchase_timestamp": ["2018-01-01 08:00:00"],
            "order_delivered_customer_date": ["2018-01-10 18:00:00"],
            "order_estimated_delivery_date": ["2018-01-10 00:00:00"],
            "review_score": [4],
        }
    )
    theo_ngay = chuan_bi_dac_trung(df, CauHinhGia(don_vi_tre="ngay"))
    theo_gio = chuan_bi_dac_trung(df, CauHinhGia(don_vi_tre="gio"))
    assert not bool(theo_ngay.loc[0, "giao_tre"])  # cung ngay 10/01 -> khong tre
    assert bool(theo_gio.loc[0, "giao_tre"])  # 18:00 > 00:00 -> tre
    assert theo_ngay.loc[0, "thoi_gian_giao"] == pytest.approx(9 + 10 / 24)
    gio = chuan_bi_dac_trung(df, CauHinhGia(don_vi_thoi_gian="gio"))
    assert gio.loc[0, "thoi_gian_giao"] == pytest.approx((9 + 10 / 24) * 24)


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
    kq = PhanTich(CauHinhGia()).tra_loi_cau_hoi(df_mo_rong)
    assert kq["tong_so_don"] == 7
    assert kq["so_cap_tuong_quan_thoi_gian_va_diem"] == 7