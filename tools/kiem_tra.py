#!/usr/bin/env python3
"""Kiểm tra repo trước khi commit: khung SKILL.md, đường dẫn, căn cứ hết hiệu lực, từ nội bộ.

Từ nội bộ: ghi mỗi dòng một từ vào .tu-cam.txt (tên công ty, dự án, IP...). Tệp này không đưa lên git.
"""
import re
import sys
from pathlib import Path

import yaml

GOC = Path(__file__).resolve().parent.parent
HET_HIEU_LUC = ["10/2021", "37/2015", "50/2021", "06/2021", "175/2024", "99/2021", "11/2021", "12/2021", "13/2021", "200/2014", "13/2023"]
NHAC_CU = ("hết hiệu lực", "cũ", "Thay cho")


def kiem_skill(thu_muc):
    loi, s = [], (thu_muc / "SKILL.md").read_text(encoding="utf-8")
    m = re.match(r"---\n(.*?)\n---\n", s, re.S)
    if not m:
        return ["thiếu phần khai báo đầu tệp"]
    kb = yaml.safe_load(m.group(1))
    if kb.get("name") != thu_muc.name or not re.fullmatch(r"[a-z0-9-]{1,64}", thu_muc.name):
        loi.append("name phải trùng tên thư mục, chữ thường và gạch nối")
    mt = kb.get("description") or ""
    if not 50 <= len(mt) <= 1024 or "<" in mt or ">" in mt:
        loi.append(f"description dài {len(mt)} ký tự (cần 50-1024) và không chứa < >")
    if s.count("\n") > 500:
        loi.append("SKILL.md dài hơn 500 dòng")
    for d in set(re.findall(r"(?:references|assets|scripts)/[\w./-]+\.\w+", s)):
        if not (thu_muc / d).exists():
            loi.append(f"nhắc đến {d} nhưng không có tệp")
    for i, dong in enumerate(s.splitlines(), 1):
        for vb in HET_HIEU_LUC:
            if vb in dong and not any(x in dong for x in NHAC_CU):
                loi.append(f"dòng {i}: căn cứ {vb} đã hết hiệu lực")
    return loi


def tu_cam():
    f = GOC / ".tu-cam.txt"
    tu = [t.strip().lower() for t in f.read_text(encoding="utf-8").splitlines() if t.strip()] if f.exists() else []
    for p in GOC.rglob("*"):
        if p.is_file() and not {".git", "dist", "__pycache__"} & set(p.relative_to(GOC).parts) and p != f:
            nd = p.read_text(encoding="utf-8", errors="ignore").lower() + str(p).lower().replace(str(GOC).lower(), "")
            for t in tu:
                if t in nd:
                    yield f"{p.relative_to(GOC)}: chứa từ nội bộ '{t}'"


def main():
    loi = []
    ds = sorted(p for p in GOC.glob("skills/*") if p.is_dir())
    for sk in ds:
        loi += [f"{sk.name}: {x}" for x in (kiem_skill(sk) if (sk / "SKILL.md").exists() else ["thiếu SKILL.md"])]
    loi += list(tu_cam())
    for x in loi:
        print("LỖI", x)
    print(f"{len(ds)} skill, {len(loi)} lỗi")
    sys.exit(1 if loi else 0)


if __name__ == "__main__":
    main()
