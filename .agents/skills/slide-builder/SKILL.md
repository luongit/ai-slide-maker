---
name: slide-builder
description: >-
  Quy trình chuẩn giúp AI Agent đồng hành cùng người dùng tạo Bộ Slide PowerPoint (.pptx)
  chất lượng cao cho mọi chủ đề (bài giảng chuyên môn như Java/Photoshop, tập huấn, báo cáo,
  thuyết trình dự án...) dựa trên tài liệu trong working/inputs/ hoặc yêu cầu trực tiếp.
  Nhấn mạnh bước phân tích đầu vào, hỏi đáp chốt các yếu tố ảnh hưởng đến slide và duyệt
  đề cương nội dung nhiều vòng trước khi dựng slide thành phẩm và kiểm định XML tự động.
---

# Slide Builder — Quy trình chuẩn tạo Slide PowerPoint cùng người dùng

Skill này kết hợp quy trình **đồng sáng tạo & duyệt đề cương với người dùng** cùng bộ kỹ thuật dựng/kiểm định PowerPoint chuyên nghiệp từ `.agents/skills/pptx/SKILL.md`.

---

## Nguyên tắc cốt lõi

- **Không áp đặt khuôn mẫu cứng**: Không phải bộ slide nào cũng cần căn cứ pháp lý, khung thời lượng hay bài kiểm tra. Mọi cấu trúc, văn phong, bảng màu và độ sâu phải xuất phát từ **chủ đề thực tế, đối tượng người nghe và mục tiêu** của người dùng (ví dụ: *"Bài 1: Giới thiệu ngôn ngữ lập trình Java"*, *"Giới thiệu phần mềm Adobe Photoshop"*, *"Báo cáo tổng kết dự án"*, *"Tập huấn chuyển đổi số"*…).
- **Chốt đề cương trước, dựng slide sau**: Trừ khi người dùng yêu cầu rõ *"tạo nhanh ngay không cần hỏi"*, Agent luôn phân tích đầu vào, hỏi làm rõ các yếu tố quan trọng và gửi đề cương nội dung để người dùng rà soát, góp ý (có thể lặp qua nhiều vòng) trước khi xuất tệp `.pptx`.

---

## Giai đoạn 1. Tiếp nhận & Phân tích đầu vào

1. Kiểm tra thư mục `working/inputs/`:
   - Nếu có tệp (`.docx`, `.pdf`, `.md`, `.txt`), chạy công cụ trích xuất để đọc trọn vẹn cả đoạn văn và bảng biểu:
     ```bash
     python scripts/extract_inputs.py
     ```
     Kết quả lưu tại `working/runtimes/extracted/`.
   - Nếu người dùng không có tài liệu sẵn mà chỉ đưa chủ đề/yêu cầu trực tiếp (ví dụ *"Soạn slide Bài 1: Giới thiệu Java"*), tiếp nhận trực tiếp yêu cầu đó.
   - Nếu có tệp hình ảnh nhận diện thương hiệu (`logo.*`, banner, con dấu…), ghi nhận để chuẩn hóa định dạng và tích hợp đồng bộ vào Slide, Word và các ấn phẩm đồ họa/video.
2. Tóm tắt ngắn gọn những gì Agent đã hiểu từ tài liệu/yêu cầu; chỉ ra các điểm còn thiếu, chưa rõ hoặc mâu thuẫn (nếu có).

---

## Giai đoạn 2. Hỏi đáp chốt yêu cầu & Duyệt Đề cương nội dung (Lặp lại đến khi chốt)

Chủ động trao đổi với người dùng để xác định các yếu tố ảnh hưởng trực tiếp đến chi tiết slide (chỉ hỏi những điểm chưa rõ, tránh hỏi dài dòng):

1. **Đối tượng người nghe & Mục đích**: Ai sẽ xem slide (sinh viên mới học, kỹ sư, học viên thiết kế, lãnh đạo, khách hàng, cán bộ công chức…)? Mục tiêu là giảng dạy, thực hành, báo cáo hay thuyết phục?
2. **Phạm vi nội dung & Mức độ chi tiết**: Những phần cốt lõi nào bắt buộc phải có (khái niệm nền tảng, minh họa công cụ/giao diện, ví dụ mã nguồn, tình huống thực hành, bài tập, quy định/pháp lý *nếu liên quan*…)?
3. **Quy mô & Thời lượng**: Dự kiến bao nhiêu slide hoặc trình bày trong bao nhiêu phút (nếu có)?
4. **Phong cách trình bày & Ngôn ngữ**: Tông màu/phong cách mong muốn (công nghệ hiện đại, sáng tạo, tối giản, học thuật, trang trọng…); tiếng Việt hay song ngữ; có cần chú thích tiếng Việt cho thuật ngữ tiếng Anh không?
5. **Tài liệu đi kèm (nếu cần)**: Chỉ cần file `.pptx`, hay cần thêm Ghi chú diễn giả (*Speaker Notes*), kịch bản trình bày `.docx`, phiếu bài tập?

**Duyệt đề cương**:
- Lập **Đề cương cấu trúc slide** (các phần lớn, dự kiến từng slide và trọng tâm từng trang) trình người dùng xem.
- Điều chỉnh theo góp ý của người dùng qua 1 hoặc nhiều vòng cho tới khi người dùng xác nhận **chốt đề cương** rồi mới chuyển sang Giai đoạn 3.

---

## Giai đoạn 3. Dựng Slide thành phẩm chuẩn cấu trúc (*Structured Deck*)

Luôn đọc và tuân thủ đầy đủ `.agents/skills/pptx/SKILL.md`. Viết script Node.js tại `working/runtimes/build_slides.js` bảo đảm các tiêu chuẩn sau:

1. **Khổ slide & Kiểu chữ an toàn**:
   - Dùng `pres.layout = "LAYOUT_WIDE"` (`13.333" × 7.5"`), cỡ chữ dễ đọc trên máy chiếu (`Tiêu đề bìa/chuyển mục: 34–40pt bold`; `Tiêu đề nội dung: 22–26pt bold`; `Nội dung chính: 13–16pt`; `Chú thích: 10.5–12pt`).
   - Font chữ an toàn hiển thị khớp trên mọi máy Windows/Office: **`Arial`** hoặc **`Calibri`** (hoặc cặp tiêu đề `Cambria` + nội dung `Calibri`).
2. **Thiết kế Layout & Theme phù hợp đúng chủ đề**:
   - Tạo các layout chuẩn bằng `defineSlideMaster` (ví dụ: `COVER_DARK`, `SECTION_DARK`, `CONTENT_LIGHT`, và layout phụ như `PRACTICE_LIGHT` / `DEMO_LIGHT` nếu bài có thực hành).
   - Chọn **bảng màu phù hợp với chủ đề** (không dùng cùng 1 màu xanh đơn điệu cho mọi ngành) và ghi Theme vào XML bằng `.agents/skills/pptx/scripts/apply_theme.js`.
   - **Motif nhất quán & chống “mùi slide AI”**: dùng thẻ bo góc (`roundRect`) + icon vector tròn sắc nét (`react-icons` → `sharp` 256px PNG), đa dạng bố cục giữa các slide liên tiếp (2 cột, 3 cột, lưới 2×2/2×3, bảng so sánh, quy trình, thẻ Trước/Sau, biểu đồ native `addChart` khi có số liệu).
   - **Cấm tuyệt đối**: không kẻ đường gạch chân dưới tiêu đề; không thêm thanh màu trang trí dọc/ngang cạnh thẻ; không gõ ký tự `•` thủ công trong danh sách (dùng `bullet: true` + `breakLine: true`).
3. **Chuẩn văn phong sư phạm & Tính thuần nhất nội dung trên Slide (BẮT BUỘC)**:
   - **Văn phong sư phạm chuẩn mực**: Sử dụng ngôn ngữ rõ ràng, chính xác, trang trọng, giàu tính giáo dục và phù hợp với đối tượng người học. **Tuyệt đối tránh** ngôn ngữ khẩu ngữ, tiếng lóng, cách xưng hô suồng sã hoặc cảm thán thiếu chuẩn mực (ví dụ: không dùng *"sếp"*, *"nhé"*, *"chém gió"*, *"dán thẳng lên"*, *"rất mượt"*… → thay bằng *"lãnh đạo"*, *"tự suy diễn thông tin"*, *"nhập trực tiếp"*, *"diễn đạt trôi chảy"*…).
   - **Tuyệt đối không đưa nội dung ngoài bài giảng (Zero Meta-talk)**:
     - **Không tự nhắc về quá trình AI/công cụ tạo ra chính bộ slide đó** (ví dụ: không viết *"Chính bộ slide hôm nay được tạo bằng Agent Skill..."*, không đưa tên tệp nháp, mã phiên bản kỹ thuật hay câu bình luận hậu trường lên mặt slide).
     - **Không trộn ghi chú điều phối của giảng viên vào nội dung chiếu cho học viên**: mọi lưu ý quản lý giờ giấc, kịch bản gọi học viên, nhắc lịch hành chính nội bộ chỉ đặt trong **Speaker Notes** (`slide.addNotes`) hoặc tệp kịch bản riêng.
     - Mọi câu chữ, bảng biểu, hình ảnh, ví dụ trên mỗi slide đều phải phục vụ **trực tiếp mục tiêu học tập** của chuyên đề — cắt bỏ mọi chi tiết thừa không gắn với kiến thức hoặc kỹ năng người học cần đạt.
   - **Chu trình sư phạm 03 bước cho mọi đơn vị kiến thức**: Khi thiết kế bài giảng và học liệu đi kèm, luôn dẫn dắt theo logic: **(1) Kiến thức nền tảng chuẩn xác về chuyên môn** (giải thích rõ khái niệm gốc trước khi sang kỹ thuật nâng cao — ví dụ: hiểu rõ *Prompt là gì & nguyên tắc viết Prompt tốt* trước khi vào công thức 5 thành phần) → **(2) Ví dụ minh họa cụ thể sát thực tiễn** → **(3) Bài tập tình huống / Phiếu thực hành có hướng dẫn từng bước & Câu hỏi ôn luyện củng cố**.
   - **Không đưa nhãn quản trị nội bộ khó hiểu lên mặt slide**: Tránh gắn các nhãn kỹ thuật quản lý đào tạo như `(Bắt buộc)`, mã số năng lực rời rạc (`1.2, 5.3*`, `[M1–1.2]`) lên bìa hoặc tiêu đề slide người học nếu không có ngữ cảnh giải thích rõ; các mã phân loại quản trị chỉ đặt trong **Speaker Notes**, giáo án hoặc ngân hàng câu hỏi.
   - **Thuật ngữ nhất quán & chú thích rõ ràng**: Sử dụng thống nhất một hệ thuật ngữ xuyên suốt bài giảng; mọi thuật ngữ tiếng Anh viết tắt (`AI`, `ML`, `DL`, `GenAI`, `OKR`, `KPI`, `Prompt`, `Dashboard`…) phải có chú thích tiếng Việt rõ nghĩa ngay khi xuất hiện.
4. **Logo & Nhận diện thương hiệu (khi `working/inputs/` có `logo.*`)**:
   - **Kiểm tra định dạng thật & chuẩn hóa**: Luôn kiểm tra định dạng nhị phân thực tế và vùng biên trong suốt bằng `Pillow`/`sharp` trước khi chèn. Nếu tệp là `WEBP` đội lốt `.png` hoặc có viền trong suốt thừa, phải chuyển sang **PNG chuẩn đã cắt sát viền** lưu tại `working/runtimes/logo_clean.png` (nâng độ phân giải ≥ 400px nếu nguồn nhỏ) và luôn khóa đúng **tỷ lệ khung hình gốc** (tuyệt đối không kéo giãn/bóp méo).
   - **Bố trí trên Slide PowerPoint** *(đặt trong `defineSlideMaster`, không dán thủ công từng trang)*:
     - **Slide nền tối (`COVER_DARK`, `SECTION_DARK`)**: Đặt góc **trên–phải** (hoặc trên–trái đồng bộ với tiêu đề). Nếu logo chứa chữ hoặc chi tiết màu tối, **bắt buộc** đặt trên một khung đệm trắng bo góc sạch (`white rounded badge`) có khoảng trống an toàn xung quanh để đảm bảo tương phản.
     - **Slide nền sáng (`CONTENT_LIGHT`, `PRACTICE_LIGHT`)**: Đặt trực tiếp dạng PNG nền trong suốt ở góc **dưới–trái chân trang** (chiều cao khoảng `0.38"–0.44"`), dịch dòng văn bản chân trang sang phải và giữ góc trên–phải thông thoáng cho tiêu đề/nhãn mục.
   - **Bố trí đồng bộ trên các ấn phẩm khác**:
     - **Tài liệu Word (`.docx`)**: Đặt logo kích thước lớn hơn ở đầu **Trang bìa** (căn giữa hoặc góc trên–trái kèm tên đơn vị) và bản thu nhỏ trong **Header góc trên–trái** từ trang 2 trở đi (không lặp dày đặc gây rối mắt).
     - **Ấn phẩm đồ họa tĩnh (`canvas-design`: bìa, poster, thumbnail)** & **Video E-learning**: Đặt góc **trên–phải** (hoặc dưới–phải tùy bố cục), luôn giữ khoảng trống an toàn ≥ 20% kích thước logo, dùng badge sáng khi nền tối, và tránh vùng 15% đáy màn hình dành cho phụ đề video.
5. **An toàn dữ liệu & Ghi chú diễn giả**:
   - Không đưa dữ liệu cá nhân thật hay thông tin bảo mật chưa được phép công khai vào ví dụ minh họa.
   - Bổ sung `slide.addNotes("...")` phù hợp với yêu cầu của người dùng.

---

## Giai đoạn 4. Kiểm định tự động & Bàn giao

1. Chạy lệnh kiểm định hợp nhất:
   ```bash
   python scripts/qa_pptx.py working/outputs/<ThuMuc>/<TenFile>.pptx
   ```
   Bảo đảm đạt **`All validations PASSED!`**, `0` hình vượt lề trang, `0` chữ mẫu sót (`TODO`, `lorem`, `xxx`) và xử lý các hộp chữ có nguy cơ tràn trước khi bàn giao.
2. Nếu người dùng có yêu cầu thêm kịch bản giảng dạy hoặc tài liệu kế hoạch bản Word, chuyển đổi bằng:
   ```bash
   python scripts/md_to_docx.py <input.md> <output.docx> "Tiêu đề chân trang"
   ```
3. Bàn giao tệp thành phẩm trong `working/outputs/<ThuMuc>/` và tiếp tục tinh chỉnh từng slide theo phản hồi sau khi người dùng mở xem trên PowerPoint.
