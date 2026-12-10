"""Giai doan lam sach: xu ly thieu, trung, sai kieu va chuan hoa danh muc."""

<<<<<<< Updated upstream
Lop BoLamSach se duoc bo sung o giai doan lap trinh loi.
"""
import pandas as pd

=======
from __future__ import annotations

import logging
import unicodedata
from typing import Any

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError, LoiDoAn, ThieuCotError

logger = logging.getLogger(__name__)

COT_BAT_BUOC_MAC_DINH: tuple[str, ...] = (
    "order_id",
    "order_status",
    "order_purchase_timestamp",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
    "review_score",
)

COT_NGAY_MAC_DINH: tuple[str, ...] = (
    "order_purchase_timestamp",
    "order_approved_at",
    "order_delivered_carrier_date",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
    "review_creation_date",
    "review_answer_timestamp",
)

ANH_XA_GIU: dict[str, str] = {
    "cuoi": "last",
    "moi_nhat": "last",
    "last": "last",
    "dau": "first",
    "cu_nhat": "first",
    "first": "first",
}


def _lay_muc_lam_sach(cau_hinh: CauHinh | dict[str, Any] | None = None) -> dict[str, Any]:
    """Trich xuat dict cau hinh muc lam_sach tu CauHinh hoac dict truyen vao."""
    if cau_hinh is None:
        cau_hinh = CauHinh.mac_dinh()
    if isinstance(cau_hinh, dict):
        return cau_hinh

    for thuoc_tinh in ("du_lieu", "_du_lieu", "cau_hinh", "_cau_hinh"):
        du_lieu = getattr(cau_hinh, thuoc_tinh, None)
        if isinstance(du_lieu, dict):
            muc = du_lieu.get("lam_sach")
            if isinstance(muc, dict):
                return dict(muc)
    try:
        muc = cau_hinh.lay("lam_sach")  # type: ignore[call-arg]
        if isinstance(muc, dict):
            return muc
    except TypeError:
        pass

    cac_khoa = (
        "cot_bat_buoc",
        "cot_ngay",
        "dinh_dang_ngay",
        "cot_danh_muc",
        "chuan_hoa",
        "khoa_trung",
        "giu_ban_ghi",
        "trang_thai_hop_le",
        "diem_hop_le",
    )
    ket_qua: dict[str, Any] = {}
    for khoa in cac_khoa:
        try:
            ket_qua[khoa] = cau_hinh.lay("lam_sach", khoa)
        except (LoiDoAn, KeyError, TypeError, AttributeError, ValueError):
            continue
    return ket_qua


class BoLamSach:
    """Lop dong goi quy trinh lam sach va chuan hoa du lieu Olist."""

    def __init__(self, cau_hinh: CauHinh | dict[str, Any] | None = None) -> None:
        """Khoi tao bo lam sach voi cau hinh tu cau_hinh.yaml hoac dict.

        Tham so:
            cau_hinh: doi tuong CauHinh, dict muc lam_sach, hoac None de nap mac dinh.
        """
        cfg = _lay_muc_lam_sach(cau_hinh)
        self.cot_bat_buoc: list[str] = list(
            cfg.get("cot_bat_buoc", COT_BAT_BUOC_MAC_DINH)
        )
        self.cot_ngay: list[str] = list(
            cfg.get("cot_ngay", cfg.get("cot_thoi_gian", COT_NGAY_MAC_DINH))
        )
        self.dinh_dang_ngay: str | None = cfg.get("dinh_dang_ngay")
        self.cot_danh_muc: list[str] = list(
            cfg.get("cot_danh_muc", ["order_status"])
        )

        chuan_hoa = cfg.get("chuan_hoa", {})
        if isinstance(chuan_hoa, dict):
            self.bo_dau: bool = bool(chuan_hoa.get("bo_dau", True))
            self.ha_chu: bool = bool(chuan_hoa.get("ha_chu", True))
            self.cat_khoang_trang: bool = bool(
                chuan_hoa.get("cat_khoang_trang", True))
        else:
            self.bo_dau = True
            self.ha_chu = True
            self.cat_khoang_trang = True

        self.khoa_trung: list[str] = list(cfg.get("khoa_trung", ["order_id"]))
        cau_hinh_giu = cfg.get("giu_ban_ghi", {})
        if isinstance(cau_hinh_giu, dict):
            self.cot_sap_xep_giu: str = str(
                cau_hinh_giu.get("sap_xep_theo", "review_answer_timestamp")
            )
            che_do_giu = str(cau_hinh_giu.get("giu", "cuoi")).strip().lower()
        else:
            self.cot_sap_xep_giu = "review_answer_timestamp"
            che_do_giu = str(cau_hinh_giu).strip().lower()

        self.giu_ban_ghi: str = ANH_XA_GIU.get(che_do_giu, "last")
        self.trang_thai_hop_le: list[str] = list(
            cfg.get("trang_thai_hop_le", ["delivered"])
        )
        diem_hop_le = cfg.get("diem_hop_le", [1, 5])
        self.diem_toi_thieu: float = float(diem_hop_le[0])
        self.diem_toi_da: float = float(diem_hop_le[1])

    @staticmethod
    def chuan_hoa_chuoi(
        gia_tri: Any,
        bo_dau: bool = True,
        ha_chu: bool = True,
        cat_khoang_trang: bool = True,
    ) -> Any:
        """Chuan hoa mot gia tri chuoi: cat khoang trang, bo dau tieng Viet va ha chu.

        Tham so:
            gia_tri: gia tri o du lieu can chuan hoa.
            bo_dau: co loai bo dau thanh/mu tieng Viet hay khong.
            ha_chu: co chuyen thanh chu thuong hay khong.
            cat_khoang_trang: co xoa khoang trang thua hai dau va giua cac tu hay khong.

        Tra ve:
            Chuoi da chuan hoa, hoac giu nguyen neu gia tri la NaN/None.
        """
        if pd.isna(gia_tri):
            return gia_tri

        chuoi = str(gia_tri)
        if cat_khoang_trang:
            chuoi = " ".join(chuoi.split())
        if bo_dau:
            chuoi = chuoi.replace("đ", "d").replace("Đ", "D")
            chuan_nfd = unicodedata.normalize("NFD", chuoi)
            chuoi = "".join(
                ky_tu for ky_tu in chuan_nfd if unicodedata.category(ky_tu) != "Mn"
            )
        if ha_chu:
            chuoi = chuoi.lower()
        return chuoi

    def kiem_tra_dau_vao(self, df: pd.DataFrame) -> None:
        """Kiem tra bang khong rong va co du cac cot bat buoc.

        Tham so:
            df: bang du lieu can kiem tra.

        Ngoai le:
            BangRongError: khi df khong co dong nao.
            ThieuCotError: khi df thieu it nhat mot cot trong cot_bat_buoc.
        """
        if df.empty:
            raise BangRongError("Bang du lieu dau vao de lam sach dang rong.")
        cot_thieu = [cot for cot in self.cot_bat_buoc if cot not in df.columns]
        if cot_thieu:
            raise ThieuCotError(
                f"Bang du lieu thieu cac cot bat buoc: {', '.join(cot_thieu)}"
            )

    def chuan_hoa_kieu_va_chuoi(self, df: pd.DataFrame) -> pd.DataFrame:
        """Ep kieu ngay/so va chuan hoa cac cot danh muc.

        Tham so:
            df: bang du lieu dau vao.

        Tra ve:
            Ban sao DataFrame da ep kieu va chuan hoa chuoi.
        """
        ket_qua = df.copy()

        for cot in self.cot_ngay:
            if cot in ket_qua.columns:
                hop_le_truoc = int(ket_qua[cot].notna().sum())
                da_ep = pd.to_datetime(
                    ket_qua[cot], format=self.dinh_dang_ngay, errors="coerce"
                )
                if hop_le_truoc > 0 and int(da_ep.notna().sum()) == 0:
                    da_ep = pd.to_datetime(ket_qua[cot], errors="coerce")
                ket_qua[cot] = da_ep
                so_loi = hop_le_truoc - int(ket_qua[cot].notna().sum())
                if so_loi > 0:
                    logger.info(
                        "Cot %s co %d gia tri ngay khong hop le da chuyen thanh NaT.",
                        cot,
                        so_loi,
                    )

        if "review_score" in ket_qua.columns:
            ket_qua["review_score"] = pd.to_numeric(
                ket_qua["review_score"], errors="coerce"
            )

        for cot in self.khoa_trung:
            if cot in ket_qua.columns:
                ket_qua[cot] = ket_qua[cot].apply(
                    lambda x: self.chuan_hoa_chuoi(
                        x, bo_dau=False, ha_chu=False, cat_khoang_trang=True
                    )
                )

        for cot in self.cot_danh_muc:
            if cot in ket_qua.columns:
                ket_qua[cot] = ket_qua[cot].apply(
                    lambda x: self.chuan_hoa_chuoi(
                        x,
                        bo_dau=self.bo_dau,
                        ha_chu=self.ha_chu,
                        cat_khoang_trang=self.cat_khoang_trang,
                    )
                )

        return ket_qua

    def khu_trung_don_hang(self, df: pd.DataFrame) -> pd.DataFrame:
        """Loai bo dong trung hoan toan va giu mot danh gia cho moi don hang.

        Tham so:
            df: bang du lieu da ep kieu.

        Tra ve:
            Ban sao DataFrame da khu trung theo khoa_trung.
        """
        ket_qua = df.copy()
        so_truoc_trung_dong = len(ket_qua)
        ket_qua = ket_qua.drop_duplicates()
        loai_trung_dong = so_truoc_trung_dong - len(ket_qua)
        if loai_trung_dong > 0:
            logger.info("Da loai %d dong trung lap hoan toan.",
                        loai_trung_dong)

        if self.cot_sap_xep_giu in ket_qua.columns:
            ket_qua = ket_qua.sort_values(
                by=self.cot_sap_xep_giu, ascending=True, na_position="first"
            )
        elif "review_creation_date" in ket_qua.columns:
            ket_qua = ket_qua.sort_values(
                by="review_creation_date", ascending=True, na_position="first"
            )

        khoa_hop_le = [
            cot for cot in self.khoa_trung if cot in ket_qua.columns]
        if khoa_hop_le:
            so_truoc_khoa = len(ket_qua)
            ket_qua = ket_qua.drop_duplicates(
                subset=khoa_hop_le, keep=self.giu_ban_ghi
            )
            loai_trung_khoa = so_truoc_khoa - len(ket_qua)
            if loai_trung_khoa > 0:
                logger.info(
                    "Da loai %d ban ghi trung theo %s (giu=%s).",
                    loai_trung_khoa,
                    khoa_hop_le,
                    self.giu_ban_ghi,
                )

        return ket_qua

    def loc_du_lieu_hop_le(self, df: pd.DataFrame) -> pd.DataFrame:
        """Loc cac dong thieu cot bat buoc, sai trang thai hoac sai thang diem.

        Tham so:
            df: bang du lieu da khu trung.

        Tra ve:
            Ban sao DataFrame hop le da danh lai chi so tu 0.

        Ngoai le:
            BangRongError: khi khong con dong nao sau khi loc.
        """
        so_truoc_thieu = len(df)
        ket_qua = df.dropna(subset=self.cot_bat_buoc).copy()
        loai_thieu = so_truoc_thieu - len(ket_qua)
        if loai_thieu > 0:
            logger.info(
                "Da loai %d dong thieu gia tri o cot bat buoc.", loai_thieu)

        if self.trang_thai_hop_le and "order_status" in ket_qua.columns:
            so_truoc_tt = len(ket_qua)
            ket_qua = ket_qua[ket_qua["order_status"].isin(
                self.trang_thai_hop_le)]
            loai_tt = so_truoc_tt - len(ket_qua)
            if loai_tt > 0:
                logger.info(
                    "Da loai %d dong co order_status ngoai %s.",
                    loai_tt,
                    self.trang_thai_hop_le,
                )

        if "review_score" in ket_qua.columns:
            so_truoc_diem = len(ket_qua)
            ket_qua = ket_qua[
                (ket_qua["review_score"] >= self.diem_toi_thieu)
                & (ket_qua["review_score"] <= self.diem_toi_da)
            ]
            loai_diem = so_truoc_diem - len(ket_qua)
            if loai_diem > 0:
                logger.info(
                    "Da loai %d dong co review_score ngoai [%.0f, %.0f].",
                    loai_diem,
                    self.diem_toi_thieu,
                    self.diem_toi_da,
                )

        if ket_qua.empty:
            raise BangRongError(
                "Khong con dong du lieu nao hop le sau khi lam sach.")

        return ket_qua.reset_index(drop=True)

    def xu_ly(self, df: pd.DataFrame) -> pd.DataFrame:
        """Thuc thi toan bo quy trinh lam sach theo cau hinh.

        Tham so:
            df: bang hop nhat tu giai doan nap.

        Tra ve:
            Bang moi da lam sach, khong sua df dau vao.
        """
        self.kiem_tra_dau_vao(df)
        logger.info("Bat dau lam sach bang du lieu gom %d dong.", len(df))

        buoc_1 = self.chuan_hoa_kieu_va_chuoi(df)
        buoc_2 = self.khu_trung_don_hang(buoc_1)
        buoc_3 = self.loc_du_lieu_hop_le(buoc_2)

        logger.info(
            "Hoan tat lam sach: giu %d/%d dong (da loai %d dong).",
            len(buoc_3),
            len(df),
            len(df) - len(buoc_3),
        )
        return buoc_3

>>>>>>> Stashed changes

def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach bang da hop nhat theo quy tac trong cau_hinh.yaml.

    Khong sua bang dau vao; goi hai lan cho cung ket qua.

    Tham so:
        df: bang hop nhat tu nap_du_lieu.

    Tra ve:
        Bang moi da lam sach.

    Ngoai le:
        BangRongError: khi df khong co dong nao hoac rong sau khi loc.
        ThieuCotError: khi df thieu cot bat buoc khai bao trong cau hinh.
    """
    raise NotImplementedError("lam_sach chua cai dat")


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Thong ke thay doi giua bang truoc va sau khi lam sach.

    Dinh nghia 4 chi so:
        - gia_tri_thieu: tong so o NaN/NaT o truoc tru tong so o NaN/NaT o sau.
        - ban_ghi_trung: chenh lech so ban ghi trung theo khoa_trung (hoac ca dong).
        - kieu_sai: so cot chung co kieu du lieu (dtype) thay doi giua hai bang.
        - danh_muc_chuan_hoa: tong muc giam so gia tri phan biet tren cac cot danh muc.

    Tham so:
        truoc: bang truoc khi lam sach.
        sau: bang sau khi lam sach.

    Tra ve:
        Dict dung 4 khoa: gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa.

    Ngoai le:
        BangRongError: khi mot trong hai bang khong co dong nao.
    """
<<<<<<< Updated upstream
    raise NotImplementedError("thong_ke_lam_sach chua cai dat")
=======
    if truoc.empty or sau.empty:
        raise BangRongError("Bang truoc hoac sau khi lam sach dang rong.")

    cfg = _lay_muc_lam_sach()
    khoa_trung = list(cfg.get("khoa_trung", ["order_id"]))
    cot_danh_muc_cfg = list(cfg.get("cot_danh_muc", ["order_status"]))
    cot_ngay_cfg = list(cfg.get("cot_ngay", COT_NGAY_MAC_DINH))

    so_nan_truoc = int(truoc.isna().sum().sum())
    so_nan_sau = int(sau.isna().sum().sum())
    gia_tri_thieu = so_nan_truoc - so_nan_sau

    if all(cot in truoc.columns and cot in sau.columns for cot in khoa_trung):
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

    cot_danh_muc = [
        cot for cot in cot_danh_muc_cfg if cot in truoc.columns and cot in sau.columns
    ]
    if not cot_danh_muc:
        cot_loai_tru = set(khoa_trung) | set(cot_ngay_cfg)
        cot_danh_muc = [
            cot
            for cot in cot_chung
            if cot not in cot_loai_tru
            and (
                pd.api.types.is_string_dtype(truoc[cot])
                or truoc[cot].dtype == "object"
            )
        ]

    danh_muc_chuan_hoa = 0
    for cot in cot_danh_muc:
        phan_biet_truoc = int(truoc[cot].dropna().nunique())
        phan_biet_sau = int(sau[cot].dropna().nunique())
        if phan_biet_truoc > phan_biet_sau:
            danh_muc_chuan_hoa += phan_biet_truoc - phan_biet_sau

    return {
        "gia_tri_thieu": int(gia_tri_thieu),
        "ban_ghi_trung": int(ban_ghi_trung),
        "kieu_sai": int(kieu_sai),
        "danh_muc_chuan_hoa": int(danh_muc_chuan_hoa),
    }
>>>>>>> Stashed changes
