"""Giai doan nap: doc cac nguon tho va hop nhat thanh mot bang.

"""
from pathlib import Path

import pandas as pd

from .lop_co_so import BangRongError, BoNap


class NapCsv(BoNap):
    """Doc mot tep csv thanh DataFrame."""

    def doc(self) -> pd.DataFrame:
        """Doc tep CSV va tra ve bang du lieu."""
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
