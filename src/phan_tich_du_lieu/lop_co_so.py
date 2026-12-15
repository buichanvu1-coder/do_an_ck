"""Lop co so dung chung cua chuong trinh: ngoai le, BoNap (ABC) va QuyTrinh."""

from __future__ import annotations

import json
import logging
from abc import ABC, abstractmethod
from collections.abc import Callable
from pathlib import Path
from typing import TYPE_CHECKING, Any

import pandas as pd

if TYPE_CHECKING:
    from .cau_hinh import CauHinh

logger = logging.getLogger(__name__)


class LoiDoAn(Exception):  # noqa: N818 - ten do de bai quy dinh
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
        return f"{self.__class__.__name__}(tep='{self.duong_dan.name}', so_dong={so_dong_str})"


class QuyTrinh:
    """Dieu phoi bon giai doan xu ly du lieu mot chieu, moi giai doan doc tu dia."""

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
        """Duong dan tep du lieu sau giai doan nap (ten tep lay tu chung.tep_trung_gian)."""
        return self.cau_hinh.thu_muc_trung_gian / self.cau_hinh.lay("chung", "tep_trung_gian")

    @property
    def tep_da_xu_ly(self) -> Path:
        """Duong dan tep du lieu sau giai doan lam sach (chung.tep_da_xu_ly)."""
        return self.cau_hinh.thu_muc_xu_ly / self.cau_hinh.lay("chung", "tep_da_xu_ly")

    @property
    def tep_bang_tong_hop(self) -> Path:
        """Duong dan bang tong hop theo ky (chung.thu_muc_bang, chung.tep_bang_tong_hop)."""
        return (
            self.cau_hinh.thu_muc_ket_qua
            / self.cau_hinh.lay("chung", "thu_muc_bang")
            / self.cau_hinh.lay("chung", "tep_bang_tong_hop")
        )

    @property
    def tep_tom_tat(self) -> Path:
        """Duong dan tom_tat.json (chung.tep_tom_tat)."""
        return self.cau_hinh.thu_muc_ket_qua / self.cau_hinh.lay("chung", "tep_tom_tat")

    @property
    def thu_muc_hinh(self) -> Path:
        """Thu muc luu bieu do PNG (chung.thu_muc_hinh)."""
        return self.cau_hinh.thu_muc_ket_qua / self.cau_hinh.lay("chung", "thu_muc_hinh")

    @staticmethod
    def _yeu_cau_tep(tep: Path, giai_doan_truoc: str) -> None:
        """Bao loi ro rang khi giai doan truoc chua tao tep dau vao.

        Tham so:
            tep: Duong dan tep dau vao can co.
            giai_doan_truoc: Ten giai doan phai chay truoc (dang --giai-doan).

        Tra ve:
            Khong co.

        Ngoai le:
            FileNotFoundError: Khi tep khong ton tai.
        """
        if not tep.is_file():
            raise FileNotFoundError(
                f"Khong tim thay {tep}. Can chay '--giai-doan {giai_doan_truoc}' truoc."
            )

    def _cap_nhat_tom_tat(self, **muc_moi: Any) -> dict[str, Any]:
        """Doc tom_tat.json (neu co), gop cac muc moi va ghi lai.

        Tham so:
            muc_moi: Cac khoa cap ngoai can ghi hoac cap nhat.

        Tra ve:
            Noi dung tom_tat.json sau khi gop.

        Ngoai le:
            ValueError: Khi tom_tat.json co san nhung khong phai JSON hop le.
        """
        tep = self.tep_tom_tat
        tom_tat: dict[str, Any] = {}
        if tep.is_file():
            tom_tat = json.loads(tep.read_text(encoding="utf-8"))
        tom_tat.update(muc_moi)
        tep.parent.mkdir(parents=True, exist_ok=True)
        tep.write_text(json.dumps(tom_tat, ensure_ascii=False, indent=2), encoding="utf-8")
        return tom_tat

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
        """Chay giai doan 2: doc tu interim, lam sach, luu ra processed va ghi tom_tat.json.

        Tham so:
            Khong co.

        Tra ve:
            Bang du lieu da duoc lam sach.

        Ngoai le:
            FileNotFoundError: Khi chua co tep trung gian tu giai doan nap.
            LoiDoAn: Khi du lieu dau vao rong hoac thieu cot bat buoc.
        """
        logger.info("Bat dau giai doan: lam-sach")
        self._yeu_cau_tep(self.tep_trung_gian, "nap")
        df_truoc = pd.read_csv(self.tep_trung_gian)
        df_sau = self._ham_lam_sach(df_truoc)
        thong_ke = self._ham_thong_ke(df_truoc, df_sau)
        logger.info("Ket qua thong ke lam sach: %s", thong_ke)

        self.tep_da_xu_ly.parent.mkdir(parents=True, exist_ok=True)
        df_sau.to_csv(self.tep_da_xu_ly, index=False)
        logger.info("Da ghi %d dong sach vao %s", len(df_sau), self.tep_da_xu_ly)

        self._cap_nhat_tom_tat(
            so_dong_tho=len(df_truoc),
            so_dong_sach=len(df_sau),
            thong_ke_lam_sach=thong_ke,
        )
        return df_sau

    def chay_phan_tich(self) -> tuple[pd.DataFrame, dict[str, Any]]:
        """Chay giai doan 3: doc tu processed, xuat bang CSV va cap nhat tom_tat.json.

        Tham so:
            Khong co.

        Tra ve:
            Cap (bang tong hop theo ky, noi dung tom_tat.json sau khi cap nhat).

        Ngoai le:
            FileNotFoundError: Khi chua co tep da xu ly tu giai doan lam-sach.
            LoiDoAn: Khi du lieu phan tich bi loi.
        """
        logger.info("Bat dau giai doan: phan-tich")
        self._yeu_cau_tep(self.tep_da_xu_ly, "lam-sach")
        df_sach = pd.read_csv(self.tep_da_xu_ly)
        df_tong_hop = self._ham_tong_hop(df_sach)
        ket_qua_cau_hoi = self._ham_tra_loi(df_sach)

        self.tep_bang_tong_hop.parent.mkdir(parents=True, exist_ok=True)
        df_tong_hop.to_csv(self.tep_bang_tong_hop, index=False)

        tom_tat = self._cap_nhat_tom_tat(so_dong_sach=len(df_sach), ket_qua=ket_qua_cau_hoi)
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
        self._yeu_cau_tep(self.tep_da_xu_ly, "lam-sach")
        df_sach = pd.read_csv(self.tep_da_xu_ly)
        ds_hinh = self._ham_ve_bieu_do(df_sach, self.thu_muc_hinh)
        logger.info("Da luu %d bieu do vao %s", len(ds_hinh), self.thu_muc_hinh)
        return ds_hinh

    def chay(self, giai_doan: str) -> None:
        """Dieu huong thuc thi theo ten giai doan.

        Tham so:
            giai_doan: Ten giai doan ('nap', 'lam-sach', 'phan-tich', 'bieu-do', 'tat-ca').

        Tra ve:
            Khong co.

        Ngoai le:
            CauHinhError: Khi ten giai doan khong hop le.
        """
        cac_giai_doan = {
            "nap": self.chay_nap,
            "lam-sach": self.chay_lam_sach,
            "phan-tich": self.chay_phan_tich,
            "bieu-do": self.chay_bieu_do,
        }
        if giai_doan == "tat-ca":
            for ham in cac_giai_doan.values():
                ham()
        elif giai_doan in cac_giai_doan:
            cac_giai_doan[giai_doan]()
        else:
            raise CauHinhError(f"Giai doan khong hop le: '{giai_doan}'.")