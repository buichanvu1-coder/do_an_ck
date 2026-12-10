"""Giai doan lam sach: xu ly thieu, trung, sai kieu va chuan hoa danh muc.

Lop BoLamSach se duoc bo sung o giai doan lap trinh loi.
"""
from __future__ import annotations

import logging
from typing import Any

import pandas as pd

from .lop_co_so import BangRongError, ThieuCotError

logger = logging.getLogger(__name__)
COT_BAT_BUOC_MAC_DINH: tuple[str, ...] = (
    "order_id",
    "order_status",
    "order_purchase_timestamp",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
    "review_score",
)

COT_THOI_GIAN_MAC_DINH: tuple[str, ...] = (
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
    "review_creation_date",
    "review_answer_timestamp",
)


class BoLamSach:
    """Lop dong goi quy trinh lam sach va chuan hoa du lieu Olist."""

    def __init__(self, cau_hinh_lam_sach: dict[str, Any] | None = None) -> None:
        """Khoi tao bo lam sach voi cau hinh tu file cau_hinh_lam_sach.
        Tham so:
            cau_hinh_lam_sach: cau hinh lam sach, co the la None de lay tu file cau_hinh_lam_sach.
        """
        cfg = cau_hinh_lam_sach or {}
        self.cot_bat_buoc: list[str] = list(
            cfg.get("cot_bat_buoc", COT_BAT_BUOC_MAC_DINH)
        )
        self.cot_thoi_gian: list[str] = list(
            cfg.get("cot_thoi_gian", COT_THOI_GIAN_MAC_DINH)
        )
        self.trang_thai_hop_le: list[str] = list(
            cfg.get("trang_thai_hop_le", ["delivered"])
        )
        self.giu_ban_ghi: str = str(cfg.get("giu_ban_ghi", "last"))

    def kiem_tra_dau_vao(self, df: pd.DataFrame) -> None:
        """Kiểm tra bảng có rỗng không (ném BangRongError) và 
        có đủ các cột bắt buộc không (ném ThieuCotError)."""
        if df.empty:
            raise BangRongError("Bang du lieu dau vao de lam sach dang rong")
        cot_thieu = [cot for cot in self.cot_bat_buoc if cot not in df.columns]
        if cot_thieu:
            raise ThieuCotError(
                f"Bang du lieu thieu cac cot bat buoc: {', '.join(cot_thieu)}"
            )

    def chuan_hoa_kieu_va_chuoi(self, df: pd.DataFrame) -> pd.DataFrame:
        """Chuan hoa kieu du lieu va chuoi trong bang.

        Tra ve:
            Bang moi da chuan hoa.
        """
        ket_qua = df.copy()

        for cot in self.cot_thoi_gian:
            if cot in ket_qua.columns:
                ket_qua[cot] = pd.to_datetime(ket_qua[cot], errors="coerce")

        if "review_score" in ket_qua.columns:
            ket_qua["review_score"] = pd.to_numeric(
                ket_qua["review_score"], errors="coerce"
            )

        if "order_status" in ket_qua.columns:
            ket_qua["order_status"] = (
                ket_qua["order_status"].str.strip().str.lower())

        if "order_id" in ket_qua.columns:
            ket_qua["order_id"] = ket_qua["order_id"].astype(str).str.strip()

        return ket_qua

    def khu_trung_don_hang(self, df: pd.DataFrame) -> pd.DataFrame:
        """Khu trung don hang trong bang.

        Tra ve:
            Bang moi da khu trung.
        """
        ket_qua = df.copy()
        if "review_creation_date" in ket_qua.columns:
            ket_qua = ket_qua.sort_values(
                by="review_creation_date", ascending=True, na_position="first"
            )
            return ket_qua.drop_duplicates(subset="order_id", keep=self.giu_ban_ghi)

        raise NotImplementedError("khu_trung_don_hang chua cai dat")

    def loc_du_lieu_hop_le(self, df: pd.DataFrame) -> pd.DataFrame:
        """Loc du lieu hop le trong bang.

        Tra ve:
            Bang moi da loc.
        """
        ket_qua = df.dropna(subset=self.cot_bat_buoc).copy()

        if self.trang_thai_hop_le:
            ket_qua = ket_qua[ket_qua["order_status"].isin(
                self.trang_thai_hop_le)]

        ket_qua = ket_qua[
            (ket_qua["review_score"] >= 1) & (ket_qua["review_score"] <= 5)
        ]

        if ket_qua.empty:
            raise BangRongError(
                "Khong con dong du lieu nao hop le sau khi lam sach.")

        return ket_qua.reset_index(drop=True)

    def xu_ly(self, df: pd.DataFrame) -> pd.DataFrame:
        """Xu ly lam sach bang theo quy tac trong cau hinh.

        Tra ve:
            Bang moi da xu ly.
        """
        self.kiem_tra_dau_vao(df)
        logger.info("Bat dau lam sach bang du lieu gom %d dong.", len(df))

        buoc_1 = self.chuan_hoa_kieu_va_chuoi(df)
        buoc_2 = self.khu_trung_don_hang(buoc_1)
        buoc_3 = self.loc_du_lieu_hop_le(buoc_2)

        logger.info("Hoan tat lam sach: giu lai %d/%d dong.",
                    len(buoc_3), len(df))
        return buoc_3


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach bang da hop nhat theo quy tac trong cau hinh.

    Khong sua bang dau vao; goi hai lan cho cung ket qua.

    Tham so:
        df: bang hop nhat tu nap_du_lieu.

    Tra ve:
        Bang moi da lam sach.

    Ngoai le:
        BangRongError: khi df khong co dong nao.
        ThieuCotError: khi df thieu cot bat buoc khai bao trong cau hinh.
    """
    bo_lam_sach = BoLamSach()
    return bo_lam_sach.xu_ly(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Thong ke nhung gi lam_sach da thay doi, suy ra tu hai bang truoc va sau.

    Tham so:
        truoc: bang truoc khi lam sach.
        sau: bang sau khi lam sach.

    Tra ve:
        Dict dung 4 khoa: gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa.

    Ngoai le:
        BangRongError: khi mot trong hai bang khong co dong nao.
    """
    if truoc.empty or sau.empty:
        raise BangRongError("Bang truoc khi lam sach dang rong")

    so_nan_truoc = int(truoc.isna().sum().sum())
    so_nan_sau = int(sau.isna().sum().sum())
    gia_tri_thieu = so_nan_truoc - so_nan_sau

    khoa_trung = ["order_id"]
    if all(cot in truoc.columns for cot in khoa_trung) and all(
        cot in sau.columns for cot in khoa_trung
    ):
        trung_truoc = int(truoc.duplicated(subset=khoa_trung).sum())
        trung_sau = int(sau.duplicated(subset=khoa_trung).sum())
    else:
        trung_truoc = int(truoc.duplicated().sum())
        trung_sau = int(sau.duplicated().sum())
    ban_ghi_trung = trung_truoc - trung_sau

    cot_chung = [cot for cot in truoc.columns if cot in sau.columns]
    kieu_sai = sum(
        1 for cot in cot_chung if str(truoc[cot].dtype) != str(sau[cot].dtype)
    )

    cot_danh_muc_ung_vien = ["customer_city", "customer_state"]
    danh_muc_chuan_hoa = 0
    for cot in cot_danh_muc_ung_vien:
        if cot in truoc.columns and cot in sau.columns:
            truc_quan_truoc = int(truoc[cot].dropna().nunique())
            truc_quan_sau = int(sau[cot].dropna().nunique())
            if truc_quan_truoc > truc_quan_sau:
                danh_muc_chuan_hoa += truc_quan_truoc - truc_quan_sau

    return {
        "gia_tri_thieu": int(gia_tri_thieu),
        "ban_ghi_trung": int(ban_ghi_trung),
        "kieu_sai": int(kieu_sai),
        "danh_muc_chuan_hoa": int(danh_muc_chuan_hoa),
    }
