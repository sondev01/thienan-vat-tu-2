#!/usr/bin/env python3
"""So sánh báo giá nhà cung cấp / thầu phụ trên cùng mặt bằng, chưa gồm VAT.

python so_sanh_bao_gia.py bao_gia.csv --dieu-kien dieu_kien.csv --lai-suat 9 -o so_sanh.xlsx
bao_gia.csv  : ncc, ma, ten, dvt, khoi_luong, don_gia, vat, gia_gom_vat (co/khong)
dieu_kien.csv: ncc, chi_phi_khac, cong_no, ky_thuat (dat/khong/chua_ro), ngay_giao, tra_truoc_pct, tra_truoc_ngay, ly_do
   chi_phi_khac: TỔNG TIỀN (đồng, chưa VAT) vận chuyển, bốc dỡ... chưa nằm trong đơn giá; báo theo đ/kg thì nhân khối lượng trước
   cong_no: số ngày được trả chậm sau khi nhận hàng; ngay_giao: số ngày từ lúc đặt đến lúc hàng tới
   tra_truoc_pct: % phải trả trước; tra_truoc_ngay: trả trước lúc giao bao nhiêu ngày (bỏ trống = ngay_giao)
   vat: bỏ trống được khi giá chưa gồm VAT
--giao-trong : số ngày phải có hàng; giao trễ hơn thì không xếp hạng
--lai-suat   : %/năm để quy đổi lợi ích trả chậm (0 = bỏ qua)
"""
import argparse
from statistics import median

from openpyxl import Workbook

from xlsx_chung import (KL, NEN_CANH_BAO, NEN_NHOM, TIEN, LoiDuLieu, an_toan, chay, chu, chuan_hoa, doc_bang,
                        ghi_canh_bao, ghi_hang, hang_tieu_de, luu, so, tieu_de, trang_in)


def don_gia_chua_vat(gia, vat, gom):
    return gia / (1 + vat / 100) if gom else gia


def loi_ich(tien, lai, cong_no, truoc_pct, truoc_ngay):
    """Lợi (+) hoặc thiệt (-) của điều kiện thanh toán, quy ra tiền."""
    return tien * lai / 100 / 365 * ((1 - truoc_pct / 100) * cong_no - truoc_pct / 100 * truoc_ngay)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("bang")
    p.add_argument("--dieu-kien", required=True)
    p.add_argument("--lai-suat", type=float, default=0)
    p.add_argument("--giao-trong", type=float, help="số ngày tối đa để có hàng")
    p.add_argument("--lech", type=float, default=20, help="%% lệch so với trung vị thì cảnh báo")
    p.add_argument("-o", "--ra", default="so_sanh.xlsx")
    a = p.parse_args()

    hang_muc, gia, cb = {}, {}, []
    for d in doc_bang(a.bang, ["ncc", "ma", "ten", "dvt", "khoi_luong", "don_gia", "vat", "gia_gom_vat"]):
        ncc, ma = chu(d, "ncc"), chu(d, "ma")
        moi = (chu(d, "ten"), chu(d, "dvt"), so(d, "khoi_luong"))
        cu = hang_muc.setdefault(ma, moi)
        if cu[1:] != moi[1:]:
            raise LoiDuLieu(f"Dòng {d['_hang']}: hạng mục {ma} khác đơn vị hoặc khối lượng giữa các báo giá; đưa về cùng mặt bằng trước")
        if chuan_hoa(cu[0]) != chuan_hoa(moi[0]):
            cb.append(f"{ncc} chào '{moi[0]}' trong khi hạng mục {ma} là '{cu[0]}': khác quy cách thì ghi ky_thuat = khong hoặc chua_ro")
        gom = chuan_hoa(d.get("gia_gom_vat"))
        if gom not in ("co", "khong"):
            raise LoiDuLieu(f"Dòng {d['_hang']}: gia_gom_vat phải là co hoặc khong")
        if (ncc, ma) in gia:
            raise LoiDuLieu(f"Dòng {d['_hang']}: {ncc} báo giá {ma} hai lần")
        g = so(d, "don_gia")
        if g > 0:
            gia[ncc, ma] = don_gia_chua_vat(g, so(d, "vat") if gom == "co" else 0, gom == "co")
        else:
            gia.setdefault((ncc, None), 0)
    dk, giao, ly = {}, {}, {}
    for d in doc_bang(a.dieu_kien, ["ncc"]):
        x = chu(d, "ncc")
        giao[x] = so(d, "ngay_giao") if chu(d, "ngay_giao") else None
        tp, ly[x] = so(d, "tra_truoc_pct", 0.0), chu(d, "ly_do")
        if tp > 100:
            raise LoiDuLieu(f"Dòng {d['_hang']}: tra_truoc_pct phải trong 0-100")
        if tp and giao[x] is None and not chu(d, "tra_truoc_ngay"):
            raise LoiDuLieu(f"Dòng {d['_hang']}: có trả trước thì cần ngay_giao hoặc tra_truoc_ngay")
        dk[x] = (so(d, "chi_phi_khac", 0.0), so(d, "cong_no", 0.0), chuan_hoa(d.get("ky_thuat")) or "chua_ro", tp, so(d, "tra_truoc_ngay", giao[x] or 0.0))
    ds = list(dict.fromkeys(n for n, _ in gia))
    thieu_dk = [n for n in ds if n not in dk]
    if thieu_dk:
        raise LoiDuLieu("Chưa có điều kiện thương mại của: " + ", ".join(thieu_dk))

    wb = Workbook()
    ws = wb.active
    ws.title = "So sánh"
    n = len(ds)
    tieu_de(ws, "SO SÁNH BÁO GIÁ (đồng, chưa VAT)", 4 + 2 * n)
    hang_tieu_de(ws, 3, ["Mã", "Hạng mục", "ĐVT", "Khối lượng"] + [f"{x} - {y}" for x in ds for y in ("đơn giá", "thành tiền")],
                 [10, 36, 8, 12] + [15, 18] * n)
    for i, (ma, (ten, dvt, kl)) in enumerate(hang_muc.items(), 4):
        r = [an_toan(ma), an_toan(ten), dvt, kl]
        co = [gia[x, ma] for x in ds if (x, ma) in gia]
        tv = median(co) if co else 0
        for j, x in enumerate(ds):
            g = gia.get((x, ma))
            o = ws.cell(i, 5 + 2 * j).column_letter
            r += [g, f"=$D{i}*{o}{i}" if g is not None else None]
        ghi_hang(ws, i, r, {4: KL} | {k: TIEN for k in range(5, 5 + 2 * n)})
        for j, x in enumerate(ds):
            g = gia.get((x, ma))
            if g is None:
                cb.append(f"{x} không báo giá {ma} {ten}")
                ws.cell(i, 5 + 2 * j).fill = NEN_CANH_BAO
            elif len(co) > 2 and abs(g / tv - 1) * 100 > a.lech:
                cb.append(f"{x} - {ma} {ten}: lệch {(g / tv - 1) * 100:+.0f}% so với trung vị, cần làm rõ")
                ws.cell(i, 5 + 2 * j).fill = NEN_CANH_BAO
    c = 3 + len(hang_muc)
    nhan = ["Cộng hàng hóa / công việc", "Chi phí khác (vận chuyển, bốc dỡ...)", "Trả chậm (-) / trả trước (+) quy đổi", "TỔNG QUY ĐỔI"]
    for k, t in enumerate(nhan):
        r = [None, t, None, None]
        for j, x in enumerate(ds):
            o = ws.cell(1 + c, 6 + 2 * j).column_letter
            r += [None, [f"=SUM({o}4:{o}{c})", dk[x][0], f"=-({o}{c + 1}+{o}{c + 2})*{a.lai_suat}/100/365*((1-{dk[x][3]}/100)*{dk[x][1]}-{dk[x][3]}/100*{dk[x][4]})",
                         f"=SUM({o}{c + 1}:{o}{c + 3})"][k]]
        ghi_hang(ws, c + 1 + k, r, {m: TIEN for m in range(5, 5 + 2 * n)}, dam=k in (0, 3), nen=NEN_NHOM if k in (0, 3) else None)

    xep = []
    for x in ds:
        du = all((x, ma) in gia for ma in hang_muc)
        t = sum(kl * gia.get((x, ma), 0) for ma, (_, _, kl) in hang_muc.items()) + dk[x][0]
        t -= loi_ich(t, a.lai_suat, dk[x][1], dk[x][3], dk[x][4])
        tre = "" if a.giao_trong is None else "chưa rõ ngày giao" if giao[x] is None else f"giao {giao[x]:g} ngày, trễ {giao[x] - a.giao_trong:g}" if giao[x] > a.giao_trong else ""
        xep.append((x, t, du, dk[x][2], tre))
    hop_le = sorted((v for v in xep if v[2] and v[3] == "dat" and not v[4]), key=lambda v: v[1])
    for i, (x, t, du, kt, tre) in enumerate(xep):
        hang = next((str(k + 1) for k, v in enumerate(hop_le) if v[0] == x), "Chưa xếp hạng")
        ly_do = "; ".join(filter(None, ["" if du else "báo giá thiếu hạng mục", {"dat": "", "khong": "không đạt kỹ thuật"}.get(kt, "chưa rõ kỹ thuật hoặc phạm vi"), tre, ly[x]]))
        ghi_hang(ws, c + 7 + i, [hang, an_toan(x), None, None, giao[x], an_toan(ly_do)])
        print(f"  {x}: {t:,.0f} | hạng: {hang}" + (f" ({ly_do})" if ly_do else ""))
    ghi_hang(ws, c + 6, ["Hạng", "Nhà cung cấp", None, None, "Giao (ngày)", "Ghi chú, lý do chưa xếp hạng"], dam=True)
    gan = [v for v in hop_le[1:] if v[1] <= hop_le[0][1] * 1.01]
    if gan:
        cb.append(f"{hop_le[0][0]} và {', '.join(v[0] for v in gan)} chênh dưới 1%: coi như tương đương, xét tiến độ giao, uy tín, chất lượng")
    if hop_le and a.giao_trong and giao[hop_le[0][0]] is not None and a.giao_trong - giao[hop_le[0][0]] <= max(2, 0.15 * a.giao_trong):
        cb.append(f"{hop_le[0][0]} hạng 1 nhưng ngày giao chỉ dư {a.giao_trong - giao[hop_le[0][0]]:g} ngày; so chênh lệch giá với thiệt hại nếu trễ")
    if hop_le and dk[hop_le[0][0]][3] >= 30:
        cb.append(f"{hop_le[0][0]} hạng 1 nhưng đòi trả trước {dk[hop_le[0][0]][3]:g}%; cần bảo lãnh hoặc giảm mức trả trước")
    if a.lai_suat == 0 and any(v[1] or v[3] for v in dk.values()):
        cb.append("Có trả chậm hoặc trả trước nhưng lãi suất đang là 0, chưa tính vào giá")
    ghi_canh_bao(ws, c + 8 + n, cb, 2)
    trang_in(ws)
    luu(wb, a.ra)
    print(f"Đã ghi {a.ra}")


if __name__ == "__main__":
    chay(main)
