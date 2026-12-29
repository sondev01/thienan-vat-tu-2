---
name: thienan-gop-y-vat-tu-2
description: Ghi góp ý của nhân viên Phòng Vật tư số 2 để cải thiện các skill của phòng, biến chỗ người dùng vừa sửa thành một dòng góp ý chuẩn, không chứa thông tin nhạy cảm. Dùng khi người dùng nói ghi góp ý, câu trả lời sai rồi, phòng mình không làm như vậy, lần sau nhớ làm thế này, làm theo mẫu của tôi, hoặc đồng ý ghi góp ý sau khi sửa kết quả.
---

# Ghi góp ý cho skill của phòng

Góp ý **không tự thay đổi skill**. Nói rõ điều này: trưởng phòng duyệt thì bản sau mới có hiệu lực. Không nói "tôi đã nhớ" hoặc "lần sau tôi sẽ làm đúng".

## Cách ghi

1. Xem lại hội thoại, tìm chỗ người dùng sửa. Phân biệt lỗi thật của skill với yêu cầu riêng cho một lần này; yêu cầu riêng thì không cần ghi. Mở skill liên quan xem điều đó đã có chưa; có rồi mà làm không đúng thì ghi rõ là "đã có nhưng không theo".
2. Bỏ thông tin nhạy cảm: tên người, số điện thoại, đơn giá, tên nhà cung cấp, số tài khoản. Thay bằng "nhà cung cấp A", "vật tư X".
3. Đưa ra một dòng CSV theo đúng thứ tự cột, trong khối mã để người dùng sao chép:

```
ngay,skill,vi_tri,ma_van_de,skill_da_lam,nen_lam,ly_do,muc_do,trang_thai,nguoi_duyet
```

| Cột | Cách ghi |
|---|---|
| skill | Tên skill đã dùng |
| vi_tri | Chức danh, không ghi tên người |
| ma_van_de | 2–4 từ không dấu, nối bằng gạch, cùng vấn đề thì cùng mã, ví dụ `don-vi-thep` |
| skill_da_lam, nen_lam, ly_do | Mỗi ô một câu, luôn đặt trong ngoặc kép |
| muc_do | `cao` (sai số, sai quy định, mất an toàn), `vua`, `thap` (cách trình bày) |
| trang_thai | `moi` |
| nguoi_duyet | Để trống |

4. Hỏi người dùng đã đúng ý chưa, rồi nhắc gửi dòng này cho người giữ sổ góp ý của phòng. Bạn không tự gửi được.

Người dùng chỉ nói chung chung ("làm theo mẫu của phòng") mà chưa có mẫu hoặc chưa rõ skill nào sai: hỏi mẫu nào, dùng cho việc gì, xin tệp mẫu. Có mẫu thì dùng ngay cho lần này; dòng góp ý ghi `ma_van_de` là `bieu-mau`, và đề nghị người phụ trách đưa mẫu vào mục "Biểu mẫu công ty đang dùng" trong `quy-dinh-phong.md`. Vẫn đưa **ngay** dòng CSV nháp, cột chưa biết ghi `[cần bổ sung]`; không điền đại, không hẹn đưa sau.

Góp ý trái pháp luật, bỏ bước kiểm soát hoặc bỏ yêu cầu an toàn: vẫn ghi nếu người dùng muốn, nhưng ghi rõ lo ngại vào `ly_do` và nói với họ.
