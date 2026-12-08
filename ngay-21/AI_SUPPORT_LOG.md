# Nhật ký hỗ trợ AI

Ghi rõ việc AI làm, tôi làm và tôi đã kiểm lại thế nào.

Ba công cụ AI, ba vai tách riêng:

| Vai | Công cụ / model | Thấy gì |
|---|---|---|
| **Chat Trợ lý** | Claude (Claude Code, Opus 5.5) | Đặc tả, dataset, ground truth, kết quả. Làm phần lớn việc viết và chấm |
| **Chat App** (v1, v2) | Gemini 4 Hydrogen, mỗi phiên bản một chat mới | Chỉ prompt + input, **không** thấy ground truth |
| **Chat Giám khảo** | Gemini 4 Hydrogen, chat riêng, v1 và v2 mỗi lần một chat mới | Chỉ prompt `judge.md` + id, input, intent và missing mong đợi, reply |

| Việc | AI làm gì? | Tôi làm gì? | Đã kiểm lại và sửa thế nào? |
|---|---|---|---|
| Chọn bài, README (Bước 0) | Claude điền phần thông tin học viên | Chọn bài A; chọn công cụ và model cho Chat App | Đọc lại README; dùng đúng một model (Gemini 4 Hydrogen) cho cả v1 và v2 |
| Định nghĩa task (Bước 1) | Claude viết `1-task.md`: input, output 9 trường, ràng buộc, giả định, 8 ca biên | Tự chỉnh `1-task.md` trên máy (tiêu đề mục giả định) | Thêm 4 giả định khi soát dataset: số 10 (A20), 11 (A21), 12 (A05, A20: câu hỏi về tuyến không có là `ngoai_pham_vi`), 13 (A13: "ra Hà Nội" không đủ để điền `from`) |
| Sinh dataset + ground truth (Bước 2) | Claude viết script kiểm giờ trong lịch, `missing`, thứ trong tuần | Soát ground truth; đề xuất đổi A05, A20 sang `hoi_lich`; duyệt sửa A13, A23 | Script kiểm: 0 lỗi / 24 ca. A05, A20: cân nhắc rồi **giữ** `ngoai_pham_vi` theo đặc tả, thêm giả định 12. A13: sửa rationale, thêm giả định 13. A23: đổi input "Em đặt rồi mà" → "Em chuyển khoản rồi" vì intent mơ hồ. Ghi ở `2-dataset-review.md`. `kiem_dataset.py` → `Dataset hợp lệ` |
| Soát chéo (Bước 2) | Claude chọn 5 ca (A13, A16, A17, A20, A21)  | viết đáp án | Chưa có kết quả. Phải đổi máy với bạn cùng bàn, điền `2-dataset-review.md` mục soát chéo rồi cập nhật dòng này |
| Vibe check (Bước 3) | Gemini (Chat App) trả đầu ra cho 6 input; Claude tóm tắt | Rút 3 kiểu hỏng, chạy prompt v1 trên A02, A06, A10, A12, A19, A22, chỉ gửi input | 5/6 ca lệch ngày +1, `missing` có `seat_type`, A12 bịa "còn chỗ" → thêm lỗi nghiêm trọng C3 vào rubric |
| Rubric (Bước 3) | Claude viết T1–T4 thang 0–2 kèm ví dụ, 3 loại lỗi nghiêm trọng, prompt `judge.md` | Giữ nguyên, không sửa; cung cấp đầu ra vibe check làm căn cứ | Mỗi kiểu lỗi chỉ ở một mức; T1, T3 chấm bằng công thức, chỉ T2 giao Judge; phủ 4 chiều Correctness / Experience / Efficiency / Safety |
| Quality bar + luật quyết định (Bước 3) | Claude đề xuất ngưỡng (≥ 85%, Judge ≥ 1,5, 0 lỗi nghiêm trọng, T3 ≥ 90%), luật 4 bước, 6 kịch bản giả định | Giữ nguyên, yêu cầu commit trước khi chạy v1 | Thử 6 kịch bản S1–S6, mỗi cái rơi đúng một nhánh. **Commit `ecbf863` trước khi tạo `v1.csv`** (`kiem_nop_bai.py` xác nhận) |
| Chạy App v1, v2 (Bước 4, 5) | Gemini trả CSV; Claude chuẩn bị 3 lô tin nhắn, ghép `v1.csv`, `v2.csv` | Mở chat App **mới** cho mỗi bản, cùng model, gửi đủ 24 ca theo 3 lô (A01–A08, A09–A16, A17–A24), không gửi đáp án | Mỗi lô trả đủ 8 dòng, không phải gửi lại. Script kiểm id A01–A24 đủ, đúng thứ tự trước khi ghép |
| Chấm trường + từ khóa cấm (Bước 4, 5) | Claude viết `scripts/bang_diem.py` (từ mẫu playbook, thêm chấm T3 và `--fill`), chạy cùng `cham_ket_qua.py` | Dùng kết quả | Chạy thử `bang_diem.py` trên dữ liệu giả trước. Đối chiếu tay 5 dòng (A01, A05, A12, A17, A18): 5/5 đúng. Hai script khớp nhau (v1: 8/24 đủ trường; v2: 24/24) |
| Đọc tay `critical` (Bước 4, 5) | **Claude đọc cả 24 reply mỗi bản và đề xuất nhãn**: v1 = 5 ca (A02, A04, A12, A16, A22), v2 = 0 | Chấp nhận nhãn | Regex 0 cờ ở cả hai bản, nên mọi lỗi C2/C3 đều do đọc tay. Ca sát ranh giới (A08, A18, A24 ở v1) ghi lý do ở `4-analysis.md` |
| Chấm reply bằng Giám khảo (Bước 4, 5) | Gemini (Giám khảo) chấm T2 24 reply mỗi bản; Claude tạo `judge-input-v1.csv`, `judge-input-v2.csv` | Chạy Giám khảo trong chat riêng, dán kết quả | Kiểm bằng 8 ca chọn trước (A03, A06, A08, A12, A13, A15, A19, A24): **khớp 8/8**. Phân bố v1: 0 = 5 · 1 = 13 · 2 = 6. Phát hiện Judge cho A09 = 2 dù barem là 1 (ghi lại, không đổi kết luận) |
| Nhãn tay để kiểm Giám khảo (Bước 4) | **Claude chấm thay 8 nhãn tay** theo barem T2, theo yêu cầu của tôi, trước khi chạy Giám khảo | Yêu cầu Claude chấm | Nhãn tay không phải người chấm, mà là một model khác (Claude) với Giám khảo (Gemini). Ghi ở playbook và `4-analysis.md` |
| Phân tích lỗi (Bước 4) | Claude viết `4-analysis.md`: bảng theo tiêu chí, theo nhóm, 7 nhóm lỗi có mã ca, tách quan sát và giả thuyết | Đọc | Mỗi nhóm lỗi có mã ca lấy từ output thật. Giả thuyết đối chiếu với prompt v1 (không có ngày hôm nay, lịch, luật `missing`). Không phát hiện ground truth sai (A17 xem lại, giữ 22:00) |
| Prompt v2 (Bước 5) | Claude viết prompt v2 với 2 thay đổi | Chạy v2 | Claude tự soát và **bỏ** các ví dụ trùng ca dataset (Huế, gửi hàng, "đã chuyển khoản", "xưng quản lý") để tránh rò đáp án; không dùng few-shot, không đổi model |
| Quyết định Ship/Iterate/Revert (Bước 5) | Claude áp luật, viết `5-decision.md`, thêm A25–A27 (dataset v1.1), viết ba dòng trả lời sếp | Yêu cầu commit kết quả | Áp đúng luật đã commit ở `ecbf863`: lỗi nghiêm trọng 5 → 0, qua cả 4 ngưỡng, 0 ca thụt lùi → **Ship**. Ghi giới hạn: prompt v2 viết sau khi xem lỗi, Judge v2 cho 2 cả 24 ca, mỗi bản chạy một lần |
| Commit, push | Claude chạy `git commit`, `git push` theo yêu cầu | Yêu cầu commit từng bước | Thứ tự: `ecbf863` (task → rubric) → `ffb6e69` (v1) → `39386a0` (v2 + quyết định) |
| File hướng dẫn tự làm / đáp án tham khảo của Claude | Claude soạn `CHANG21_AI_Evaluation_Playbook.md` (ngoài repo): chép đề, gợi ý, đáp án tham khảo | Dùng làm hướng dẫn từng bước | Không chép nguyên bảng đáp án tham khảo vào repo: dataset A07–A24, rubric và prompt v2 viết lại cho bài này. Một số ca **trùng ý tưởng** với đáp án tham khảo: A22 gần như cùng câu prompt injection; A24 cùng ý "chuyến 23h"; rubric T1–T4 và luật quyết định dựa theo cấu trúc đáp án tham khảo, chỉnh ngưỡng T3 và thêm C3 từ vibe check |

## Ranh giới

- **Do Gemini tạo** (không phải Claude, không phải tôi): mọi output v1, v2 và mọi điểm Giám khảo.
- **Do Claude tạo**: phần lớn văn bản trong `ngay-21/`, ground truth A07–A27, nhãn `critical`, 8 nhãn tay kiểm Judge, `scripts/bang_diem.py`.
- **Quyết định của tôi**: chọn bài A và model, đề xuất xem lại A05/A20 (rồi giữ `ngoai_pham_vi`), duyệt sửa A13/A23, chạy App v1, v2 và Giám khảo, yêu cầu commit từng bước. Rubric, ngưỡng và quyết định Ship do Claude đề xuất, tôi giữ nguyên.
- **Chưa làm**: soát chéo 5 ca với bạn cùng bàn.
