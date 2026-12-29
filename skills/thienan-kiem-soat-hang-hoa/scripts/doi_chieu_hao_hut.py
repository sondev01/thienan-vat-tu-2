#!/usr/bin/env python3
"""Đối chiếu vật tư đã dùng với định mức, tách phần giải thích được và phần chưa.

python doi_chieu_hao_hut.py doi_chieu.csv --nguong 3 -o doi_chieu.xlsx
Cột: ma_vt, ten_vt, dvt, ton_dau, nhap, ton_cuoi, khoi_luong, dinh_muc
     (tùy chọn: tra_lai, chuyen_di, da_lap_chua_tinh, lam_lai, phe_lieu, hao_hut)
  khoi_luong: khối lượng công việc đã làm ĐẾN ĐÚNG NGÀY KIỂM KÊ, gồm phần chưa nghiệm thu
  dinh_muc  : lượng vật tư cho 1 đơn vị khối lượng; hao_hut: % cộng thêm, để trống nếu định mức đã gồm
  da_lap_chua_tinh, lam_lai, phe_lieu: lượng có chứng từ giải thích phần lệch; ô trống = chưa có số
     Định mức đã gồm hao hụt thì phế liệu nằm sẵn trong đó: để trống phe_lieu, tránh trừ hai lần
  Một vật tư dùng cho nhiều việc (xi măng xây và trát): thêm dòng cùng ma_vt, chỉ điền khoi_luong, dinh_muc, hao_hut
"""
import argparse

from openpyxl import Workbook

from xlsx_chung import (KL, NEN_CANH_BAO, NEN_NHAP, LoiDuLieu, an_toan, chay, chu, doc_bang, ghi_canh_bao, ghi_hang, hang_tieu_de, luu, so, tieu_de, trang_in)

GT = ("da_lap_chua_tinh", "lam_lai", "phe_lieu")
TEN = {"da_lap_chua_tinh": "đã lắp nhưng chưa tính vào khối lượng", "lam_lai": "phá đi làm lại", "phe_lieu": "phế liệu đã cân"}


def lech(ton_dau, nhap, tra, chuyen, ton_cuoi, kl, dm, hh, giai_thich=0):
    """-> (đã dùng, theo định mức, chênh lệch, chưa giải thích)."""
    dung = ton_dau + nhap - tra - chuyen - ton_cuoi
    theo = kl * dm * (1 + hh / 100)
    return dung, theo, dung - theo, dung - theo - giai_thich


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("bang")
    p.add_argument("--nguong", type=float, default=3, help="%% lệch chưa giải thích thì tô màu; mức do công ty quy định")
    p.add_argument("-o", "--ra", default="doi_chieu.xlsx")
    a = p.parse_args()
    wb = Workbook()
    ws = wb.active
    ws.title = "Đối chiếu"
    cot = ["Mã", "Vật tư", "ĐVT", "Tồn đầu", "Nhập", "Trả lại", "Chuyển đi", "Tồn cuối kiểm kê", "Đã dùng", "Khối lượng đã làm", "Định mức", "Hao hụt %",
           "Theo định mức", "Chênh lệch", "% lệch", "Đã lắp chưa tính", "Làm lại", "Phế liệu", "Chưa giải thích", "% chưa giải thích"]
    tieu_de(ws, "ĐỐI CHIẾU VẬT TƯ VỚI ĐỊNH MỨC", len(cot))
    hang_tieu_de(ws, 3, cot, [10, 30, 8] + [13] * 17)
    cb, gop, viec = [], {}, []
    for d in doc_bang(a.bang, ["ma_vt", "ten_vt", "dvt", "ton_dau", "nhap", "ton_cuoi", "khoi_luong", "dinh_muc"]):
        m = chu(d, "ma_vt")
        kl, dm, h_ = so(d, "khoi_luong"), so(d, "dinh_muc"), so(d, "hao_hut", 0.0)
        if m in gop:
            if any(chu(d, c) for c in ("ton_dau", "nhap", "ton_cuoi")):
                raise LoiDuLieu(f"Dòng {d['_hang']}: vật tư {m} đã có số nhập xuất tồn; dòng thêm chỉ điền khoi_luong, dinh_muc, hao_hut")
        else:
            gop[m] = d
        viec.append((m, chu(d, "cong_viec"), kl, dm, h_))
    nhieu = {m for m in gop if sum(v[0] == m for v in viec) > 1}
    if nhieu:
        ct = wb.create_sheet("Định mức theo việc")
        hang_tieu_de(ct, 1, ["Mã", "Công việc", "Khối lượng", "Định mức", "Hao hụt %", "Lượng theo định mức"], [12, 34, 14, 14, 11, 20])
        for i, v in enumerate((v for v in viec if v[0] in nhieu), 2):
            ghi_hang(ct, i, [an_toan(v[0]), an_toan(v[1]), v[2], v[3], v[4], f"=C{i}*D{i}*(1+E{i}/100)"], {3: KL, 4: KL, 6: "#,##0.###"})
        trang_in(ct)
    for i, d in enumerate(gop.values(), 4):
        if chu(d, "ma_vt") in nhieu:
            d["khoi_luong"], d["hao_hut"] = 1, None
            d["dinh_muc"] = float(sum(v[2] * v[3] * (1 + v[4] / 100) for v in viec if v[0] == chu(d, "ma_vt")))
        n = [so(d, c, 0.0 if c in ("tra_lai", "chuyen_di") else None) for c in ("ton_dau", "nhap", "tra_lai", "chuyen_di", "ton_cuoi", "khoi_luong", "dinh_muc")]
        hh, g = so(d, "hao_hut", 0.0), [so(d, c) if chu(d, c) else None for c in GT]
        ghi_hang(ws, i, [an_toan(chu(d, "ma_vt")), an_toan(chu(d, "ten_vt")), chu(d, "dvt"), *n[:5], f"=D{i}+E{i}-F{i}-G{i}-H{i}", n[5], n[6], hh,
                         f"=J{i}*K{i}*(1+L{i}/100)", f"=I{i}-M{i}", f'=IF(M{i}=0,"",N{i}/M{i})', *g, f"=N{i}-SUM(P{i}:R{i})", f'=IF(M{i}=0,"",S{i}/M{i})'],
                 {k: "#,##0.###" for k in (4, 5, 6, 7, 8, 9, 13, 14, 16, 17, 18, 19)} | {10: KL, 15: "0.0%", 20: "0.0%"})
        for k, x in enumerate(g):
            if x is None:
                ws.cell(i, 16 + k).fill = NEN_NHAP
        dung, theo, ch, con = lech(*n, hh, sum(x or 0 for x in g))
        ten = chu(d, "ten_vt")
        print(f"  {ten}: đã dùng {dung:,.0f}, định mức {theo:,.0f}, lệch {ch:+,.0f} ({ch / theo * 100 if theo else 0:+.1f}%), chưa giải thích {con:+,.0f} {chu(d, 'dvt')}")
        if g[2] and not hh:
            cb.append(f"{ten}: đang trừ phế liệu {g[2]:,.0f}; nếu định mức đã gồm hao hụt thì phần chưa giải thích có thể tới {con + g[2]:+,.0f}")
        if dung < 0:
            cb.append(f"{ten}: lượng đã dùng âm, số nhập xuất tồn sai")
        elif theo and abs(con) / theo * 100 > a.nguong:
            ws.cell(i, 19).fill = ws.cell(i, 20).fill = NEN_CANH_BAO
            thieu = [TEN[c] for c, x in zip(GT, g) if x is None]
            cb.append(f"{ten}: còn {con:+,.0f} ({con / theo * 100:+.1f}%) chưa giải thích" + (f"; chưa có số cho: {', '.join(thieu)}" if thieu else ""))
        if con < 0 and theo and -con / theo * 100 > a.nguong:
            cb.append(f"{ten}: dùng ÍT hơn định mức; kiểm tra khối lượng khai thừa, bớt vật liệu hoặc sai kiểm kê")
    h = ws.max_row + 2
    ws.cell(h, 2, "Ô vàng chưa có số liệu. Chênh lệch là dữ kiện cần kiểm tra, chưa phải kết luận về trách nhiệm của ai.")
    ghi_canh_bao(ws, h + 1, cb, 2)
    trang_in(ws)
    luu(wb, a.ra)
    print(f"Đã ghi {a.ra}")


if __name__ == "__main__":
    chay(main)
