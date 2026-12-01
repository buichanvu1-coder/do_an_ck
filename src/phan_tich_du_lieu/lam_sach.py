"""Giai doan lam sach: xu ly thieu, trung, sai kieu va chuan hoa danh muc.

Lop BoLamSach se duoc bo sung o giai doan lap trinh loi.
"""
import pandas as pd


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach bang da hop nhat theo quy tac trong cau hinh.

    Khong sua bang dau vao; goi hai lan cho cung ket qua.

    Tham so:
        df: bang hop nhat tu nap_du_lieu.

    Tra ve:
        Bang moi da lam sach.

    Ngoai le:
        BangRongError: khi df khong co dong nao.
        ThieuCotError: khi df thieu cot bat buoc khai bao trong cau hinh.
    """
    raise NotImplementedError("lam_sach chua cai dat")


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Thong ke nhung gi lam_sach da thay doi, suy ra tu hai bang truoc va sau.

    Tham so:
        truoc: bang truoc khi lam sach.
        sau: bang sau khi lam sach.

    Tra ve:
        Dict dung 4 khoa: gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa.

    Ngoai le:
        BangRongError: khi mot trong hai bang khong co dong nao.
    """
    raise NotImplementedError("thong_ke_lam_sach chua cai dat")
