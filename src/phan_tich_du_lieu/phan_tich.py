"""Giai doan phan tich: tong hop va tra loi cau hoi bang so.

Lop PhanTich se duoc bo sung o giai doan lap trinh loi.
"""

from typing import Any

import numpy as np
import pandas as pd

from .lop_co_so import BangRongError, ThieuCotError

COT_BAT_BUOC = [
    "order_id",
    "order_purchase_timestamp",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
    "review_score",
]


def _kiem_tra_dau_vao(df: pd.DataFrame) -> None:
    """Kiem tra bang rong va thieu cot bat buoc."""
    if df.empty:
        raise BangRongError("Bang du lieu dau vao rong.")
    thieu = [c for c in COT_BAT_BUOC if c not in df.columns]
    if thieu:
        raise ThieuCotError(f"Thieu cot bat buoc cho phan tich: {thieu}")


def _chuan_bi_dac_trung(df: pd.DataFrame) -> pd.DataFrame:
    """Tao cac cot thoi_gian_giao_ngay (dung NumPy) va co giao_tre."""
    kq = df.copy()
    ngay_mua = pd.to_datetime(kq["order_purchase_timestamp"], errors="coerce")
    ngay_giao = pd.to_datetime(kq["order_delivered_customer_date"], errors="coerce")
    ngay_du_kien = pd.to_datetime(kq["order_estimated_delivery_date"], errors="coerce")

    hieu_s = (ngay_giao.to_numpy() - ngay_mua.to_numpy()).astype("timedelta64[s]")
    so_giay = np.where(np.isnat(hieu_s), np.nan, hieu_s.astype(np.float64))
    kq["thoi_gian_giao_ngay"] = so_giay / 86400.0
    kq["giao_tre"] = ngay_giao > ngay_du_kien
    kq["ngay_mua_dt"] = ngay_mua
    return kq


def _tinh_tuong_quan(x: pd.Series, y: pd.Series) -> tuple[float | None, int]:
    """Tinh he so tuong quan Pearson sau khi bo cap thieu du lieu."""
    cap = pd.DataFrame({"x": x, "y": y}).dropna()
    so_cap = int(len(cap))
    if so_cap < 2:
        return None, so_cap
    arr_x = cap["x"].to_numpy(dtype=np.float64)
    arr_y = cap["y"].to_numpy(dtype=np.float64)
    if np.std(arr_x) == 0.0 or np.std(arr_y) == 0.0:
        return None, so_cap
    r = float(np.corrcoef(arr_x, arr_y)[0, 1])
    return round(r, 4), so_cap


def tong_hop(
    df: pd.DataFrame,
    ky: str = "M",
    nguong_don_toi_thieu: int = 1,
) -> pd.DataFrame:
    """Tong hop bang sach theo ky (thang 'M' hoac quy 'Q').

    Tham so:
        df: bang da lam sach.
        ky: chuoi ky tong hop ('M' cho thang, 'Q' cho quy).
        nguong_don_toi_thieu: so don duy nhat toi thieu de giu lai ky.

    Tra ve:
        Bang tong hop gom ky, so_don, so_don_tre, ty_le_giao_tre,
        diem_trung_binh, diem_trung_vi, thoi_gian_giao_tb, tang_truong_so_don.

    Ngoai le:
        BangRongError: khi df khong co dong nao.
        ThieuCotError: khi df thieu cot bat buoc.
    """
    _kiem_tra_dau_vao(df)
    du_lieu = _chuan_bi_dac_trung(df)
    du_lieu = du_lieu.dropna(subset=["ngay_mua_dt"])
    du_lieu["ky"] = du_lieu["ngay_mua_dt"].dt.to_period(ky).astype(str)

    bang = (
        du_lieu.groupby("ky", as_index=False)
        .agg(
            so_don=("order_id", "nunique"),
            so_don_tre=("giao_tre", "sum"),
            ty_le_giao_tre=("giao_tre", "mean"),
            diem_trung_binh=("review_score", "mean"),
            diem_trung_vi=("review_score", "median"),
            thoi_gian_giao_tb=("thoi_gian_giao_ngay", "mean"),
        )
        .sort_values("ky")
        .reset_index(drop=True)
    )
    bang["so_don_tre"] = bang["so_don_tre"].astype(int)
    bang = bang[bang["so_don"] >= nguong_don_toi_thieu].reset_index(drop=True)
    bang["tang_truong_so_don"] = bang["so_don"].pct_change()
    return bang


def tra_loi_cau_hoi(
    df: pd.DataFrame,
    ky: str = "M",
    nguong_don_toi_thieu: int = 1,
) -> dict[str, Any]:
    """Tra loi cau hoi nghien cuu bang cac chi so thong ke va tuong quan.

    Tham so:
        df: bang da lam sach.
        ky: ky tong hop dung tinh tang truong ('M' hoac 'Q').
        nguong_don_toi_thieu: so don toi thieu cua moi ky.

    Tra ve:
        Dict chua cac chi so tom tat de ghi vao tom_tat.json. Neu cot toan NaN
        hoac khong du 2 cap quan sat hop le (hay do lech chuan bang 0), he so
        tuong quan tra ve None thay vi phat sinh loi chia cho 0.

    Ngoai le:
        BangRongError: khi df khong co dong nao.
        ThieuCotError: khi df thieu cot bat buoc.
    """
    _kiem_tra_dau_vao(df)
    du_lieu = _chuan_bi_dac_trung(df)
    bang_ky = tong_hop(df, ky=ky, nguong_don_toi_thieu=nguong_don_toi_thieu)

    dung_hen = du_lieu[~du_lieu["giao_tre"]]["review_score"].dropna()
    giao_tre = du_lieu[du_lieu["giao_tre"]]["review_score"].dropna()

    r_tg_diem, so_cap_tg_diem = _tinh_tuong_quan(
        du_lieu["thoi_gian_giao_ngay"], du_lieu["review_score"]
    )
    r_tt_tre, so_cap_tt_tre = _tinh_tuong_quan(
        bang_ky["tang_truong_so_don"], bang_ky["ty_le_giao_tre"]
    )

    return {
        "tong_so_don": int(du_lieu["order_id"].nunique()),
        "so_don_tre": int(du_lieu["giao_tre"].sum()),
        "ty_le_giao_tre": round(float(du_lieu["giao_tre"].mean()), 4),
        "ty_le_giao_tre_ky_min": (
            round(float(bang_ky["ty_le_giao_tre"].min()), 4)
            if not bang_ky.empty
            else None
        ),
        "ty_le_giao_tre_ky_max": (
            round(float(bang_ky["ty_le_giao_tre"].max()), 4)
            if not bang_ky.empty
            else None
        ),
        "diem_tb_dung_hen": round(float(dung_hen.mean()), 4) if len(dung_hen) else None,
        "diem_tv_dung_hen": round(float(dung_hen.median()), 4) if len(dung_hen) else None,
        "diem_tb_giao_tre": round(float(giao_tre.mean()), 4) if len(giao_tre) else None,
        "diem_tv_giao_tre": round(float(giao_tre.median()), 4) if len(giao_tre) else None,
        "tuong_quan_thoi_gian_va_diem": r_tg_diem,
        "so_cap_tuong_quan_thoi_gian_va_diem": so_cap_tg_diem,
        "tuong_quan_tang_truong_va_tre": r_tt_tre,
        "so_cap_tuong_quan_tang_truong_va_tre": so_cap_tt_tre,
    }


class PhanTich:
    """Lop bao dong giai doan phan tich."""

    def __init__(self, cau_hinh: dict[str, Any] | None = None) -> None:
        self.cau_hinh = cau_hinh or {}

    def tong_hop(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tong hop du lieu theo ky tu cau hinh."""
        ky = str(self.cau_hinh.get("ky_tong_hop", "M"))
        nguong = int(self.cau_hinh.get("nguong_don_toi_thieu", 1))
        return tong_hop(df, ky=ky, nguong_don_toi_thieu=nguong)

    def tra_loi_cau_hoi(self, df: pd.DataFrame) -> dict[str, Any]:
        """Tinh cac chi so tom tat tra loi cau hoi nghien cuu."""
        ky = str(self.cau_hinh.get("ky_tong_hop", "M"))
        nguong = int(self.cau_hinh.get("nguong_don_toi_thieu", 1))
        return tra_loi_cau_hoi(df, ky=ky, nguong_don_toi_thieu=nguong)

    def chay(self, df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
        """Thuc hien tong hop theo ky va tinh cac chi so tom tat."""
        bang = self.tong_hop(df)
        tom_tat = self.tra_loi_cau_hoi(df)
        return bang, tom_tat

