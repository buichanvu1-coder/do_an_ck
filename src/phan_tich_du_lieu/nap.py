"""Giai doan nap: doc cac nguon tho va hop nhat thanh mot bang.

"""
from collections.abc import Sequence
from pathlib import Path

import pandas as pd

from .lop_co_so import (
    BangRongError,
    BoNap,
    CauHinhError,
    KhoaTrungError,
    ThieuCotError,
)


class NapCsv(BoNap):
    """Doc CSV, kiem tra cot bat buoc va chuyen cot ngay."""

    def __init__(
        self,
        duong_dan: str | Path,
        cot_bat_buoc: Sequence[str] = (),
        cot_ngay: Sequence[str] = (),
    ) -> None:
        """Khoi tao bo doc CSV voi danh sach cot can co.

        Tham so:
            duong_dan: Duong dan toi tep CSV.
            cot_bat_buoc: Danh sach cot phai co trong tep.
            cot_ngay: Danh sach cot can chuyen sang kieu ngay.

        Tra ve:
            Khong co.

        Ngoai le:
            Khong co.
        """
        super().__init__(duong_dan)
        self.cot_bat_buoc = tuple(cot_bat_buoc)
        self.cot_ngay = tuple(cot_ngay)

    def doc(self) -> pd.DataFrame:
        """Doc tep CSV va tra ve bang du lieu.

        Tham so:
            Khong co.

        Tra ve:
            Bang du lieu pandas DataFrame.

        Ngoai le:
            FileNotFoundError: Khi khong tim thay tep CSV.
            BangRongError: Khi tep CSV rong hoac khong co ban ghi.
            ThieuCotError: Khi tep thieu cot bat buoc hoac cot ngay.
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

        cot_can_co = tuple(dict.fromkeys(self.cot_bat_buoc + self.cot_ngay))
        cot_thieu = [cot for cot in cot_can_co if cot not in bang.columns]
        if cot_thieu:
            raise ThieuCotError(
                f"Tep CSV {self.duong_dan} thieu cot bat buoc: {cot_thieu}"
            )

        for cot in self.cot_ngay:
            bang[cot] = pd.to_datetime(bang[cot], errors="coerce")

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

    _QUAN_HE_HOP_LE = {
        "one_to_one",
        "one_to_many",
        "many_to_one",
        "many_to_many",
    }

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
    """
    raise NotImplementedError("nap_du_lieu chua cai dat")
