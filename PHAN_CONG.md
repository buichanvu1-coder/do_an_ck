# Phân công công việc – Nhóm 6, lớp 24TTH

Đề tài: **Phân tích giao hàng trễ và điểm đánh giá trên dữ liệu Olist** – môn MTH10605 (Python cho Khoa học Dữ liệu).

Số commit khớp với lịch sử Git (`git shortlog -sn`, tổng **101 commit** cá nhân trên toàn dự án).

## 1. Bảng phân công

| Thành viên | MSSV | Mô-đun và lớp phụ trách | Công việc | Tổng commit cá nhân |
|---|---|---|---|---:|
| Bùi Chấn Vũ *(trưởng kỹ thuật)* | 24110274 | `cau_hinh.py` (`CauHinh`), `lop_co_so.py` (`LoiDoAn` và 4 lớp con, `BoNap`, `QuyTrinh`), `chay.py`; mục `chung` và `khao_sat` của `cau_hinh.yaml` | Thiết kế khung dự án và cấu hình, hệ thống ngoại lệ, điều phối pipeline bốn giai đoạn, khảo sát ban đầu, tài liệu (`README.md`, từ điển dữ liệu), tổng hợp `BAO_CAO.md` và slide thuyết trình | **39** *(35 `Bui Chan Vu` + 4 `buichanvu1-coder`)* |
| Phạm Ngọc Hải | 24110153 | `nap.py` (`NapCsv`, `NapJson`, `GhepBang`, `TrinhNap`), `bieu_do.py` (`BieuDo`), `test_nap.py`, `test_bieu_do.py`; mục `nap` và `bieu_do` của YAML | Nạp và ghép ba nguồn dữ liệu, kiểm tra SHA-256, dựng năm biểu đồ PNG, kiểm thử (30 ca) | **33** *(`PhamNgocHai240306`)* |
| Lường Thị Hoài Linh | 24110195 | `lam_sach.py` (`BoLamSach`), `test_lam_sach.py`; mục `lam_sach` của YAML | Làm sạch dữ liệu (ép kiểu, khử trùng, lọc hợp lệ), `thong_ke_lam_sach`, kiểm thử (17 ca) | **16** *(15 `Luong Thi Hoai Linh` + 1 `Lường Hoài Linh`)* |
| Ngô Nguyễn Huy Khương | 24110191 | `phan_tich.py` (`PhanTich`), `test_phan_tich.py`; mục `phan_tich` của YAML | Tổng hợp theo kỳ (tháng/quý), tính chỉ số và hệ số tương quan, kiểm thử (13 ca) | **13** *(`huykhuong2345`)* |

Tổng số ca kiểm thử tự động toàn dự án: **60 ca** (`30 + 17 + 13`), chạy trên môi trường thống nhất **Python 3.13.17 / pytest 9.2.0** (`60 passed in 2.45s`).

## 2. Tiến độ theo tuần

Thống kê số commit theo lịch sử Git toàn dự án (từ 23/11/2026 đến 20/12/2026):

| Tuần | Bùi Chấn Vũ | Phạm Ngọc Hải | Lường Thị Hoài Linh | Ngô Nguyễn Huy Khương | Tổng |
|---|---:|---:|---:|---:|---:|
| **Tuần 1** (23–29/11/2026) | 0 | 0 | 0 | 0 | **0** |
| **Tuần 2** (30/11–06/12/2026) | 4 | 0 | 1 | 0 | **5** |
| **Tuần 3** (07–13/12/2026) | 11 | 18 | 11 | 7 | **47** |
| **Tuần 4** (14–20/12/2026) | 19 | 13 | 3 | 4 | **39** |

*Lưu ý: Bảng trên chỉ thống kê commit trên nhánh chính của từng tác giả trong khoảng ngày tương ứng (chưa tính các commit hợp nhất nhánh hoặc lệch múi giờ nếu có).*

### Tóm tắt công việc theo tuần

* **Tuần 2 (30/11–06/12/2026):** Khởi tạo kho mã nguồn, cấu hình ban đầu (`cau_hinh.py`, `cau_hinh.yaml`), khung lớp cơ sở và ngoại lệ (`lop_co_so.py`).
* **Tuần 3 (07–13/12/2026):** Triển khai song song bốn mô-đun cốt lõi (`nap.py`, `lam_sach.py`, `phan_tich.py`, `bieu_do.py`), hoàn thiện xử lý dữ liệu thiếu ngày, kiểm thử đếm đơn duy nhất, tổng hợp quý và ngưỡng đơn.
* **Tuần 4 (14–20/12/2026):** Hoàn thiện phương thức tổng hợp và trả lời câu hỏi, chuẩn hóa cấu hình YAML, giải quyết xung đột khi hợp nhất mã nguồn, chạy kiểm thử tích hợp toàn dự án và hoàn thiện báo cáo / slide.

## 3. Phần báo cáo do từng người viết

| Phần báo cáo | Người phụ trách | Nội dung |
|---|---|---|
| Phần A và tổng hợp `BAO_CAO.md` | Bùi Chấn Vũ | Thiết kế lớp (`BoNap`, `QuyTrinh`, hệ thống ngoại lệ `LoiDoAn`), cấu hình YAML, tái lập kết quả, tổng hợp báo cáo và slide |
| Phần B | Phạm Ngọc Hải | Nạp dữ liệu, biểu đồ và diễn giải năm biểu đồ (Hình 4–8 trong báo cáo), kiểm chứng phần B |
| Phần C | Lường Thị Hoài Linh | Dữ liệu, ý nghĩa cột, làm sạch và kiểm chứng `lam_sach` |
| Phần D | Ngô Nguyễn Huy Khương | Thiết kế `PhanTich`, tổng hợp theo kỳ, kiểm chứng phần D |

## 4. Công cụ AI hỗ trợ

Nhóm dùng Gemini và Claude (Anthropic) để đề xuất dàn ý và bản nháp mã nguồn, lên kế hoạch đề tài và chỉnh câu chữ cho nội dung báo cáo. Nhóm đọc, chỉnh sửa và chạy lại mã trước khi đưa vào kho; mọi số liệu trong báo cáo lấy từ `ket_qua/tom_tat.json` do pipeline tự sinh ra, không do AI cung cấp. Mỗi thành viên chịu trách nhiệm và giải thích được phần mã đứng tên mình.

## 5. Cách kiểm tra lại số commit

```bash
git shortlog -sn                              # tổng commit theo từng tài khoản
git log --author="<tài khoản>" --since="2026-12-07" --until="2026-12-13" --oneline | wc -l   # commit theo tuần