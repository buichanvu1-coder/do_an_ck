"""Giai doan phan tich: tong hop va tra loi cau hoi bang so.

Lop PhanTich se duoc bo sung o giai doan lap trinh loi.
"""

from typing import Any

import pandas as pd


def tong_hop(df: pd.DataFrame) -> pd.DataFrame:
    """Tong hop bang sach theo cac ky va chi so khai bao trong cau hinh.

    Tham so:
        df: bang da lam sach.

    Tra ve:
        Bang tong hop, moi dong la mot ky (thang hoac quy).

    Ngoai le:
        BangRongError: khi df khong co dong nao.
        ThieuCotError: khi df thieu cot can de tong hop.
    """
    raise NotImplementedError("tong_hop chua cai dat")


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, Any]:
    """Tra loi cau hoi nghien cuu bang cac con so (he so tuong quan, ty le, ...).

    Tham so:
        df: bang da lam sach.

    Tra ve:
        Dict ten chi so -> gia tri, dung de ghi vao tom_tat.json.

    Ngoai le:
        BangRongError: khi df khong co dong nao.
        ThieuCotError: khi df thieu cot can de tinh.
    """
    raise NotImplementedError("tra_loi_cau_hoi chua cai dat")
