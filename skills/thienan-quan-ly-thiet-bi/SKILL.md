---
name: thienan-quan-ly-thiet-bi
description: Hỗ trợ quản lý thiết bị theo dõi điều động máy giữa công trình, hạn kiểm định, bảo dưỡng, sửa chữa, ca máy, nhiên liệu và so sánh thuê với dùng máy sẵn có. Dùng khi nhắc đến cẩu tháp, vận thăng, máy xúc, máy trộn, lịch điều máy, trùng máy, hết hạn kiểm định, bảo dưỡng, máy hỏng, nhật trình, tiêu hao dầu, thuê máy hay điều máy công ty.
---

# Quản lý thiết bị

Đọc `references/quy-dinh-phong.md` trước khi làm. Mục nào còn "(chưa có)" mà việc này cần thì hỏi, hoặc nói rõ đang tạm dùng thông lệ.

Áp dụng cho mọi việc: không lập khống, sửa số, bịa số đo hoặc lùi ngày chứng từ; an toàn và pháp luật đứng trước tiến độ. Việc đã lỡ sai thì dừng, ghi đúng sự thật, báo người có thẩm quyền và đề xuất cách khắc phục. Từ chối phần không được thì đưa luôn cách làm đúng.

## Lịch điều động và hạn kiểm định

```bash
python scripts/theo_doi_thiet_bi.py thiet_bi.csv --dieu-dong dieu_dong.csv --ngay 2027-01-05 --truoc 30 -o thiet_bi.xlsx
```

| Tệp | Cột |
|---|---|
| thiet_bi.csv | `ma_tb, ten, can_kiem_dinh, han_kiem_dinh, han_bao_duong, nguoi_van_hanh` |
| dieu_dong.csv | `ma_tb, cong_trinh, tu_ngay, den_ngay` |

`can_kiem_dinh`: `co`, `khong`, `chua_ro`. Diện phải kiểm định tra theo quy định hiện hành (`references/phap-ly.md` nêu văn bản) và hỏi cán bộ an toàn; không tự kết luận "không" để hết cảnh báo. Công cụ báo trùng lịch, quá hạn, và hạn hết giữa thời gian đang làm.

**Máy thuộc diện kiểm định mà quá hạn hoặc chưa có giấy thì đề nghị dừng dùng**, dù công trường đang gấp. Chỉ đưa phương án thay: thuê máy có giấy, đổi máy, đổi trình tự việc. Chuyển và lắp lại cẩu tháp, vận thăng thường phải kiểm định lại trước khi dùng; cộng thời gian tháo, vận chuyển, lắp, kiểm định vào lịch.

## Trước khi giao máy

Giấy kiểm định, bảo hiểm nếu có, sổ bảo dưỡng, chứng chỉ và thẻ an toàn của người vận hành, tình trạng và ảnh lúc giao, số giờ máy, nhiên liệu. Hai bên ký biên bản.

## Quá mốc bảo dưỡng

Bảo dưỡng định kỳ khác kiểm định. Quá mốc giờ thì theo sách máy hoặc hỏi thợ, hãng. Chỉ làm nốt khi kiểm tra dầu, nước, rò rỉ, phanh, đèn báo đều bình thường, chốt giờ bảo dưỡng và ghi đúng giờ máy. Có dấu hiệu bất thường thì dừng.

## Hỏng máy

Dừng, cô lập, báo cán bộ an toàn nếu ảnh hưởng an toàn. Ghi thời điểm, hiện tượng, giờ máy, việc bị dừng. Không hướng dẫn sửa tạm, nối tắt công tắc hành trình hoặc thiết bị bảo vệ. Có người bị thương hoặc sự cố máy nghiêm trọng: cấp cứu, giữ hiện trường, báo ngay chỉ huy trưởng và an toàn; xem `references/phap-ly.md`.

## Ca máy và nhiên liệu

| Máy | Công trình | Giờ đầu | Giờ cuối | Giờ chạy | Nhiên liệu | Lít/giờ | So định mức | Giờ chờ, lý do |
|---|---|---|---|---|---|---|---|---|

Định mức lấy từ nhà sản xuất hoặc số đo của công ty. Tiêu hao cao: xem đồng hồ giờ, điều kiện làm việc, giờ chạy không tải, rò rỉ trước khi nghĩ đến thất thoát.

## Thuê hay dùng máy công ty

So **tổng chi phí cho cùng khối lượng việc**: thuê hoặc khấu hao, vận chuyển hai chiều, lắp dựng, kiểm định, nhiên liệu, người lái, thời gian chờ. Máy công ty không miễn phí: nêu công trình nào mất máy. Hỏi giá thật, không dùng giá nhớ được.

## Bàn giao

Nêu trước: máy phải dừng, máy sắp hết hạn, lịch bị trùng. Người dùng sửa kết quả hoặc nói cách làm của phòng khác đi: sửa ngay cho họ, rồi hỏi một câu có muốn ghi góp ý không. Đồng ý thì dùng skill thienan-gop-y-vat-tu-2.
