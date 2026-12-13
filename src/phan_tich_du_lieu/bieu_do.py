<<<<<<< HEAD
"""Giai doan ve bieu do. Chi tep nay duoc ghi hinh ra dia."""
=======
"""Giai doan ve bieu do. Chi tep nay duoc ghi hinh ra dia.
"""

<<<<<<< HEAD
import matplotlib.pyplot as plt
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError, ThieuCotError


class BieuDo:
    """Tao bieu do cho cau hoi phan tich cua du an."""

    COT_CAN_VE = (
        "order_id",
        "review_score",
        "order_purchase_timestamp",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    )

    def __init__(self, dpi: int = 150) -> None:
        """Khoi tao lop ve bieu do.

        Tham so:
            dpi: Do phan giai khi luu hinh.

        Tra ve:
            Khong co.

        Ngoai le:
            ValueError: Khi dpi khong phai so nguyen duong.
        """
        if isinstance(dpi, bool) or not isinstance(dpi, int) or dpi <= 0:
            raise ValueError("dpi phai la so nguyen duong.")
        self.dpi = dpi

    def kiem_tra_dau_vao(self, df: pd.DataFrame) -> None:
        """Kiem tra bang co du lieu va cac cot can cho bieu do.

        Tham so:
            df: Bang du lieu da lam sach.

        Tra ve:
            Khong co.

        Ngoai le:
            BangRongError: Khi bang khong co dong.
            ThieuCotError: Khi bang thieu cot can ve.
        """
        if df.empty:
            raise BangRongError("Bang du lieu de ve bieu do dang rong.")

        cot_thieu = [cot for cot in self.COT_CAN_VE if cot not in df.columns]
        if cot_thieu:
            raise ThieuCotError(
                f"Bang du lieu thieu cot can ve: {cot_thieu}"
            )

    def _tao_nhom_giao(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tao cot phan nhom giao dung han hoac tre.

        Tham so:
            df: Bang du lieu can ve.

        Tra ve:
            Ban sao co them cot tinh_trang_giao.

        Ngoai le:
            BangRongError: Khi khong con dong co du ngay giao.
        """
        self.kiem_tra_dau_vao(df)

        ngay_giao = pd.to_datetime(
            df["order_delivered_customer_date"],
            errors="coerce",
        )
        ngay_du_kien = pd.to_datetime(
            df["order_estimated_delivery_date"],
            errors="coerce",
        )
        hop_le = ngay_giao.notna() & ngay_du_kien.notna()
        bang = df.loc[hop_le].copy()

        if bang.empty:
            raise BangRongError("Khong co dong hop le de xac dinh tinh trang giao.")

        bang["tinh_trang_giao"] = "Dung han"
        don_tre = ngay_giao.loc[hop_le] > ngay_du_kien.loc[hop_le]
        bang.loc[don_tre, "tinh_trang_giao"] = "Tre"
        return bang

    def ve_diem_danh_gia_theo_tinh_trang(
        self,
        df: pd.DataFrame,
        thu_muc_hinh: str | Path,
    ) -> Path:
        """Ve diem danh gia trung binh theo tinh trang giao hang.

        Tham so:
            df: Bang du lieu da lam sach.
            thu_muc_hinh: Thu muc luu tep PNG.

        Tra ve:
            Duong dan tep bieu do da luu.

        Ngoai le:
            BangRongError: Khi khong co du lieu hop le de ve.
            ThieuCotError: Khi bang thieu cot can ve.
        """
        bang = self._tao_nhom_giao(df)
        bang["review_score"] = pd.to_numeric(
            bang["review_score"],
            errors="coerce",
        )
        diem_tb = (
            bang.dropna(subset=["review_score"])
            .groupby("tinh_trang_giao")["review_score"]
            .mean()
            .reindex(["Dung han", "Tre"])
        )

        if diem_tb.notna().sum() == 0:
            raise BangRongError("Khong co diem danh gia hop le de ve.")

        fig, truc = plt.subplots(figsize=(8, 5))
        diem_tb.plot(
            kind="bar",
            ax=truc,
            color=["#4C78A8", "#F58518"],
        )
        truc.set_title("Diem danh gia trung binh theo tinh trang giao")
        truc.set_xlabel("Tinh trang giao")
        truc.set_ylabel("Diem trung binh")
        truc.tick_params(axis="x", rotation=0)

        thu_muc = Path(thu_muc_hinh)
        thu_muc.mkdir(parents=True, exist_ok=True)
        tep = thu_muc / "diem_trung_binh_theo_tinh_trang_giao.png"
        fig.tight_layout()
        fig.savefig(tep, dpi=self.dpi)
        plt.close(fig)
        return tep

    def ve_ty_le_giao_tre_theo_thang(
        self,
        df: pd.DataFrame,
        thu_muc_hinh: str | Path,
    ) -> Path:
        """Ve ty le don giao tre theo thang dat hang.

        Tham so:
            df: Bang du lieu da lam sach.
            thu_muc_hinh: Thu muc luu tep PNG.

        Tra ve:
            Duong dan tep bieu do da luu.

        Ngoai le:
            BangRongError: Khi khong co du lieu hop le de ve.
            ThieuCotError: Khi bang thieu cot can ve.
        """
        bang = self._tao_nhom_giao(df)
        bang["ngay_dat_hang"] = pd.to_datetime(
            bang["order_purchase_timestamp"],
            errors="coerce",
        )
        bang = bang.dropna(subset=["ngay_dat_hang"]).copy()

        if bang.empty:
            raise BangRongError(
                "Khong co ngay dat hang hop le de ve bieu do."
            )

        bang["don_tre"] = bang["tinh_trang_giao"].eq("Tre")
        ty_le_tre = (
            bang.groupby(bang["ngay_dat_hang"].dt.to_period("M"))["don_tre"]
            .mean()
            .mul(100)
        )

        fig, truc = plt.subplots(figsize=(10, 5))
        truc.plot(
            ty_le_tre.index.to_timestamp(),
            ty_le_tre.to_numpy(),
            marker="o",
            color="#F58518",
        )
        truc.set_title("Ty le don giao tre theo thang dat hang")
        truc.set_xlabel("Thang dat hang")
        truc.set_ylabel("Don giao tre (%)")
        truc.set_ylim(0, 100)
        truc.tick_params(axis="x", rotation=45)
        truc.grid(axis="y", alpha=0.3)

        thu_muc = Path(thu_muc_hinh)
        thu_muc.mkdir(parents=True, exist_ok=True)
        tep = thu_muc / "ty_le_giao_tre_theo_thang.png"
        fig.tight_layout()
        fig.savefig(tep, dpi=self.dpi)
        plt.close(fig)
        return tep

    def ve_so_don_hang_theo_thang(
        self,
        df: pd.DataFrame,
        thu_muc_hinh: str | Path,
    ) -> Path:
        """Ve so don hang theo thang dat hang.

        Tham so:
            df: Bang du lieu da lam sach.
            thu_muc_hinh: Thu muc luu tep PNG.

        Tra ve:
            Duong dan tep bieu do da luu.

        Ngoai le:
            BangRongError: Khi khong co du lieu hop le de ve.
            ThieuCotError: Khi bang thieu cot can ve.
        """
        if df.empty:
            raise BangRongError("Bang du lieu de ve bieu do dang rong.")

        cot_can_ve = ("order_id", "order_purchase_timestamp")
        cot_thieu = [cot for cot in cot_can_ve if cot not in df.columns]
        if cot_thieu:
            raise ThieuCotError(
                f"Bang du lieu thieu cot can ve: {cot_thieu}"
            )

        bang = df.loc[:, list(cot_can_ve)].copy()
        bang["ngay_dat_hang"] = pd.to_datetime(
            bang["order_purchase_timestamp"],
            errors="coerce",
        )
        bang = bang.dropna(subset=["order_id", "ngay_dat_hang"])

        if bang.empty:
            raise BangRongError(
                "Khong co don hang hoac ngay dat hang hop le de ve."
            )

        so_don = (
            bang.groupby(bang["ngay_dat_hang"].dt.to_period("M"))["order_id"]
            .nunique()
        )

        fig, truc = plt.subplots(figsize=(10, 5))
        truc.plot(
            so_don.index.to_timestamp(),
            so_don.to_numpy(),
            marker="o",
            color="#4C78A8",
        )
        truc.set_title("So don hang theo thang dat hang")
        truc.set_xlabel("Thang dat hang")
        truc.set_ylabel("So don hang")
        truc.tick_params(axis="x", rotation=45)
        truc.grid(axis="y", alpha=0.3)

        thu_muc = Path(thu_muc_hinh)
        thu_muc.mkdir(parents=True, exist_ok=True)
        tep = thu_muc / "so_don_hang_theo_thang.png"
        fig.tight_layout()
        fig.savefig(tep, dpi=self.dpi)
        plt.close(fig)
        return tep


def ve_bieu_do(df: pd.DataFrame, thu_muc_hinh: str | Path) -> list[Path]:
    """Ve va luu ba bieu do PNG, khong goi plt.show().

    Tham so:
        df: Bang du lieu da lam sach.
        thu_muc_hinh: Thu muc dich de luu cac tep hinh.

    Tra ve:
        Danh sach duong dan cac tep hinh da luu.

    Ngoai le:
        BangRongError: Khi bang du lieu rong.
        ThieuCotError: Khi bang thieu cot can ve.
        CauHinhError: Khi khong doc duoc cau hinh.
        ValueError: Khi dpi trong cau hinh khong hop le.
    """
    cau_hinh = CauHinh.mac_dinh()
    dpi = cau_hinh.muc("bieu_do").get("dpi", 150)
    bo_ve = BieuDo(dpi=dpi)
    bo_ve.kiem_tra_dau_vao(df)

    thu_muc = Path(thu_muc_hinh)
    return [
        bo_ve.ve_diem_danh_gia_theo_tinh_trang(df, thu_muc),
        bo_ve.ve_ty_le_giao_tre_theo_thang(df, thu_muc),
        bo_ve.ve_so_don_hang_theo_thang(df, thu_muc),
    ]
=======
>>>>>>> main
from pathlib import Path
from typing import Any

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .lop_co_so import BangRongError, ThieuCotError
from .phan_tich import COT_BAT_BUOC, _chuan_bi_dac_trung, tong_hop

def _dinh_dang_truc(ax, tieu_de: str, nhan_x: str, nhan_y: str) -> None:
    """Chuan hoa nhan truc, luoi mo va vien khung cho bieu do."""
    ax.set_title(tieu_de, fontsize=12, fontweight="bold", pad=10)
    ax.set_xlabel(nhan_x, fontsize=10)
    ax.set_ylabel(nhan_y, fontsize=10)
    ax.grid(True, linestyle="--", alpha=0.4)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

def _lay_tham_so_hinh(cau_hinh: dict | None) -> tuple[int, tuple[float, float]]:
    """Doc tham so dpi va kich_thuoc tu cau hinh bieu do.

    Tham so:
        cau_hinh: tu dien cau hinh (co the None).

    Tra ve:
        Cap (dpi, (chieu_rong, chieu_cao)).
    """
    cfg = (cau_hinh or {}).get("bieu_do", cau_hinh or {})
    dpi = int(cfg.get("dpi", 150))
    kich_thuoc = cfg.get("kich_thuoc", [8, 5])
    return dpi, (float(kich_thuoc[0]), float(kich_thuoc[1]))


def _kiem_tra_dau_vao(df: pd.DataFrame) -> None:
    """Kiem tra bang rong va thieu cot bat buoc."""
    if df.empty:
        raise BangRongError("Bang du lieu dau vao rong.")
    thieu = [c for c in COT_BAT_BUOC if c not in df.columns]
    if thieu:
        raise ThieuCotError(f"Thieu cot bat buoc de ve bieu do: {thieu}")


def ve_bieu_do(
    df: pd.DataFrame,
    thu_muc_hinh: str | Path,
    dpi: int = 150,
    kich_thuoc: tuple[float, float] = (10, 6),
) -> list[Path]:
    """Dung va luu 4 bieu do PNG, khong goi plt.show()."""
    _kiem_tra_dau_vao(df)
    thu_muc = Path(thu_muc_hinh)
    thu_muc.mkdir(parents=True, exist_ok=True)

    du_lieu = _chuan_bi_dac_trung(df)
    bang_thang = tong_hop(df, ky="M")
    ds_tep: list[Path] = []

    # 1. Ty le giao tre theo thang
    fig, ax = plt.subplots(figsize=kich_thuoc)
    ax.plot(bang_thang["ky"], bang_thang["ty_le_giao_tre"] * 100, marker="o")
    ax.set_title("Ty le don giao tre theo thang (%)")
    ax.set_xlabel("Thang")
    ax.set_ylabel("Ty le giao tre (%)")
    ax.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    tep1 = thu_muc / "ty_le_giao_tre_theo_thang.png"
    fig.savefig(tep1, dpi=dpi)
    plt.close(fig)
    ds_tep.append(tep1)

    # 2. Diem danh gia trung binh / trung vi: dung hen vs giao tre
    nhom = du_lieu.groupby("giao_tre")["review_score"].agg(["mean", "median"])
    nhan = ["Dung hen" if not k else "Giao tre" for k in nhom.index]
    fig, ax = plt.subplots(figsize=kich_thuoc)
    x = range(len(nhan))
    ax.bar([i - 0.15 for i in x], nhom["mean"], width=0.3, label="Trung binh")
    ax.bar([i + 0.15 for i in x], nhom["median"], width=0.3, label="Trung vi")
    ax.set_xticks(list(x))
    ax.set_xticklabels(nhan)
    ax.set_ylim(0, 5.5)
    ax.set_title("Diem danh gia: Giao dung hen vs Giao tre")
    ax.set_ylabel("Diem danh gia (1-5)")
    ax.legend()
    fig.tight_layout()
    tep2 = thu_muc / "diem_danh_gia_dung_hen_va_tre.png"
    fig.savefig(tep2, dpi=dpi)
    plt.close(fig)
    ds_tep.append(tep2)

    # 3. Tuong quan thoi gian giao thuc te va diem danh gia
    fig, ax = plt.subplots(figsize=kich_thuoc)
    ax.scatter(
        du_lieu["thoi_gian_giao_ngay"],
        du_lieu["review_score"],
        alpha=0.3,
        s=15,
    )
    ax.set_title("Thoi gian giao thuc te va Diem danh gia")
    ax.set_xlabel("Thoi gian giao thuc te (ngay)")
    ax.set_ylabel("Diem danh gia")
    fig.tight_layout()
    tep3 = thu_muc / "tuong_quan_thoi_gian_va_diem.png"
    fig.savefig(tep3, dpi=dpi)
    plt.close(fig)
    ds_tep.append(tep3)

    # 4. Tang truong so don hang theo thang va ty le giao tre
    hop_le = bang_thang.dropna(subset=["tang_truong_so_don"])
    fig, ax1 = plt.subplots(figsize=kich_thuoc)
    ax1.bar(
        hop_le["ky"],
        hop_le["tang_truong_so_don"] * 100,
        alpha=0.6,
        label="Tang truong so don (%)",
    )
    ax1.set_xlabel("Thang")
    ax1.set_ylabel("Tang truong so don (%)")
    ax1.tick_params(axis="x", rotation=45)

    ax2 = ax1.twinx()
    ax2.plot(
        hop_le["ky"],
        hop_le["ty_le_giao_tre"] * 100,
        color="red",
        marker="o",
        label="Ty le giao tre (%)",
    )
    ax2.set_ylabel("Ty le giao tre (%)", color="red")
    ax1.set_title("Tang truong so don va Ty le giao tre theo thang")
    fig.tight_layout()
    tep4 = thu_muc / "tang_truong_don_va_ty_le_tre.png"
    fig.savefig(tep4, dpi=dpi)
    plt.close(fig)
    ds_tep.append(tep4)

    return ds_tep


class BieuDo:
    """Lop bao dong giai doan ve bieu do."""

    def __init__(self, cau_hinh: dict[str, Any] | None = None) -> None:
        self.cau_hinh = cau_hinh or {}

    def chay(self, df: pd.DataFrame, thu_muc_hinh: str | Path) -> list[Path]:
        """Ve va luu toan bo bieu do theo cau hinh."""
        dpi = int(self.cau_hinh.get("dpi", 150))
        kt = tuple(self.cau_hinh.get("kich_thuoc", [10, 6]))
        return ve_bieu_do(df, thu_muc_hinh=thu_muc_hinh, dpi=dpi, kich_thuoc=kt)
>>>>>>> 3f0a41564f0c3ba1b188b2c101a3c9633f6a1cad
