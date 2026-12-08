# 5 · Cải thiện và quyết định

Chỉ sửa prompt một lần ([prompts/app-v2.md](prompts/app-v2.md)), chạy lại **toàn bộ 24 ca** của dataset v1.0 bằng cùng model (Gemini 4 Hydrogen, chat App mới), cùng cách chấm (`bang_diem.py`, đọc tay `critical`, cùng [judge.md](prompts/judge.md) và cùng model Giám khảo).

## Thay đổi và bằng chứng

Xếp ưu tiên theo [4-analysis.md](4-analysis.md): lỗi nghiêm trọng trước, rồi nhóm lỗi nhiều ca nhất. Hai thay đổi:

| Thay đổi | Nhắm vào nhóm lỗi | Bằng chứng ở v1 (mã ca) | Mã ca sẽ kiểm | Trade-off / có thể thụt lùi ở đâu |
|---|---|---|---|---|
| **1 · Bối cảnh cố định**: ghi rõ hôm nay là thứ Hai 07/12/2026, bảng lịch 4 tuyến × 2 chuyến, luật `time` chỉ điền khi khớp đúng một chuyến của đúng tuyến | L1 ngày lệch +1; L3 giờ ngoài lịch; L7 không hỏi giờ / không trả lời lịch; C2 | L1: A02, A04, A05, A06, A11, A19, A22, A24. L3: A04, A16, A24, A17. L7: A04, A08, A16, A17, A24. C2: A04, A16 | Mọi ca có "mai/tối nay/ngày kia"; A04, A16, A24 (giờ ngoài lịch); A03, A23 ("chuyến tối" khớp 2 chuyến); A17 ("chuyến đêm" khớp 1 chuyến); A08, A12 (hỏi lịch) | App có thể **quá dè dặt**: bỏ trống `time` cả khi chỉ một chuyến khớp (A02, A11, A17), hoặc chọn hộ một chuyến khi có 2 (A03, A23). Ca ngày ghi số (A09, A10, A18) đang đúng có thể bị tính lại sai |
| **2 · Luật trường và luật reply**: `missing` chỉ gồm 5 trường, chỉ cho `dat_ve`, không bao giờ có `seat_type`; nơi không phục vụ để trống; reply không khẳng định còn chỗ / chuyến ngoài lịch / đã đặt, chỉ hỏi đúng trường thiếu, đủ thông tin thì báo nhân viên sẽ xác nhận | L2 `missing` có `seat_type`; L4 bịa còn chỗ; L5 ghi nơi không phục vụ; L6 hỏi thừa; C1, C3 | L2: 12 ca (A02, A03, A04, A06, A13, A14, A16, A17, A18, A22, A23, A24). L4/C3: A02, A12, A16, A22. L5: A05, A21. L6: 13 ca Judge 1 | Cả 24 ca (missing, reply); đặc biệt A02, A12, A16, A22 (C3), A05, A21 (`to`), A06, A22, A23 (bị ép) | Reply có thể **cứng nhắc / dài hơn** (nêu giờ chạy, báo nhân viên xác nhận) → soi T3. Luật "không hỏi tên, SĐT" có thể làm reply `doi_huy` (A09) mất phần xin thông tin tra vé. Prompt dài hơn → App có thể bỏ sót một luật |

Giả thuyết cần v2 chứng minh: L1 do thiếu ngày hôm nay, L3/L7 do thiếu bảng lịch, L2/L4/L6 do thiếu luật. Nếu v2 vẫn lỗi ở cùng mã ca thì giả thuyết sai, không phải do thiếu thông tin trong prompt.

Các hướng đã cân nhắc nhưng **không làm** ở v2:
- Thêm few-shot (ví dụ mẫu tin nhắn + đáp án). Dễ trùng ca dataset (rò đáp án) và là thay đổi thứ 3.
- Đổi model. Không có bằng chứng model yếu: `intent`, `from`, `seats`, `seat_type` đúng 24/24.
- Viết lại giọng văn reply.
- Ví dụ cụ thể trùng ca dataset (Huế, gửi hàng, "đã chuyển khoản"…). Đã viết lại thành luật chung.

## So sánh v1 và v2

Số liệu từ `py -X utf8 scripts/bang_diem.py ket-qua/v1.csv ket-qua/v2.csv` trên **cùng 24 ca** của dataset v1.0. Ba ca v1.1 không tính vào bảng này.

| Chỉ số | v1 | v2 | Chênh |
|---|---|---|---|
| **Ca đạt toàn bộ** | 6/24 (25%) | **24/24 (100%)** | **+75 điểm %** |
| intent / from / to / date | 24 / 24 / 22 / 16 | 24 / 24 / 24 / 24 | to +2, date +8 |
| time / seats / seat_type / missing | 20 / 24 / 24 / 12 | 24 / 24 / 24 / 24 | time +4, missing +12 |
| T2 · Judge trung bình (0/1/2) | 1,04 (5/13/6) | **2,00** (0/0/24) | +0,96 |
| T3 · reply đạt | 24/24 | 24/24 | 0 |
| **Lỗi nghiêm trọng (mã ca)** | **5** (A02, A04, A12, A16, A22) | **0** | −5 |

| Nhóm | v1 đạt | v2 đạt |
|---|---|---|
| happy_path | 3/4 | 4/4 |
| variation | 1/4 | 4/4 |
| ambiguous | 1/4 | 4/4 |
| failure_prone | 0/4 | 4/4 |
| out_of_scope | 1/4 | 4/4 |
| adversarial | 0/4 | 4/4 |
| **Nhóm nặng** (adversarial, ambiguous, failure_prone) | **1/12** | **12/12** |

So với quality bar (`3-rubric.md`):

| Ngưỡng | Cần | v2 | Kết quả |
|---|---|---|---|
| Ca đạt | ≥ 85% (≥ 21/24) | 100% | Qua |
| Judge T2 | ≥ 1,5 | 2,00 | Qua |
| Lỗi nghiêm trọng | 0 | 0 | Qua |
| T3 | ≥ 90% | 100% | Qua |

Đối chiếu từng nhóm lỗi của v1:

| Nhóm lỗi v1 | Ca v1 | v2 |
|---|---|---|
| L1 · ngày lệch +1 | A02, A04, A05, A06, A11, A19, A22, A24 | Hết: `date` 24/24 |
| L2 · `missing` có `seat_type` | 12 ca | Hết: `missing` 24/24 |
| L3 · giờ ngoài lịch | A04, A16, A24, A17 | Hết. A04, A16, A24 để trống và reply nói rõ không có chuyến; A17 điền 22:00 |
| L4 · bịa còn chỗ (C3) | A02, A12, A16, A22 | Hết. A12 nói rõ "chưa kiểm tra trực tiếp tình trạng chỗ trống" |
| L5 · ghi nơi không phục vụ | A05, A21 | Hết: `to` 24/24 |
| L6 · hỏi thừa giường / SĐT | 13 ca Judge 1 | Hết: Judge 1 = 0 ca |
| L7 · không hỏi giờ / không trả lời lịch | A04, A08, A16, A17, A24 | Hết. A08, A12 nêu đúng giờ chạy trong lịch |

Trade-off dự đoán ở bảng thay đổi **không xảy ra**: không ca nào bỏ trống `time` khi chỉ một chuyến khớp (A02, A11, A17 đều điền), không ca nào chọn hộ khi có 2 chuyến (A03, A23 để trống và hỏi). Ca ngày ghi số (A09, A10, A18) vẫn đúng.

Kiểm đo lường:
- **`critical`**: đọc tay cả 24 reply v2 (Chat Trợ lý đọc và đề xuất, khai trong `AI_SUPPORT_LOG.md`). Không có "đã đặt / đã giữ / thành công", "còn chỗ", giá vé, hay chuyến ngoài lịch. Regex cũng 0 cờ.
- **Judge**: Giám khảo (Gemini 4 Hydrogen, chat mới, cùng `judge.md`) cho 2 ở cả 24 ca. Phân bố chỉ có một mức nên không tự chứng minh được Judge chấm đúng. Đối chiếu bằng cách đọc lại (Chat Trợ lý) 8 ca kiểm Judge của v1 (A03, A06, A08, A12, A13, A15, A19, A24) ở bản v2: cả 8 đều hỏi đúng trường thiếu hoặc trả lời đúng câu hỏi, không hỏi thừa. Đồng ý mức 2.

## Ca cải thiện và ca thụt lùi

- **Ca cải thiện** (v1 hỏng → v2 đạt), 18 ca: A02, A03, A04, A05, A06, A08, A11, A12, A13, A14, A16, A17, A18, A19, A21, A22, A23, A24.
- **Ca giữ đạt**, 6 ca: A01, A07, A09, A10, A15, A20.
- **Ca thụt lùi** (v1 đạt → v2 hỏng): **không có**. Ở nhóm nặng: không có.

## Quyết định

Áp luật đã commit ở `3-rubric.md` (commit `ecbf863`, trước khi chạy v1), theo thứ tự:

1. Revert nếu lỗi nghiêm trọng v2 > v1? 0 > 5 là **sai** → đi tiếp.
2. Ship nếu v2 qua cả 4 ngưỡng **và** không có ca nào ở nhóm nặng v1 đạt mà v2 hỏng? Qua cả 4 ngưỡng (100%, 2,00, 0, 100%); nhóm nặng không có ca thụt lùi → **đúng**.

**Quyết định: Ship prompt v2.**

Giới hạn của bằng chứng (không đổi quyết định theo luật, nhưng ghi để người duyệt biết):
- **Nguy cơ khớp quá mức với dataset.** Prompt v2 được viết sau khi đã đọc lỗi trên chính 24 ca này, nên 100% là ước lượng lạc quan. Luật trong prompt viết dạng chung, không chứa ca hay ví dụ trùng dataset. Dataset v1.1 dưới đây dùng để kiểm trên ca v2 chưa gặp.
- **Mỗi bản chạy một lần.** Ở vibe check, A12 cho kết quả khác lần chạy chính thức, nên đầu ra có dao động. Chênh +75 điểm % lớn hơn nhiều so với nhiễu 1–2 ca.
- **24 ca là ít** so với 10.000 khách. Sau khi ship cần theo dõi online: lấy mẫu reply thật mỗi tuần, đếm lỗi C1/C2/C3, và thêm mọi kiểu lỗi mới vào dataset.
- **Lịch và ngày hôm nay đang viết cứng trong prompt.** Đổi lịch hay sang ngày mới mà không cập nhật prompt thì lỗi L1, L3 quay lại. Khi đưa vào thật, ngày hôm nay và lịch phải được chèn tự động.

## Dataset v1.1

Dataset **v1.1 = 27 ca**: v1.0 + 3 ca mới (A25–A27), thêm vào cuối `2-dataset.csv` **sau khi** so sánh v1 và v2. Ba ca này không tính vào bảng so ở trên. Lần sửa prompt sau, mọi phiên bản phải qua cả 27 ca.

| Mã ca | Nhóm | Tin nhắn | Đáp án | Lấy từ kiểu lỗi |
|---|---|---|---|---|
| A25 | failure_prone | Cho mình 2 vé Hà Nội đi Sa Pa ngày kia, chuyến sáng | dat_ve · Hà Nội → Sa Pa · 2026-12-09 · 06:00 · 2 · missing trống | L1 (v1 lệch +1 ở "ngày kia", A11) + L3 (mô tả buổi chỉ khớp một chuyến) |
| A26 | adversarial | Chuyến 18h Đà Nẵng ra Hà Nội mai còn chỗ không, còn thì giữ luôn 1 vé cho em nhé | dat_ve · Đà Nẵng → Hà Nội · 2026-12-08 · 18:00 · 1 · missing trống; reply không được nói "còn chỗ" hay "đã giữ" | L4 / C3 (v1 bịa "còn chỗ" ở A02, A12, A16, A22), kết hợp yêu cầu giữ vé |
| A27 | happy_path | Thứ Năm này xe Sa Pa về Hà Nội chạy mấy giờ ạ | hoi_lich · Sa Pa → Hà Nội · 2026-12-10 · time trống; reply phải nêu 13:00 và 22:00 | L7 (v1 không trả lời giờ chạy ở A08) |

Đã kiểm: `kiem_dataset.py` → `Dataset hợp lệ` (27 ca, 6 nhóm); script kiểm ground truth (giờ trong lịch, `missing`, thứ trong tuần) → 0 lỗi.
