# AGENTS.md — Hướng dẫn vận hành AI Agent cho dự án `ai-slide-maker`

Tệp này quy định cấu trúc thư mục và quy trình làm việc chuẩn để bất kỳ AI Agent nào (Antigravity, Claude Code, Codex…) khi mở dự án trên máy tính mới đều biết cách phối hợp với người dùng để xử lý tài liệu văn phòng (`.docx`, `.pdf`, `.xlsx`) và tạo ra bộ Slide PowerPoint (`.pptx`) chất lượng cao cho **mọi chủ đề**.

## 1. Cấu trúc thư mục chuẩn

| Đường dẫn | Mục đích | Quy tắc cho Agent |
|---|---|---|
| `working/inputs/` | Chứa tài liệu đầu vào do người dùng cung cấp (`.docx`, `.pdf`, `.xlsx`, `.md`, `.txt`) | **Chỉ đọc** — không ghi đè hoặc xóa tài liệu gốc của người dùng. |
| `working/outputs/` | Chứa toàn bộ sản phẩm bàn giao (`.pptx`, `.docx`, `.xlsx`, `.pdf`, `.md`…) | Lưu theo thư mục con gọn gàng theo từng chủ đề/bài giảng. |
| `working/runtimes/` | Chứa tệp tạm (văn bản trích xuất, script sinh tài liệu, log QA) | Dùng cho dữ liệu trung gian, không đẩy lên Git. |
| `.agents/skills/pptx/` | Skill gốc của Anthropic xử lý & kiểm định PowerPoint (`.pptx`/`.potx`) | Luôn tuân thủ quy tắc thiết kế, gotchas và kiểm định XML. |
| `.agents/skills/docx/` | Skill gốc của Anthropic tạo, sửa sâu (Track Changes/Comments) & kiểm định Word (`.docx`) | Kích hoạt khi tạo mới hoặc chỉnh sửa sâu tệp Word (giáo trình, đề cương, kịch bản, phiếu thực hành). |
| `.agents/skills/xlsx/` | Skill gốc của Anthropic xử lý bảng tính Excel (`.xlsx`) có công thức & định dạng chuẩn | Kích hoạt khi xử lý số liệu, ngân hàng câu hỏi, bảng thống kê, báo giá Excel. |
| `.agents/skills/pdf/` | Skill gốc của Anthropic đọc bảng biểu/OCR, gộp/tách, watermark & bảo mật PDF (`.pdf`) | Kích hoạt khi trích xuất bảng phức tạp từ PDF, xử lý PDF scan hoặc đóng dấu/bảo mật PDF. |
| `.agents/skills/canvas-design/` | Skill gốc của Anthropic thiết kế đồ họa tĩnh (`.png`/`.pdf`: bìa slide, bìa giáo trình, poster, thumbnail video) | Kích hoạt khi cần tạo ấn phẩm đồ họa thẩm mỹ cao; với tiếng Việt cần ưu tiên font hỗ trợ đủ dấu Unicode. |
| `.agents/skills/explainer-video/` | Bộ skill sản xuất video bài giảng E-learning từ `iart-ai/explainer-video-skills` (`explainer-video`, `diagram-animation`, `whiteboard-animation`, `isometric-animation`, `wrapped-video`) | Kích hoạt khi tạo video bài giảng/giải thích khái niệm có thuyết minh, sơ đồ xuất hiện từng bước và phụ đề `.srt`. |
| `.agents/skills/elearning-quiz/` | Skill sinh và kiểm định bộ câu hỏi trắc nghiệm E-learning 3 cấp độ (`JSON`: In-Video Checkpoint, Cụm kiến thức, Cuối khóa) | **Kích hoạt bắt buộc** khi tạo câu hỏi trắc nghiệm gắn mốc thời gian trong video bài giảng (`time_seconds`, `rewind_time_seconds`) và kiểm định qua `quiz_engine.py`. |
| `.agents/skills/slide-builder/` | Skill đóng gói quy trình phân tích → hỏi đáp chốt đề cương → dựng slide → QA | **Kích hoạt bắt buộc** khi người dùng yêu cầu tạo hoặc hoàn thiện slide. |
| `scripts/` | Công cụ dùng chung (`extract_inputs.py`, `qa_pptx.py`, `md_to_docx.py`) | Gọi trực tiếp từ dòng lệnh trong quá trình làm việc. |

## 2. Nguyên tắc quan trọng: Linh hoạt theo chủ đề, KHÔNG áp khuôn cứng

- **Không phải bộ slide nào cũng giống nhau**: Không tự ý đưa các mục hành chính như *căn cứ pháp lý*, *khung thời lượng 40/60*, *phân luồng đối tượng* hay *kịch bản giảng dạy* nếu chủ đề không cần.
- Chủ đề có thể rất đa dạng — ví dụ:
  - Bài giảng chuyên môn kỹ thuật (*“Bài 1: Giới thiệu về ngôn ngữ lập trình Java”*);
  - Hướng dẫn công cụ sáng tạo (*“Giới thiệu về phần mềm Adobe Photoshop”*);
  - Báo cáo công việc, phân tích số liệu Excel, thuyết trình dự án (*Pitch deck*);
  - Tài liệu đào tạo, tập huấn cho doanh nghiệp hoặc cơ quan nhà nước.
- Mọi thành phần, cấu trúc, văn phong, bảng màu và độ sâu nội dung phải bám sát **tài liệu thực tế và yêu cầu cụ thể của người dùng**.

## 3. Quy trình bắt buộc khi tạo Slide & Học liệu (Đề cao bước trao đổi & duyệt đề cương)

1. **Đọc kỹ skill liên quan trước khi làm**:
   - Tạo slide: đọc `.agents/skills/slide-builder/SKILL.md` và `.agents/skills/pptx/SKILL.md`.
   - Làm việc với `.docx` / `.xlsx` / `.pdf` / thiết kế đồ họa tĩnh (`.png`/`.pdf`): đọc thêm `SKILL.md` tương ứng trong `.agents/skills/`.
2. **Đọc hiểu & rà soát tài liệu đầu vào**:
   - Nếu `working/inputs/` có tài liệu (`.docx`, `.pdf`, `.xlsx`, `.md`, `.txt`), chạy `python scripts/extract_inputs.py` để trích xuất toàn bộ nội dung (gồm cả bảng biểu) sang `working/runtimes/extracted/`.
   - Nếu người dùng chỉ mô tả chủ đề trực tiếp bằng lời, tiếp nhận và phân tích ngay yêu cầu đó.
   - Tóm tắt ngắn gọn những gì Agent đã hiểu và nêu rõ các điểm còn thiếu hoặc cần làm rõ (nếu có).
3. **Hỏi đáp chốt yêu cầu & Duyệt Đề cương nội dung (Bước cốt lõi)**:
   - **Không vội xuất ngay tệp `.pptx` ở lượt đầu** *(trừ khi người dùng nói rõ “tạo nhanh ngay không cần hỏi”)*.
   - Chủ động trao đổi để người dùng xác định các yếu tố quyết định chất lượng slide: **đối tượng người nghe**, **mục đích thuyết trình**, **phạm vi kiến thức/ví dụ/thực hành cần đưa vào**, **thời lượng hoặc số lượng slide dự kiến**, **phong cách/tông màu**, và **tài liệu đi kèm nếu cần** (Speaker Notes, giáo trình/kịch bản `.docx`, bảng tính/ngân hàng câu hỏi `.xlsx`…).
   - Đề xuất **Đề cương nội dung chi tiết từng phần/từng slide** để người dùng góp ý, chỉnh sửa **qua nhiều vòng nếu cần** cho đến khi người dùng xác nhận chốt nội dung.
4. **Dựng sản phẩm thành phẩm chuẩn kỹ thuật**:
   - **Slide (`.pptx`)**: Viết script Node.js lưu trong `working/runtimes/` dùng `pptxgenjs` + `LAYOUT_WIDE` (`13.333" × 7.5"`), `defineSlideMaster`, `SchemeColor`, bảng màu phù hợp riêng với chủ đề, icon vector (`react-icons` + `sharp` 256px PNG), biểu đồ native (`addChart` khi có dữ liệu số), và áp bảng màu Theme qua `.agents/skills/pptx/scripts/apply_theme.js`. **Tuyệt đối không** dùng đường gạch chân dưới tiêu đề, không dùng thanh màu trang trí cạnh thẻ/mép slide.
   - **Chuẩn ngôn ngữ sư phạm trên Slide**: Trình bày bằng ngôn ngữ chuẩn mực, chính xác, trang trọng, dễ hiểu, không dùng khẩu ngữ suồng sã; **tuyệt đối không đưa nội dung ngoài bài giảng** (không tự nhắc về quy trình AI tạo slide, không đưa tên tệp nháp hay ghi chú hậu trường lên mặt slide — chỉ đặt hướng dẫn điều phối vào Speaker Notes); mọi thuật ngữ tiếng Anh viết tắt đều kèm chú thích tiếng Việt rõ ràng.
   - **Word (`.docx`) / Excel (`.xlsx`) / PDF (`.pdf`) / Đồ họa tĩnh (`.png`/`.pdf`)** *(khi có yêu cầu)*: Tuân thủ quy chuẩn của từng skill (`docx-js` + `validate.py`, `openpyxl` dùng công thức động thay vì điền số cứng, `pdfplumber`/`pypdf`, và với `canvas-design` dùng font hỗ trợ đầy đủ dấu tiếng Việt khi thiết kế bìa/poster/thumbnail).
   - **Video bài giảng E-learning (`.mp4` + `.srt` + `.txt` Minimax)** *(khi kích hoạt `explainer-video-skills`)*:
     - Tuân thủ quy trình *kịch bản lời thoại (~135–145 từ/phút) → phân cảnh → sơ đồ xuất hiện từng bước (`diagram-animation` / `whiteboard-animation` / `isometric-animation`) → lồng tiếng & đồng bộ phụ đề `.srt`*; xuất chuẩn **Full HD `1920×1080`, `30 fps`, `H.264 + AAC 48 kHz` (`faststart`)**, giữ trống **15% đáy màn hình** cho phụ đề và đặt logo thương hiệu ở góc trên–phải.
     - **Chuẩn lời giảng chi tiết theo luồng logic**: *(a) Video lý thuyết*: **Giảng khái niệm → Minh họa gần gũi *(nếu có)* → Tình huống cụ thể *(nếu có)***; *(b) Video thực hành*: **Giảng phần giới thiệu kiến thức trong bài thực hành → Chuẩn bị thực hành** *(chừa phân đoạn/hướng dẫn để giảng viên quay video thao tác thật trám vào ví dụ)* **→ Kết luận các điều cần ghi nhớ**.
     - **Diễn đạt tự nhiên, tránh lặp từ khuôn mẫu**: Không lặp đi lặp lại cùng một cụm từ mở đầu kiểu máy móc (như *"Hãy liên tưởng..."* ở mọi phân cảnh); cần chuyển ý linh hoạt, tự nhiên như giảng viên đứng lớp (ví dụ: *"Nói một cách gần gũi..."*, *"Trong đời sống hằng ngày, anh chị sẽ thấy..."*, *"Hình dung đơn giản thế này..."*, *"Lấy một ví dụ quen thuộc..."*).
     - **Xuất kịch bản giọng đọc Minimax (`.txt`)**: Ngoài tệp phụ đề `.srt`, **bắt buộc** xuất kèm tệp `.txt` văn bản hội thoại dùng thẻ ngừng nghỉ `<#0.5#>`, `<#1#>` giữa các đoạn (`Đoạn văn 1 <#0.5#> Đoạn văn 2 <#1#> Đoạn văn 3...`) để người dùng sao chép trực tiếp vào `minimax.io`.
     - **Cấu trúc thư mục chuẩn cho Video & Câu hỏi**:
       - `working/outputs/<ThuMuc>/05_Video_Elearning/Video_0X/` chứa: `0X. <Ten_Video>.mp4`, `0X. <Ten_Video>.srt`, `0X. LoiThoai_Minimax.txt`, `0X. Question-quiz.json`.
       - `working/outputs/<ThuMuc>/06_Questions/` chứa bộ câu hỏi trắc nghiệm **Cấp độ 2 & Cấp độ 3**.
   - **Câu hỏi trắc nghiệm tương tác trong Video E-learning (`elearning-quiz`)**: Mỗi video tự học phải xuất kèm bộ câu hỏi JSON chuẩn Cấp 1 (*In-Video Interactive Form*, `2–3` câu/video gắn chính xác mốc `time_seconds` và `rewind_time_seconds` khớp lời thoại video; lưu Cấp 2 cụm bài học & Cấp 3 cuối khóa tại `06_Questions/`), và **bắt buộc kiểm định qua `python .agents/skills/elearning-quiz/quiz_engine.py <file.json>`** đạt **`[PASS]`** trước khi bàn giao.
5. **Kiểm định chất lượng tự động (bắt buộc PASS trước khi bàn giao)**:
   - Với `.pptx`: chạy `python scripts/qa_pptx.py <đường_dẫn_file.pptx>` → chỉ bàn giao khi đạt **`All validations PASSED!`**, `0` hình tràn lề, `0` chữ mẫu sót (`TODO`, `lorem`) và đã xử lý hộp chữ có nguy cơ tràn.
   - Với `.docx`: chạy `python .agents/skills/docx/scripts/office/validate.py <đường_dẫn_file.docx>` → đạt **`All validations PASSED!`**.

## 4. An toàn dữ liệu & Git

- Không đưa dữ liệu cá nhân thật, tài liệu mật hoặc thông tin nhạy cảm chưa công khai vào nội dung slide ví dụ; sử dụng dữ liệu công khai hoặc dữ liệu giả lập khi cần minh họa.
- Không đẩy `node_modules/`, `working/inputs/*`, `working/outputs/*`, `working/runtimes/*` lên GitHub (đã cấu hình sẵn trong `.gitignore`).
