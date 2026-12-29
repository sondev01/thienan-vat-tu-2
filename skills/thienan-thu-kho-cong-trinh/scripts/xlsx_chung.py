"""Hàm dùng chung: đọc bảng CSV/XLSX và định dạng Excel.

Bản gốc nằm ở shared/. Các bản trong plugins/*/skills/*/scripts/ do tools/dong_bo.py chép sang,
không sửa trực tiếp ở đó.
"""
import csv
import datetime as dt
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile

from openpyxl import load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter


class LoiDuLieu(ValueError):
    """Dữ liệu đầu vào sai; thông báo dành cho người dùng."""


def chuan_hoa(ten):
    """'Khối lượng' -> 'khoi_luong'."""
    s = str(ten or "").strip().lower().replace("đ", "d")
    s = "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")


def doc_bang(duong_dan, bat_buoc=()):
    """Đọc CSV (UTF-8, dấu phẩy hoặc chấm phẩy) hoặc sheet đầu của XLSX. Hàng 1 là tiêu đề."""
    if str(duong_dan).lower().endswith((".xlsx", ".xlsm")):
        try:
            ws = load_workbook(duong_dan, data_only=True).worksheets[0]
            goc = load_workbook(duong_dan).worksheets[0]
        except (BadZipFile, KeyError) as e:
            raise LoiDuLieu(f"{duong_dan}: không phải tệp Excel hợp lệ hoặc tệp bị hỏng") from e
        hang = [list(r) for r in ws.iter_rows(values_only=True)]
        # Công thức chưa được Excel tính sẽ đọc ra ô trống; bỏ qua thì thiếu số mà không ai biết.
        for r in goc.iter_rows():
            for o in r:
                if o.data_type == "f" and ws[o.coordinate].value is None:
                    raise LoiDuLieu(f"{duong_dan}: ô {o.coordinate} là công thức chưa có kết quả. Mở tệp bằng Excel, lưu lại rồi chạy")
    elif str(duong_dan).lower().endswith(".xls"):
        raise LoiDuLieu(f"{duong_dan}: định dạng .xls cũ, hãy lưu lại thành .xlsx hoặc .csv")
    else:
        try:
            with open(duong_dan, encoding="utf-8-sig", newline="") as f:
                noi_dung = f.read()
        except UnicodeDecodeError as e:
            raise LoiDuLieu(f"{duong_dan}: không đọc được chữ. Lưu lại dạng 'CSV UTF-8' hoặc .xlsx") from e
        dau = noi_dung.split("\n", 1)[0]
        hang = list(csv.reader(io.StringIO(noi_dung, newline=""), delimiter=";" if dau.count(";") > dau.count(",") else ","))
    if not hang:
        raise LoiDuLieu(f"{duong_dan}: tệp rỗng")
    cot = [chuan_hoa(c) for c in hang[0]]
    thieu = [c for c in bat_buoc if c not in cot]
    if thieu:
        raise LoiDuLieu(f"{duong_dan}: thiếu cột {', '.join(thieu)}. Đang có: {', '.join(cot)}")
    kq = []
    for i, r in enumerate(hang[1:], start=2):
        if all(v is None or str(v).strip() == "" for v in r):
            continue
        d = {c: (r[j] if j < len(r) else None) for j, c in enumerate(cot) if c}
        d["_hang"] = i
        kq.append(d)
    if not kq:
        raise LoiDuLieu(f"{duong_dan}: không có dòng dữ liệu")
    return kq


def chu(d, cot):
    v = d.get(cot)
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    return "" if v is None else str(v).strip()


COT_TIEN = {"vl", "nc", "m", "don_gia", "gia_tri", "thu_hoi", "chi_phi_khac",
            "gia_hd", "gia_von_kh", "chi_phi_tt", "uoc_con_lai", "nghiem_thu", "da_thu", "so_tien",
            "kh_nam", "kh_luy_ke", "tt_luy_ke", "uoc_ca_nam", "thu", "chi",
            "gia_de_nghi", "gia_duyet", "chi_phi", "tac_dong_thap", "tac_dong_kha_di", "tac_dong_cao",
            "thanh_tien", "dieu_chinh", "gia_von",
            "luong_thang", "phu_cap_chiu_thue", "phu_cap_mien_thue", "luong_dong_bh", "khau_tru_khac"}
SO_CAN_XEM = []


def so(d, cot, mac_dinh=None, am=False):
    """Đọc số dạng 1234.5; kiểu có dấu phân cách rõ nghĩa ('1.500.000', '1,500,000', '1.234,5') cũng đọc được.
    Từ chối '1,234' và '12,5' vì không đoán chắc được.

    '1.234' cũng mơ hồ: ở cột tiền thì từ chối, ở cột khối lượng thì hiểu là số lẻ và nhắc kiểm tra.
    """
    v = d.get(cot)
    if v is None or str(v).strip() == "":
        if mac_dinh is not None:
            return mac_dinh
        raise LoiDuLieu(f"Dòng {d.get('_hang')}: cột {cot} đang trống")
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        x = float(v)
    else:
        s = str(v).strip()
        if re.fullmatch(r"-?[1-9]\d{0,2}((\.\d{3}){2,}(,\d+)?|\.\d{3},\d+)", s):
            s = s.replace(".", "").replace(",", ".")
        elif re.fullmatch(r"-?[1-9]\d{0,2}((,\d{3}){2,}(\.\d+)?|,\d{3}\.\d+)", s):
            s = s.replace(",", "")
        mo_ho = re.fullmatch(r"-?[1-9]\d{0,2}\.\d{3}", s)
        if mo_ho and cot not in COT_TIEN:
            SO_CAN_XEM.append(f"dòng {d.get('_hang')} {cot}={s}")
        if not re.fullmatch(r"-?\d+(\.\d+)?", s) or (mo_ho and cot in COT_TIEN):
            raise LoiDuLieu(
                f"Dòng {d.get('_hang')}: cột {cot} = '{s}' không rõ là số nào. "
                "Hàng nghìn: viết liền, ví dụ 17600. Phần lẻ: dùng dấu chấm, ví dụ 12.5; đúng ba số lẻ thì thêm số 0, ví dụ 1.2340."
            )
        x = float(s)
    if x < 0 and not am:
        raise LoiDuLieu(f"Dòng {d.get('_hang')}: cột {cot} không được âm ({x})")
    return x


def ngay(v, mo_ta="ngày"):
    if v is None or str(v).strip() == "":
        raise LoiDuLieu(f"{mo_ta}: đang trống")
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    for mau in ("%Y-%m-%d", "%d/%m/%Y"):
        try:
            return dt.datetime.strptime(str(v).strip(), mau).date()
        except ValueError:
            pass
    raise LoiDuLieu(f"{mo_ta}: '{v}' không đúng dạng 2027-01-31 hoặc 31/01/2027")


VIEN = Border(*[Side(style="thin", color="BFBFBF")] * 4)
NEN_TIEU_DE = PatternFill("solid", fgColor="1F4E78")
NEN_NHOM = PatternFill("solid", fgColor="DDEBF7")
NEN_NHAP = PatternFill("solid", fgColor="FFF2CC")
NEN_CANH_BAO = PatternFill("solid", fgColor="F8CBAD")
DAM = Font(name="Times New Roman", size=11, bold=True)
THUONG = Font(name="Times New Roman", size=11)
TIEN = "#,##0"
KL = "#,##0.000"


class ChuThuong(str):
    """Chữ lấy từ dữ liệu: ghi nguyên văn, không để '=...' thành công thức."""


def an_toan(v):
    return ChuThuong(v) if isinstance(v, str) else v


def tieu_de(ws, ten, so_cot):
    ws["A1"] = ten
    ws["A1"].font = Font(name="Times New Roman", size=14, bold=True)
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=so_cot)
    ws["A1"].alignment = Alignment(horizontal="center")


def hang_tieu_de(ws, hang, cot, rong=None):
    for j, c in enumerate(cot, 1):
        o = ws.cell(hang, j, c)
        o.font = Font(name="Times New Roman", size=11, bold=True, color="FFFFFF")
        o.fill = NEN_TIEU_DE
        o.border = VIEN
        o.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        if rong:
            ws.column_dimensions[get_column_letter(j)].width = rong[j - 1]
    ws.freeze_panes = ws.cell(hang + 1, 1)
    ws.print_title_rows = f"{hang}:{hang}"


def ghi_hang(ws, hang, gia_tri, dinh_dang=None, dam=False, nen=None):
    for j, v in enumerate(gia_tri, 1):
        o = ws.cell(hang, j, v)
        if isinstance(v, ChuThuong) and o.data_type == "f":
            o.data_type = "s"
        o.font = DAM if dam else THUONG
        o.border = VIEN
        o.alignment = Alignment(vertical="center", wrap_text=True)
        if nen:
            o.fill = nen
        if dinh_dang and dinh_dang.get(j):
            o.number_format = dinh_dang[j]


def trang_in(ws, ngang=True):
    ws.page_setup.orientation = "landscape" if ngang else "portrait"
    ws.page_setup.paperSize = 9
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr.fitToPage = True


def _dien_gia_tri(goc, da_tinh):
    """Chép kết quả công thức từ bản LibreOffice đã tính vào tệp gốc, giữ nguyên định dạng gốc."""
    gt, loi = load_workbook(da_tinh, data_only=True), []
    tam = str(goc) + ".tam"
    with ZipFile(goc) as vao, ZipFile(tam, "w", ZIP_DEFLATED) as ra:
        for muc in vao.namelist():
            nd = vao.read(muc)
            m = re.fullmatch(r"xl/worksheets/sheet(\d+)\.xml", muc)
            if m:
                ws = gt.worksheets[int(m.group(1)) - 1]

                def thay(k, ws=ws):
                    o, tt, ct = k.group(1), re.sub(r' t="\w+"', "", k.group(2)), k.group(3)
                    v = ws[o].value
                    if isinstance(v, str) and v.startswith("#"):
                        loi.append(f"{ws.title}!{o} {v}")
                        return f'<c r="{o}"{tt} t="e">{ct}<v>{v}</v></c>'
                    if isinstance(v, (int, float)) and not isinstance(v, bool):
                        return f'<c r="{o}"{tt}>{ct}<v>{v!r}</v></c>'
                    return f'<c r="{o}"{tt} t="str">{ct}<v>{escape(str(v or ""))}</v></c>'

                nd = re.sub(r'<c r="([A-Z]+\d+)"([^>]*)>(<f>.*?</f>)<v ?(?:/>|></v>)</c>', thay, nd.decode("utf-8")).encode("utf-8")
            ra.writestr(muc, nd)
    os.replace(tam, goc)
    return loi


def luu(wb, duong_dan):
    """Lưu tệp; có LibreOffice thì điền sẵn kết quả công thức để trình xem trước không hiện ô trống."""
    wb.calculation.fullCalcOnLoad = True
    wb.save(duong_dan)
    lo = shutil.which("soffice") or shutil.which("libreoffice")
    if os.environ.get("KHONG_TINH_LAI"):
        return
    if not lo:
        print("Ghi chú: công thức sẽ tính khi mở bằng Excel; trình xem trước có thể hiện ô trống")
        return
    try:
        with tempfile.TemporaryDirectory() as t:
            subprocess.run([lo, "--headless", f"-env:UserInstallation={Path(t, 'hs').as_uri()}", "--convert-to", "xlsx:Calc MS Excel 2007 XML",
                            "--outdir", str(Path(t, "ra")), str(duong_dan)], check=True, capture_output=True, timeout=120)
            loi = _dien_gia_tri(duong_dan, next(Path(t, "ra").glob("*.xlsx")))
    except (subprocess.SubprocessError, OSError, StopIteration):
        print("Ghi chú: chưa tính sẵn được công thức; mở bằng Excel sẽ tự tính")
        return
    for x in loi[:10]:
        print("CẢNH BÁO: ô công thức lỗi", x)


def ghi_canh_bao(ws, hang, ds, cot=1):
    """Ghi cảnh báo vào tệp và in ra màn hình, để người chỉ mở Excel cũng thấy."""
    for i, t in enumerate(ds, hang):
        o = ws.cell(i, cot, ChuThuong("Cảnh báo: " + t))
        o.font = THUONG
        print("CẢNH BÁO:", t)


def chay(ham):
    """Chạy main(), in lỗi dữ liệu gọn gàng thay vì traceback."""
    try:
        ham()
        if SO_CAN_XEM:
            print("CẦN XEM: đã hiểu dấu chấm là thập phân (không phải hàng nghìn) ở " + "; ".join(SO_CAN_XEM[:10])
                  + (f" và {len(SO_CAN_XEM) - 10} ô khác" if len(SO_CAN_XEM) > 10 else ""))
    except (LoiDuLieu, FileNotFoundError) as e:
        print(f"LỖI: {e}", file=sys.stderr)
        sys.exit(2)
    except PermissionError as e:
        print(f"LỖI: không ghi được {e.filename}. Đóng tệp đang mở trong Excel rồi chạy lại", file=sys.stderr)
        sys.exit(2)
