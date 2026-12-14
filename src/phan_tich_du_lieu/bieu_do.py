<<<<<<< HEAD
"""Giai doan ve bieu do. Chi tep nay duoc ghi hinh ra dia."""
=======
"""Giai doan ve bieu do. Chi tep nay duoc ghi hinh ra dia.

Lop BieuDo se duoc bo sung o giai doan lap trinh loi.
"""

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