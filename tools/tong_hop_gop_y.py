#!/usr/bin/env python3
"""Gom góp ý mới theo skill và mã vấn đề, việc nặng và lặp nhiều xếp trước.

python tools/tong_hop_gop_y.py [gop-y/so-gop-y.csv]
"""
import csv
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent
MUC = {"cao": 3, "vua": 2, "thap": 1}
TRANG_THAI = {"moi", "duyet", "tu-choi", "da-phat-hanh"}


def gom(dong):
    nhom = {}
    for i, d in enumerate(dong, 2):
        if d["muc_do"] not in MUC or d["trang_thai"] not in TRANG_THAI:
            raise ValueError(f"Dòng {i}: muc_do hoặc trang_thai không hợp lệ")
        if not (GOC / "skills" / d["skill"]).is_dir():
            raise ValueError(f"Dòng {i}: không có skill {d['skill']}")
        if d["trang_thai"] in ("duyet", "da-phat-hanh") and not d["nguoi_duyet"]:
            raise ValueError(f"Dòng {i}: đã duyệt nhưng thiếu người duyệt")
        if d["trang_thai"] == "moi":
            nhom.setdefault((d["skill"], d["ma_van_de"]), []).append(d)
    return sorted(nhom.items(), key=lambda x: (-max(MUC[d["muc_do"]] for d in x[1]), -len(x[1]), x[0]))


def main():
    f = Path(sys.argv[1]) if len(sys.argv) > 1 else GOC / "gop-y/so-gop-y.csv"
    with open(f, encoding="utf-8-sig", newline="") as t:
        try:
            ds = gom(csv.DictReader(t))
        except ValueError as e:
            sys.exit(f"LỖI: {e}")
    print(f"{len(ds)} vấn đề chờ duyệt")
    for (sk, ma), ds_ in ds:
        print(f"\n[{max((d['muc_do'] for d in ds_), key=MUC.get)}] {sk} / {ma}: {len(ds_)} góp ý")
        for nen in dict.fromkeys(d["nen_lam"] for d in ds_):
            print(f"  - {nen}")
        if len({d["nen_lam"] for d in ds_}) > 1:
            print("  Có nhiều cách đề xuất khác nhau: trưởng phòng chọn một")


if __name__ == "__main__":
    main()
