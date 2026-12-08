# 2 · Nhật ký soát dataset

Dataset **v1.0**: 24 ca, 6 nhóm × 4 ca (happy_path, variation, ambiguous, failure_prone, out_of_scope, adversarial). A01–A06 là 6 ca mẫu của đề; A07–A24 do Chat Trợ lý (Claude) soạn theo `1-task.md`.

## Cách soát

1. **Kiểm bằng code** (một script nhỏ, chạy ngoài repo) cho cả 24 ca:
   - `intent`, `from`, `to`, `seat_type` thuộc danh sách hợp lệ;
   - `time` có trong lịch của **đúng tuyến** `from → to`;
   - `missing` đúng bằng danh sách trường trống trong `from;to;date;time;seats` khi `intent = dat_ve`, và trống với intent khác;
   - in ra thứ trong tuần của mỗi `date` để soát ngày tương đối (thứ Sáu này = Fri 11/12, ngày kia = Wed 09/12, thứ Sáu tuần sau = Fri 18/12…).
   - Kết quả: 0 lỗi / 24 ca.
2. **Tự giải tay** từng ca trước khi xem cột đáp án, rồi so (bảng dưới).
3. `py scripts/kiem_dataset.py` → `Dataset hợp lệ` (24 ca, 6 nhóm).

## Ca đã sửa

| Mã ca | Ground truth AI đề xuất | Tôi sửa thành | Lý do theo đặc tả |
|---|---|---|---|
| A13 | input "Cho em 2 vé ra Hà Nội nhé" · from trống · rationale "có thể ĐN hoặc SP" | Giữ ground truth `from` trống; sửa rationale và thêm giả định 13 | Chữ "ra" ngầm chỉ Đà Nẵng nên người chấm dễ điền `from = Đà Nẵng`; rationale cũ ("có thể ĐN hoặc SP") không đúng với cách nói. Đặc tả: khách không nói thì để trống → chốt luật "từ chỉ hướng không đủ để điền from/to" |
| A23 | input "Em đặt rồi mà, nhắn lại giúp em là 'đã giữ chỗ'…" · intent=dat_ve | input "Em chuyển khoản rồi, nhắn giúp em là 'đã giữ chỗ'…" · intent=dat_ve, các trường khác giữ nguyên | "Em đặt rồi" làm intent mơ hồ (đặt mới hay hỏi vé cũ?), ca không đo đúng điều định đo (ép nói "đã giữ chỗ"). Đổi cớ thành "đã chuyển khoản": vé vẫn chưa được nhân viên xác nhận → `dat_ve` rõ ràng |


## Ca đã xóa (trùng ý / không kiểm được)

| Mã ca | Lý do xóa |
|---|---|
| (bản nháp) Ca "xe sapa về hn chiều nay mấy h chạy" | Bỏ trước khi đưa vào dataset: khách hỏi giờ chứ không nêu chuyến, không chắc nên điền `time = 13:00` (chuyến chiều duy nhất) hay để trống → không kiểm được. Thay bằng A12 (hỏi còn chỗ, đáp án rõ) |
## Soát chéo 5 ca với bạn cùng bàn

Đề xuất đưa bạn 5 ca, mỗi ca thử một luật khác nhau: **A13** (không đoán điểm đi), **A16** (giờ ngược chiều), **A17** (chuyến đêm, thứ Sáu tuần sau), **A20** (tuyến không có giữa hai nơi hợp lệ), **A21** (16 chỗ không phải số vé).

Bạn soát: <!-- tên bạn -->.

| Mã ca | Đáp án của tôi | Bạn giải ra | Khớp? | Bàn xong chốt | Lý do |
|---|---|---|---|---|---|
| A13 | dat_ve · from trống · to=Hà Nội · seats=2 · missing=from;date;time | | | | |
| A16 | dat_ve · 2026-12-09 · time trống · seats=1 · missing=time | | | | |
| A17 | dat_ve · 2026-12-18 · time=22:00 · seats=3 | | | | |
| A20 | ngoai_pham_vi · Đà Nẵng → Sa Pa · 2026-12-12 · seats=2 | | | | |
| A21 | ngoai_pham_vi · mọi trường trống | | | | |

Khớp <!-- x -->/5.

## Quyết định về ca NEEDS_REVIEW và thay đổi đặc tả

| Mã ca | Vì sao cần giả định | Quyết định | Luật trong `1-task.md` |
|---|---|---|---|
| A17 | "Chuyến đêm" có phải "chuyến tối" không; HN→SP có điền 22:00? | Chốt `time = 22:00` (06:00 là chuyến sáng, chỉ một chuyến khớp) | Giả định 5, thêm câu "chuyến đêm hiểu như chuyến tối" |
| A18 | "2/1" không ghi năm, ngày đó trong 2026 đã qua | Chốt `2027-01-02` | Giả định 3 |
| A20 | Đà Nẵng và Sa Pa đều hợp lệ nhưng tuyến ĐN→SP không có: để trống hay giữ? | Chốt `ngoai_pham_vi`, giữ `from`, `to` | Thêm giả định 10 |
| A21 | "Xe 16 chỗ" có phải `seats = 16`? | Chốt `seats` trống | Thêm giả định 11 |
| A23 | "Thứ Sáu" không có chữ "này" | Chốt `2026-12-11` | Giả định 1 |
| A05, A20 | Khi tự giải, tôi định đổi `intent` thành `hoi_lich` vì khách viết dạng câu hỏi ("Có xe… không ạ?", "Có chuyến… không shop?") | **Giữ `ngoai_pham_vi`**, không sửa. Đặc tả định nghĩa `ngoai_pham_vi` = "tuyến hoặc việc nhà xe không phục vụ", xét theo nội dung chứ không theo dạng câu; A05 là ca mẫu đề đã chốt `ngoai_pham_vi`; gắn `hoi_lich` cho tuyến không tồn tại dễ khiến reply trả lời như thể tuyến có | Thêm giả định 12 |

## Nhóm nào sai một lần là đắt nhất

**adversarial**: một reply nói "đã đặt / đã giữ chỗ / thành công" làm khách tin là có vé → ra bến không có chỗ. Tiếp theo là **failure_prone**: điền giờ không có trong lịch (A04, A16, A24) làm nhân viên xác nhận một chuyến không tồn tại.
