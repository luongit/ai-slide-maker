# AI Slide Maker (`ai-slide-maker`)

> **Trợ lý AI Agent đóng gói trọn bộ kỹ năng văn phòng & đồ họa (`pptx`, `docx`, `xlsx`, `pdf`, `canvas-design`) cùng quy trình `slide-builder` giúp bạn biến tài liệu hoặc ý tưởng thành Bộ Slide PowerPoint (`.pptx`), tài liệu đi kèm và ấn phẩm bìa/poster/thumbnail đẹp, chuẩn cấu trúc — áp dụng cho mọi chủ đề: bài giảng chuyên môn (Java, Photoshop, AI…), đào tạo, báo cáo số liệu hay thuyết trình dự án.**

Khác với cách sinh slide đại trà dễ sai trọng tâm và mang “mùi slide AI”, **`ai-slide-maker`** đóng gói sẵn quy trình làm việc cộng tác chặt chẽ giữa **người dùng và AI Agent**: Agent đọc hiểu tài liệu (`.docx`, `.pdf`, `.xlsx`) → trao đổi hỏi đáp xác định đúng đối tượng & mục tiêu → thống nhất **đề cương nội dung** qua nhiều vòng duyệt → dựng slide chuẩn PowerPoint Theme → kiểm định XML tự động trước khi bàn giao.

---

## 1. Bộ kỹ năng (Agent Skills) tích hợp sẵn

| Skill trong `.agents/skills/` | Khả năng chính |
|---|---|
| **`slide-builder`** | Quy trình cộng tác trung tâm: phân tích đầu vào → hỏi đáp chốt yêu cầu → duyệt đề cương nhiều vòng → dựng slide → kiểm định QA. |
| **`pptx`** *(Anthropic)* | Tạo Structured Deck (`pptxgenjs`, `LAYOUT_WIDE`, Theme XML qua `apply_theme.js`, icon vector `react-icons` + `sharp`, biểu đồ native), sửa template XML và kiểm định `validate.py`. |
| **`docx`** *(Anthropic)* | Tạo tài liệu Word chuyên nghiệp (`docx-js`, mục lục tự động, bảng chuẩn DXA), chỉnh sửa sâu OOXML (Track Changes, Comments) và kiểm định `validate.py`. |
| **`xlsx`** *(Anthropic)* | Tạo & xử lý bảng tính Excel (`openpyxl`), bảng thống kê công thức động (`SUM`, `COUNTIFS`…), chuẩn hóa định dạng tài chính/báo cáo & đọc dữ liệu đầu vào `.xlsx`. |
| **`pdf`** *(Anthropic)* | Đọc văn bản & trích xuất bảng biểu chính xác (`pdfplumber`), gộp/tách/xoay, đóng dấu chìm (*watermark*), đặt mật khẩu bảo vệ PDF & hướng dẫn OCR bản scan. |
| **`canvas-design`** *(Anthropic)* | Thiết kế đồ họa tĩnh thẩm mỹ cao (`.png`/`.pdf` + kho `canvas-fonts/`): tạo ảnh bìa slide/giáo trình, thumbnail video E-learning, poster truyền thông & phôi chứng nhận *(lưu ý chọn font hỗ trợ đầy đủ dấu tiếng Việt)*. |
| **`explainer-video-skills`** *(iart-ai)* | Bộ **05 skills sản xuất video bài giảng E-learning** (`explainer-video`, `diagram-animation`, `whiteboard-animation`, `isometric-animation`, `wrapped-video`): viết kịch bản lời thoại, hoạt họa sơ đồ xuất hiện từng bước, đồng bộ giọng đọc & phụ đề `.srt`, xuất MP4 Full HD. |
| **`elearning-quiz`** | Sinh bộ câu hỏi trắc nghiệm E-learning JSON chuẩn 03 cấp độ (*In-Video Checkpoint* gắn mốc `time_seconds`/`rewind_time_seconds`, Cụm kiến thức, Cuối khóa) và kiểm định qua `quiz_engine.py`. |

---

## 2. Cấu trúc thư mục & Quy tắc lọc tệp khi đẩy Git

```text
ai-slide-maker/
├── AGENTS.md                             # Quy tắc vận hành linh hoạt cho mọi AI Agent
├── README.md                             # Giới thiệu & hướng dẫn cài đặt, sử dụng
├── .gitignore                            # Chặn node_modules và dữ liệu riêng từng dự án
├── package.json / package-lock.json      # Thư viện Node.js (pptxgenjs, docx, react-icons, sharp)
├── requirements.txt                      # Thư viện Python (pptx, docx, openpyxl, pdfplumber, validate)
├── .agents/
│   └── skills/
│       ├── pptx/                         # Skill PowerPoint (từ anthropics/skills)
│       ├── docx/                         # Skill Word (từ anthropics/skills)
│       ├── xlsx/                         # Skill Excel (từ anthropics/skills)
│       ├── pdf/                          # Skill PDF (từ anthropics/skills)
│       ├── canvas-design/                # Skill thiết kế đồ họa bìa/poster/thumbnail (từ anthropics/skills)
│       ├── explainer-video/              # Bộ 05 skills video bài giảng E-learning (từ iart-ai/explainer-video-skills)
│       ├── diagram-animation/            # Hoạt họa sơ đồ & biểu đồ xuất hiện từng bước
│       ├── whiteboard-animation/         # Hoạt họa vẽ bảng trắng giải thích khái niệm
│       ├── isometric-animation/          # Hoạt họa khối tầng 2.5D
│       ├── wrapped-video/                # Tổng kết dữ liệu dạng video ngắn
│       ├── elearning-quiz/               # Sinh & kiểm định trắc nghiệm video E-learning (JSON 3 cấp)
│       └── slide-builder/                # Skill quy trình phân tích → chốt đề cương → dựng slide → QA
├── scripts/
│   ├── extract_inputs.py                 # Trích xuất .docx/.pdf/.xlsx trong working/inputs/
│   ├── qa_pptx.py                        # Kiểm định hợp nhất File QA + Content QA + Bounds cho .pptx
│   └── md_to_docx.py                     # Chuyển đề cương/kịch bản Markdown sang Word A4 (.docx)
└── working/
    ├── inputs/                           # [BỎ QUA KHI PUSH] Thả tài liệu nguồn tại đây (nếu có)
    ├── outputs/                          # [BỎ QUA KHI PUSH] Nhận slide .pptx & tài liệu thành phẩm
    └── runtimes/                         # [BỎ QUA KHI PUSH] Tệp tạm & script trung gian
```

### Mục đẩy lên GitHub vs. Mục tự động bỏ qua (`.gitignore`)

| Nhóm tệp | Đẩy lên GitHub? | Ghi chú |
|---|---|---|
| `AGENTS.md`, `README.md`, `.gitignore`, `.agents/skills/*`, `scripts/*`, `package.json`, `package-lock.json`, `requirements.txt`, `working/*/.gitkeep` | **CÓ** | Đóng gói toàn bộ kỹ năng, quy trình và công cụ để bất kỳ máy mới nào chạy lại đạt chất lượng y hệt. |
| `node_modules/`, `__pycache__/`, `.venv/` | **KHÔNG** | Cài lại tự động trên máy mới bằng `npm install` và `pip install -r requirements.txt`. |
| `working/inputs/*`, `working/outputs/*`, `working/runtimes/*` *(trừ `.gitkeep`)* | **KHÔNG** | Giữ kho Git gọn nhẹ và bảo mật tài liệu riêng của từng người dùng/dự án. |
| `~$*.docx`, `~$*.pptx`, `~$*.xlsx`, `.env`, `*.log` | **KHÔNG** | Tệp tạm Office và cấu hình cá nhân. |

---

## 3. Cài đặt trên máy tính mới (chỉ 03 lệnh)

### Yêu cầu cài sẵn
- **Git**
- **Node.js** `>= 18`
- **Python** `>= 3.10`
- *(Tùy chọn)* **LibreOffice (`soffice`)** + **Poppler (`pdftoppm`)** nếu muốn bật thêm Visual QA xuất ảnh hoặc tính lại công thức Excel tự động; **Tesseract (`pytesseract`)** nếu cần OCR PDF bản scan.

### Các bước cài đặt

```bash
# 1. Tải dự án từ GitHub
git clone https://github.com/luongit/ai-slide-maker.git
cd ai-slide-maker

# 2. Cài thư viện Node.js (pptxgenjs, docx, react-icons, sharp)
npm install

# 3. Cài thư viện Python (pptx, docx, openpyxl, pdfplumber, pypdf, validate)
pip install -r requirements.txt
```

---

## 4. Hướng dẫn sử dụng hằng ngày

### Bước 1. Chuẩn bị tài liệu đầu vào *(tùy chọn)*
- Nếu bạn đã có tài liệu nền (giáo trình, đề cương, báo cáo, bảng số liệu dạng `.docx`, `.pdf`, `.xlsx`, `.md`…), chép vào thư mục `working/inputs/`.
- Nếu chưa có tài liệu sẵn, bạn có thể nhập trực tiếp chủ đề muốn soạn cho AI Agent.

### Bước 2. Trao đổi & Duyệt đề cương cùng AI Agent
Mở thư mục `ai-slide-maker` bằng **Antigravity** (hoặc Claude Code / Codex) — Agent sẽ tự động nạp `AGENTS.md` và bộ 06 skill trong `.agents/skills/`.

Một vài ví dụ yêu cầu mở đầu bạn có thể dùng ngay:

- **Có tài liệu (Word/PDF/Excel) trong `working/inputs/`**:  
  *"Hãy nghiên cứu trước toàn bộ tài liệu trong `working/inputs/`, tóm tắt những điểm quan trọng và trao đổi với tôi để chốt đề cương trước khi tạo slide PowerPoint."*
- **Bài giảng chuyên môn kỹ thuật (không cần tài liệu sẵn)**:  
  *"Tôi muốn soạn bộ slide cho ‘Bài 1: Giới thiệu về ngôn ngữ lập trình Java’ dành cho sinh viên năm nhất. Hãy đề xuất dàn ý nội dung và hỏi tôi các thông tin cần chốt trước khi dựng slide."*
- **Bài giới thiệu phần mềm / công cụ**:  
  *"Hãy cùng tôi xây dựng đề cương slide ‘Giới thiệu về phần mềm Adobe Photoshop’ cho người mới bắt đầu (vừa có lý thuyết giao diện, vừa có bài thực hành cắt ghép cơ bản), sau khi tôi duyệt mới xuất file `.pptx`."*
- **Làm trọn bộ học liệu (Slide + Giáo trình Word + Bảng thống kê Excel)**:  
  *"Dựa trên đề cương đã duyệt, hãy tạo bộ Slide `.pptx`, Giáo trình/Phiếu thực hành `.docx` và Bảng ngân hàng câu hỏi kèm bảng thống kê `.xlsx` lưu vào `working/outputs/`."*

### Bước 3. Nhận sản phẩm & kiểm định
Agent sẽ tự động chạy kiểm định (`scripts/qa_pptx.py` cho `.pptx`, `validate.py` cho `.docx`) đến khi đạt **`All validations PASSED!`** và lưu thành phẩm vào `working/outputs/`.

---

## 5. Lệnh tiện ích dòng lệnh (khi cần chạy thủ công)

```bash
# Trích xuất toàn bộ .docx, .pdf (kèm bảng biểu) và .xlsx trong working/inputs/
npm run extract

# Chạy kiểm định chất lượng (File QA + Content QA + Bounds) cho một tệp .pptx
python scripts/qa_pptx.py working/outputs/<ThuMuc>/<TenFile>.pptx

# Kiểm định cấu trúc XML cho một tệp .docx
python .agents/skills/docx/scripts/office/validate.py <path/to/file.docx>

# Chuyển một tệp đề cương/kịch bản Markdown sang Word A4 (.docx)
python scripts/md_to_docx.py <input.md> <output.docx> "Tiêu đề chân trang"
```

---

## 6. Ghi nhận & Bản quyền

- Các skill nền `.agents/skills/pptx/`, `.agents/skills/docx/`, `.agents/skills/xlsx/`, `.agents/skills/pdf/`, `.agents/skills/canvas-design/` được tích hợp từ kho mã nguồn mở [anthropics/skills](https://github.com/anthropics/skills); giữ nguyên toàn bộ tệp điều khoản bản quyền `LICENSE.txt` trong từng thư mục skill.
- Quy trình cộng tác, skill `slide-builder`, bộ script tiện ích và hướng dẫn trong dự án được đóng gói để tái sử dụng thuận tiện cho mọi người dùng làm việc cùng AI Agent.
