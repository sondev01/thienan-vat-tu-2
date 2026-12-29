#!/usr/bin/env python3
"""Kiểm tra lịch điều động, hạn kiểm định và bảo dưỡng thiết bị.

python theo_doi_thiet_bi.py thiet_bi.csv --dieu-dong dieu_dong.csv --truoc 30 -o thiet_bi.xlsx
thiet_bi.csv : ma_tb, ten, can_kiem_dinh (co/khong/chua_ro), han_kiem_dinh, han_bao_duong, nguoi_van_hanh
dieu_dong.csv: ma_tb, cong_trinh, tu_ngay, den_ngay   (tính cả hai ngày đầu và cuối)
--truoc: báo trước bao nhiêu ngày
"""
import argparse
import datetime as dt
import re

from openpyxl import Workbook

from xlsx_chung import (NEN_CANH_BAO, NEN_NHAP, LoiDuLieu, an_toan, chay, chu, chuan_hoa, doc_bang, ghi_canh_bao, ghi_hang,
                        hang_tieu_de, luu, ngay, tieu_de, trang_in)


def trung_lich(lich):
    """lich: [(từ, đến, công trình)] -> các cặp chồng ngày."""
    ds = sorted(lich)
    return [(x, y) for i, x in enumerate(ds) for y in ds[i + 1:] if y[0] <= x[1]]


def trang_thai(han, hom_nay, truoc):
    if han is None:
        return "Chưa có ngày"
    con = (han - hom_nay).days
    return f"QUÁ HẠN {-con} ngày" if con < 0 else f"Còn {con} ngày" if con <= truoc else "Còn hạn"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("thiet_bi")
    p.add_argument("--dieu-dong")
    p.add_argument("--truoc", type=int, default=30)
    p.add_argument("--hom-nay", "--ngay", default=dt.date.today().isoformat())
    p.add_argument("-o", "--ra", default="thiet_bi.xlsx")
    a = p.parse_args()
    nay, tb, lich, cb = ngay(a.hom_nay, "--hom-nay"), {}, {}, []
    for d in doc_bang(a.thiet_bi, ["ma_tb", "ten", "can_kiem_dinh", "han_kiem_dinh", "han_bao_duong"]):
        m, kd = chu(d, "ma_tb"), chuan_hoa(d["can_kiem_dinh"]) or "chua_ro"
        if not m or m in tb:
            raise LoiDuLieu(f"Dòng {d['_hang']}: mã thiết bị trống hoặc bị lặp ({m})")
        if kd not in ("co", "khong", "chua_ro"):
            raise LoiDuLieu(f"Dòng {d['_hang']}: can_kiem_dinh phải là co, khong hoặc chua_ro")
        han = [ngay(d[c], f"Dòng {d['_hang']} {c}") if chu(d, c) else None for c in ("han_kiem_dinh", "han_bao_duong")]
        tb[m] = (chu(d, "ten"), kd, *han, chu(d, "nguoi_van_hanh"))
    for d in doc_bang(a.dieu_dong, ["ma_tb", "cong_trinh", "tu_ngay", "den_ngay"]) if a.dieu_dong else []:
        m, tu, den = chu(d, "ma_tb"), ngay(d["tu_ngay"], f"Dòng {d['_hang']}"), ngay(d["den_ngay"], f"Dòng {d['_hang']}")
        if m not in tb:
            raise LoiDuLieu(f"Điều động dòng {d['_hang']}: không có thiết bị {m} trong danh sách")
        if den < tu:
            raise LoiDuLieu(f"Điều động dòng {d['_hang']}: den_ngay trước tu_ngay")
        lich.setdefault(m, []).append((tu, den, chu(d, "cong_trinh")))

    wb = Workbook()
    ws, dd = wb.active, wb.create_sheet("Điều động")
    ws.title = "Tình trạng"
    cot = ["Mã", "Thiết bị", "Cần kiểm định", "Hạn kiểm định", "Tình trạng kiểm định", "Hạn bảo dưỡng", "Tình trạng bảo dưỡng", "Người vận hành", "Đang ở"]
    tieu_de(ws, f"TÌNH TRẠNG THIẾT BỊ NGÀY {nay:%d/%m/%Y}", len(cot))
    hang_tieu_de(ws, 3, cot, [10, 30, 12, 14, 20, 14, 20, 22, 26])
    for i, (m, (ten, kd, h1, h2, ng)) in enumerate(tb.items(), 4):
        t1 = "Không thuộc diện" if kd == "khong" else trang_thai(h1, nay, a.truoc)
        t2 = trang_thai(h2, nay, a.truoc)
        o = ", ".join(c for x, y, c in lich.get(m, []) if x <= nay <= y)
        ghi_hang(ws, i, [an_toan(m), an_toan(ten), {"co": "Có", "khong": "Không", "chua_ro": "Chưa rõ"}[kd], h1, t1, h2, t2, an_toan(ng), an_toan(o or "Chưa bố trí")],
                 {4: "dd/mm/yyyy", 6: "dd/mm/yyyy"})
        for k, t in ((5, t1), (7, t2)):
            if t.startswith("QUÁ"):
                ws.cell(i, k).fill = NEN_CANH_BAO
            elif t.startswith("Còn ") and t != "Còn hạn" or t == "Chưa có ngày":
                ws.cell(i, k).fill = NEN_NHAP
        nhan = f"{m} {ten}"
        print(f"  {nhan}: kiểm định {t1.lower()}, bảo dưỡng {t2.lower()}, {o or 'chưa bố trí'}")
        if kd == "chua_ro":
            cb.append(f"{nhan}: chưa rõ có thuộc diện kiểm định không")
        if kd != "khong":
            if h1 is None:
                cb.append(f"{nhan}: chưa có hạn kiểm định; chưa bố trí làm việc khi chưa có giấy")
            elif h1 < nay:
                cb.append(f"{nhan}: hết hạn kiểm định từ {h1:%d/%m/%Y}; dừng sử dụng đến khi kiểm định lại")
        if h2 and h2 < nay:
            cb.append(f"{nhan}: quá hạn bảo dưỡng từ {h2:%d/%m/%Y}")
        if o and not ng:
            cb.append(f"{nhan}: đang ở {o} nhưng chưa ghi người vận hành")
        ct = {c for _, _, c in lich.get(m, [])}
        if len(ct) > 1 and re.search(r"cau_thap|van_thang", chuan_hoa(ten)):
            cb.append(f"{nhan}: tháo lắp sang công trình khác thì phải kiểm định lại sau khi lắp, dù giấy cũ còn hạn")
        for x, y in trung_lich(lich.get(m, [])):
            cb.append(f"{nhan}: trùng lịch {x[2]} và {y[2]} từ {y[0]:%d/%m/%Y} đến {min(x[1], y[1]):%d/%m/%Y}")
        for tu, den, c in lich.get(m, []):
            if kd != "khong" and h1 and nay <= h1 < den:
                cb.append(f"{nhan}: hạn kiểm định {h1:%d/%m/%Y} hết trước khi xong việc ở {c} ({den:%d/%m/%Y})")
    hang_tieu_de(dd, 1, ["Mã", "Thiết bị", "Công trình", "Từ ngày", "Đến ngày"], [10, 30, 30, 14, 14])
    for i, (m, tu, den, c) in enumerate(sorted((m, *x) for m, ds in lich.items() for x in ds), 2):
        ghi_hang(dd, i, [an_toan(m), an_toan(tb[m][0]), an_toan(c), tu, den], {4: "dd/mm/yyyy", 5: "dd/mm/yyyy"})
    ghi_canh_bao(ws, len(tb) + 5, cb)
    trang_in(ws)
    trang_in(dd)
    luu(wb, a.ra)
    print(f"Đã ghi {a.ra}")


if __name__ == "__main__":
    chay(main)
