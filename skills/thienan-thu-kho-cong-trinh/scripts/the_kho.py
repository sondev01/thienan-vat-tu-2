#!/usr/bin/env python3
"""Lập báo cáo nhập xuất tồn từ sổ phiếu, so với kiểm kê.

python the_kho.py giao_dich.csv --ton-dau ton_dau.csv --kiem-ke kiem_ke.csv --den-ngay 2027-01-31 -o nxt.xlsx
giao_dich.csv: ngay, loai, ma_vt, ten_vt, dvt, so_luong, so_phieu, nguoi_nhan, hang_muc
   loai: nhap, hoan_kho (cộng tồn); xuat, chuyen_di, tra_ncc (trừ tồn)
ton_dau.csv  : ma_vt, ten_vt, dvt, so_luong   (tồn trước giao dịch đầu tiên trong sổ)
kiem_ke.csv  : ma_vt, so_luong                (số đếm thực tế tại --den-ngay)
"""
import argparse
import datetime as dt

from openpyxl import Workbook

from xlsx_chung import (KL, NEN_CANH_BAO, LoiDuLieu, an_toan, chay, chu, chuan_hoa, doc_bang, ghi_canh_bao, ghi_hang,
                        hang_tieu_de, luu, ngay, so, tieu_de, trang_in)

LOAI = {"nhap": 1, "hoan_kho": 1, "xuat": -1, "chuyen_di": -1, "tra_ncc": -1}


def am_kho(ton, gd):
    """gd: [(ngày, dấu, lượng)]. Trả về ngày đầu tiên tồn sổ âm; cùng ngày thì tính nhập trước."""
    for d, dau, sl in sorted(gd, key=lambda x: (x[0], -x[1])):
        ton += dau * sl
        if ton < -1e-6:
            return d, ton
    return None


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("giao_dich")
    p.add_argument("--ton-dau")
    p.add_argument("--kiem-ke")
    p.add_argument("--den-ngay", default=dt.date.today().isoformat())
    p.add_argument("-o", "--ra", default="nxt.xlsx")
    a = p.parse_args()
    den, vt, ton, cb = ngay(a.den_ngay, "--den-ngay"), {}, {}, []

    def khai(d):
        m, dvt = chu(d, "ma_vt"), chu(d, "dvt")
        if not m:
            raise LoiDuLieu(f"Dòng {d['_hang']}: thiếu ma_vt")
        if vt.setdefault(m, (chu(d, "ten_vt"), dvt))[1] != dvt:
            raise LoiDuLieu(f"Dòng {d['_hang']}: vật tư {m} có hai đơn vị tính: {vt[m][1]} và {dvt}. Quy đổi về một đơn vị trước")
        return m

    for d in doc_bang(a.ton_dau, ["ma_vt", "ten_vt", "dvt", "so_luong"]) if a.ton_dau else []:
        m = khai(d)
        if m in ton:
            raise LoiDuLieu(f"Vật tư {m} bị lặp trong tệp tồn đầu")
        ton[m] = so(d, "so_luong")
    gd, phieu, bo = [], {}, 0
    for d in doc_bang(a.giao_dich, ["ngay", "loai", "ma_vt", "ten_vt", "dvt", "so_luong", "so_phieu"]):
        n, loai = ngay(d["ngay"], f"Dòng {d['_hang']}"), chuan_hoa(d["loai"])
        if loai not in LOAI:
            raise LoiDuLieu(f"Dòng {d['_hang']}: loai '{d['loai']}' không hợp lệ. Dùng: {', '.join(LOAI)}")
        if n > den:
            bo += 1
            continue
        m, sl, sp = khai(d), so(d, "so_luong"), chu(d, "so_phieu")
        if not sp:
            cb.append(f"Dòng {d['_hang']}: {loai} {vt[m][0]} {sl:,.3f} không có số phiếu")
        elif (loai, sp, m) in phieu:
            cb.append(f"Dòng {d['_hang']}: phiếu {sp} đã ghi {vt[m][0]} ở dòng {phieu[loai, sp, m]}; kiểm tra có nhập trùng không")
        phieu.setdefault((loai, sp, m), d["_hang"])
        if loai == "xuat" and not (chu(d, "nguoi_nhan") and chu(d, "hang_muc")):
            cb.append(f"Dòng {d['_hang']}: phiếu xuất {sp or '(trống)'} thiếu người nhận hoặc hạng mục")
        gd.append((n, loai, m, sl, sp, chu(d, "nguoi_nhan"), chu(d, "hang_muc")))
    if bo:
        cb.append(f"Bỏ qua {bo} dòng sau ngày {den:%d/%m/%Y}")
    if not a.ton_dau:
        cb.append("Chưa có tệp tồn đầu: đang tính tồn đầu bằng 0")
    kk = {}
    for d in doc_bang(a.kiem_ke, ["ma_vt", "so_luong"]) if a.kiem_ke else []:
        m = chu(d, "ma_vt")
        if m in kk:
            raise LoiDuLieu(f"Vật tư {m} bị lặp trong tệp kiểm kê; cộng các vị trí để thành một dòng")
        if m not in vt:
            cb.append(f"Kiểm kê có mã {m} nhưng sổ không có")
            vt[m] = (chu(d, "ten_vt") or m, chu(d, "dvt"))
        kk[m] = so(d, "so_luong")

    wb = Workbook()
    ws, ct = wb.active, wb.create_sheet("Sổ phiếu")
    ws.title = "Nhập xuất tồn"
    hang_tieu_de(ct, 1, ["Ngày", "Loại", "Mã VT", "Vật tư", "ĐVT", "Số lượng", "Số phiếu", "Người nhận", "Hạng mục"],
                 [12, 12, 12, 34, 8, 14, 14, 22, 26])
    for i, (n, loai, m, sl, sp, ng, hm) in enumerate(sorted(gd), 2):
        ghi_hang(ct, i, [n, loai, an_toan(m), an_toan(vt[m][0]), vt[m][1], sl, an_toan(sp), an_toan(ng), an_toan(hm)], {1: "dd/mm/yyyy", 6: KL})
    cuoi = len(gd) + 1
    cot = ["Mã VT", "Vật tư", "ĐVT", "Tồn đầu", "Nhập", "Hoàn kho", "Xuất", "Chuyển đi", "Trả NCC", "Tồn sổ", "Kiểm kê", "Chênh lệch"]
    tieu_de(ws, f"BÁO CÁO NHẬP XUẤT TỒN ĐẾN {den:%d/%m/%Y}", len(cot))
    hang_tieu_de(ws, 3, cot, [12, 34, 8] + [13] * 9)
    h = 4
    for m in sorted(vt):
        rieng = [(n, LOAI[x], sl) for n, x, k, sl, *_ in gd if k == m]
        so_sach = ton.get(m, 0.0) + sum(x * y for _, x, y in rieng)
        cong = [f'=SUMIFS(\'Sổ phiếu\'!$F$2:$F${cuoi},\'Sổ phiếu\'!$C$2:$C${cuoi},A{h},\'Sổ phiếu\'!$B$2:$B${cuoi},"{x}")'
                for x in ("nhap", "hoan_kho", "xuat", "chuyen_di", "tra_ncc")]
        lech = kk[m] - so_sach if m in kk else None
        ghi_hang(ws, h, [an_toan(m), an_toan(vt[m][0]), vt[m][1], ton.get(m, 0.0), *cong, f"=D{h}+E{h}+F{h}-G{h}-H{h}-I{h}",
                         kk.get(m), f"=K{h}-J{h}" if m in kk else None], {k: KL for k in range(4, 13)})
        print(f"  {m} {vt[m][0]}: tồn sổ {so_sach:,.3f} {vt[m][1]}" + (f", kiểm kê {kk[m]:,.3f}, lệch {lech:+,.3f}" if m in kk else ""))
        am = am_kho(ton.get(m, 0.0), rieng)
        if am:
            cb.append(f"{vt[m][0]}: tồn sổ âm {am[1]:,.3f} vào ngày {am[0]:%d/%m/%Y}; thiếu phiếu nhập hoặc ghi sai ngày, sai lượng")
        if lech is not None and abs(lech) > 1e-6:
            ws.cell(h, 12).fill = NEN_CANH_BAO
            cb.append(f"{vt[m][0]}: kiểm kê {'thiếu' if lech < 0 else 'thừa'} {abs(lech):,.3f} {vt[m][1]} so với sổ")
        if a.kiem_ke and m not in kk:
            cb.append(f"{vt[m][0]}: chưa có số kiểm kê")
        h += 1
    ghi_canh_bao(ws, h + 1, cb)
    trang_in(ws)
    trang_in(ct)
    luu(wb, a.ra)
    print(f"Đã ghi {a.ra}")


if __name__ == "__main__":
    chay(main)
