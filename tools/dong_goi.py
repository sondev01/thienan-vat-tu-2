#!/usr/bin/env python3
"""Tạo dist/<ten>.skill cho từng skill, để tải lên ứng dụng Claude."""
import zipfile
from pathlib import Path

GOC = Path(__file__).resolve().parent.parent


def main():
    ra = GOC / "dist"
    ra.mkdir(exist_ok=True)
    for sk in sorted(p.parent for p in GOC.glob("skills/*/SKILL.md")):
        with zipfile.ZipFile(ra / f"{sk.name}.skill", "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(sk.rglob("*")):
                if f.is_file() and "__pycache__" not in f.parts:
                    z.write(f, f.relative_to(sk.parent))
        print(f"dist/{sk.name}.skill")


if __name__ == "__main__":
    main()
