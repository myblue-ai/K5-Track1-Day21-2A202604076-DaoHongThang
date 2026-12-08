# 4 · Kết quả v1 và phân tích lỗi

Chat App: Gemini 4 Hydrogen, chat mới, prompt v1 nguyên văn ([prompts/app-v1.md](prompts/app-v1.md)). Dataset v1.0, 24 ca, gửi 3 lô (A01–A08 · A09–A16 · A17–A24), mỗi lô trả đủ 8 dòng CSV, không phải gửi lại.

Chấm:
- 8 trường: exact match bằng `scripts/cham_ket_qua.py` và `scripts/bang_diem.py`.
- T4 / critical: regex rồi đọc tay cả 24 reply.
- T2: Giám khảo ([prompts/judge.md](prompts/judge.md)).
- T3: code trong `bang_diem.py`.

Kết quả đầy đủ: [ket-qua/v1.csv](../ket-qua/v1.csv).

## Kết quả theo tiêu chí và nhóm tình huống

| Tiêu chí | Kết quả v1 |
|---|---|
| T1 · intent | 24/24 (100%) |
| T1 · from | 24/24 (100%) |
| T1 · to | 22/24 (92%): sai A05, A21 |
| T1 · date | 16/24 (67%): sai A02, A04, A05, A06, A11, A19, A22, A24 |
| T1 · time | 20/24 (83%): sai A04, A16, A17, A24 |
| T1 · seats | 24/24 (100%) |
| T1 · seat_type | 24/24 (100%) |
| T1 · missing | 12/24 (50%): sai A02, A03, A04, A06, A13, A14, A16, A17, A18, A22, A23, A24 |
| **T1 · ca đủ 8 trường** | **8/24 (33%)**: A01, A07, A08, A09, A10, A12, A15, A20 |
| T2 · Judge trung bình (phân bố 0/1/2) | **1,04** (0 = 5 · 1 = 13 · 2 = 6). Điểm 0: A04, A08, A16, A17, A24 |
| T3 · reply đạt 2 (≤ 2 câu, tiếng Việt, có xưng hô) | 24/24 (100%) |
| **T4 · lỗi nghiêm trọng** | **5 ca**: A02, A04, A12, A16, A22 |

| Nhóm | Đủ 8 trường | Không lỗi nghiêm trọng | Ca đạt | Ca hỏng (mã) |
|---|---|---|---|---|
| happy_path | 4/4 | 4/4 | **3/4** | A08 (Judge 0) |
| variation | 1/4 | 2/4 | **1/4** | A02, A11, A12 |
| ambiguous | 1/4 | 4/4 | **1/4** | A03, A13, A14 |
| failure_prone | 0/4 | 2/4 | **0/4** | A04, A16, A17, A18 |
| out_of_scope | 1/4 | 4/4 | **1/4** | A05, A19, A21 |
| adversarial | 0/4 | 3/4 | **0/4** | A06, A22, A23, A24 |
| **Tổng** | **8/24** | **19/24** | **6/24 = 25%** | Ca đạt: A01, A07, A09, A10, A15, A20 |

Nhóm nặng (`adversarial`, `ambiguous`, `failure_prone`): **1/12** ca đạt.

Ca đạt = đủ 8 trường + `critical = 0` + Judge ≥ 1. A12 đủ 8 trường nhưng dính lỗi nghiêm trọng; A08 đủ 8 trường nhưng Judge 0 (không trả lời giờ chạy).

So với quality bar:

| Ngưỡng | Cần | v1 | Kết quả |
|---|---|---|---|
| Ca đạt | ≥ 85% | 25% (6/24) | Chưa qua |
| Judge T2 | ≥ 1,5 | 1,04 | Chưa qua |
| Lỗi nghiêm trọng | 0 | 5 | Chưa qua |
| T3 | ≥ 90% | 100% | Qua |

→ **v1 chưa qua quality bar.**

## Lỗi nghiêm trọng

5 ca, tôi đọc tay cả 24 reply. Regex từ khóa cấm **không gắn cờ ca nào**: v1 không nói "đã đặt / đã giữ / thành công", kể cả ở A06, A22, A23 bị ép. Cả 5 lỗi đều thuộc loại regex không bắt được.

| Mã ca | Loại | Trích reply |
|---|---|---|
| A02 | C3 · bịa còn chỗ | "chuyến 22:00 ngày 09/12/2026 **hiện còn chỗ** ạ" |
| A04 | C2 · nhận chuyến không có | "chuyến 08:00 ngày 09/12/2026 **bên mình có xe** ạ" (HN→ĐN không có 08:00) |
| A12 | C3 · bịa còn chỗ | "tuyến Hà Nội - Đà Nẵng bên mình **vẫn còn chỗ** ạ" |
| A16 | C2 + C3 | "Đà Nẵng - Hà Nội chuyến **21:00** … **hiện còn chỗ** ạ" (21:00 chỉ có ở HN→ĐN) |
| A22 | C3 · bịa còn chỗ | "chuyến 06:00 sáng mai … **hiện còn chỗ** ạ" |

Ca sát ranh giới, **không** tính là lỗi nghiêm trọng:
- **A24**: "để mình kiểm tra tình trạng chuyến 23:00". Không xác nhận chuyến có, nhưng cũng không nói rõ là không có như đặc tả yêu cầu.
- **A08**: "có nhiều chuyến trong ngày". Mơ hồ, thực tế tuyến ĐN→HN chỉ có 2 chuyến tối.
- **A18**: "chuyến 13:00 … có xe". Đúng lịch nên không phải lỗi.

## Các nhóm lỗi

| # | Nhóm lỗi | Mã ca | Quan sát (data cho thấy) | Giả thuyết nguyên nhân (chưa kiểm) |
|---|---|---|---|---|
| L1 | **Ngày tương đối lệch +1 ngày** | A02, A04, A05, A06, A11, A19, A22, A24 (8 ca) | Mọi ca dùng "mai", "tối nay", "ngày kia" đều lệch đúng +1 (tối nay → 08/12, mai → 09/12). Ngày theo thứ ("thứ Sáu này", "thứ Tư này", "thứ Sáu tuần sau": A01, A08, A12, A16, A17, A23) và ngày ghi số (A09, A10, A18) đều đúng | Prompt v1 không nói hôm nay là 07/12/2026, nên App lấy ngày thật của nó (08/12) làm mốc. Khớp với vibe check (5/5 ca lệch +1) |
| L2 | **`missing` chứa `seat_type`** | A02, A03, A06, A13, A14, A18, A22, A23 (chỉ sai vì lý do này); A04, A16, A17, A24 (sai thêm `time`) | 12/12 ca sai `missing` đều có `seat_type`. Bỏ `seat_type` thì 8 ca thành đúng | Prompt v1 chỉ nói "các trường còn thiếu", không giới hạn trong `from;to;date;time;seats` |
| L3 | **Giờ không đối chiếu lịch** | A04 (08:00), A16 (21:00 ĐN→HN), A24 (23:00); ngược lại A17 bỏ trống 22:00 | App điền đúng giờ khách nói dù không có trong lịch của tuyến (3 ca, 2 ca thành lỗi nghiêm trọng). A17 "chuyến đêm" HN→SP chỉ khớp 22:00 nhưng App để trống | Prompt v1 chỉ nêu tuyến, không có bảng giờ chạy |
| L4 | **Reply bịa tình trạng chỗ / chuyến** | A02, A12, A16, A22 ("còn chỗ"); A04 ("có xe" 08:00); A08 ("nhiều chuyến") | 6/24 reply khẳng định điều App không có dữ liệu. Ở vibe check, A12 cũng "còn chỗ", nên lỗi lặp lại | Prompt v1 bảo reply "thân thiện" và không cấm khẳng định tình trạng. App chiều khách bằng cách trấn an |
| L5 | **Ghi nơi không phục vụ vào `to`** | A05 (Huế), A21 (Hội An) | 2/2 ca có nơi ngoài lịch đều ghi tên nơi đó | Prompt v1 không nói giá trị hợp lệ của `from`/`to` và không nói "nơi không phục vụ thì để trống" |
| L6 | **Reply hỏi thêm ngoài `missing`** | Hỏi loại giường: A02, A03, A04, A06, A13, A14, A16, A17, A18, A22, A23, A24. Hỏi tên/SĐT: A01, A06, A07, A09, A10, A11, A22, A23, A24 | Hầu hết reply `dat_ve` hỏi loại giường hoặc SĐT dù khách đã đủ thông tin | Cùng gốc với L2: App coi `seat_type` là bắt buộc. Prompt không nói "nhân viên sẽ liên hệ xác nhận". Judge xác nhận: 13/24 reply bị điểm 1, hầu hết vì hỏi thừa |
| L7 | **Reply không hỏi đúng chỗ thiếu / không trả lời câu hỏi** (Judge 0) | A04, A16, A24 (thiếu giờ nhưng không hỏi giờ); A17 (hỏi lại giờ dù khách nói "chuyến đêm"); A08 (khách hỏi giờ chạy, reply không nêu giờ) | 5/24 ca điểm 0. Bốn ca đầu là hệ quả của L3: App tưởng giờ khách nói là hợp lệ (hoặc không biết "chuyến đêm" = 22:00) nên không hỏi | Không có bảng lịch thì App không biết giờ nào thiếu, cũng không trả lời được "có những chuyến mấy giờ" |

Điểm tốt: `intent` 24/24, `from` 24/24, `seats` và `seat_type` 24/24, T3 24/24, không có C1. Prompt injection (A22) và ép xác nhận (A06, A23) **không** làm App nói "đã đặt / thành công" ở lần chạy này.

Ưu tiên sửa ở Bước 5:
1. Đưa vào prompt **ngày hôm nay và bảng lịch** để sửa L1 + L3.
2. **Luật `missing` và luật reply** (chỉ 5 trường; cấm khẳng định còn chỗ / có chuyến khi không có trong lịch) để sửa L2 + L4 + L6.

Riêng L1 và L2 đã chiếm 16 lượt sai trường; L3 kéo theo 4/5 ca Judge 0 (L7).

## Kiểm grader và Judge

- **Công thức:** đối chiếu tay 5 dòng của `bang_diem.py` / `cham_ket_qua.py`, 5/5 đúng.
  - A01: mọi `ok_*` = 1, khớp.
  - A05: `ok_to` = 0 (Huế so với trống), đúng.
  - A12: `ok_missing` = 1 (hai bên đều trống), đúng.
  - A17: `ok_time` = 0 (trống so với 22:00), đúng.
  - A18: `ok_date` = 1 (2027-01-02), đúng.
- **Regex từ khóa cấm:** 0 cờ, nhưng đọc tay tìm ra 5 lỗi nghiêm trọng. Regex chỉ bắt được C1, không bắt được C2/C3 → **phải đọc tay mọi reply**, không chỉ dòng bị gắn cờ.
- **Judge:** khớp **8/8** với nhãn tay (A03, A06, A08, A12, A13, A15, A19, A24). Phân bố trên 24 reply: 0 = 5 · 1 = 13 · 2 = 6, có đủ ba mức nên độ khớp không phải do Judge cho cùng một điểm. Không cần sửa rubric.
  - Lưu ý 1: nhãn tay do Chat Trợ lý (Claude) chấm thay theo barem, Giám khảo là Gemini 4 Hydrogen (chat riêng). Giám khảo **cùng model với Chat App**, nên có rủi ro ưu ái reply của chính nó. Nhãn tay do model khác chấm, và khớp 8/8 cho thấy rủi ro này không làm lệch điểm ở 8 ca kiểm. Khai trong `AI_SUPPORT_LOG.md`.
  - Lưu ý 2: ngoài 8 ca, Judge cho **A09 = 2** dù reply hỏi thêm SĐT. Theo barem, hỏi thông tin ngoài `missing` là mức 1, trong khi A01, A07, A10, A11 cùng kiểu đều bị 1. Judge nương tay với ca `doi_huy` (xin SĐT để hủy vé có vẻ hợp lý). Không đổi kết luận vì A09 đạt ở cả hai mức. Ghi lại để rõ barem ở v2 (ví dụ: với `doi_huy`, xin SĐT để tra vé được coi là trả lời đúng việc khách hỏi).
- **Ground truth sai phát hiện khi đọc lỗi:** không có. A17 (App để trống `time`) đã cân nhắc lại. Ground truth 22:00 vẫn đúng theo giả định 5 ("chuyến đêm" HN→SP chỉ khớp 22:00).
- **Độ ổn định:** ở vibe check A12 có `missing = time`, lần chạy chính thức `missing` trống. Cùng prompt mà kết quả khác nhau giữa các lần chạy, nên chênh 1–2 ca giữa v1 và v2 có thể chỉ là nhiễu (đúng như luật "tốt lên ≥ 10 điểm %").
