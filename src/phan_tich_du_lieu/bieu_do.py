"""Giai doan ve bieu do. Chi tep nay duoc ghi hinh ra dia.

Lop BieuDo se duoc bo sung o giai doan lap trinh loi.
"""

from pathlib import Path

import pandas as pd


def ve_bieu_do(df: pd.DataFrame, thu_muc_hinh: str | Path) -> list[Path]:
    """Dung va luu cac bieu do (PNG, dpi lay tu cau hinh), khong goi plt.show().

    Tham so:
        df: bang tong hop hoac bang sach can ve.
        thu_muc_hinh: thu muc dich de luu hinh (tuong doi, thuong la ket_qua/hinh).

    Tra ve:
        Danh sach duong dan cac tep hinh da luu.

    Ngoai le:
        BangRongError: khi df khong co dong nao.
        ThieuCotError: khi df thieu cot can de ve.
    """
    raise NotImplementedError("ve_bieu_do chua cai dat")
