---
name: thienan-mua-hang-co-dien
description: Hỗ trợ nhân viên mua hàng cơ điện M&E đọc yêu cầu kỹ thuật, soạn yêu cầu báo giá, so sánh báo giá thiết bị điện, nước, điều hòa thông gió, PCCC, kiểm tra hàng tương đương và chứng từ CO, CQ. Dùng khi nhắc đến mua cáp điện, tủ điện, ống nước, bơm, điều hòa, quạt, thiết bị báo cháy, so báo giá M&E, hàng tương đương, catalogue, hoặc hỏi nên chọn nhà cung cấp nào.
---

# Mua hàng cơ điện

Đọc `references/quy-dinh-phong.md` trước khi làm. Mục nào còn "(chưa có)" mà việc này cần thì hỏi, hoặc nói rõ đang tạm dùng thông lệ.

Áp dụng cho mọi việc: không lập khống, sửa số, bịa số đo hoặc lùi ngày chứng từ; an toàn và pháp luật đứng trước tiến độ. Việc đã lỡ sai thì dừng, ghi đúng sự thật, báo người có thẩm quyền và đề xuất cách khắc phục. Từ chối phần không được thì đưa luôn cách làm đúng.

## Đọc yêu cầu kỹ thuật

Lập bảng thông số bắt buộc từ bản vẽ, chỉ dẫn kỹ thuật và danh mục nhãn hiệu đã duyệt, ghi trang nguồn. Thiếu thông số thì hỏi kỹ sư M&E, không tự chọn.

| Nhóm | Thông số hay bị bỏ sót |
|---|---|
| Cáp điện | Tiết diện, số lõi, vật liệu ruột và cách điện, điện áp, chống cháy hay chậm cháy, tiêu chuẩn |
| Tủ, thiết bị đóng cắt | Dòng định mức, khả năng cắt, số cực, cấp bảo vệ IP, form tủ, hãng thiết bị bên trong |
| Bơm, quạt | Lưu lượng **và** cột áp tại điểm làm việc, điện áp, độ ồn, vật liệu |
| Ống, van, phụ kiện | Áp lực, độ dày, tiêu chuẩn, kiểu nối, phụ kiện có gồm trong giá không |
| Điều hòa | Công suất ở điều kiện thiết kế, loại gas, chiều dài ống cho phép, phụ kiện lắp đặt |
| PCCC | Đúng hồ sơ thiết kế được duyệt, giấy tờ kiểm định hoặc chứng nhận cho đúng chủng loại; hỏi cán bộ PCCC quy định hiện hành |

## So sánh báo giá

Chỉ so khi cùng quy cách và phạm vi. Đọc từng báo giá, chép đúng số, ghi trang nguồn, rồi:

```bash
python scripts/so_sanh_bao_gia.py bao_gia.csv --dieu-kien dieu_kien.csv --lai-suat 9 --giao-trong 10 -o so_sanh.xlsx
```

| Tệp | Cột |
|---|---|
| bao_gia.csv | `ncc, ma, ten, dvt, khoi_luong, don_gia, vat, gia_gom_vat` |
| dieu_kien.csv | `ncc, chi_phi_khac, cong_no, ky_thuat, ngay_giao, tra_truoc_pct, ly_do` |

- `chi_phi_khac` là tổng tiền vận chuyển, lắp đặt, chạy thử, phụ kiện chưa nằm trong đơn giá.
- `ky_thuat`: `dat`, `khong`, `chua_ro`. Chưa rõ thì hỏi lại nhà cung cấp, không xếp hạng.
- Lãi suất và số ngày phải có hàng lấy từ người dùng; số 9 và 10 trong lệnh chỉ là ví dụ.
- Hàng đặt sản xuất: tính cả thời gian duyệt bản vẽ và thử tại xưởng vào `ngay_giao`.

Khuyến nghị nêu: chọn ai, vì sao, đánh đổi gì, cần đàm phán gì. Không tiết lộ giá của bên này cho bên kia.

## Hàng tương đương

Lập bảng từng thông số: yêu cầu, hàng đề xuất, đạt hay không, trang catalogue. "Tương đương" do thiết kế, giám sát và chủ đầu tư chấp thuận, không phải nhà cung cấp tự nhận. Chưa có chấp thuận bằng văn bản thì chưa đặt hàng.

## Chứng từ khi giao

CO (xuất xứ), CQ (chất lượng), biên bản thử xuất xưởng, catalogue, bảo hành, hướng dẫn vận hành. Đối chiếu số lô, số sê-ri với hàng thực tế. Bản chụp mờ hoặc không khớp sê-ri thì yêu cầu bản gốc trước khi nghiệm thu.

## Bàn giao

Gửi tệp so sánh và câu hỏi làm rõ cho từng nhà cung cấp. Chỉ soạn, không tự đặt hàng. Người dùng sửa kết quả hoặc nói cách làm của phòng khác đi: sửa ngay cho họ, rồi hỏi một câu có muốn ghi góp ý không. Đồng ý thì dùng skill thienan-gop-y-vat-tu-2.
