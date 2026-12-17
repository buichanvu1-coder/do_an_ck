"""Giai doan lam sach: xu ly thieu, trung, sai kieu va chuan hoa danh muc.

Moi quy tac (ten cot, dinh dang, nguong) doc tu muc `lam_sach` cua cau_hinh.yaml;
thieu khoa thi bao CauHinhError, khong co gia tri mac dinh viet cung trong ma.
"""

from __future__ import annotations

import logging
import unicodedata
from typing import Any

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError, CauHinhError, ThieuCotError

logger = logging.getLogger(__name__)

MUC_CAU_HINH = "lam_sach"

KHOA_BAT_BUOC: tuple[str, ...] = (
    "cot_bat_buoc",
    "cot_diem",
    "cot_trang_thai",
    "cot_ngay",
    "dinh_dang_ngay",
    "cot_danh_muc",
    "chuan_hoa",
    "khoa_trung",
    "giu_ban_ghi",
    "trang_thai_hop_le",
    "diem_hop_le",
)
KHOA_CHUAN_HOA: tuple[str, ...] = ("bo_dau", "ha_chu", "cat_khoang_trang")
KHOA_GIU_BAN_GHI: tuple[str, ...] = ("sap_xep_theo", "khoa_phu", "giu")

# Tu khoa trong YAML -> tham so keep cua pandas (khong phai gia tri cua bo du lieu).
ANH_XA_GIU: dict[str, str] = {"cuoi": "last", "dau": "first"}


def _doc_muc_con(cfg: dict[str, Any], ten_cha: str, cac_khoa: tuple[str, ...]) -> dict[str, Any]:
    """Lay khoa con dang dict cua muc lam_sach va kiem tra du cac khoa can co.

    Tham so:
        cfg: dict muc lam_sach.
        ten_cha: ten khoa cha can doc (vd chuan_hoa).
        cac_khoa: cac khoa con bat buoc.

    Tra ve:
        Dict con cua khoa cha.

    Ngoai le:
        CauHinhError: khi khoa cha khong phai dict hoac thieu khoa con.
    """
    muc_con = cfg[ten_cha]
    if not isinstance(muc_con, dict):
        raise CauHinhError(
            f"{MUC_CAU_HINH}.{ten_cha} phai la dict gom cac khoa: {', '.join(cac_khoa)}."
        )
    thieu = [khoa for khoa in cac_khoa if khoa not in muc_con]
    if thieu:
        raise CauHinhError(f"Thieu khoa trong {MUC_CAU_HINH}.{ten_cha}: {', '.join(thieu)}.")
    return muc_con


class BoLamSach:
    """Lop dong goi quy trinh lam sach va chuan hoa du lieu Olist."""

    def __init__(self, cau_hinh: CauHinh | None = None) -> None:
        """Khoi tao bo lam sach tu muc lam_sach cua cau_hinh.yaml.

        Tham so:
            cau_hinh: doi tuong CauHinh; None thi nap CauHinh.mac_dinh().

        Ngoai le:
            CauHinhError: khi muc lam_sach thieu khoa hoac gia tri khong hop le.
        """
        if cau_hinh is None:
            cau_hinh = CauHinh.mac_dinh()
        cau_hinh.yeu_cau_khoa(MUC_CAU_HINH, KHOA_BAT_BUOC)
        cfg = cau_hinh.muc(MUC_CAU_HINH)

        self.cot_bat_buoc: list[str] = list(cfg["cot_bat_buoc"])
        self.cot_diem: str = str(cfg["cot_diem"])
        self.cot_trang_thai: str = str(cfg["cot_trang_thai"])
        self.cot_ngay: list[str] = list(cfg["cot_ngay"])
        self.dinh_dang_ngay: str = str(cfg["dinh_dang_ngay"])
        self.cot_danh_muc: list[str] = list(cfg["cot_danh_muc"])
        self.khoa_trung: list[str] = list(cfg["khoa_trung"])

        chuan_hoa = _doc_muc_con(cfg, "chuan_hoa", KHOA_CHUAN_HOA)
        self.bo_dau: bool = bool(chuan_hoa["bo_dau"])
        self.ha_chu: bool = bool(chuan_hoa["ha_chu"])
        self.cat_khoang_trang: bool = bool(chuan_hoa["cat_khoang_trang"])

        giu = _doc_muc_con(cfg, "giu_ban_ghi", KHOA_GIU_BAN_GHI)
        che_do_giu = str(giu["giu"]).strip().lower()
        if che_do_giu not in ANH_XA_GIU:
            raise CauHinhError(
                f"{MUC_CAU_HINH}.giu_ban_ghi.giu phai la mot trong: {', '.join(ANH_XA_GIU)}."
            )
        self.giu_ban_ghi: str = ANH_XA_GIU[che_do_giu]
        self.cot_sap_xep_giu: str = str(giu["sap_xep_theo"])
        self.khoa_phu: list[str] = list(giu["khoa_phu"])

        diem = cfg["diem_hop_le"]
        if not isinstance(diem, (list, tuple)) or len(diem) != 2 or diem[0] > diem[1]:
            raise CauHinhError(
                f"{MUC_CAU_HINH}.diem_hop_le phai la [toi_thieu, toi_da] voi toi_thieu <= toi_da."
            )
        self.diem_toi_thieu: float = float(diem[0])
        self.diem_toi_da: float = float(diem[1])

        # Trang thai hop le duoc chuan hoa cung quy tac voi cot trang thai.
        trang_thai = list(cfg["trang_thai_hop_le"])
        if self.cot_trang_thai in self.cot_danh_muc:
            trang_thai = [self._chuan_hoa_danh_muc(gia_tri) for gia_tri in trang_thai]
        self.trang_thai_hop_le: list[str] = trang_thai

    @property
    def cot_can_co(self) -> list[str]:
        """Danh sach cot ma bang dau vao bat buoc phai co (khong lap, giu thu tu)."""
        cot = [
            *self.cot_bat_buoc,
            self.cot_diem,
            self.cot_trang_thai,
            *self.khoa_trung,
            self.cot_sap_xep_giu,
            *self.khoa_phu,
        ]
        return list(dict.fromkeys(cot))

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
            chuoi = "".join(ky_tu for ky_tu in chuan_nfd if unicodedata.category(ky_tu) != "Mn")
        if ha_chu:
            chuoi = chuoi.lower()
        return chuoi

    def _chuan_hoa_danh_muc(self, gia_tri: Any) -> Any:
        """Chuan hoa mot gia tri danh muc theo tuy chon chuan_hoa trong cau hinh."""
        return self.chuan_hoa_chuoi(
            gia_tri,
            bo_dau=self.bo_dau,
            ha_chu=self.ha_chu,
            cat_khoang_trang=self.cat_khoang_trang,
        )

    def kiem_tra_dau_vao(self, df: pd.DataFrame) -> None:
        """Kiem tra bang khong rong va co du cac cot ma cac buoc lam sach can.

        Tham so:
            df: bang du lieu can kiem tra.

        Ngoai le:
            BangRongError: khi df khong co dong nao.
            ThieuCotError: khi df thieu it nhat mot cot trong cot_can_co.
        """
        if df.empty:
            raise BangRongError("Bang du lieu dau vao de lam sach dang rong.")
        cot_thieu = [cot for cot in self.cot_can_co if cot not in df.columns]
        if cot_thieu:
            raise ThieuCotError(f"Bang du lieu thieu cac cot bat buoc: {', '.join(cot_thieu)}")

    def _ep_ngay(self, cot: pd.Series) -> pd.Series:
        """Ep mot cot sang datetime theo dinh_dang_ngay; sai dinh dang thanh NaT."""
        da_ep = pd.to_datetime(cot, format=self.dinh_dang_ngay, errors="coerce")
        if cot.notna().any() and da_ep.notna().sum() == 0:
            logger.warning(
                "Cot %s khong khop dinh dang %s, thu lai khong co dinh dang.",
                cot.name,
                self.dinh_dang_ngay,
            )
            da_ep = pd.to_datetime(cot, errors="coerce")
        return da_ep

    def chuan_hoa_kieu_va_chuoi(self, df: pd.DataFrame) -> pd.DataFrame:
        """Ep kieu ngay/so va chuan hoa cac cot danh muc.

        Tham so:
            df: bang du lieu dau vao.

        Tra ve:
            Ban sao DataFrame da ep kieu va chuan hoa chuoi.
        """
        ket_qua = df.copy()

        for cot in self.cot_ngay:
            if cot not in ket_qua.columns:
                continue
            hop_le_truoc = int(ket_qua[cot].notna().sum())
            ket_qua[cot] = self._ep_ngay(ket_qua[cot])
            so_loi = hop_le_truoc - int(ket_qua[cot].notna().sum())
            if so_loi > 0:
                logger.info("Cot %s co %d gia tri ngay khong hop le da thanh NaT.", cot, so_loi)

        ket_qua[self.cot_diem] = pd.to_numeric(ket_qua[self.cot_diem], errors="coerce")

        for cot in self.khoa_trung:
            ket_qua[cot] = ket_qua[cot].apply(
                lambda x: self.chuan_hoa_chuoi(x, bo_dau=False, ha_chu=False, cat_khoang_trang=True)
            )

        for cot in self.cot_danh_muc:
            if cot in ket_qua.columns:
                ket_qua[cot] = ket_qua[cot].apply(self._chuan_hoa_danh_muc)

        return ket_qua

    def khu_trung_don_hang(self, df: pd.DataFrame) -> pd.DataFrame:
        """Loai dong trung hoan toan va giu mot danh gia cho moi don hang.

        Thu tu sap xep co dinh (khoa sap xep, khoa phu, khoa trung) nen ket qua
        khong phu thuoc thu tu dong cua bang dau vao.

        Tham so:
            df: bang du lieu da ep kieu.

        Tra ve:
            Ban sao DataFrame da khu trung theo khoa_trung, sap theo khoa_trung.
        """
        ket_qua = df.drop_duplicates()
        loai_trung_dong = len(df) - len(ket_qua)
        if loai_trung_dong > 0:
            logger.info("Da loai %d dong trung lap hoan toan.", loai_trung_dong)

        cot_xep = list(dict.fromkeys([self.cot_sap_xep_giu, *self.khoa_phu, *self.khoa_trung]))
        # Giu "cuoi" thi dong thieu moc thoi gian phai nam dau de bi loai truoc.
        vi_tri_nan = "first" if self.giu_ban_ghi == "last" else "last"
        ket_qua = ket_qua.sort_values(by=cot_xep, kind="stable", na_position=vi_tri_nan)

        so_truoc_khoa = len(ket_qua)
        ket_qua = ket_qua.drop_duplicates(subset=self.khoa_trung, keep=self.giu_ban_ghi)
        loai_trung_khoa = so_truoc_khoa - len(ket_qua)
        if loai_trung_khoa > 0:
            logger.info(
                "Da loai %d ban ghi trung theo %s (giu=%s).",
                loai_trung_khoa,
                self.khoa_trung,
                self.giu_ban_ghi,
            )

        return ket_qua.sort_values(by=self.khoa_trung, kind="stable").reset_index(drop=True)

    def loc_du_lieu_hop_le(self, df: pd.DataFrame) -> pd.DataFrame:
        """Loc dong sai trang thai, thieu cot bat buoc hoac sai thang diem.

        Thu tu loc: trang thai, thieu cot bat buoc, thang diem; nhat ky ghi so dong
        bi loai o tung buoc de biet ly do that su.

        Tham so:
            df: bang du lieu da khu trung.

        Tra ve:
            Ban sao DataFrame hop le da danh lai chi so tu 0.

        Ngoai le:
            BangRongError: khi khong con dong nao sau khi loc.
        """
        ket_qua = df

        if self.trang_thai_hop_le:
            so_truoc = len(ket_qua)
            ket_qua = ket_qua[ket_qua[self.cot_trang_thai].isin(self.trang_thai_hop_le)]
            if so_truoc > len(ket_qua):
                logger.info(
                    "Da loai %d dong co %s ngoai %s.",
                    so_truoc - len(ket_qua),
                    self.cot_trang_thai,
                    self.trang_thai_hop_le,
                )

        so_truoc = len(ket_qua)
        thieu_theo_cot = ket_qua[self.cot_bat_buoc].isna().sum()
        ket_qua = ket_qua.dropna(subset=self.cot_bat_buoc)
        if so_truoc > len(ket_qua):
            chi_tiet = ", ".join(f"{cot}={so}" for cot, so in thieu_theo_cot.items() if so > 0)
            logger.info(
                "Da loai %d dong thieu cot bat buoc (so o thieu theo cot: %s).",
                so_truoc - len(ket_qua),
                chi_tiet,
            )

        so_truoc = len(ket_qua)
        diem = ket_qua[self.cot_diem]
        ket_qua = ket_qua[(diem >= self.diem_toi_thieu) & (diem <= self.diem_toi_da)]
        if so_truoc > len(ket_qua):
            logger.info(
                "Da loai %d dong co %s ngoai [%.0f, %.0f].",
                so_truoc - len(ket_qua),
                self.cot_diem,
                self.diem_toi_thieu,
                self.diem_toi_da,
            )

        if ket_qua.empty:
            raise BangRongError("Khong con dong du lieu nao hop le sau khi lam sach.")

        return ket_qua.reset_index(drop=True)

    def xu_ly(self, df: pd.DataFrame) -> pd.DataFrame:
        """Thuc thi toan bo quy trinh lam sach theo cau hinh.

        Tham so:
            df: bang hop nhat tu giai doan nap.

        Tra ve:
            Bang moi da lam sach, khong sua df dau vao.

        Ngoai le:
            BangRongError: khi df rong hoac khong con dong nao sau khi loc.
            ThieuCotError: khi df thieu cot bat buoc.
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

    def thong_ke(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
        """Thong ke thay doi giua bang truoc va sau khi lam sach.

        Tham so:
            truoc: bang truoc khi lam sach.
            sau: bang sau khi lam sach.

        Tra ve:
            Dict dung 4 khoa so nguyen (xem thong_ke_lam_sach).

        Ngoai le:
            BangRongError: khi mot trong hai bang khong co dong nao.
        """
        if truoc.empty or sau.empty:
            raise BangRongError("Bang truoc hoac sau khi lam sach dang rong.")

        gia_tri_thieu = int(truoc.isna().sum().sum()) - int(sau.isna().sum().sum())

        if all(cot in truoc.columns and cot in sau.columns for cot in self.khoa_trung):
            khoa = self.khoa_trung
        else:
            khoa = None  # khong co khoa chung thi so ca dong
        ban_ghi_trung = int(truoc.duplicated(subset=khoa).sum()) - int(
            sau.duplicated(subset=khoa).sum()
        )

        cot_chung = [cot for cot in truoc.columns if cot in sau.columns]
        kieu_sai = sum(1 for cot in cot_chung if str(truoc[cot].dtype) != str(sau[cot].dtype))

        danh_muc_chuan_hoa = 0
        for cot in self.cot_danh_muc:
            if cot in cot_chung:
                giam = int(truoc[cot].dropna().nunique()) - int(sau[cot].dropna().nunique())
                danh_muc_chuan_hoa += max(giam, 0)

        return {
            "gia_tri_thieu": int(gia_tri_thieu),
            "ban_ghi_trung": int(ban_ghi_trung),
            "kieu_sai": int(kieu_sai),
            "danh_muc_chuan_hoa": int(danh_muc_chuan_hoa),
        }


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
        CauHinhError: khi muc lam_sach trong YAML thieu khoa hoac sai gia tri.
    """
    return BoLamSach().xu_ly(df)


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Thong ke thay doi giua bang truoc va sau khi lam sach.

    Ten cot khoa va cot danh muc lay tu muc lam_sach cua cau_hinh.yaml (khoa_trung,
    cot_danh_muc), nen ket qua phu thuoc YAML; doi YAML thi phai tinh lai so tay.

    Dinh nghia 4 chi so (deu la hieu truoc tru sau, tinh tren hai bang):
        - gia_tri_thieu: tong o NaN/NaT o truoc tru tong o NaN/NaT o sau. Dong bi
          loai cung lam giam so o thieu nen chi so gom ca tac dong cua viec loc dong.
        - ban_ghi_trung: so dong lap theo khoa_trung o truoc tru o sau (khong co
          khoa chung thi tinh theo ca dong).
        - kieu_sai: so cot chung co dtype khac nhau giua hai bang.
        - danh_muc_chuan_hoa: tong muc giam so gia tri phan biet tren cac cot
          cot_danh_muc. Loc dong (vd chi giu order_status = delivered) cung lam giam
          so gia tri phan biet, nen chi so gom ca tac dong cua viec loc.

    Tham so:
        truoc: bang truoc khi lam sach.
        sau: bang sau khi lam sach.

    Tra ve:
        Dict dung 4 khoa: gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa.

    Ngoai le:
        BangRongError: khi mot trong hai bang khong co dong nao.
        CauHinhError: khi muc lam_sach trong YAML thieu khoa hoac sai gia tri.
    """
    return BoLamSach().thong_ke(truoc, sau)