#!/usr/bin/env python3
"""Tính nhu cầu vật tư và ngày phải đặt hàng.

python ke_hoach_vat_tu.py --khoi-luong kl.csv --dinh-muc dm.csv --kho kho.csv -o vat_tu.xlsx
kl.csv : ma_cv, khoi_luong, ngay_can
dm.csv : ma_cv, ma_vt, ten_vt, dvt, dinh_muc, hao_hut   (hao_hut %; để 0 nếu định mức đã gồm hao hụt)
kho.csv: ma_vt, ton, ngay_giao, dat_toi_thieu, boi_so   (tùy chọn; ngay_giao = số ngày lịch từ đặt đến về)
dat_toi_thieu: mức đặt ít nhất mỗi lần. boi_so: quy cách bán nguyên cuộn, bao, cây, xe; lượng đặt làm tròn lên theo số này.
--nghi tệp ngày nghỉ (mỗi dòng một ngày hoặc 2027-02-04..2027-02-12): hạn đặt rơi vào Chủ nhật, ngày nghỉ thì lùi về trước.
"""
import argparse
import datetime as dt
import math

from openpyxl import Workbook

from xlsx_chung import (KL, NEN_CANH_BAO, LoiDuLieu, an_toan, chay, chu, doc_bang, ghi_hang, hang_tieu_de, luu, ngay,
                        so, tieu_de, trang_in)


def luong_dat(thieu, toi_thieu, boi_so):
    if thieu <= 1e-9:
        return 0.0
    x = max(thieu, toi_thieu)
    return math.ceil(round(x / boi_so, 9)) * boi_so if boi_so > 0 else x


def phan_bo(nhu_cau, ton, toi_thieu, boi_so=0.0):
    """nhu_cau: [(ngày, lượng)]. Dùng tồn kho trước, phần dư do đặt tối thiểu chuyển kỳ sau."""
    kq, con = [], ton
    for d, can in sorted(nhu_cau):
        dung = min(con, can)
        thieu = can - dung
        dat = luong_dat(thieu, toi_thieu, boi_so)
        con = con - dung + dat - thieu
        kq.append((d, can, dung, dat, con))
    return kq


def doc_nghi(tep):
    kq = set()
    for dong in open(tep, encoding="utf-8-sig") if tep else []:
        dong = dong.split("#")[0].strip()
        if dong:
            a, _, b = dong.partition("..")
            x, y = ngay(a, "ngày nghỉ"), ngay(b or a, "ngày nghỉ")
            kq |= {x + dt.timedelta(i) for i in range((y - x).days + 1)}
    return kq


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--khoi-luong", required=True)
    p.add_argument("--dinh-muc", required=True)
    p.add_argument("--kho")
    p.add_argument("--hom-nay", "--ngay", default=dt.date.today().isoformat())
    p.add_argument("--nghi", help="tệp ngày nghỉ lễ, Tết")
    p.add_argument("-o", "--ra", default="vat_tu.xlsx")
    a = p.parse_args()
    hom_nay, nghi = ngay(a.hom_nay), doc_nghi(a.nghi)

    dm = {}
    for d in doc_bang(a.dinh_muc, ["ma_cv", "ma_vt", "ten_vt", "dvt", "dinh_muc", "hao_hut"]):
        dm.setdefault(chu(d, "ma_cv"), []).append((chu(d, "ma_vt"), chu(d, "ten_vt"), chu(d, "dvt"), so(d, "dinh_muc"), so(d, "hao_hut")))
    kho = {}
    for d in doc_bang(a.kho, ["ma_vt"]) if a.kho else []:
        if chu(d, "ma_vt") in kho:
            raise LoiDuLieu(f"Vật tư {chu(d, 'ma_vt')} bị lặp trong tệp kho")
        kho[chu(d, "ma_vt")] = (so(d, "ton", 0.0), so(d, "ngay_giao", -1.0), so(d, "dat_toi_thieu", 0.0), so(d, "boi_so", 0.0))

    wb = Workbook()
    kh = wb.active
    kh.title = "Kế hoạch đặt"
    ct = wb.create_sheet("Diễn giải")
    tieu_de(ct, "DIỄN GIẢI NHU CẦU VẬT TƯ", 9)
    hang_tieu_de(ct, 3, ["Công việc", "Ngày cần", "Khối lượng", "Mã VT", "Vật tư", "ĐVT", "Định mức", "Hao hụt (%)", "Nhu cầu"],
                 [14, 12, 13, 12, 34, 8, 12, 10, 14])
    nhu_cau, ten, canh_bao, h = {}, {}, [], 4
    for d in doc_bang(a.khoi_luong, ["ma_cv", "khoi_luong", "ngay_can"]):
        cv, kl, nc = chu(d, "ma_cv"), so(d, "khoi_luong"), ngay(d["ngay_can"], f"Dòng {d['_hang']}")
        if cv not in dm:
            canh_bao.append(f"Công việc {cv} không có định mức: CHƯA tính vật tư")
        for vt, t, dvt, m, hh in dm.get(cv, []):
            if ten.setdefault(vt, (t, dvt))[1] != dvt:
                raise LoiDuLieu(f"Vật tư {vt} có hai đơn vị tính: {ten[vt][1]} và {dvt}")
            nhu_cau.setdefault(vt, {}).setdefault(nc, 0.0)
            nhu_cau[vt][nc] += kl * m * (1 + hh / 100)
            ghi_hang(ct, h, [an_toan(cv), nc, kl, an_toan(vt), an_toan(t), dvt, m, hh, f"=C{h}*G{h}*(1+H{h}/100)"],
                     {2: "dd/mm/yyyy", 3: KL, 7: "#,##0.####", 9: KL})
            h += 1
    if not nhu_cau:
        raise LoiDuLieu("Không công việc nào khớp định mức; kiểm tra lại ma_cv")

    tieu_de(kh, "KẾ HOẠCH ĐẶT VẬT TƯ", 10)
    hang_tieu_de(kh, 3, ["Mã VT", "Vật tư", "ĐVT", "Ngày cần", "Nhu cầu", "Lấy từ kho", "Phải đặt", "Dư sau kỳ", "Đặt trước ngày", "Ghi chú"],
                 [12, 34, 8, 12, 14, 13, 14, 13, 14, 30])
    h = 4
    for vt in sorted(nhu_cau):
        ton, giao, tt, bs = kho.get(vt, (0.0, -1.0, 0.0, 0.0))
        for d, can, dung, dat, con in phan_bo(nhu_cau[vt].items(), ton, tt, bs):
            han = d - dt.timedelta(math.ceil(giao)) if giao >= 0 and dat > 0 else None
            while han and (han.weekday() == 6 or han in nghi):
                han -= dt.timedelta(1)
            ghi_chu = "Đã trễ hạn đặt" if han and han < hom_nay else "Chưa có thời gian giao hàng" if dat > 0 and giao < 0 else ""
            ghi_hang(kh, h, [an_toan(vt), an_toan(ten[vt][0]), ten[vt][1], d, can, dung, dat, con, han, ghi_chu],
                     {4: "dd/mm/yyyy", 9: "dd/mm/yyyy", 5: KL, 6: KL, 7: KL, 8: KL}, nen=NEN_CANH_BAO if ghi_chu else None)
            print(f"  {vt} {ten[vt][0]} | cần {d:%d/%m/%Y}: {can:,.3f} | đặt {dat:,.3f} {ten[vt][1]}"
                  + (f" trước {han:%d/%m/%Y}" if han else "") + (f" | {ghi_chu}" if ghi_chu else ""))
            h += 1
    trang_in(kh)
    trang_in(ct)
    luu(wb, a.ra)
    print(f"Đã ghi {a.ra}")
    for c in dict.fromkeys(canh_bao):
        print("CẢNH BÁO:", c)


if __name__ == "__main__":
    chay(main)
