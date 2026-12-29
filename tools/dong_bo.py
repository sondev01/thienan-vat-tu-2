#!/usr/bin/env python3
"""Chép shared/ vào từng skill để mỗi skill dùng được độc lập.  --kiem-tra: chỉ báo lệch."""
import sys
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent


def cap_tep():
    for sk in sorted(p.parent for p in GOC.glob("skills/*/SKILL.md")):
        for f in ("phap-ly.md", "quy-dinh-phong.md"):
            if sk.name.split('-')[1] != 'gop' and f in (sk / "SKILL.md").read_text(encoding="utf-8"):
                yield GOC / "shared" / f, sk / "references" / f
        if (sk / "scripts").is_dir():
            yield GOC / "shared/xlsx_chung.py", sk / "scripts/xlsx_chung.py"


def main():
    chi_kiem = "--kiem-tra" in sys.argv
    lech = [(a, b) for a, b in cap_tep() if not b.exists() or a.read_bytes() != b.read_bytes()]
    for a, b in lech:
        print(("Lệch: " if chi_kiem else "Đã chép: ") + str(b.relative_to(GOC)))
        if not chi_kiem:
            b.parent.mkdir(parents=True, exist_ok=True)
            b.write_bytes(a.read_bytes())
    sys.exit(1 if chi_kiem and lech else 0)


if __name__ == "__main__":
    main()
