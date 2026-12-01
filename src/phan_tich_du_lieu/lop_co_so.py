"""Lop co so dung chung cua chuong trinh.

Hien chi co cac ngoai le rieng. Giai doan lap trinh loi se bo sung BoNap (ABC)
va QuyTrinh vao tep nay.
"""


class LoiDoAn(Exception):
    """Ngoai le goc cua do an; chay.py bat lop nay de in thong bao gon."""


class ThieuCotError(LoiDoAn):
    """Bang thieu mot hoac nhieu cot bat buoc (cot khoa, cot phan tich...)."""


class KhoaTrungError(LoiDoAn):
    """Khoa o bang phai bi trung, hoac phep ghep lam so dong tang ngoai du kien."""



class BangRongError(LoiDoAn):
    """Bang dau vao khong co dong nao, hoac tro nen rong sau khi loc."""
