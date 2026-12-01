"""Giai doan nap: doc cac nguon tho va hop nhat thanh mot bang.

Cac lop NapCsv, NapJson, GhepBang, TrinhNap se duoc bo sung o giai doan lap trinh loi.
"""
from pathlib import Path

import pandas as pd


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
