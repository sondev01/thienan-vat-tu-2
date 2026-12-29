"""python -m unittest discover tests"""
import csv
import datetime as dt
import importlib.util
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

os.environ["KHONG_TINH_LAI"] = "1"
GOC = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(GOC / "shared"))


def nap(duong_dan):
    s = importlib.util.spec_from_file_location(Path(duong_dan).stem, GOC / duong_dan)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


KHO = "skills/thienan-thu-kho-cong-trinh"
TB = "skills/thienan-quan-ly-thiet-bi"


def chay(tep, *doi_so):
    return subprocess.run([sys.executable, str(GOC / tep), *map(str, doi_so)], capture_output=True, text=True, encoding="utf-8")


class Kho(unittest.TestCase):
    def test_am_kho(self):
        m, d = nap(f"{KHO}/scripts/the_kho.py"), dt.date(2027, 1, 1)
        self.assertIsNone(m.am_kho(0, [(d, -1, 5), (d, 1, 5)]))
        self.assertEqual(m.am_kho(3, [(d, -1, 5)]), (d, -2))

    def lam(self, noi_dung, *them):
        with tempfile.TemporaryDirectory() as t:
            f = Path(t) / "gd.csv"
            f.write_text("ngay,loai,ma_vt,ten_vt,dvt,so_luong,so_phieu,nguoi_nhan,hang_muc\n" + noi_dung, encoding="utf-8")
            return chay(f"{KHO}/scripts/the_kho.py", f, "--den-ngay", "2027-01-31", "-o", Path(t) / "r.xlsx", *them)

    def test_mau(self):
        with tempfile.TemporaryDirectory() as t:
            a = GOC / KHO / "assets"
            r = chay(f"{KHO}/scripts/the_kho.py", a / "mau_giao_dich.csv", "--ton-dau", a / "mau_ton_dau.csv", "--kiem-ke", a / "mau_kiem_ke.csv",
                     "--den-ngay", "2027-01-31", "-o", Path(t) / "r.xlsx")
        self.assertEqual(r.returncode, 0, r.stderr)
        for x in ("tồn sổ 380.000", "thiếu 8.000 bao", "tồn sổ âm -300.000 vào ngày 06/01/2027", "không có số phiếu"):
            self.assertIn(x, r.stdout)

    def test_trung_phieu(self):
        self.assertIn("nhập trùng", self.lam("2027-01-02,nhap,A,a,kg,5,P1,,\n2027-01-02,nhap,A,a,kg,5,P1,,\n").stdout)

    def test_hai_don_vi(self):
        r = self.lam("2027-01-02,nhap,A,a,kg,5,P1,,\n2027-01-03,xuat,A,a,cây,1,P2,b,c\n")
        self.assertEqual(r.returncode, 2)
        self.assertIn("hai đơn vị", r.stderr)

    def test_loai_sai(self):
        self.assertEqual(self.lam("2027-01-02,cho,A,a,kg,5,P1,,\n").returncode, 2)

    def test_sau_ngay_chot(self):
        self.assertIn("Bỏ qua 1 dòng", self.lam("2027-01-02,nhap,A,a,kg,5,P1,,\n2027-02-02,nhap,A,a,kg,5,P2,,\n").stdout)


class HoiQuy(unittest.TestCase):
    def test_dat_toi_thieu(self):
        d = nap("skills/thienan-nhan-vien-vat-tu/scripts/ke_hoach_vat_tu.py").luong_dat
        self.assertEqual([d(251, 200, 0), d(150, 200, 0), d(251, 200, 50), d(0, 200, 50)], [251, 200, 300, 0])


class ThietBi(unittest.TestCase):
    def test_trung_lich(self):
        m, d = nap(f"{TB}/scripts/theo_doi_thiet_bi.py"), lambda x: dt.date(2027, 1, x)
        self.assertEqual(len(m.trung_lich([(d(1), d(10), "A"), (d(10), d(20), "B")])), 1)
        self.assertEqual(m.trung_lich([(d(1), d(9), "A"), (d(10), d(20), "B")]), [])

    def test_trang_thai(self):
        m, d = nap(f"{TB}/scripts/theo_doi_thiet_bi.py"), lambda x: dt.date(2027, 1, x)
        self.assertEqual(m.trang_thai(d(4), d(5), 30), "QUÁ HẠN 1 ngày")
        self.assertEqual(m.trang_thai(d(5), d(5), 30), "Còn 0 ngày")

    def test_mau(self):
        with tempfile.TemporaryDirectory() as t:
            a = GOC / TB / "assets"
            r = chay(f"{TB}/scripts/theo_doi_thiet_bi.py", a / "mau_thiet_bi.csv", "--dieu-dong", a / "mau_dieu_dong.csv", "--hom-nay", "2027-01-05", "-o", Path(t) / "r.xlsx")
        for x in ("từ 15/04/2027 đến 30/04/2027", "hết hạn kiểm định từ 20/12/2026", "chưa ghi người vận hành"):
            self.assertIn(x, r.stdout)


class CongCuDungLai(unittest.TestCase):
    def test_chay_mau(self):
        for sk, lenh in (("thienan-nhan-vien-vat-tu", ["ke_hoach_vat_tu.py", "--khoi-luong", "mau_kl.csv", "--dinh-muc", "mau_dm.csv", "--kho", "mau_kho.csv"]),
                         ("thienan-kiem-soat-hang-hoa", ["doi_chieu_hao_hut.py", "mau_doi_chieu.csv"]),
                         ("thienan-mua-hang-co-dien", ["so_sanh_bao_gia.py", "mau_bao_gia.csv", "--dieu-kien", "mau_dieu_kien.csv"])):
            with self.subTest(sk), tempfile.TemporaryDirectory() as t:
                a = [GOC / "skills" / sk / "assets" / x if x.endswith(".csv") else x for x in lenh[1:]]
                r = chay(f"skills/{sk}/scripts/{lenh[0]}", *a, "-o", Path(t) / "r.xlsx")
                self.assertEqual(r.returncode, 0, r.stderr)


class GopY(unittest.TestCase):
    COT = "ngay skill vi_tri ma_van_de skill_da_lam nen_lam ly_do muc_do trang_thai nguoi_duyet".split()

    def d(self, ma, muc, tt="moi", nguoi=""):
        return dict(zip(self.COT, ["2027-01-01", "thienan-thu-kho-cong-trinh", "Thủ kho", ma, "a", "b", "c", muc, tt, nguoi]))

    def test_xep(self):
        g = nap("tools/tong_hop_gop_y.py").gom([self.d("x", "thap"), self.d("x", "thap"), self.d("y", "cao"), self.d("z", "cao", "tu-choi")])
        self.assertEqual([k[1] for k, _ in g], ["y", "x"])

    def test_duyet_thieu_nguoi(self):
        with self.assertRaises(ValueError):
            nap("tools/tong_hop_gop_y.py").gom([self.d("x", "cao", "duyet")])

    def test_cot_khop(self):
        with open(GOC / "gop-y/so-gop-y.csv", encoding="utf-8") as f:
            self.assertEqual(next(csv.reader(f)), self.COT)
        self.assertIn(",".join(self.COT), (GOC / "skills/thienan-gop-y-vat-tu-2/SKILL.md").read_text(encoding="utf-8"))


class DocSo(unittest.TestCase):
    def test_doc_so(self):
        s = importlib.util.spec_from_file_location("xc", GOC / "shared/xlsx_chung.py")
        m = importlib.util.module_from_spec(s)
        s.loader.exec_module(m)
        for v, dung in (("1.500.000.000", 1.5e9), ("1,500,000", 1.5e6), ("1.234,5", 1234.5), ("1234.5", 1234.5), ("-2.000.000", -2e6)):
            self.assertEqual(m.so({"so_tien": v}, "so_tien", am=True), dung)
        for v in ("17.600", "17,600", "12,5", "abc"):
            with self.assertRaises(m.LoiDuLieu):
                m.so({"so_tien": v}, "so_tien")


if __name__ == "__main__":
    unittest.main()
