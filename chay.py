"""Diem vao dong lenh dieu phoi bon giai doan pipeline MTH10605.

Cach dung (chay tu thu muc goc kho):
    python chay.py --giai-doan nap
    python chay.py --giai-doan lam-sach
    python chay.py --giai-doan phan-tich
    python chay.py --giai-doan bieu-do
    python chay.py --giai-doan tat-ca
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
from pathlib import Path

os.environ.setdefault("MPLBACKEND", "Agg")
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from phan_tich_du_lieu import (  # noqa: E402
    lam_sach,
    nap_du_lieu,
    thong_ke_lam_sach,
    tong_hop,
    tra_loi_cau_hoi,
    ve_bieu_do,
)
from phan_tich_du_lieu.cau_hinh import CauHinh  # noqa: E402
from phan_tich_du_lieu.lop_co_so import LoiDoAn, QuyTrinh  # noqa: E402

CAC_GIAI_DOAN = ("nap", "lam-sach", "phan-tich", "bieu-do", "tat-ca")


def thiet_lap_nhat_ky(thu_muc_ket_qua: Path) -> None:
    """Cau hinh logging ghi ra man hinh va tep nhat_ky.log.

    Tham so:
        thu_muc_ket_qua: Thu muc ket qua, noi dat tep nhat_ky.log.

    Tra ve:
        Khong co.

    Ngoai le:
        Khong co.
    """
    thu_muc_ket_qua.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler(thu_muc_ket_qua / "nhat_ky.log", mode="a", encoding="utf-8"),
        ],
        force=True,
    )


def phan_tich_doi_so(argv: list[str] | None = None) -> argparse.Namespace:
    """Doc tham so dong lenh --giai-doan.

    Tham so:
        argv: Danh sach doi so; None thi lay tu dong lenh.

    Tra ve:
        Namespace co thuoc tinh giai_doan.

    Ngoai le:
        Khong co.
    """
    parser = argparse.ArgumentParser(
        description="Chay pipeline phan tich giao hang tre va diem danh gia Olist."
    )
    parser.add_argument(
        "--giai-doan",
        required=True,
        choices=CAC_GIAI_DOAN,
        help="Giai doan can chay: nap, lam-sach, phan-tich, bieu-do hoac tat-ca.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Chay giai doan duoc chon, bat loi cua do an va tra ma thoat.

    Tham so:
        argv: Danh sach doi so; None thi lay tu dong lenh.

    Tra ve:
        0 khi thanh cong, 1 khi co loi da biet (LoiDoAn, thieu tep, gia tri sai).

    Ngoai le:
        Khong co.
    """
    args = phan_tich_doi_so(argv)
    try:
        cau_hinh = CauHinh.mac_dinh()
        thiet_lap_nhat_ky(cau_hinh.thu_muc_ket_qua)
        logger = logging.getLogger("chay")
        logger.info("Chay giai doan: %s", args.giai_doan)
        quy_trinh = QuyTrinh(
            cau_hinh,
            nap_du_lieu,
            lam_sach,
            thong_ke_lam_sach,
            tong_hop,
            tra_loi_cau_hoi,
            ve_bieu_do,
        )
        quy_trinh.chay(args.giai_doan)
    except (LoiDoAn, FileNotFoundError, ValueError) as loi:
        logging.getLogger("chay").error("%s", loi)
        return 1
    sys.stdout.write("[xong]\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())