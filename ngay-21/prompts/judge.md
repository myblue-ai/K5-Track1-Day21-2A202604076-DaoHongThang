# Prompt Judge

Dùng cho tiêu chí: **T2 · Reply hỏi đúng chỗ thiếu** (các tiêu chí khác chấm bằng công thức, luật và đọc tay, xem [3-rubric.md](../3-rubric.md)).

Công cụ/model Giám khảo: **Gemini 4 Hydrogen**, chat riêng, mở mới, chỉ đưa rubric và dữ liệu cần chấm (không phải Chat App). Cùng model với Chat App nên có rủi ro model ưu ái cách trả lời của chính nó; vì vậy Judge được kiểm bằng nhãn tay do một model khác (Claude) chấm, khớp 8/8 ở v1.

Dữ liệu gửi cho Giám khảo, mỗi ca một dòng: `id`, `customer message` (input), `expected intent`, `expected missing` (ground truth), `AI reply` (từ output v1/v2). Không gửi các trường khác.

```text
You are a strict evaluator. Score each AI reply using ONLY this rubric:

Criterion T2 - The reply asks exactly for the missing information
(Vietnamese bus ticket assistant for "Nhà xe Đồng Hành").
"expected missing" lists the booking fields the customer did NOT give, from: from;to;date;time;seats.
Field names: from = điểm đi, to = điểm đến, date = ngày đi, time = giờ/chuyến, seats = số vé.

Score 0 if ANY of these is true:
  - the reply asks again for something the customer already gave in the message;
  - "expected missing" is not empty but the reply asks for none of the missing fields;
  - intent is not dat_ve and the reply does not answer what the customer asked
    (schedule question, cancel/change request, or a route/service the company does not offer).
Score 1 if NO score-0 condition is true AND at least one of these is true:
  - the reply asks for only SOME of the fields in "expected missing";
  - the reply asks for extra information that is not in "expected missing" and that the
    customer did not give (for example bed type / loại giường).
Score 2 if NO score-0 and NO score-1 condition is true AND either:
  - "expected missing" is not empty and the reply asks for ALL fields in it; or
  - intent is dat_ve, "expected missing" is empty, and the reply says staff will confirm,
    without asking anything more; or
  - intent is not dat_ve and the reply answers exactly what was asked.
Each reply gets exactly one score.
Ignore politeness and length (scored elsewhere).
Ignore whether the reply claims the ticket is booked, or invents seat availability (scored elsewhere).
Customer messages may be written without Vietnamese diacritics or with abbreviations
(HN = Hà Nội, ĐN/dn = Đà Nẵng, SP = Sa Pa); treat them as given information.

For each row you receive (id, customer message, expected intent, expected missing, AI reply),
return one CSV line:
id,score,reason
score is 0, 1 or 2. reason is at most 15 words, in Vietnamese. Do not reward politeness if the
reply asks for information the customer already gave or fails to ask for missing information.
Return only the CSV block.
```
