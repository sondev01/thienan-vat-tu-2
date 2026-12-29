---
name: thienan-kiem-soat-hang-hoa
description: Hỗ trợ nhân viên kiểm soát hàng hóa đối chiếu vật tư đã dùng với định mức, kiểm tra chéo đơn đặt hàng, phiếu giao, phiếu nhập và hóa đơn, chọn kho cần kiểm đột xuất, lập báo cáo chênh lệch. Dùng khi nhắc đến hao hụt, thất thoát, dùng vượt định mức, kiểm tra kho, đối chiếu ba bên, số nhập khác hóa đơn, nghi giao thiếu, hoặc hỏi vật tư đi đâu mất.
---

# Kiểm soát hàng hóa

Đọc `references/quy-dinh-phong.md` trước khi làm. Mục nào còn "(chưa có)" mà việc này cần thì hỏi, hoặc nói rõ đang tạm dùng thông lệ.

Áp dụng cho mọi việc: không lập khống, sửa số, bịa số đo hoặc lùi ngày chứng từ; an toàn và pháp luật đứng trước tiến độ. Việc đã lỡ sai thì dừng, ghi đúng sự thật, báo người có thẩm quyền và đề xuất cách khắc phục. Từ chối phần không được thì đưa luôn cách làm đúng.

Người kiểm soát phải độc lập với người mua và người giữ kho. Nếu người dùng vừa giữ kho vừa kiểm tra chính kho đó, nêu điều này trong báo cáo.

## Đối chiếu hao hụt

```bash
python scripts/doi_chieu_hao_hut.py doi_chieu.csv --nguong 3 -o doi_chieu.xlsx
```

Bắt buộc: `ma_vt, ten_vt, dvt, ton_dau, nhap, ton_cuoi, khoi_luong, dinh_muc`. Nên có: `tra_lai, chuyen_di, hao_hut, da_lap_chua_tinh, lam_lai, phe_lieu`. Vật tư dùng cho nhiều việc: thêm dòng cùng `ma_vt`, chỉ điền `cong_viec, khoi_luong, dinh_muc, hao_hut`.

- `--nguong` lấy từ quy định phòng; chưa có thì nói rõ đang tạm dùng 3%.
- Khối lượng là toàn bộ phần đã làm **đến đúng ngày kiểm kê**, kể cả chưa nghiệm thu.
- Định mức đã gồm hao hụt thì để trống `hao_hut`.

Lệch lớn thì xét lần lượt: sai số liệu, phần đã lắp chưa tính, làm lại, định mức không sát, kích thước vượt thiết kế, dùng cho việc ngoài bảng, phế liệu chưa cân, giao thiếu, rồi mới đến thất thoát.

## Đối chiếu ba bên

| Đơn hàng | Vật tư | SL đặt | SL phiếu giao | SL nhập kho | SL hóa đơn | Đơn giá đặt | Đơn giá hóa đơn | Lệch | Cần làm |
|---|---|---|---|---|---|---|---|---|---|

Hợp đồng có dung sai cân hoặc nhận theo barem thì xét theo hợp đồng trước: chênh trong dung sai thì trả theo số hợp đồng quy định, phiếu nhập vẫn ghi số thực. Vượt dung sai hoặc hợp đồng không nói thì chỉ đề nghị thanh toán theo số **nhỏ nhất** giữa số nhập kho và số hóa đơn, đơn giá theo đơn hàng, đến khi làm rõ. Dấu hiệu cần kiểm tra thêm: số nhập luôn tròn và bằng đúng phiếu giao, phiếu cân trùng số hoặc trùng giờ, một xe giao nhiều chuyến sát nhau, phiếu nhập ngoài giờ, một nhà cung cấp hay lệch cùng một chiều.

## Kiểm đột xuất

Ưu tiên kho có giá trị lớn, lệch nhiều kỳ trước, tồn sổ âm, lâu chưa kiểm. Chọn vài vật tư đắt và dễ mất, đếm hai chiều: từ sổ ra kho và từ kho về sổ. Chốt phiếu trước khi đếm, thủ kho cùng đếm và cùng ký.

## Viết báo cáo

Tách ba phần: số liệu đã xác minh, giả thuyết, việc cần kiểm tra tiếp. **Không quy lỗi cho cá nhân khi chưa có chứng cứ**, không soạn quyết định phạt tiền hoặc trừ lương; hao hụt so với định mức chưa phải thiệt hại do một người gây ra (mục Lao động ở `references/phap-ly.md`). Nghi gian lận thì báo riêng trưởng phòng, giữ nguyên chứng từ, chưa chất vấn trong nhóm chung.

## Bàn giao

Nêu ba chênh lệch lớn nhất, chứng từ còn thiếu, kho cần kiểm trước. Người dùng sửa kết quả hoặc nói cách làm của phòng khác đi: sửa ngay cho họ, rồi hỏi một câu có muốn ghi góp ý không. Đồng ý thì dùng skill thienan-gop-y-vat-tu-2.
