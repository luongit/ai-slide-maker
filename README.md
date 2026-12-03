# AI Slide Maker (`ai-slide-maker`)

> **Trợ lý AI Agent giúp bạn biến tài liệu hoặc ý tưởng thành Bộ Slide PowerPoint (`.pptx`) đẹp, chuẩn bố cục và không lỗi định dạng — áp dụng cho mọi chủ đề: bài giảng chuyên môn (Java, Photoshop, AI…), đào tạo, báo cáo công việc hay thuyết trình dự án.**

Khác với cách sinh slide đại trà dễ bị sai trọng tâm và mang “mùi slide AI”, **`ai-slide-maker`** đóng gói sẵn quy trình làm việc cộng tác chặt chẽ giữa **người dùng và AI Agent**: Agent đọc hiểu tài liệu → trao đổi hỏi đáp xác định đúng đối tượng & mục tiêu → thống nhất **đề cương nội dung** qua nhiều vòng duyệt → dựng slide chuẩn PowerPoint Theme → kiểm định XML tự động trước khi bàn giao.

---

## 1. Điểm nổi bật

- **Áp dụng linh hoạt cho mọi chủ đề**: Từ bài giảng kỹ thuật (*“Bài 1: Giới thiệu về ngôn ngữ lập trình Java”*), hướng dẫn phần mềm (*“Giới thiệu về phần mềm Adobe Photoshop”*), báo cáo dự án, đến chương trình tập huấn chuyên sâu — không áp đặt khuôn mẫu cứng.
- **Quy trình đồng duyệt đề cương thông minh**: Agent luôn rà soát tài liệu trong `working/inputs/`, chủ động hỏi rõ đối tượng, phạm vi, độ sâu, phong cách và chốt đề cương cùng bạn trước khi xuất slide thành phẩm.
- **Slide PowerPoint chuẩn cấu trúc (*Structured Decks*)**:
  - Khổ `16:9 Widescreen` (`13.333" × 7.5"`), phân tách Layout rõ ràng, áp bảng màu Theme trực tiếp vào XML (`apply_theme.js`) giúp đổi màu toàn bộ bài chỉ với 1 click trong PowerPoint.
  - Đa dạng bố cục trực quan (2 cột, 3 cột, lưới 2×2/2×3, bảng so sánh, quy trình, thẻ Trước/Sau), **biểu đồ native PowerPoint** và **icon vector sắc nét** (`react-icons` + `sharp`).
  - Tuân thủ quy chuẩn thẩm mỹ sạch sẽ (không kẻ đường gạch chân dưới tiêu đề, không thanh màu trang trí cạnh thẻ, cỡ chữ dễ đọc trên máy chiếu).
- **Kiểm định chất lượng tự động (QA)**: Tự động chạy kiểm tra schema `ISO-IEC29500` / OOXML (`validate.py` → `All validations PASSED!`), kiểm tra tràn lề, kiểm tra sót chữ mẫu và cảnh báo tràn chữ trước khi bàn giao.

---

## 2. Cấu trúc thư mục & Quy tắc lọc tệp khi đẩy Git

```text
ai-slide-maker/
├── AGENTS.md                             # Quy tắc vận hành linh hoạt cho mọi AI Agent
├── README.md                             # Giới thiệu & hướng dẫn cài đặt, sử dụng
├── .gitignore                            # Chặn node_modules và dữ liệu riêng từng dự án
├── package.json / package-lock.json      # Thư viện Node.js (pptxgenjs, react-icons, sharp)
├── requirements.txt                      # Thư viện Python (docx, pdf, pptx, validate)
├── .agents/
│   └── skills/
│       ├── pptx/                         # Skill xử lý & kiểm định PPTX (từ anthropics/skills)
│       └── slide-builder/                # Skill quy trình phân tích → chốt đề cương → dựng slide → QA
├── scripts/
│   ├── extract_inputs.py                 # Trích xuất .docx/.pdf trong working/inputs/
│   ├── qa_pptx.py                        # Kiểm định hợp nhất File QA + Content QA + Bounds
│   └── md_to_docx.py                     # Chuyển đề cương/kịch bản Markdown sang Word A4 (.docx)
└── working/
    ├── inputs/                           # [BỎ QUA KHI PUSH] Thả tài liệu nguồn tại đây (nếu có)
    ├── outputs/                          # [BỎ QUA KHI PUSH] Nhận slide .pptx thành phẩm tại đây
    └── runtimes/                         # [BỎ QUA KHI PUSH] Tệp tạm & script sinh slide
```

### Mục đẩy lên GitHub vs. Mục tự động bỏ qua (`.gitignore`)

| Nhóm tệp | Đẩy lên GitHub? | Ghi chú |
|---|---|---|
| `AGENTS.md`, `README.md`, `.gitignore`, `.agents/skills/*`, `scripts/*`, `package.json`, `package-lock.json`, `requirements.txt`, `working/*/.gitkeep` | **CÓ** | Đóng gói toàn bộ kỹ năng, quy trình và công cụ để bất kỳ máy mới nào chạy lại đạt chất lượng y hệt. |
| `node_modules/`, `__pycache__/`, `.venv/` | **KHÔNG** | Cài lại tự động trên máy mới bằng `npm install` và `pip install -r requirements.txt`. |
| `working/inputs/*`, `working/outputs/*`, `working/runtimes/*` *(trừ `.gitkeep`)* | **KHÔNG** | Giữ kho Git gọn nhẹ và bảo mật tài liệu riêng của từng người dùng/dự án. |
| `~$*.docx`, `~$*.pptx`, `.env`, `*.log` | **KHÔNG** | Tệp tạm Office và cấu hình cá nhân. |

---

## 3. Cài đặt trên máy tính mới (chỉ 03 lệnh)

### Yêu cầu cài sẵn
- **Git**
- **Node.js** `>= 18`
- **Python** `>= 3.10`
- *(Tùy chọn)* **LibreOffice (`soffice`)** + **Poppler (`pdftoppm`)** nếu muốn bật thêm chế độ Visual QA xuất slide ra ảnh.

### Các bước cài đặt

```bash
# 1. Tải dự án từ GitHub
git clone https://github.com/luongit/ai-slide-maker.git
cd ai-slide-maker

# 2. Cài thư viện Node.js (pptxgenjs, react-icons, sharp)
npm install

# 3. Cài thư viện Python (đọc .docx/.pdf & kiểm định XML)
pip install -r requirements.txt
```

---

## 4. Hướng dẫn sử dụng hằng ngày

### Bước 1. Chuẩn bị tài liệu đầu vào *(tùy chọn)*
- Nếu bạn đã có tài liệu nền (giáo trình, đề cương, báo cáo, công văn dạng `.docx`, `.pdf`, `.md`…), chép vào thư mục `working/inputs/`.
- Nếu chưa có tài liệu sẵn, bạn có thể nhập trực tiếp chủ đề muốn soạn cho AI Agent.

### Bước 2. Trao đổi & Duyệt đề cương cùng AI Agent
Mở thư mục `ai-slide-maker` bằng **Antigravity** (hoặc Claude Code / Codex) — Agent sẽ tự động nạp `AGENTS.md` và 02 skill trong `.agents/skills/`.

Một vài ví dụ yêu cầu mở đầu bạn có thể dùng ngay:

- **Có tài liệu trong `working/inputs/`**:  
  *"Hãy nghiên cứu trước toàn bộ tài liệu trong `working/inputs/`, tóm tắt những điểm quan trọng và trao đổi với tôi để chốt đề cương trước khi tạo slide PowerPoint."*
- **Bài giảng chuyên môn kỹ thuật (không cần tài liệu sẵn)**:  
  *"Tôi muốn soạn bộ slide cho ‘Bài 1: Giới thiệu về ngôn ngữ lập trình Java’ dành cho sinh viên năm nhất. Hãy đề xuất dàn ý nội dung và hỏi tôi các thông tin cần chốt trước khi dựng slide."*
- **Bài giới thiệu phần mềm / công cụ**:  
  *"Hãy cùng tôi xây dựng đề cương slide ‘Giới thiệu về phần mềm Adobe Photoshop’ cho người mới bắt đầu (vừa có lý thuyết giao diện, vừa có bài thực hành cắt ghép cơ bản), sau khi tôi duyệt mới xuất file `.pptx`."*

### Bước 3. Nhận slide thành phẩm & tinh chỉnh
Sau khi bạn duyệt chốt đề cương, Agent sẽ tự động dựng file `.pptx`, áp Theme chuẩn PowerPoint, chạy kiểm định `scripts/qa_pptx.py` đến khi đạt **`All validations PASSED!`** và lưu thành phẩm vào `working/outputs/`.

---

## 5. Lệnh tiện ích dòng lệnh (khi cần chạy thủ công)

```bash
# Trích xuất toàn bộ .docx và .pdf trong working/inputs/ sang văn bản sạch
npm run extract

# Chạy kiểm định chất lượng (File QA + Content QA + Bounds) cho một tệp .pptx
python scripts/qa_pptx.py working/outputs/<ThuMuc>/<TenFile>.pptx

# Chuyển một tệp đề cương/kịch bản Markdown sang Word A4 (.docx)
python scripts/md_to_docx.py <input.md> <output.docx> "Tiêu đề chân trang"
```

---

## 6. Ghi nhận & Bản quyền

- Skill nền `.agents/skills/pptx/` được tích hợp từ kho mã nguồn mở [anthropics/skills](https://github.com/anthropics/skills/tree/main/skills/pptx); giữ nguyên điều khoản bản quyền tại [.agents/skills/pptx/LICENSE.txt](.agents/skills/pptx/LICENSE.txt).
- Quy trình cộng tác, skill `slide-builder`, bộ script kiểm định và hướng dẫn trong dự án được đóng gói để tái sử dụng thuận tiện cho cộng đồng và đội ngũ giảng dạy/làm việc cùng AI Agent.
