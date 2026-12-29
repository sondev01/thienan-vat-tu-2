# Skill Phòng Vật tư số 2

Mỗi vị trí một skill, cộng một skill ghi góp ý.

| Vị trí | Skill | Việc chính | Công cụ Excel |
|---|---|---|---|
| Trưởng phòng | `thienan-truong-phong-vat-tu-2` | Xem đề nghị mua, báo cáo phòng, duyệt góp ý | |
| Quản lý thiết bị | `thienan-quan-ly-thiet-bi` | Điều động, kiểm định, bảo dưỡng, ca máy | Có |
| Nhân viên vật tư | `thienan-nhan-vien-vat-tu` | Nhu cầu, kế hoạch đặt hàng, điều chuyển | Có |
| Mua hàng cơ điện M&E | `thienan-mua-hang-co-dien` | Thông số, so báo giá, hàng tương đương | Có |
| Kiểm soát hàng hóa | `thienan-kiem-soat-hang-hoa` | Hao hụt, đối chiếu ba bên, kiểm đột xuất | Có |
| Thủ kho công trình | `thienan-thu-kho-cong-trinh` | Nhận hàng, xuất kho, nhập xuất tồn, kiểm kê | Có |
| Cả phòng | `thienan-gop-y-vat-tu-2` | Ghi góp ý để cải thiện skill | |

> Phần việc của từng vị trí đang suy từ tên chức danh và thông lệ ngành. Trưởng phòng cần duyệt và điền `shared/quy-dinh-phong.md` trước khi dùng rộng.

## Cài đặt

Ứng dụng Claude: **Plugin › Thêm › Thêm marketplace**, nhập `sondev01/thienan-vat-tu-2`.

Claude Code:

```
/plugin marketplace add sondev01/thienan-vat-tu-2
/plugin install thienan-vat-tu-2@thienan-vat-tu-2
```

## Skill tốt lên như thế nào

1. Nhân viên sửa câu trả lời, skill góp ý tạo ra một dòng chuẩn.
2. Người giữ sổ dán dòng đó vào `gop-y/so-gop-y.csv`.
3. Mỗi tuần chạy `python tools/tong_hop_gop_y.py` để gom các góp ý trùng nhau.
4. Trưởng phòng duyệt hoặc từ chối, ghi vào cột `trang_thai`, `nguoi_duyet`.
5. Sửa skill hoặc `shared/quy-dinh-phong.md`, chạy lại `kiem-thu/tinh-huong.md`.
6. Tăng số phiên bản, ghi `CHANGELOG.md`, đẩy lên GitHub.

Skill không tự thay đổi khi chưa duyệt.

## Sửa repo

`shared/` là bản gốc. Sửa xong chạy:

```
python tools/dong_bo.py && python tools/kiem_tra.py && python -m unittest discover tests
```

Repo để riêng tư. Không đưa giá mua, tên người, số tài khoản lên đây.
