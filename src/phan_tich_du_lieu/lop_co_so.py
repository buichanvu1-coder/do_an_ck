"""Lop co so dung chung cua chuong trinh: ngoai le, BoNap (ABC) va QuyTrinh."""

from __future__ import annotations

import json
import logging
from abc import ABC, abstractmethod
from pathlib import Path
from typing import TYPE_CHECKING, Any, Callable

import pandas as pd

if TYPE_CHECKING:
    from .cau_hinh import CauHinh

logger = logging.getLogger(__name__)


class LoiDoAn(Exception):
    """Ngoai le goc cua do an; chay.py bat lop nay de in thong bao gon."""


class ThieuCotError(LoiDoAn):
    """Bang thieu mot hoac nhieu cot bat buoc (cot khoa, cot phan tich...)."""


class KhoaTrungError(LoiDoAn):
    """Khoa o bang phai bi trung, hoac phep ghep lam so dong tang ngoai du kien."""


class BangRongError(LoiDoAn):
    """Bang dau vao khong co dong nao, hoac tro nen rong sau khi loc."""


class CauHinhError(LoiDoAn):
    """Tep cau hinh thieu, sai cu phap hoac tham so khong hop le."""


class BoNap(ABC):
    """Giao dien truu tuong cho cac bo doc du lieu nguon."""

    def __init__(self, duong_dan: str | Path) -> None:
        """Khoi tao bo doc voi duong dan tep nguon.

        Tham so:
            duong_dan: Duong dan den tep du lieu nguon.

        Tra ve:
            Khong co.

        Ngoai le:
            Khong co.
        """
        self.duong_dan = Path(duong_dan)
        self._so_dong: int | None = None

    @abstractmethod
    def doc(self) -> pd.DataFrame:
        """Doc du lieu tu tep nguon va tra ve DataFrame.

        Tham so:
            Khong co.

        Tra ve:
            Bang du lieu pandas DataFrame.

        Ngoai le:
            FileNotFoundError: Khi tep nguon khong ton tai.
            BangRongError: Khi tep nguon rong hoac chi co tieu de.
        """

    def __repr__(self) -> str:
        """Bieu dien chuoi phuc vu ghi nhat ky va go loi.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi mo ta ten lop, ten tep va so dong da doc.

        Ngoai le:
            Khong co.
        """
        so_dong_str = str(self._so_dong) if self._so_dong is not None else "chua_doc"
        return (
            f"{self.__class__.__name__}(tep='{self.duong_dan.name}', "
            f"so_dong={so_dong_str})"
        )


class QuyTrinh:
    """Dieu phoi bon giai doan xu ly du lieu mot chieu doc lap."""

    def __init__(
        self,
        cau_hinh: CauHinh,
        ham_nap: Callable[[str | Path], pd.DataFrame],
        ham_lam_sach: Callable[[pd.DataFrame], pd.DataFrame],
        ham_thong_ke: Callable[[pd.DataFrame, pd.DataFrame], dict[str, int]],
        ham_tong_hop: Callable[[pd.DataFrame], pd.DataFrame],
        ham_tra_loi: Callable[[pd.DataFrame], dict[str, Any]],
        ham_ve_bieu_do: Callable[[pd.DataFrame, str | Path], list[Path]],
    ) -> None:
        """Khoi tao quy trinh voi cau hinh va cac ham xu ly cua tung giai doan.

        Tham so:
            cau_hinh: Doi tuong CauHinh da kiem tra hop le.
            ham_nap: Ham cong khai nap va ghep du lieu tho.
            ham_lam_sach: Ham cong khai lam sach DataFrame.
            ham_thong_ke: Ham tinh 4 chi so khuyet tat truoc va sau lam sach.
            ham_tong_hop: Ham tong hop so lieu theo ky.
            ham_tra_loi: Ham tinh cac chi so tra loi cau hoi nghien cuu.
            ham_ve_bieu_do: Ham ve va luu bieu do PNG.

        Tra ve:
            Khong co.

        Ngoai le:
            Khong co.
        """
        self.cau_hinh = cau_hinh
        self._ham_nap = ham_nap
        self._ham_lam_sach = ham_lam_sach
        self._ham_thong_ke = ham_thong_ke
        self._ham_tong_hop = ham_tong_hop
        self._ham_tra_loi = ham_tra_loi
        self._ham_ve_bieu_do = ham_ve_bieu_do

    @property
    def tep_trung_gian(self) -> Path:
        """Duong dan tep du lieu sau giai doan nap."""
        return self.cau_hinh.thu_muc_trung_gian / "du_lieu_ghep.csv"

    @property
    def tep_da_xu_ly(self) -> Path:
        """Duong dan tep du lieu sau giai doan lam sach."""
        return self.cau_hinh.thu_muc_xu_ly / "du_lieu_sach.csv"

    def chay_nap(self) -> pd.DataFrame:
        """Chay giai doan 1: nap cac nguon tu thu muc tho va luu ra interim.

        Tham so:
            Khong co.

        Tra ve:
            Bang du lieu sau khi ghep cac nguon.

        Ngoai le:
            FileNotFoundError: Khi thieu tep nguon.
            LoiDoAn: Khi du lieu nguon hoac cau hinh nap bi loi.
        """
        logger.info("Bat dau giai doan: nap")
        df_tho = self._ham_nap(self.cau_hinh.thu_muc_tho)
        self.tep_trung_gian.parent.mkdir(parents=True, exist_ok=True)
        df_tho.to_csv(self.tep_trung_gian, index=False)
        logger.info("Da ghi %d dong vao %s", len(df_tho), self.tep_trung_gian)
        return df_tho

    def chay_lam_sach(self) -> pd.DataFrame:
        """Chay giai doan 2: doc tu interim, lam sach va luu ra processed.

        Tham so:
            Khong co.

        Tra ve:
            Bang du lieu da duoc lam sach.

        Ngoai le:
            FileNotFoundError: Khi chua co tep trung gian tu giai doan nap.
            LoiDoAn: Khi du lieu dau vao rong hoac thieu cot bat buoc.
        """
        logger.info("Bat dau giai doan: lam-sach")
        if not self.tep_trung_gian.is_file():
            raise FileNotFoundError(
                f"Khong tim thay {self.tep_trung_gian}. Can chay '--giai-doan nap' truoc."
            )
        df_truoc = pd.read_csv(self.tep_trung_gian)
        df_sau = self._ham_lam_sach(df_truoc)
        thong_ke = self._ham_thong_ke(df_truoc, df_sau)
        logger.info("Ket qua thong ke lam sach: %s", thong_ke)

        self.tep_da_xu_ly.parent.mkdir(parents=True, exist_ok=True)
        df_sau.to_csv(self.tep_da_xu_ly, index=False)
        logger.info("Da ghi %d dong sach vao %s", len(df_sau), self.tep_da_xu_ly)
        return df_sau

    def chay_phan_tich(self) -> tuple[pd.DataFrame, dict[str, Any]]:
        """Chay giai doan 3: doc tu processed, xuat bang CSV va tom_tat.json.

        Tham so:
            Khong co.

        Tra ve:
            Cap (bang tong hop theo ky, dict tom tat ket qua).

        Ngoai le:
            FileNotFoundError: Khi chua co tep da xu ly tu giai doan lam-sach.
            LoiDoAn: Khi du lieu phan tich bi loi.
        """
        logger.info("Bat dau giai doan: phan-tich")
        if not self.tep_da_xu_ly.is_file():
            raise FileNotFoundError(
                f"Khong tim thay {self.tep_da_xu_ly}. Can chay '--giai-doan lam-sach' truoc."
            )
        df_sach = pd.read_csv(self.tep_da_xu_ly)
        df_tong_hop = self._ham_tong_hop(df_sach)
        ket_qua_cau_hoi = self._ham_tra_loi(df_sach)

        so_dong_tho = (
            len(pd.read_csv(self.tep_trung_gian))
            if self.tep_trung_gian.is_file()
            else len(df_sach)
        )
        tom_tat: dict[str, Any] = {
            "so_dong_tho": int(so_dong_tho),
            "so_dong_sach": int(len(df_sach)),
            "ket_qua": ket_qua_cau_hoi,
        }

        thu_muc_bang = self.cau_hinh.thu_muc_ket_qua / "bang"
        thu_muc_bang.mkdir(parents=True, exist_ok=True)
        df_tong_hop.to_csv(thu_muc_bang / "tong_hop_theo_ky.csv", index=False)

        tep_tom_tat = self.cau_hinh.thu_muc_ket_qua / "tom_tat.json"
        tep_tom_tat.parent.mkdir(parents=True, exist_ok=True)
        tep_tom_tat.write_text(
            json.dumps(tom_tat, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        logger.info("Da xuat ket qua phan tich vao %s", self.cau_hinh.thu_muc_ket_qua)
        return df_tong_hop, tom_tat

    def chay_bieu_do(self) -> list[Path]:
        """Chay giai doan 4: doc tu processed va luu cac bieu do PNG.

        Tham so:
            Khong co.

        Tra ve:
            Danh sach duong dan cac tep bieu do PNG da tao.

        Ngoai le:
            FileNotFoundError: Khi chua co tep da xu ly tu giai doan lam-sach.
            LoiDoAn: Khi du lieu ve bieu do bi loi.
        """
        logger.info("Bat dau giai doan: bieu-do")
        if not self.tep_da_xu_ly.is_file():
            raise FileNotFoundError(
                f"Khong tim thay {self.tep_da_xu_ly}. Can chay '--giai-doan lam-sach' truoc."
            )
        df_sach = pd.read_csv(self.tep_da_xu_ly)
        thu_muc_hinh = self.cau_hinh.thu_muc_ket_qua / "hinh"
        return self._ham_ve_bieu_do(df_sach, thu_muc_hinh)

    def chay(self, giai_doan: str) -> None:
        """Dieu huong thuc thi theo ten giai doan.

        Tham so:
            giai_doan: Ten giai doan ('nap', 'lam-sach', 'phan-tich', 'bieu-do', 'tat-ca').

        Tra ve:
            Khong co.

        Ngoai le:
            CauHinhError: Khi ten giai doan khong hop le.
        """
        if giai_doan == "nap":
            self.chay_nap()
        elif giai_doan == "lam-sach":
            self.chay_lam_sach()
        elif giai_doan == "phan-tich":
            self.chay_phan_tich()
        elif giai_doan == "bieu-do":
            self.chay_bieu_do()
        elif giai_doan == "tat-ca":
            self.chay_nap()
            self.chay_lam_sach()
            self.chay_phan_tich()
            self.chay_bieu_do()
        else:
            raise CauHinhError(f"Giai doan khong hop le: '{giai_doan}'.")