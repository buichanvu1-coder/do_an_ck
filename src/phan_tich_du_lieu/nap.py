"""Giai doan nap: doc cac nguon tho va hop nhat thanh mot bang.

"""
from collections.abc import Sequence
from pathlib import Path

import pandas as pd

from .lop_co_so import BangRongError, BoNap, ThieuCotError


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
