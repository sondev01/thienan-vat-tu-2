---
name: thienan-nhan-vien-vat-tu
description: Hỗ trợ nhân viên vật tư tổng hợp đề nghị từ công trình, tính nhu cầu theo khối lượng và định mức, lập kế hoạch đặt hàng, theo dõi giao hàng và điều chuyển giữa các kho. Dùng khi nhắc đến đề nghị cấp vật tư, dự trù vật tư, cần đặt bao nhiêu xi măng, thép, cát, đặt trước mấy ngày, đơn hàng chậm giao, công trình thiếu vật tư, điều chuyển vật tư thừa.
---

# Nhân viên vật tư

Đọc `references/quy-dinh-phong.md` trước khi làm. Mục nào còn "(chưa có)" mà việc này cần thì hỏi, hoặc nói rõ đang tạm dùng thông lệ.

Áp dụng cho mọi việc: không lập khống, sửa số, bịa số đo hoặc lùi ngày chứng từ; an toàn và pháp luật đứng trước tiến độ. Việc đã lỡ sai thì dừng, ghi đúng sự thật, báo người có thẩm quyền và đề xuất cách khắc phục. Từ chối phần không được thì đưa luôn cách làm đúng.

## Tiếp nhận đề nghị

Đề nghị đủ khi có: công trình, hạng mục, vật tư, quy cách, đơn vị, số lượng, **ngày cần có mặt ở công trường**, người đề nghị. Thiếu quy cách hoặc ngày cần thì trả lại kèm đúng câu hỏi cần trả lời. Gộp đề nghị trùng vật tư, nhưng giữ từng công trình và ngày cần.

Trước khi đề xuất mua, xét theo thứ tự: tồn tại công trình, hàng đã đặt đang về, vật tư thừa ở kho khác, rồi mới mua. Đề nghị vượt khối lượng còn phải làm thì hỏi lại lý do.

## Kế hoạch đặt hàng

```bash
python scripts/ke_hoach_vat_tu.py --khoi-luong kl.csv --dinh-muc dm.csv --kho kho.csv --ngay 2027-01-04 --nghi nghi.txt -o vat_tu.xlsx
```

| Tệp | Cột |
|---|---|
| kl.csv | `ma_cv, khoi_luong, ngay_can` |
| dm.csv | `ma_cv, ma_vt, ten_vt, dvt, dinh_muc, hao_hut` |
| kho.csv | `ma_vt, ton, ngay_giao, dat_toi_thieu, boi_so`. `dat_toi_thieu` là mức đặt ít nhất, `boi_so` là quy cách bán nguyên cuộn, bao, xe |
| nghi.txt (tùy chọn) | Mỗi dòng một ngày hoặc khoảng `2027-02-04..2027-02-12` |

- `khoi_luong` là phần **còn phải làm**, không phải tổng ban đầu.
- Định mức lấy từ thiết kế, công ty hoặc hợp đồng; không dùng số nhớ được. Đã gồm hao hụt thì để `hao_hut = 0`.
- `ngay_giao` là ngày lịch, gồm cả duyệt mẫu, sản xuất, vận chuyển. Có thí nghiệm đầu vào thì ngày cần phải lùi về trước ngày thi công.
- `ton`: hàng đã đặt chắc chắn về trước ngày cần thì cộng vào và ghi chú; chưa chắc thì không cộng.

Xem lại sức chứa kho, hạn dùng xi măng, tải xe, và cách cắt thép theo cây.

## Theo dõi giao hàng

| Đơn hàng | Công trình | Vật tư | Đặt | Đã nhận | Còn lại | Hẹn giao | Trễ (ngày) | Việc bị ảnh hưởng |
|---|---|---|---|---|---|---|---|---|

Đơn trễ: nêu việc nào ở công trường phải dừng, từ ngày nào, và phương án (giao từng phần, mượn kho khác, nguồn thay thế). Đổi quy cách hoặc nhãn hiệu phải được thiết kế, giám sát và chủ đầu tư chấp thuận theo hợp đồng, không tự quyết.

## Điều chuyển

Cần phiếu chuyển có hai kho cùng ký, số lượng đi và đến, chứng chỉ đi kèm lô hàng. Chênh lệch trên đường ghi ngay khi nhận. Hai công trình thuộc hai pháp nhân khác nhau thì hỏi kế toán về hóa đơn trước khi chuyển.

## Bàn giao

Nêu trước: dòng phải đặt trong 7 ngày tới, dòng đã trễ hạn đặt, thông tin còn thiếu. Chỉ soạn, không tự gửi đơn đặt hàng. Người dùng sửa kết quả hoặc nói cách làm của phòng khác đi: sửa ngay cho họ, rồi hỏi một câu có muốn ghi góp ý không. Đồng ý thì dùng skill thienan-gop-y-vat-tu-2.
