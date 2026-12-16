from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from .lop_co_so import BangRongError, CauHinhError, ThieuCotError

from .cau_hinh import CauHinh

_LOAI_KY = {"M": "thang", "Q": "quy"}
_GIAY_MOI_DON_VI = {"ngay": 86400.0, "gio": 3600.0}
_KHOA_CAU_HINH = (
    "cot_ma_don",
    "cot_ngay_mua",
    "cot_ngay_giao",
    "cot_ngay_du_kien",
    "cot_diem",
    "don_vi_thoi_gian",
    "don_vi_tre",
    "ky_tong_hop",
    "ky_bang",
    "nguong_don_toi_thieu",
)


def doc_tham_so(cau_hinh: CauHinh) -> dict[str, Any]:
    """Doc va kiem tra muc `phan_tich` cua cau hinh.

    Tham so:
        cau_hinh: Doi tuong CauHinh da kiem tra hop le.

    Tra ve:
        Dict tham so phan tich (ten cot, don vi, ky, nguong).

    Ngoai le:
        CauHinhError: Khi don vi hoac ky tong hop khong duoc ho tro.
    """
    tp = {khoa: cau_hinh.lay("phan_tich", khoa) for khoa in _KHOA_CAU_HINH}
    tp["nguong_don_toi_thieu"] = int(tp["nguong_don_toi_thieu"])
    for khoa in ("don_vi_thoi_gian", "don_vi_tre"):
        if tp[khoa] not in _GIAY_MOI_DON_VI:
            raise CauHinhError(
                f"phan_tich.{khoa}='{tp[khoa]}' khong hop le, chon {list(_GIAY_MOI_DON_VI)}."
            )
    cac_ky = [tp["ky_tong_hop"], *tp["ky_bang"]]
    for ky in cac_ky:
        if ky not in _LOAI_KY:
            raise CauHinhError(f"Ky tong hop '{ky}' khong duoc ho tro, chon {list(_LOAI_KY)}.")
    return tp


def _tao_dac_trung(df: pd.DataFrame, tp: dict[str, Any]) -> pd.DataFrame:
    """Them cot thoi_gian_giao, giao_tre va ngay_mua_dt vao ban sao cua df."""
    kq = df.copy()
    ngay_mua = pd.to_datetime(kq[tp["cot_ngay_mua"]], errors="coerce")
    ngay_giao = pd.to_datetime(kq[tp["cot_ngay_giao"]], errors="coerce")
    ngay_du_kien = pd.to_datetime(kq[tp["cot_ngay_du_kien"]], errors="coerce")

    hieu = ngay_giao.to_numpy() - ngay_mua.to_numpy()  # timedelta64, NaT neu thieu ngay
    so_giay = hieu / np.timedelta64(1, "s")  # NaT -> NaN
    kq["thoi_gian_giao"] = so_giay / _GIAY_MOI_DON_VI[tp["don_vi_thoi_gian"]]

    if tp["don_vi_tre"] == "ngay":  # chi so sanh ngay, bo qua gio
        ngay_giao, ngay_du_kien = ngay_giao.dt.normalize(), ngay_du_kien.dt.normalize()
    kq["giao_tre"] = ngay_giao > ngay_du_kien
    kq["ngay_mua_dt"] = ngay_mua
    return kq


def chuan_bi_dac_trung(df: pd.DataFrame, cau_hinh: CauHinh) -> pd.DataFrame:
    """Tao cot dac trung dung chung cho phan_tich.py va bieu_do.py.

    Tham so:
        df: Bang da lam sach (cot ngay co the la chuoi).
        cau_hinh: Doi tuong CauHinh (muc `phan_tich` cho ten cot va don vi).

    Tra ve:
        Ban sao cua df them 3 cot: thoi_gian_giao (theo don_vi_thoi_gian),
        giao_tre (bool, so sanh theo don_vi_tre) va ngay_mua_dt (datetime64).

    Ngoai le:
        KeyError: Khi df thieu cot ngay (hay goi sau khi kiem tra cot bat buoc).
        CauHinhError: Khi cau hinh phan_tich khong hop le.
    """
    return _tao_dac_trung(df, doc_tham_so(cau_hinh))


def _tinh_tuong_quan(x: pd.Series, y: pd.Series) -> tuple[float | None, int]:
    """Tinh he so tuong quan Pearson bang NumPy sau khi bo cap thieu du lieu."""
    cap = pd.DataFrame({"x": x, "y": y}).dropna()
    so_cap = int(len(cap))
    if so_cap < 2:
        return None, so_cap
    arr_x = cap["x"].to_numpy(dtype=np.float64)
    arr_y = cap["y"].to_numpy(dtype=np.float64)
    if np.std(arr_x) == 0.0 or np.std(arr_y) == 0.0:
        return None, so_cap
    return round(float(np.corrcoef(arr_x, arr_y)[0, 1]), 4), so_cap


def _lam_tron(gia_tri: float | None) -> float | None:
    """Lam tron 4 chu so; tra None neu khong co gia tri."""
    return None if gia_tri is None or pd.isna(gia_tri) else round(float(gia_tri), 4)


class PhanTich:
    """Giai doan phan tich: tong hop theo ky va tinh chi so tra loi cau hoi."""

    def __init__(self, cau_hinh: CauHinh) -> None:
        """Khoi tao bo phan tich voi tham so doc tu muc `phan_tich` cua cau hinh.

        Tham so:
            cau_hinh: Doi tuong CauHinh da kiem tra hop le.

        Tra ve:
            Khong co.

        Ngoai le:
            CauHinhError: Khi don vi hoac ky tong hop trong cau hinh khong ho tro.
        """
        self.cau_hinh = cau_hinh
        self._tp = doc_tham_so(cau_hinh)

    # ---------- ham cong khai ----------

    def tong_hop(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tong hop bang sach theo cac ky trong cau hinh (thang, quy).

        Tham so:
            df: Bang da lam sach.

        Tra ve:
            Bang gom loai_ky ('thang'/'quy'), ky, so_don, so_don_tre,
            ty_le_giao_tre, diem_trung_binh, diem_trung_vi, thoi_gian_giao_tb,
            tang_truong_so_don. Ky co so_don < nguong_don_toi_thieu bi loai;
            thang khong co don duoc xem la thieu nen tang truong cua thang sau
            no (va thang sau mot ky bi loai) la NaN.

        Ngoai le:
            BangRongError: Khi df rong hoac khong co ngay mua hop le.
            ThieuCotError: Khi df thieu cot bat buoc.
        """
        self._kiem_tra_dau_vao(df)
        return self._bang_tong_hop(_tao_dac_trung(df, self._tp))

    def tra_loi_cau_hoi(self, df: pd.DataFrame) -> dict[str, Any]:
        """Tinh cac chi so tra loi cau hoi nghien cuu cho tom_tat.json.

        Tham so:
            df: Bang da lam sach.

        Tra ve:
            Dict chi chua so Python hoac None. He so tuong quan la None khi
            co duoi 2 cap quan sat hop le hoac do lech chuan bang 0.

        Ngoai le:
            BangRongError: Khi df rong, hoac cot diem / thoi gian giao toan NaN.
            ThieuCotError: Khi df thieu cot bat buoc.
        """
        self._kiem_tra_dau_vao(df)
        return self._tom_tat(_tao_dac_trung(df, self._tp))

    def chay(self, df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
        """Chay ca hai ham cong khai, chi chuan bi dac trung mot lan.

        Tham so:
            df: Bang da lam sach.

        Tra ve:
            Cap (bang_tong_hop, dict_tom_tat).

        Ngoai le:
            BangRongError: Khi df rong hoac cot phan tich toan NaN.
            ThieuCotError: Khi df thieu cot bat buoc.
        """
        self._kiem_tra_dau_vao(df)
        du_lieu = _tao_dac_trung(df, self._tp)
        return self._bang_tong_hop(du_lieu), self._tom_tat(du_lieu)

    # ---------- ham noi bo ----------

    def _kiem_tra_dau_vao(self, df: pd.DataFrame) -> None:
        """Kiem tra bang rong va thieu cot bat buoc (cac cot_* trong cau hinh)."""
        if df.empty:
            raise BangRongError("Bang du lieu dau vao rong.")
        bat_buoc = [self._tp[k] for k in _KHOA_CAU_HINH if k.startswith("cot_")]
        thieu = [c for c in bat_buoc if c not in df.columns]
        if thieu:
            raise ThieuCotError(f"Thieu cot bat buoc cho phan tich: {thieu}")

    def _bang_mot_ky(self, du_lieu: pd.DataFrame, ky: str) -> pd.DataFrame:
        """Tong hop theo mot ky; reindex ky lien tuc roi moi tinh tang truong."""
        tp = self._tp
        nguong = tp["nguong_don_toi_thieu"]
        nhom = du_lieu.assign(ky=du_lieu["ngay_mua_dt"].dt.to_period(ky)).groupby("ky")
        bang = nhom.agg(
            so_don=(tp["cot_ma_don"], "nunique"),
            so_don_tre=("giao_tre", "sum"),
            ty_le_giao_tre=("giao_tre", "mean"),
            diem_trung_binh=(tp["cot_diem"], "mean"),
            diem_trung_vi=(tp["cot_diem"], "median"),
            thoi_gian_giao_tb=("thoi_gian_giao", "mean"),
        )
        bang = bang.reindex(pd.period_range(bang.index.min(), bang.index.max(), freq=ky))
        so_don_hop_le = bang["so_don"].where(bang["so_don"] >= nguong)
        bang["tang_truong_so_don"] = so_don_hop_le.pct_change(fill_method=None)
        bang = bang[bang["so_don"] >= nguong].copy()
        bang[["so_don", "so_don_tre"]] = bang[["so_don", "so_don_tre"]].astype(int)
        bang.index = bang.index.astype(str)
        bang = bang.rename_axis("ky").reset_index()
        bang.insert(0, "loai_ky", _LOAI_KY[ky])
        return bang

    def _bang_tong_hop(self, du_lieu: pd.DataFrame) -> pd.DataFrame:
        """Noi bang cua cac ky trong cau hinh `ky_bang` (thang truoc, quy sau)."""
        du_lieu = du_lieu.dropna(subset=["ngay_mua_dt"])
        if du_lieu.empty:
            raise BangRongError("Khong co don nao co ngay mua hop le.")
        cac_bang = [self._bang_mot_ky(du_lieu, ky) for ky in self._tp["ky_bang"]]
        khac_rong = [b for b in cac_bang if not b.empty]
        return pd.concat(khac_rong, ignore_index=True) if khac_rong else cac_bang[0]

    def _tom_tat(self, du_lieu: pd.DataFrame) -> dict[str, Any]:
        """Tinh dict chi so tom tat tu bang da co dac trung."""
        tp = self._tp
        for cot in (tp["cot_diem"], "thoi_gian_giao"):
            if du_lieu[cot].isna().all():
                raise BangRongError(f"Cot '{cot}' toan NaN, khong the tinh chi so.")
        du_lieu_ngay = du_lieu.dropna(subset=["ngay_mua_dt"])
        if du_lieu_ngay.empty:
            raise BangRongError("Khong co don nao co ngay mua hop le.")
        bang_ky = self._bang_mot_ky(du_lieu_ngay, tp["ky_tong_hop"])

        tre = du_lieu["giao_tre"]
        diem = du_lieu[tp["cot_diem"]]
        dung_hen, giao_tre = diem[~tre].dropna(), diem[tre].dropna()
        r_tg_diem, so_cap_tg_diem = _tinh_tuong_quan(du_lieu["thoi_gian_giao"], diem)
        r_tt_tre, so_cap_tt_tre = _tinh_tuong_quan(
            bang_ky["tang_truong_so_don"], bang_ky["ty_le_giao_tre"]
        )
        return {
            "tong_so_don": int(du_lieu[tp["cot_ma_don"]].nunique()),
            "so_don_tre": int(tre.sum()),
            "ty_le_giao_tre": _lam_tron(tre.mean()),
            "ty_le_giao_tre_ky_min": _lam_tron(bang_ky["ty_le_giao_tre"].min()),
            "ty_le_giao_tre_ky_max": _lam_tron(bang_ky["ty_le_giao_tre"].max()),
            "diem_tb_dung_hen": _lam_tron(dung_hen.mean()),
            "diem_tv_dung_hen": _lam_tron(dung_hen.median()),
            "diem_tb_giao_tre": _lam_tron(giao_tre.mean()),
            "diem_tv_giao_tre": _lam_tron(giao_tre.median()),
            "tuong_quan_thoi_gian_va_diem": r_tg_diem,
            "so_cap_tuong_quan_thoi_gian_va_diem": so_cap_tg_diem,
            "tuong_quan_tang_truong_va_tre": r_tt_tre,
            "so_cap_tuong_quan_tang_truong_va_tre": so_cap_tt_tre,
        }
def tong_hop(df: pd.DataFrame) -> pd.DataFrame:
    """Tong hop bang sach theo cac ky trong cau_hinh.yaml."""
    return PhanTich(CauHinh.mac_dinh()).tong_hop(df)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, Any]:
    """Tinh cac chi so tra loi cau hoi nghien cuu tu cau_hinh.yaml."""
    return PhanTich(CauHinh.mac_dinh()).tra_loi_cau_hoi(df)