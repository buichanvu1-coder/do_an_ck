"""Doc va kiem tra cau_hinh.yaml; cung cap tham so va duong dan cho moi giai doan."""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import Any

import yaml

from .lop_co_so import CauHinhError


class CauHinh:
    """Giu noi dung cau_hinh.yaml sau khi da kiem tra cau truc.

    Cac lop khac (PhanTich, BoLamSach, ...) nhan mot CauHinh qua __init__ va lay
    ten cot, nguong, duong dan tu day thay vi viet cung trong ma.
    """

    MUC_BAT_BUOC = ("chung", "nap", "lam_sach", "phan_tich", "bieu_do")
    KHOA_THU_MUC = ("thu_muc_tho", "thu_muc_trung_gian", "thu_muc_xu_ly", "thu_muc_ket_qua")

    def __init__(self, du_lieu: dict[str, Any], goc: Path) -> None:
        """Nhan noi dung YAML da doc va thu muc goc kho, roi kiem tra ngay.

        Tham so:
            du_lieu: dict doc tu cau_hinh.yaml.
            goc: thu muc goc kho; moi duong dan tuong doi tinh tu day.

        Tra ve:
            Khong co.

        Ngoai le:
            CauHinhError: khi thieu muc/khoa bat buoc hoac gia tri khong hop le.
        """
        self._du_lieu = du_lieu
        self._goc = Path(goc)
        self._kiem_tra()

    @classmethod
    def tu_tep(cls, duong_dan: str | Path) -> CauHinh:
        """Doc cau hinh tu mot tep YAML; thu muc goc kho la thu muc chua tep do.

        Tham so:
            duong_dan: duong dan toi tep YAML.

        Tra ve:
            Doi tuong CauHinh da kiem tra hop le.

        Ngoai le:
            CauHinhError: khi tep khong ton tai, khong phai YAML hop le, hoac sai cau truc.
        """
        duong_dan = Path(duong_dan).resolve()
        if not duong_dan.is_file():
            raise CauHinhError(f"Khong tim thay tep cau hinh: {duong_dan}")
        try:
            with open(duong_dan, encoding="utf-8") as tep:
                du_lieu = yaml.safe_load(tep)
        except yaml.YAMLError as loi:
            raise CauHinhError(f"{duong_dan.name} khong phai YAML hop le: {loi}") from loi
        if not isinstance(du_lieu, dict):
            raise CauHinhError(f"{duong_dan.name} phai la mot dict o cap ngoai cung")
        return cls(du_lieu, duong_dan.parent)

    @classmethod
    def mac_dinh(cls) -> CauHinh:
        """Doc cau_hinh.yaml o goc kho, tinh tu vi tri tep ma nay (khong dung duong dan tuyet doi).

        src/ten_goi/cau_hinh.py -> parents[2] la thu muc goc kho.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong CauHinh doc tu cau_hinh.yaml o goc kho.

        Ngoai le:
            CauHinhError: khi tep khong ton tai, khong phai YAML hop le, hoac sai cau truc.
        """
        return cls.tu_tep(Path(__file__).resolve().parents[2] / "cau_hinh.yaml")

    def muc(self, ten: str) -> dict[str, Any]:
        """Tra ve mot muc cua YAML (vi du 'lam_sach') duoi dang dict.

        Tham so:
            ten: ten muc cap ngoai cua YAML.

        Tra ve:
            Dict noi dung cua muc do.

        Ngoai le:
            CauHinhError: khi muc khong ton tai hoac khong phai dict.
        """
        muc = self._du_lieu.get(ten)
        if not isinstance(muc, dict):
            raise CauHinhError(f"Thieu muc '{ten}' (phai la dict) trong cau_hinh.yaml")
        return muc

    def lay(self, muc: str, khoa: str) -> Any:
        """Tra ve gia tri cua khoa trong muc, vi du lay('nap', 'nguon').

        Tham so:
            muc: ten muc cap ngoai cua YAML.
            khoa: ten khoa trong muc do.

        Tra ve:
            Gia tri cua khoa.

        Ngoai le:
            CauHinhError: khi muc hoac khoa khong ton tai.
        """
        noi_dung = self.muc(muc)
        if khoa not in noi_dung:
            raise CauHinhError(f"Thieu khoa '{muc}.{khoa}' trong cau_hinh.yaml")
        return noi_dung[khoa]

    def yeu_cau_khoa(self, muc: str, khoa_bat_buoc: Sequence[str]) -> None:
        """Kiem tra mot muc co du cac khoa ma giai doan goi can, bao het khoa thieu mot lan.

        Moi giai doan tu goi ham nay cho muc cua minh (vi du khi khoi tao lop), de loi
        YAML lo ra som va day du thay vi vo tung khoa mot luc dang chay.

        Tham so:
            muc: ten muc cap ngoai cua YAML.
            khoa_bat_buoc: cac khoa phai co trong muc do.

        Tra ve:
            Khong co.

        Ngoai le:
            CauHinhError: khi muc khong ton tai hoac thieu it nhat mot khoa.
        """
        noi_dung = self.muc(muc)
        thieu = [khoa for khoa in khoa_bat_buoc if khoa not in noi_dung]
        if thieu:
            raise CauHinhError(f"Thieu khoa {thieu} trong muc '{muc}' cua cau_hinh.yaml")

    def _kiem_tra(self) -> None:
        """Kiem tra cac muc bat buoc, cac khoa thu muc va seed.

        Tham so:
            Khong co.

        Tra ve:
            Khong co.

        Ngoai le:
            CauHinhError: khi thieu muc/khoa, duong dan khong tuong doi hoac seed khong nguyen.
        """
        for ten in self.MUC_BAT_BUOC:
            self.muc(ten)
        for khoa in self.KHOA_THU_MUC:
            gia_tri = self.lay("chung", khoa)
            if not isinstance(gia_tri, str) or Path(gia_tri).is_absolute():
                raise CauHinhError(
                    f"'chung.{khoa}' phai la duong dan tuong doi (chuoi), nhan: {gia_tri!r}"
                )
        seed = self.lay("chung", "seed")
        if isinstance(seed, bool) or not isinstance(seed, int):
            raise CauHinhError(f"'chung.seed' phai la so nguyen, nhan: {seed!r}")

    @property
    def goc(self) -> Path:
        """Thu muc goc kho (noi chua cau_hinh.yaml)."""
        return self._goc

    @property
    def thu_muc_tho(self) -> Path:
        """Thu muc du lieu tho (chi doc), mac dinh data/raw."""
        return self._goc / self.lay("chung", "thu_muc_tho")

    @property
    def thu_muc_trung_gian(self) -> Path:
        """Thu muc dau ra giai doan nap, mac dinh data/interim."""
        return self._goc / self.lay("chung", "thu_muc_trung_gian")

    @property
    def thu_muc_xu_ly(self) -> Path:
        """Thu muc dau ra giai doan lam sach, mac dinh data/processed."""
        return self._goc / self.lay("chung", "thu_muc_xu_ly")

    @property
    def thu_muc_ket_qua(self) -> Path:
        """Thu muc ket qua cuoi (bang, hinh, tom_tat.json, nhat_ky.log)."""
        return self._goc / self.lay("chung", "thu_muc_ket_qua")

    @property
    def seed(self) -> int:
        """Seed co dinh cho moi buoc co yeu to ngau nhien."""
        return self.lay("chung", "seed")

    def __repr__(self) -> str:
        """Hien thu muc goc va cac muc co trong cau hinh, tien cho viec go loi.

        Tham so:
            Khong co.

        Tra ve:
            Chuoi dang CauHinh(goc=..., muc=[...]).

        Ngoai le:
            Khong co.
        """
        return f"CauHinh(goc={self._goc}, muc={sorted(self._du_lieu)})"