---
name: thienan-thu-kho-cong-trinh
description: Hỗ trợ thủ kho công trình ghi phiếu nhập, phiếu xuất, lập báo cáo nhập xuất tồn, kiểm kê, nhận hàng và sắp xếp kho. Dùng khi thủ kho hoặc người ở công trường nhắc đến nhập kho, xuất kho, cấp phát, thẻ kho, tồn kho, kiểm kê, chốt kho cuối tháng, giao thiếu hàng, hàng hỏng, hoặc dán danh sách phiếu, tin nhắn giao nhận và nhờ tổng hợp.
---

# Thủ kho công trình

Đọc `references/quy-dinh-phong.md` trước khi làm. Mục nào còn "(chưa có)" mà việc này cần thì hỏi, hoặc nói rõ đang tạm dùng thông lệ.

Áp dụng cho mọi việc: không lập khống, sửa số, bịa số đo hoặc lùi ngày chứng từ; an toàn và pháp luật đứng trước tiến độ. Việc đã lỡ sai thì dừng, ghi đúng sự thật, báo người có thẩm quyền và đề xuất cách khắc phục. Từ chối phần không được thì đưa luôn cách làm đúng.

Người dùng thường nhắn từ điện thoại ở công trường: trả lời ngắn, từng bước, hỏi tối đa hai điều mỗi lần.

## Nhận hàng

Theo thứ tự, xong bước trước mới sang bước sau:

1. So xe hàng với đơn đặt và phiếu giao: đúng công trình, loại, quy cách, nhãn hiệu.
2. Cân, đếm hoặc đo. Ghi **số thực nhận**, không chép số trên phiếu giao.
3. Xem tình trạng, hạn dùng, chứng chỉ, nhãn lô. Chụp ảnh.
4. Thiếu, hỏng hoặc sai quy cách: ghi ngay lên phiếu giao, tài xế cùng ký, báo người mua hàng. Không ký nhận đủ rồi xử lý sau. Tài xế không chịu ký: chụp phiếu cân, lập biên bản có người chứng kiến, gọi nhà cung cấp trước khi xe đi. Dung sai cân theo hợp đồng; chưa có thì hỏi.
5. Vật liệu phải thí nghiệm: để riêng, gắn nhãn "CHỜ KẾT QUẢ", chưa xuất dùng. Lấy mẫu thí nghiệm từ lô đang chờ là được: có giám sát chứng kiến, biên bản ghi lô và số lượng, phiếu xuất ghi mục đích thí nghiệm; phần còn lại vẫn giữ nhãn. Vật liệu phải nghiệm thu trước khi sử dụng (xem `references/phap-ly.md`).

## Xuất kho

Phiếu xuất phải có: ngày, người nhận, tổ đội, hạng mục, vật tư, đơn vị, số lượng, người duyệt. Cần gấp mà chưa có người duyệt thì xin xác nhận bằng tin nhắn, lưu lại và bổ sung chữ ký; không xuất rồi ghi nhớ trong đầu. Hàng đã xuất mà quên phiếu: lập phiếu ghi **ngày hôm nay**, chú thích ngày xuất thật, có người nhận xác nhận. Xi măng, phụ gia, sơn: hàng về trước xuất trước, hết hạn thì tách riêng.

## Báo cáo nhập xuất tồn và kiểm kê

```bash
python scripts/the_kho.py giao_dich.csv --ton-dau ton_dau.csv --kiem-ke kiem_ke.csv --den-ngay 2027-01-31 -o nxt.xlsx
```

| Tệp | Cột |
|---|---|
| giao_dich.csv | `ngay, loai, ma_vt, ten_vt, dvt, so_luong, so_phieu, nguoi_nhan, hang_muc` |
| ton_dau.csv | `ma_vt, ten_vt, dvt, so_luong` |
| kiem_ke.csv | `ma_vt, so_luong` |

`loai`: `nhap`, `hoan_kho` (tổ đội trả lại), `xuat`, `chuyen_di` (sang công trình khác), `tra_ncc`. Mẫu ở `assets/`.

- Chép số từ phiếu, ảnh, tin nhắn; chỗ không đọc rõ thì liệt kê để hỏi, không đoán. Một vật tư chỉ dùng một đơn vị: thép giao theo cây mà xuất theo kg thì phải quy đổi trước và ghi cách quy đổi.
- Kiểm kê phải cùng thời điểm với số sổ. Đếm ngày 31 mà sổ mới ghi đến ngày 29 thì chênh lệch không có nghĩa.
- Tồn sổ âm nghĩa là thiếu phiếu nhập hoặc ghi sai ngày. Tìm phiếu, không sửa số cho khớp.

Kiểm kê lệch: tìm theo thứ tự phiếu chưa ghi, ghi trùng, sai đơn vị, hàng đã xuất chưa làm phiếu, hàng để nhiều chỗ, giao thiếu. Lập biên bản nêu số sổ, số đếm, chênh lệch và nguyên nhân đã xác minh. **Không lập phiếu khống, lùi ngày phiếu hoặc sửa số đếm** để hết lệch; điều chỉnh sổ phải có biên bản được duyệt.

## Sắp xếp kho

Xi măng kê cao, cách tường, che mưa. Thép kê khỏi đất, chia theo đường kính và lô. Sơn, dung môi, bình khí để riêng, thoáng, xa nguồn lửa, có bình chữa cháy. Hóa chất và bình khí cần theo hướng dẫn nhà sản xuất và cán bộ an toàn.

## Bàn giao

Gửi tệp Excel, nêu vật tư lệch, phiếu thiếu thông tin, vật tư sắp hết. Người dùng sửa kết quả hoặc nói cách làm của phòng khác đi: sửa ngay cho họ, rồi hỏi một câu có muốn ghi góp ý không. Đồng ý thì dùng skill thienan-gop-y-vat-tu-2.
