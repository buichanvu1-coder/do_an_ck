"""Giai doan ve bieu do. Chi tep nay duoc ghi hinh ra dia.
"""
from pathlib import Path

import matplotlib
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError, ThieuCotError

matplotlib.use("Agg")
import matplotlib.pyplot as plt


class BieuDo:
    """Tao bieu do cho cau hoi phan tich cua du an."""

    COT_CAN_VE = (
        "order_id",
        "review_score",
        "order_purchase_timestamp",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    )

    def __init__(self, dpi: int = 150, nguong_don_toi_thieu: int = 1) -> None:
        """Khoi tao lop ve bieu do.

        Tham so:
            dpi: Do phan giai khi luu hinh.
            nguong_don_toi_thieu: So don duy nhat toi thieu de hien mot thang.

        Tra ve:
            Khong co.

        Ngoai le:
            ValueError: Khi dpi duoi 150 hoac nguong don khong hop le.
        """
        if isinstance(dpi, bool) or not isinstance(dpi, int) or dpi < 150:
            raise ValueError("dpi phai la so nguyen tu 150 tro len.")
        if (
            isinstance(nguong_don_toi_thieu, bool)
            or not isinstance(nguong_don_toi_thieu, int)
            or nguong_don_toi_thieu < 1
        ):
            raise ValueError("nguong_don_toi_thieu phai la so nguyen duong.")
        self.dpi = dpi
        self.nguong_don_toi_thieu = nguong_don_toi_thieu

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
            Ban sao co them cot tinh_trang_giao va so_ngay_tre.

        Ngoai le:
            BangRongError: Khi khong con dong co du ngay giao.
        """
        self.kiem_tra_dau_vao(df)

        ngay_giao = pd.to_datetime(
            df["order_delivered_customer_date"],
            errors="coerce",
        ).dt.normalize()
        ngay_du_kien = pd.to_datetime(
            df["order_estimated_delivery_date"],
            errors="coerce",
        ).dt.normalize()
        hop_le = ngay_giao.notna() & ngay_du_kien.notna()
        bang = df.loc[hop_le].copy()

        if bang.empty:
            raise BangRongError("Khong co dong hop le de xac dinh tinh trang giao.")

        bang["so_ngay_tre"] = (
            ngay_giao.loc[hop_le] - ngay_du_kien.loc[hop_le]
        ).dt.days.clip(lower=0)
        bang["tinh_trang_giao"] = "Dung han"
        bang.loc[bang["so_ngay_tre"].gt(0), "tinh_trang_giao"] = "Tre"
        return bang

    def ve_diem_danh_gia_theo_tinh_trang(
        self,
        df: pd.DataFrame,
        thu_muc_hinh: str | Path,
    ) -> Path:
        """Ve diem trung binh va trung vi theo tinh trang giao hang.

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
        diem = (
            bang.dropna(subset=["review_score"])
            .groupby("tinh_trang_giao")["review_score"]
            .agg(["mean", "median"])
            .rename(columns={"mean": "Trung binh", "median": "Trung vi"})
            .reindex(["Dung han", "Tre"])
        )

        if diem["Trung binh"].notna().sum() == 0:
            raise BangRongError("Khong co diem danh gia hop le de ve.")

        fig, truc = plt.subplots(figsize=(8, 5))
        diem.plot(
            kind="bar",
            ax=truc,
            color=["#4C78A8", "#F58518"],
        )
        truc.set_title("Diem danh gia theo tinh trang giao")
        truc.set_xlabel("Tinh trang giao")
        truc.set_ylabel("Diem danh gia (thang 1-5)")
        truc.set_ylim(0, 5)
        truc.legend(title="Chi so")
        truc.tick_params(axis="x", rotation=0)

        thu_muc = Path(thu_muc_hinh)
        thu_muc.mkdir(parents=True, exist_ok=True)
        tep = thu_muc / "diem_trung_binh_theo_tinh_trang_giao.png"
        fig.tight_layout()
        fig.savefig(tep, dpi=self.dpi)
        plt.close(fig)
        return tep

    def _tinh_ty_le_tre_theo_thang(self, df: pd.DataFrame) -> pd.Series:
        """Tinh ty le tre theo thang, moi ma don chi dem mot lan.

        Tham so:
            df: Bang du lieu da lam sach.

        Tra ve:
            Ty le phan tram cua cac thang du so don.

        Ngoai le:
            BangRongError: Khi khong co thang hop le du so don.
            ThieuCotError: Khi thieu cot can cho bieu do.
        """
        bang = self._tao_nhom_giao(df)
        bang["ngay_dat_hang"] = pd.to_datetime(
            bang["order_purchase_timestamp"],
            errors="coerce",
        )
        bang = bang.dropna(subset=["order_id", "ngay_dat_hang"])
        bang = bang.drop_duplicates(subset=["order_id"]).copy()
        if bang.empty:
            raise BangRongError("Khong co don hang hoac ngay dat hang hop le de ve.")

        bang["don_tre"] = bang["tinh_trang_giao"].eq("Tre")
        thong_ke = bang.groupby(bang["ngay_dat_hang"].dt.to_period("M")).agg(
            so_don=("order_id", "nunique"),
            ty_le_tre=("don_tre", "mean"),
        )
        ty_le = thong_ke.loc[
            thong_ke["so_don"] >= self.nguong_don_toi_thieu,
            "ty_le_tre",
        ].mul(100)
        if ty_le.empty:
            raise BangRongError("Khong co thang du so don de ve ty le giao tre.")
        return ty_le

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
        ty_le_tre = self._tinh_ty_le_tre_theo_thang(df)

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

    def ve_so_don_theo_nhom_ngay_tre(
        self,
        df: pd.DataFrame,
        thu_muc_hinh: str | Path,
    ) -> Path:
        """Ve so don hang theo nhom so ngay giao tre.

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
        nhan = ["Dung han", "Tre 1-3 ngay", "Tre 4-7 ngay", "Tre tren 7 ngay"]
        bang["nhom_ngay_tre"] = pd.cut(
            bang["so_ngay_tre"],
            bins=[-1, 0, 3, 7, float("inf")],
            labels=nhan,
        )
        so_don = (
            bang.groupby("nhom_ngay_tre", observed=False)["order_id"]
            .nunique()
            .reindex(nhan, fill_value=0)
        )

        fig, truc = plt.subplots(figsize=(9, 5))
        truc.bar(
            so_don.index.astype(str),
            so_don.to_numpy(),
            color=["#4C78A8", "#F58518", "#E45756", "#B279A2"],
        )
        truc.set_title("So don hang theo nhom so ngay tre")
        truc.set_xlabel("Nhom so ngay tre")
        truc.set_ylabel("So don hang")
        truc.tick_params(axis="x", rotation=20)
        truc.grid(axis="y", alpha=0.3)

        thu_muc = Path(thu_muc_hinh)
        thu_muc.mkdir(parents=True, exist_ok=True)
        tep = thu_muc / "so_don_theo_nhom_ngay_tre.png"
        fig.tight_layout()
        fig.savefig(tep, dpi=self.dpi)
        plt.close(fig)
        return tep

    def ve_ty_le_tre_theo_bang(
        self,
        df: pd.DataFrame,
        thu_muc_hinh: str | Path,
    ) -> Path:
        """Ve ty le giao tre theo bang cua khach hang.

        Tham so:
            df: Bang du lieu da lam sach co cot customer_state.
            thu_muc_hinh: Thu muc luu tep PNG.

        Tra ve:
            Duong dan tep bieu do da luu.

        Ngoai le:
            BangRongError: Khi khong con don hang co bang hop le.
            ThieuCotError: Khi bang thieu cot can ve.
        """
        bang = self._tao_nhom_giao(df)
        if "customer_state" not in bang.columns:
            raise ThieuCotError("Bang du lieu thieu cot customer_state.")

        bang["customer_state"] = (
            bang["customer_state"].astype("string").str.strip().str.upper()
        )
        bang = bang.dropna(subset=["customer_state", "order_id"])
        bang = bang.loc[bang["customer_state"].ne("")]
        bang = bang.drop_duplicates(subset=["order_id"])
        if bang.empty:
            raise BangRongError("Khong co don hang co bang hop le de ve.")

        bang["don_tre"] = bang["so_ngay_tre"].gt(0)
        ty_le = (
            bang.groupby("customer_state")["don_tre"]
            .mean()
            .mul(100)
            .sort_values()
        )

        fig, truc = plt.subplots(figsize=(10, max(5, len(ty_le) * 0.35)))
        truc.barh(ty_le.index.astype(str), ty_le.to_numpy(), color="#F58518")
        truc.set_title("Ty le don giao tre theo bang khach hang")
        truc.set_xlabel("Ty le don giao tre (%)")
        truc.set_ylabel("Bang khach hang")
        truc.set_xlim(0, min(100, max(10, ty_le.max() * 1.15)))
        truc.grid(axis="x", alpha=0.3)

        thu_muc = Path(thu_muc_hinh)
        thu_muc.mkdir(parents=True, exist_ok=True)
        tep = thu_muc / "ty_le_giao_tre_theo_bang.png"
        fig.tight_layout()
        fig.savefig(tep, dpi=self.dpi)
        plt.close(fig)
        return tep


def ve_bieu_do(df: pd.DataFrame, thu_muc_hinh: str | Path) -> list[Path]:
    """Ve va luu nam bieu do PNG, khong goi plt.show().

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
    nguong_don = cau_hinh.muc("phan_tich").get("nguong_don_toi_thieu", 1)
    bo_ve = BieuDo(dpi=dpi, nguong_don_toi_thieu=nguong_don)
    bo_ve.kiem_tra_dau_vao(df)
    if "customer_state" not in df.columns:
        raise ThieuCotError("Bang du lieu thieu cot customer_state.")

    thu_muc = Path(thu_muc_hinh)
    return [
        bo_ve.ve_diem_danh_gia_theo_tinh_trang(df, thu_muc),
        bo_ve.ve_ty_le_giao_tre_theo_thang(df, thu_muc),
        bo_ve.ve_so_don_hang_theo_thang(df, thu_muc),
        bo_ve.ve_so_don_theo_nhom_ngay_tre(df, thu_muc),
        bo_ve.ve_ty_le_tre_theo_bang(df, thu_muc),
    ]
