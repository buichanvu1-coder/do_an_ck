"""Giai doan ve bieu do. Chi tep nay duoc ghi hinh ra dia.
"""
from pathlib import Path

import matplotlib
import pandas as pd

from .cau_hinh import CauHinh
from .lop_co_so import BangRongError, CauHinhError, ThieuCotError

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

    def __init__(
        self,
        dpi: int = 150,
        nguong_don_toi_thieu: int = 1,
        cau_hinh_bieu_do: dict[str, object] | None = None,
    ) -> None:
        """Khoi tao lop ve bieu do.

        Tham so:
            dpi: Do phan giai khi luu hinh.
            nguong_don_toi_thieu: So don duy nhat toi thieu de hien mot thang.
            cau_hinh_bieu_do: Mau, kich thuoc va ten anh trong YAML.

        Tra ve:
            Khong co.

        Ngoai le:
            ValueError: Khi dpi duoi 150 hoac nguong don khong hop le.
            CauHinhError: Khi mau, kich thuoc hoac ten anh trong YAML sai.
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
        cfg = (
            CauHinh.mac_dinh().muc("bieu_do")
            if cau_hinh_bieu_do is None else cau_hinh_bieu_do
        )
        kich_thuoc = cfg.get("kich_thuoc")
        mau = cfg.get("mau")
        ten_tep = cfg.get("ten_tep")
        if (
            not isinstance(kich_thuoc, list)
            or len(kich_thuoc) != 2
            or any(isinstance(x, bool) or not isinstance(x, (int, float)) or x <= 0
                   for x in kich_thuoc)
        ):
            raise CauHinhError("bieu_do.kich_thuoc phai gom hai so duong.")
        if not isinstance(mau, dict) or not all(
            isinstance(mau.get(khoa), str) for khoa in ("chinh", "phu", "trung_tinh")
        ):
            raise CauHinhError("Muc bieu_do.mau thieu mau bat buoc.")
        if not isinstance(ten_tep, dict) or not all(
            isinstance(ten_tep.get(khoa), str)
            and Path(ten_tep[khoa]).name == ten_tep[khoa]
            and Path(ten_tep[khoa]).suffix.lower() == ".png"
            for khoa in ("diem", "ty_le_thang", "tang_truong", "tuong_quan", "ty_le_bang")
        ):
            raise CauHinhError("Muc bieu_do.ten_tep thieu ten anh PNG hop le.")
        self.kich_thuoc = tuple(kich_thuoc)
        self.mau = mau
        self.ten_tep = ten_tep

    def _luu(self, fig: plt.Figure, thu_muc_hinh: str | Path, ten_tep: str) -> Path:
        """Luu bieu do PNG va dong Figure ke ca khi luu that bai.

        Tham so:
            fig: Figure can luu.
            thu_muc_hinh: Thu muc chua anh.
            ten_tep: Ten tep PNG.

        Tra ve:
            Duong dan anh da luu.

        Ngoai le:
            OSError: Khi khong tao duoc thu muc hoac khong ghi duoc anh.
        """
        thu_muc = Path(thu_muc_hinh)
        try:
            thu_muc.mkdir(parents=True, exist_ok=True)
            tep = thu_muc / ten_tep
            fig.tight_layout()
            fig.savefig(tep, dpi=self.dpi)
            return tep
        finally:
            plt.close(fig)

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

        fig, truc = plt.subplots(figsize=self.kich_thuoc)
        diem.plot(
            kind="bar",
            ax=truc,
            color=[self.mau["chinh"], self.mau["phu"]],
        )
        truc.set_title("Diem danh gia theo tinh trang giao")
        truc.set_xlabel("Tinh trang giao")
        truc.set_ylabel("Diem danh gia (thang 1-5)")
        truc.set_ylim(0, 5)
        truc.legend(title="Chi so")
        truc.tick_params(axis="x", rotation=0)

        return self._luu(fig, thu_muc_hinh, self.ten_tep["diem"])

    def _thong_ke_theo_thang(self, df: pd.DataFrame) -> pd.DataFrame:
        """Dem don duy nhat va don tre theo chuoi thang lien tuc.

        Tham so:
            df: Bang da lam sach co ngay mua va ngay giao.

        Tra ve:
            Bang theo thang, gom so_don, so_don_tre va ty_le_tre.

        Ngoai le:
            BangRongError: Khi khong co don co ngay mua hop le.
            ThieuCotError: Khi thieu cot can thiet.
        """
        bang = self._tao_nhom_giao(df)
        bang["ngay_dat_hang"] = pd.to_datetime(
            bang["order_purchase_timestamp"], errors="coerce"
        )
        bang = bang.dropna(subset=["order_id", "ngay_dat_hang"])
        bang = bang.drop_duplicates(subset=["order_id"]).copy()
        if bang.empty:
            raise BangRongError("Khong co don hang hoac ngay dat hang hop le de ve.")

        bang["don_tre"] = bang["so_ngay_tre"].gt(0)
        thong_ke = bang.groupby(bang["ngay_dat_hang"].dt.to_period("M")).agg(
            so_don=("order_id", "nunique"),
            so_don_tre=("don_tre", "sum"),
        )
        cac_thang = pd.period_range(thong_ke.index.min(), thong_ke.index.max(), freq="M")
        thong_ke = thong_ke.reindex(cac_thang, fill_value=0)
        thong_ke["ty_le_tre"] = (
            thong_ke["so_don_tre"]
            .div(thong_ke["so_don"].replace(0, float("nan")))
            .mul(100)
        )
        return thong_ke

    def _tinh_ty_le_tre_theo_thang(self, df: pd.DataFrame) -> pd.Series:
        """Tra ve ty le tre, de trong cac thang khong du so don.

        Tham so:
            df: Bang da lam sach can thong ke.

        Tra ve:
            Series ty le tre theo chuoi thang lien tuc.

        Ngoai le:
            BangRongError: Khi khong co thang nao du so don.
            ThieuCotError: Khi thieu cot can thiet.
        """
        thong_ke = self._thong_ke_theo_thang(df)
        ty_le = thong_ke["ty_le_tre"].where(
            thong_ke["so_don"] >= self.nguong_don_toi_thieu
        )
        if ty_le.notna().sum() == 0:
            raise BangRongError("Khong co thang du so don de ve ty le giao tre.")
        return ty_le

    def _tinh_tang_truong_va_ty_le_tre(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tinh tang truong theo thang lien ke va ty le tre.

        Tham so:
            df: Bang da lam sach can thong ke.

        Tra ve:
            Bang so don, tang truong va ty le tre theo chuoi thang.

        Ngoai le:
            BangRongError: Khi khong co thang nao du so don.
            ThieuCotError: Khi thieu cot can thiet.
        """
        thong_ke = self._thong_ke_theo_thang(df)
        so_don_thang_truoc = thong_ke["so_don"].shift(1).replace(0, float("nan"))
        thong_ke["tang_truong"] = (
            thong_ke["so_don"].div(so_don_thang_truoc).sub(1).mul(100)
        ).where(so_don_thang_truoc >= self.nguong_don_toi_thieu)
        du_don = thong_ke["so_don"] >= self.nguong_don_toi_thieu
        if not du_don.any():
            raise BangRongError("Khong co thang du so don de ve tang truong.")
        thong_ke.loc[~du_don, ["ty_le_tre", "tang_truong"]] = float("nan")
        return thong_ke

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

        fig, truc = plt.subplots(figsize=self.kich_thuoc)
        truc.plot(
            ty_le_tre.index.to_timestamp(),
            ty_le_tre.to_numpy(),
            marker="o",
            color=self.mau["phu"],
        )
        truc.set_title("Ty le don giao tre theo thang dat hang")
        truc.set_xlabel("Thang dat hang")
        truc.set_ylabel("Don giao tre (%)")
        truc.set_ylim(0, 100)
        truc.tick_params(axis="x", rotation=45)
        truc.grid(axis="y", alpha=0.3)

        return self._luu(fig, thu_muc_hinh, self.ten_tep["ty_le_thang"])

    def ve_tang_truong_don_va_ty_le_tre(
        self, df: pd.DataFrame, thu_muc_hinh: str | Path
    ) -> Path:
        """Ve tang truong so don va ty le tre tren hai bieu do con.

        Tham so:
            df: Bang du lieu da lam sach.
            thu_muc_hinh: Thu muc luu tep PNG.

        Tra ve:
            Duong dan tep bieu do da luu.

        Ngoai le:
            BangRongError: Khi khong co thang du so don.
            ThieuCotError: Khi thieu cot can thiet.
        """
        thong_ke = self._tinh_tang_truong_va_ty_le_tre(df)
        fig, (truc_tang, truc_tre) = plt.subplots(
            2, 1, figsize=self.kich_thuoc, sharex=True
        )
        moc_thang = thong_ke.index.to_timestamp()
        truc_tang.plot(
            moc_thang, thong_ke["tang_truong"], marker="o", color=self.mau["chinh"]
        )
        truc_tang.axhline(0, color=self.mau["trung_tinh"], linewidth=1)
        truc_tang.set_title("Tang truong don giao va ty le tre theo thang")
        truc_tang.set_ylabel("Tang truong don (%)")
        truc_tang.grid(axis="y", alpha=0.3)

        truc_tre.plot(
            moc_thang, thong_ke["ty_le_tre"], marker="o", color=self.mau["phu"]
        )
        truc_tre.set_xlabel("Thang dat hang")
        truc_tre.set_ylabel("Don giao tre (%)")
        truc_tre.set_ylim(0, 100)
        truc_tre.tick_params(axis="x", rotation=45)
        truc_tre.grid(axis="y", alpha=0.3)
        return self._luu(fig, thu_muc_hinh, self.ten_tep["tang_truong"])

    def ve_tuong_quan_thoi_gian_va_diem(
        self, df: pd.DataFrame, thu_muc_hinh: str | Path
    ) -> Path:
        """Ve diem trung binh theo so ngay tre va he so tuong quan Pearson.

        Tham so:
            df: Bang du lieu da lam sach.
            thu_muc_hinh: Thu muc luu tep PNG.

        Tra ve:
            Duong dan tep bieu do da luu.

        Ngoai le:
            BangRongError: Khi khong co don co so ngay tre va diem hop le.
            ThieuCotError: Khi thieu cot can thiet.
        """
        bang = self._tao_nhom_giao(df)
        bang["review_score"] = pd.to_numeric(bang["review_score"], errors="coerce")
        bang = bang.dropna(subset=["order_id", "review_score"])
        bang = bang.loc[bang["review_score"].between(1, 5)]
        bang = bang.drop_duplicates(subset=["order_id"])
        if bang.empty:
            raise BangRongError("Khong co diem va so ngay tre hop le de ve.")

        theo_ngay = bang.groupby("so_ngay_tre").agg(
            diem_trung_binh=("review_score", "mean"),
            so_don=("order_id", "nunique"),
        )
        he_so = float("nan")
        if bang["so_ngay_tre"].nunique() > 1 and bang["review_score"].nunique() > 1:
            he_so = bang["so_ngay_tre"].corr(bang["review_score"])

        fig, truc = plt.subplots(figsize=self.kich_thuoc)
        kich_co = 20 + 180 * theo_ngay["so_don"] / theo_ngay["so_don"].max()
        truc.scatter(
            theo_ngay.index, theo_ngay["diem_trung_binh"],
            s=kich_co, color=self.mau["chinh"], alpha=0.7,
        )
        tieu_de = "Diem danh gia theo so ngay giao tre"
        if pd.notna(he_so):
            tieu_de += f" (r={he_so:.2f})"
        truc.set_title(tieu_de)
        truc.set_xlabel("So ngay giao tre")
        truc.set_ylabel("Diem danh gia trung binh (1-5)")
        truc.set_ylim(1, 5)
        truc.grid(alpha=0.3)
        return self._luu(fig, thu_muc_hinh, self.ten_tep["tuong_quan"])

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

        chieu_cao = max(self.kich_thuoc[1], len(ty_le) * 0.35)
        fig, truc = plt.subplots(figsize=(self.kich_thuoc[0], chieu_cao))
        truc.barh(ty_le.index.astype(str), ty_le.to_numpy(), color=self.mau["phu"])
        truc.set_title("Ty le don giao tre theo bang khach hang")
        truc.set_xlabel("Ty le don giao tre (%)")
        truc.set_ylabel("Bang khach hang")
        truc.set_xlim(0, min(100, max(10, ty_le.max() * 1.15)))
        truc.grid(axis="x", alpha=0.3)

        return self._luu(fig, thu_muc_hinh, self.ten_tep["ty_le_bang"])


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
    cfg_bieu_do = cau_hinh.muc("bieu_do")
    dpi = cfg_bieu_do.get("dpi", 150)
    nguong_don = cfg_bieu_do.get("nguong_don_toi_thieu", 1)
    bo_ve = BieuDo(
        dpi=dpi, nguong_don_toi_thieu=nguong_don,
        cau_hinh_bieu_do=cfg_bieu_do,
    )
    bo_ve.kiem_tra_dau_vao(df)
    if "customer_state" not in df.columns:
        raise ThieuCotError("Bang du lieu thieu cot customer_state.")

    thu_muc = Path(thu_muc_hinh)
    return [
        bo_ve.ve_diem_danh_gia_theo_tinh_trang(df, thu_muc),
        bo_ve.ve_ty_le_giao_tre_theo_thang(df, thu_muc),
        bo_ve.ve_tang_truong_don_va_ty_le_tre(df, thu_muc),
        bo_ve.ve_tuong_quan_thoi_gian_va_diem(df, thu_muc),
        bo_ve.ve_ty_le_tre_theo_bang(df, thu_muc),
    ]
