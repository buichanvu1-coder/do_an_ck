"""Giai doan nap: doc cac nguon tho va hop nhat thanh mot bang.

"""
import hashlib
import logging
from collections.abc import Sequence
from pathlib import Path

import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import (
    BangRongError,
    BoNap,
    CauHinhError,
    KhoaTrungError,
    ThieuCotError,
)

logger = logging.getLogger(__name__)


class NapCsv(BoNap):
    """Doc CSV, kiem tra cot bat buoc va giu nguyen du lieu tho."""

    def __init__(
        self,
        duong_dan: str | Path,
        cot_bat_buoc: Sequence[str] = (),
    ) -> None:
        """Khoi tao bo doc CSV voi danh sach cot can co.

        Tham so:
            duong_dan: Duong dan toi tep CSV.
            cot_bat_buoc: Danh sach cot phai co trong tep.

        Tra ve:
            Khong co.

        Ngoai le:
            Khong co.
        """
        super().__init__(duong_dan)
        self.cot_bat_buoc = tuple(cot_bat_buoc)

    def doc(self) -> pd.DataFrame:
        """Doc tep CSV va tra ve bang du lieu.

        Tham so:
            Khong co.

        Tra ve:
            Bang du lieu pandas DataFrame.

        Ngoai le:
            FileNotFoundError: Khi khong tim thay tep CSV.
            BangRongError: Khi tep CSV rong hoac khong co ban ghi.
            ThieuCotError: Khi tep thieu cot bat buoc.
        """
        if not self.duong_dan.is_file():
            raise FileNotFoundError(
                f"Khong tim thay tep CSV: {self.duong_dan}"
            )

        try:
            bang = pd.read_csv(self.duong_dan)
        except pd.errors.EmptyDataError as loi:
            raise BangRongError(
                f"Tep CSV rong: {self.duong_dan}"
            ) from loi

        if bang.empty:
            raise BangRongError(
                f"Tep CSV khong co ban ghi: {self.duong_dan}"
            )

        cot_thieu = [cot for cot in self.cot_bat_buoc if cot not in bang.columns]
        if cot_thieu:
            raise ThieuCotError(
                f"Tep CSV {self.duong_dan} thieu cot bat buoc: {cot_thieu}"
            )

        self._so_dong = len(bang)
        return bang


class NapJson(BoNap):
    """Doc mot tep JSON thanh DataFrame."""

    def doc(self) -> pd.DataFrame:
        """Doc tep JSON va tra ve bang du lieu.

        Tham so:
            Khong co.

        Tra ve:
            Bang du lieu doc duoc.

        Ngoai le:
            FileNotFoundError: Khi khong tim thay tep JSON.
            BangRongError: Khi tep JSON rong hoac khong co ban ghi.
            ValueError: Khi noi dung JSON khong hop le.
        """
        if not self.duong_dan.is_file():
            raise FileNotFoundError(
                f"Khong tim thay tep JSON: {self.duong_dan}"
            )

        if self.duong_dan.stat().st_size == 0:
            raise BangRongError(
                f"Tep JSON rong: {self.duong_dan}"
            )

        bang = pd.read_json(self.duong_dan)

        if bang.empty:
            raise BangRongError(
                f"Tep JSON khong co ban ghi: {self.duong_dan}"
            )

        self._so_dong = len(bang)
        return bang


class GhepBang:
    """Ghep hai bang theo khoa va quan he da khai bao."""

    _QUAN_HE_HOP_LE = (
        "one_to_one",
        "one_to_many",
        "many_to_one",
        "many_to_many",
    )

    def __init__(
        self,
        khoa: Sequence[str],
        quan_he: str = "one_to_many",
    ) -> None:
        """Khoi tao bo ghep bang.

        Tham so:
            khoa: Danh sach cot khoa dung de ghep.
            quan_he: Quan he khoa giua bang goc va bang phai.

        Tra ve:
            Khong co.

        Ngoai le:
            CauHinhError: Khi khoa hoac quan he khong hop le.
        """
        if isinstance(khoa, str) or not khoa:
            raise CauHinhError("Danh sach khoa ghep khong duoc rong.")

        if quan_he not in self._QUAN_HE_HOP_LE:
            raise CauHinhError(f"Quan he ghep khong hop le: {quan_he}")

        self.khoa = tuple(khoa)
        self.quan_he = quan_he
        self._so_khoa_mo_coi = 0

    @property
    def so_khoa_mo_coi(self) -> int:
        """Tra ve so dong bang phai co khoa khong tim thay trong bang goc.

        Tham so:
            Khong co.

        Tra ve:
            So dong bang phai co khoa mo coi.

        Ngoai le:
            Khong co.
        """
        return self._so_khoa_mo_coi

    def ghep(
        self,
        bang_goc: pd.DataFrame,
        bang_phai: pd.DataFrame,
    ) -> pd.DataFrame:
        """Ghep bang phai vao bang goc bang phep ghep trai.

        Tham so:
            bang_goc: Bang chinh can duoc giu lai.
            bang_phai: Bang bo sung du lieu.

        Tra ve:
            Bang sau khi ghep theo cac cot khoa.

        Ngoai le:
            BangRongError: Khi mot trong hai bang khong co dong.
            ThieuCotError: Khi mot bang thieu cot khoa.
            KhoaTrungError: Khi khoa khong theo dung quan he da khai bao.
        """
        if bang_goc.empty or bang_phai.empty:
            raise BangRongError("Khong the ghep bang rong.")

        thieu_goc = [cot for cot in self.khoa if cot not in bang_goc.columns]
        thieu_phai = [cot for cot in self.khoa if cot not in bang_phai.columns]
        if thieu_goc or thieu_phai:
            raise ThieuCotError(
                f"Bang goc thieu {thieu_goc}; bang phai thieu {thieu_phai}."
            )

        try:
            ket_qua = bang_goc.merge(
                bang_phai,
                on=list(self.khoa),
                how="left",
                validate=self.quan_he,
            )
        except pd.errors.MergeError as loi:
            raise KhoaTrungError(
                f"Khoa khong tuan thu quan he {self.quan_he}."
            ) from loi

        so_dong_goc = len(bang_goc)
        so_dong_sau_ghep = len(ket_qua)
        if so_dong_sau_ghep < so_dong_goc:
            raise KhoaTrungError("Phep ghep lam giam so dong cua bang goc.")

        quan_he_khong_tang_dong = {"one_to_one", "many_to_one"}
        if (
            self.quan_he in quan_he_khong_tang_dong
            and so_dong_sau_ghep != so_dong_goc
        ):
            raise KhoaTrungError(
                "So dong sau ghep thay doi ngoai quan he da khai bao."
            )

        khoa_phai = bang_phai.loc[:, list(self.khoa)]
        khoa_phai_day_du = khoa_phai.notna().all(axis=1)
        so_khoa_mo_coi = int((~khoa_phai_day_du).sum())
        if khoa_phai_day_du.any():
            khoa_goc = (
                bang_goc.loc[:, list(self.khoa)]
                .dropna()
                .drop_duplicates()
            )
            doi_chieu = khoa_phai.loc[khoa_phai_day_du].merge(
                khoa_goc,
                on=list(self.khoa),
                how="left",
                indicator=True,
            )
            so_khoa_mo_coi += int(
                doi_chieu["_merge"].eq("left_only").sum()
            )

        self._so_khoa_mo_coi = so_khoa_mo_coi
        return ket_qua


class TrinhNap:
    """Dieu phoi cac bo doc theo cau hinh."""

    def __init__(
        self,
        duong_dan: str | Path,
        cau_hinh: CauHinh,
    ) -> None:
        """Khoi tao trinh nap.

        Tham so:
            duong_dan: Thu muc chua cac tep du lieu tho.
            cau_hinh: Cau hinh cua du an.

        Tra ve:
            Khong co.

        Ngoai le:
            Khong co.
        """
        self.duong_dan = Path(duong_dan)
        self.cau_hinh = cau_hinh

    def _kiem_tra_sha256(self) -> None:
        """Doi chieu SHA-256 cua raw chinh voi cau_hinh.yaml.

        Tham so:
            Khong co.

        Tra ve:
            Khong co.

        Ngoai le:
            CauHinhError: Khi ma bam khai bao sai hoac tep raw da doi.
            FileNotFoundError: Khi thieu tep raw da khai bao.
        """
        if self.duong_dan.resolve() != self.cau_hinh.thu_muc_tho.resolve():
            return

        ma_bam = self.cau_hinh.lay("nap", "sha256")
        if not isinstance(ma_bam, dict) or not ma_bam:
            raise CauHinhError("Muc nap.sha256 phai la dict khong rong.")

        for ten_tep, ma_mong_doi in ma_bam.items():
            if (
                not isinstance(ten_tep, str)
                or Path(ten_tep).name != ten_tep
                or not isinstance(ma_mong_doi, str)
                or len(ma_mong_doi) != 64
                or any(ky_tu not in "0123456789abcdefABCDEF" for ky_tu in ma_mong_doi)
            ):
                raise CauHinhError(f"Ma SHA-256 khong hop le cho tep {ten_tep!r}.")

            tep = self.duong_dan / ten_tep
            if not tep.is_file():
                raise FileNotFoundError(f"Khong tim thay tep raw de kiem SHA-256: {tep}")
            with tep.open("rb") as du_lieu:
                ma_thuc_te = hashlib.file_digest(du_lieu, "sha256").hexdigest()
            if ma_thuc_te != ma_mong_doi.lower():
                raise CauHinhError(f"SHA-256 khong khop cho tep raw: {tep}")
            logger.info("SHA-256 khop: %s", ten_tep)

    def _doc_nguon(self) -> dict[str, pd.DataFrame]:
        """Doc cac nguon du lieu duoc khai bao trong YAML.

        Tham so:
            Khong co.

        Tra ve:
            Cac DataFrame, duoc tra theo ten logic cua nguon.

        Ngoai le:
            CauHinhError: Khi cau hinh nguon khong hop le.
            FileNotFoundError: Khi khong tim thay tep nguon.
            BangRongError: Khi tep rong hoac khong co ban ghi.
        """
        danh_sach_nguon = self.cau_hinh.lay("nap", "nguon")
        if not isinstance(danh_sach_nguon, list) or not danh_sach_nguon:
            raise CauHinhError("Muc nap.nguon phai la danh sach khong rong.")

        cac_bang: dict[str, pd.DataFrame] = {}

        for nguon in danh_sach_nguon:
            if not isinstance(nguon, dict):
                raise CauHinhError("Moi nguon trong nap.nguon phai la dict.")

            ten = nguon.get("ten")
            loai = nguon.get("loai")
            tep = nguon.get("tep")

            if not isinstance(ten, str) or not ten.strip():
                raise CauHinhError("Moi nguon phai co ten logic hop le.")
            if not isinstance(tep, str) or not tep.strip():
                raise CauHinhError(f"Nguon {ten} phai co ten tep hop le.")
            if ten in cac_bang:
                raise CauHinhError(f"Ten nguon bi trung: {ten}")

            duong_dan_tep = self.duong_dan / tep
            if loai == "csv":
                bo_doc = NapCsv(duong_dan_tep)
            elif loai == "json":
                bo_doc = NapJson(duong_dan_tep)
            else:
                raise CauHinhError(
                    f"Loai tep cua nguon {ten} khong hop le: {loai!r}"
                )

            cac_bang[ten] = bo_doc.doc()
            logger.info("Da nap nguon %s: %r", ten, bo_doc)

        return cac_bang

    def chay(self) -> pd.DataFrame:
        """Doc cac nguon va ghep theo cau hinh.

        Tham so:
            Khong co.

        Tra ve:
            Bang du lieu sau khi ghep cac nguon.

        Ngoai le:
            CauHinhError: Khi cau hinh ghep sai hoac SHA-256 raw lech.
            FileNotFoundError: Khi thieu tep raw da khai bao.
            BangRongError: Khi bang nguon rong.
            ThieuCotError: Khi thieu cot khoa.
            KhoaTrungError: Khi khoa sai quan he da khai bao.
        """
        self._kiem_tra_sha256()
        cac_bang = self._doc_nguon()
        cau_hinh_ghep = self.cau_hinh.lay("nap", "ghep")

        if not isinstance(cau_hinh_ghep, dict):
            raise CauHinhError("Muc nap.ghep phai la dict.")

        ten_goc = cau_hinh_ghep.get("goc")
        if not isinstance(ten_goc, str) or ten_goc not in cac_bang:
            raise CauHinhError(f"Bang goc khong hop le: {ten_goc!r}")

        bang_goc = cac_bang[ten_goc]
        cac_buoc = cau_hinh_ghep.get("buoc", [])
        if not isinstance(cac_buoc, list):
            raise CauHinhError("Muc nap.ghep.buoc phai la danh sach.")

        for buoc in cac_buoc:
            if not isinstance(buoc, dict):
                raise CauHinhError("Moi buoc ghep phai la dict.")

            ten_phai = buoc.get("phai")
            khoa = buoc.get("khoa")
            quan_he = buoc.get("quan_he")

            if not isinstance(ten_phai, str) or ten_phai not in cac_bang:
                raise CauHinhError(
                    f"Nguon ghep phai khong hop le: {ten_phai!r}"
                )
            if (
                not isinstance(khoa, list)
                or not khoa
                or not all(isinstance(cot, str) and cot for cot in khoa)
            ):
                raise CauHinhError("Danh sach khoa ghep khong hop le.")
            if not isinstance(quan_he, str):
                raise CauHinhError("Quan he ghep phai la chuoi.")

            so_dong_truoc = len(bang_goc)
            bo_ghep = GhepBang(khoa=khoa, quan_he=quan_he)
            bang_goc = bo_ghep.ghep(bang_goc, cac_bang[ten_phai])

            logger.info(
                "Da ghep %s vao %s: trai=%d, phai=%d, ket_qua=%d; "
                "khoa_mo_coi_phai=%d",
                ten_phai,
                ten_goc,
                so_dong_truoc,
                len(cac_bang[ten_phai]),
                len(bang_goc),
                bo_ghep.so_khoa_mo_coi,
            )

        self._kiem_tra_sha256()
        return bang_goc


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nap cac nguon du lieu tho va hop nhat thanh mot bang.

    Tham so:
        duong_dan: duong dan (tuong doi) toi du lieu tho, thuong la data/raw.

    Tra ve:
        Bang hop nhat, chua lam sach (giu nguyen khuyet tat cua nguon).

    Ngoai le:
        ThieuCotError: khi mot nguon thieu cot khoa hoac cot bat buoc.
        KhoaTrungError: khi khoa o bang phai bi trung hoac so dong tang ngoai du kien.
        BangRongError: khi bang nap duoc khong co dong nao.
        FileNotFoundError: Khi khong tim thay tep nguon.
        CauHinhError: Khi cau_hinh.yaml khong hop le.
    """
    cau_hinh = CauHinh.mac_dinh()
    trinh_nap = TrinhNap(duong_dan, cau_hinh)
    return trinh_nap.chay()
