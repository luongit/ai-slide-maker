# AGENTS.md — Hướng dẫn vận hành AI Agent cho dự án `ai-slide-maker`

Tệp này quy định cấu trúc thư mục và quy trình làm việc chuẩn để bất kỳ AI Agent nào (Antigravity, Claude Code, Codex…) khi mở dự án trên máy tính mới đều biết cách phối hợp với người dùng và tạo ra bộ Slide PowerPoint chất lượng cao cho **mọi chủ đề**.

## 1. Cấu trúc thư mục chuẩn

| Đường dẫn | Mục đích | Quy tắc cho Agent |
|---|---|---|
| `working/inputs/` | Chứa tài liệu đầu vào do người dùng cung cấp (`.docx`, `.pdf`, `.md`, `.txt`) | **Chỉ đọc** — không ghi đè hoặc xóa tài liệu gốc của người dùng. |
| `working/outputs/` | Chứa toàn bộ sản phẩm bàn giao (`.pptx`, `.docx`, `.md`…) | Lưu theo thư mục con gọn gàng theo từng chủ đề/bài giảng. |
| `working/runtimes/` | Chứa tệp tạm (văn bản trích xuất, script sinh slide, log QA) | Dùng cho dữ liệu trung gian, không đẩy lên Git. |
| `.agents/skills/pptx/` | Skill gốc của Anthropic xử lý & kiểm định PowerPoint (`.pptx`/`.potx`) | Luôn tuân thủ quy tắc thiết kế, gotchas và kiểm định XML. |
| `.agents/skills/slide-builder/` | Skill đóng gói quy trình phân tích → hỏi đáp chốt đề cương → dựng slide → QA | **Kích hoạt bắt buộc** khi người dùng yêu cầu tạo hoặc hoàn thiện slide. |
| `scripts/` | Công cụ dùng chung (`extract_inputs.py`, `qa_pptx.py`, `md_to_docx.py`) | Gọi trực tiếp từ dòng lệnh trong quá trình làm việc. |

## 2. Nguyên tắc quan trọng: Linh hoạt theo chủ đề, KHÔNG áp khuôn cứng

- **Không phải bộ slide nào cũng giống nhau**: Không tự ý đưa các mục hành chính như *căn cứ pháp lý*, *khung thời lượng 40/60*, *phân luồng đối tượng* hay *kịch bản giảng dạy* nếu chủ đề không cần.
- Chủ đề có thể rất đa dạng — ví dụ:
  - Bài giảng chuyên môn kỹ thuật (*“Bài 1: Giới thiệu về ngôn ngữ lập trình Java”*);
  - Hướng dẫn công cụ sáng tạo (*“Giới thiệu về phần mềm Adobe Photoshop”*);
  - Báo cáo công việc, thuyết trình dự án, giới thiệu sản phẩm (*Pitch deck*);
  - Tài liệu đào tạo, tập huấn cho doanh nghiệp hoặc cơ quan nhà nước.
- Mọi thành phần, cấu trúc, văn phong, bảng màu và độ sâu nội dung phải bám sát **tài liệu thực tế và yêu cầu cụ thể của người dùng**.

## 3. Quy trình bắt buộc khi tạo Slide (Đề cao bước trao đổi & duyệt đề cương)

1. **Đọc kỹ skill trước khi làm**:
   - Đọc `.agents/skills/slide-builder/SKILL.md` và `.agents/skills/pptx/SKILL.md`.
2. **Đọc hiểu & rà soát tài liệu đầu vào**:
   - Nếu `working/inputs/` có tài liệu, chạy `python scripts/extract_inputs.py` để trích xuất toàn bộ nội dung (gồm cả bảng biểu) sang `working/runtimes/extracted/`.
   - Nếu người dùng chỉ mô tả chủ đề trực tiếp bằng lời, tiếp nhận và phân tích ngay yêu cầu đó.
   - Tóm tắt ngắn gọn những gì Agent đã hiểu và nêu rõ các điểm còn thiếu hoặc cần làm rõ (nếu có).
3. **Hỏi đáp chốt yêu cầu & Duyệt Đề cương nội dung (Bước cốt lõi)**:
   - **Không vội xuất ngay tệp `.pptx` ở lượt đầu** *(trừ khi người dùng nói rõ “tạo nhanh ngay không cần hỏi”)*.
   - Chủ động trao đổi để người dùng xác định các yếu tố quyết định chất lượng slide: **đối tượng người nghe**, **mục đích thuyết trình**, **phạm vi kiến thức/ví dụ/thực hành cần đưa vào**, **thời lượng hoặc số lượng slide dự kiến**, **phong cách/tông màu**, và **tài liệu đi kèm nếu cần** (Speaker Notes, kịch bản `.docx`, bài tập…).
   - Đề xuất **Đề cương nội dung chi tiết từng phần/từng slide** để người dùng góp ý, chỉnh sửa **qua nhiều vòng nếu cần** cho đến khi người dùng xác nhận chốt nội dung.
4. **Dựng Slide thành phẩm chuẩn cấu trúc (*Structured Deck*)**:
   - Viết script Node.js lưu trong `working/runtimes/` dùng `pptxgenjs` + `LAYOUT_WIDE` (`13.333" × 7.5"`), `defineSlideMaster`, `SchemeColor`, bảng màu phù hợp riêng với chủ đề, icon vector (`react-icons` + `sharp` 256px PNG), biểu đồ native (`addChart` khi có dữ liệu số), và áp bảng màu Theme qua `.agents/skills/pptx/scripts/apply_theme.js`.
   - **Tuyệt đối không** dùng đường gạch chân dưới tiêu đề, không dùng thanh màu trang trí cạnh thẻ/mép slide; trình bày thoáng, đa dạng bố cục, cỡ chữ rõ ràng.
5. **Kiểm định chất lượng tự động (bắt buộc PASS trước khi bàn giao)**:
   - Chạy `python scripts/qa_pptx.py <đường_dẫn_file.pptx>`.
   - Chỉ bàn giao khi đạt **`All validations PASSED!`**, `0` hình tràn lề, `0` chữ mẫu sót (`TODO`, `lorem`) và đã xử lý các hộp chữ có nguy cơ tràn.
   - Nếu người dùng có yêu cầu thêm kịch bản thuyết trình hoặc tài liệu kế hoạch bản Word, dùng `python scripts/md_to_docx.py` xuất vào cùng thư mục trong `working/outputs/`.

## 4. An toàn dữ liệu & Git

- Không đưa dữ liệu cá nhân thật, tài liệu mật hoặc thông tin nhạy cảm chưa công khai vào nội dung slide ví dụ; sử dụng dữ liệu công khai hoặc dữ liệu giả lập khi cần minh họa.
- Không đẩy `node_modules/`, `working/inputs/*`, `working/outputs/*`, `working/runtimes/*` lên GitHub (đã cấu hình sẵn trong `.gitignore`).
