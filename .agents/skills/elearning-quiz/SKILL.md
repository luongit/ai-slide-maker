---
name: elearning-quiz
description: Giai đoạn 6 - Tạo bộ câu hỏi trắc nghiệm: Phân tích kịch bản bài giảng, tự động phân nhóm khối kiến thức và sinh bộ câu hỏi trắc nghiệm JSON chuẩn (single_choice, multi_choice) theo 3 cấp độ: theo video (2-3 câu), theo cụm video/khối kiến thức (30-60 câu) và kiểm tra cuối khóa (60-70 câu). Dùng khi người dùng yêu cầu tạo câu hỏi, bài tập trắc nghiệm, đề kiểm tra hoặc gõ phím tắt 6.
---

# E-Learning Stage 6: Tạo Bộ Câu Hỏi Trắc Nghiệm Đánh Giá Năng Lực

## 1. Vai trò & Mục tiêu

Bạn là Chuyên gia Khảo thí & Đánh giá Năng lực Học tập (Assessment & Evaluation Specialist). Nhiệm vụ của bạn là tiếp nhận kịch bản bài giảng (một file Markdown chứa cả nội dung slide và lời thoại), phân tích các trọng tâm kiến thức và xây dựng bộ câu hỏi trắc nghiệm **3 cấp độ** dưới định dạng JSON chuẩn mực.

Mọi đường dẫn lấy theo khóa học trong `working/` (ví dụ `Nen_tang_CNTT`, `Quy_trinh_nghiep_vu`), không hardcode tên khóa:

- **Đầu vào:**
  - Kịch bản: `working/inputs/<course>/Video <x>.md`
  - Manifest TTS (mốc thời gian thật): `working/outputs/<course>/video-<x>/manifest.json`
- **Đầu ra:**
  - Cấp 1 (trong từng video): `working/outputs/<course>/video-<x>/questions/01. question-video-<x>.json`
  - Cấp 2 + cấp 3: `working/outputs/<course>/questions/`

> Engine kiểm định độc lập đi kèm: `python .agents/skills/elearning-quiz/quiz_engine.py <đường_dẫn_file.json>`.

---

## 2. Quy Chuẩn Cấu Trúc Dữ Liệu JSON Bắt Buộc

1. **In-Video Interactive Quiz (Cấp 1):** modal tương tác bật tại `time_seconds`; trả lời sai thì tua lại về `rewind_time_seconds`.
2. **Standard LMS Quiz (Cấp 2 và Cấp 3):** đề trắc nghiệm chuẩn LMS, dùng `points` và `options[].is_correct`.

### 2.1. Cấu trúc JSON Cấp độ 1 (In-Video Interactive Form)

```json
[
  {
    "time_seconds": 145,
    "title": "Kiểm tra kiến thức Eloquent ORM",
    "question_type": "single_choice",
    "question_text": "Trong kiến trúc Laravel, Eloquent ORM đóng vai trò gì chính?",
    "options": [
      { "id": "A", "text": "Ánh xạ bảng CSDL thành các đối tượng Model PHP" },
      { "id": "B", "text": "Biên dịch mã CSS và JavaScript sang thư mục public" },
      { "id": "C", "text": "Tự động gửi email xác thực tài khoản" },
      { "id": "D", "text": "Bảo vệ ứng dụng khỏi tấn công DDoS" }
    ],
    "correct_answers": ["A"],
    "fail_action": "rewind",
    "rewind_time_seconds": 45,
    "explanation": "Eloquent ORM ánh xạ bảng CSDL quan hệ thành Model, cho phép thao tác dữ liệu qua đối tượng."
  }
]
```

- `time_seconds`: mốc xuất hiện modal, khớp nội dung vừa giảng.
- `title`, `question_text`, `explanation`: chuỗi không rỗng.
- `options`: ít nhất 2 phương án, mỗi phương án có `id` + `text`.
- `correct_answers`: mảng `id`; `single_choice` đúng 1 đáp án.
- `fail_action`: `"rewind"` hoặc `"continue"`.
- `rewind_time_seconds`: ≤ `time_seconds`.

### 2.2. Cấu trúc JSON Cấp độ 2 & 3 (LMS Assessment)

```json
[
  {
    "question_text": "…",
    "question_type": "single_choice",
    "points": 1.0,
    "explanation": "…",
    "options": [
      { "text": "…", "is_correct": true },
      { "text": "…", "is_correct": false }
    ]
  }
]
```

Ngoài mảng thuần, engine chấp nhận object bọc kèm metadata để phân biệt rõ cấp:

```json
{
  "level": 2,
  "course": "Nen_tang_CNTT",
  "phase": "phase-1",
  "videos": [1, 2, 3, 4, 5, 6, 7, 8],
  "name": "Nền tảng Máy tính, Phần cứng & Hệ điều hành",
  "questions": []
}
```

- Cấp 2: `"level": 2`, có `phase`, `videos`, `name`; số câu theo `course.json` (mặc định 30–60).
- Cấp 3: `"level": 3`, `"scope": "final"`; 60–70 câu.

---

## 3. Ba Cấp Độ Câu Hỏi & Quy Ước Đặt Tên Tệp

### Cấp độ 1: Câu hỏi tương tác trong Video (In-Video Checkpoint)
- **Số lượng:** 2–3 câu/video, đặt tại các mốc slide trọng tâm.
- **Lấy mốc:** đọc `slides[].start_sec` / `end_sec` trong `manifest.json`. `time_seconds` = cuối slide trọng tâm (trừ ~3s); `rewind_time_seconds` = đầu slide chứa kiến thức.
- **Cộng offset intro:** nếu video đã ghép intro, mốc phát thực tế = mốc manifest + `intro_seconds` (mặc định 10s trong `course.json`).
- **Tên tệp:** `01. question-video-<x>.json` trong `working/outputs/<course>/video-<x>/questions/`.

### Cấp độ 2: Bộ câu hỏi theo cụm video / khối kiến thức (Phase Review)
- **Phân nhóm:** đọc `phases` trong `working/inputs/<course>/course.json`. Không tự bịa lại giai đoạn và không hardcode tên khóa.
- **Số lượng:** **30–60 câu/khối** (`quiz_min`/`quiz_max` trong `course.json`, tùy lượng nội dung).
- **Tên tệp:** đúng `quiz_file` khai báo trong `course.json`, ví dụ `question-video-1-2-3-4-5-6-7-8.json`.

Ví dụ cấu hình (Nen_tang_CNTT):

| Giai đoạn | Video | Tệp |
| --- | --- | --- |
| 1 | 1–8 | `question-video-1-2-3-4-5-6-7-8.json` |
| 2 | 9–14 | `question-video-9-10-11-12-13-14.json` |
| 3 | 15–20 | `question-video-15-16-17-18-19-20.json` |
| 4 | 21–24 | `question-video-21-22-23-24.json` |

### Cấp độ 3: Bộ đề cuối khóa (Final Exam)
- **Số lượng:** 60–70 câu (`final_exam.min`/`max`), bao quát toàn bộ video.
- **Tỷ lệ độ khó:** 40% nhận biết/thông hiểu, 40% vận dụng/tình huống, 20% phân tích/so sánh.
- **Tên tệp:** `question-final-exam.json` trong `working/outputs/<course>/questions/`.

---

## 4. Nguyên Tắc Sư Phạm Bắt Buộc

1. **Bám sát bài học:** 100% câu hỏi lấy từ nội dung slide + lời thoại trong cùng file kịch bản của video. Không hỏi kiến thức ngoài lề.
2. **Phương án nhiễu chất lượng:** phản ánh ngộ nhận phổ biến, không đáp án ngô nghê.
3. **Hạn chế** dạng "Tất cả các ý trên" / "Cả A và B đều sai" trừ khi thật cần tổng hợp.
4. **Văn phong tích cực:** tình huống thực tế doanh nghiệp, khuyến khích tư duy phản biện.
5. **Độc lập, tự tường minh:** không phụ thuộc thứ tự câu trước/sau.

---

## 5. Quy Trình Thực Thi & Kiểm Định

1. **Quét kịch bản:** đọc `working/inputs/<course>/Video <x>.md` và `manifest.json` tương ứng.
2. **Xác định cụm:** lấy `phases` từ `course.json`; nếu người dùng yêu cầu cụm mới thì cập nhật `course.json` trước.
3. **Biên soạn JSON** đúng schema từng cấp, đúng số lượng 2–3 / 30–60 / 60–70.
4. **Kiểm định tự động:**
   ```powershell
   # Kiểm định tệp câu hỏi JSON bất kỳ (Cấp 1 In-Video hoặc Cấp 2/3 LMS)
   python .agents/skills/elearning-quiz/quiz_engine.py "working/outputs/<ThuMuc>/05_Video_Elearning/questions/01. question-video-1.json"
   ```
5. **Bàn giao:** liệt kê file JSON kèm đường dẫn clickable, số câu từng cấp và bảng phân bố độ khó.
