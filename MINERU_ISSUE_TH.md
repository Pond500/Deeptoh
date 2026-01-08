# ปัญหา MinerU Parser บน Apple Silicon (ARM)

## 📋 สรุปปัญหา

ฟีเจอร์ Knowledge Base ของ DeepTutor ไม่สามารถประมวลผลเอกสารบน Mac ที่ใช้ชิป Apple Silicon (M1/M2/M3) ได้ เนื่องจาก MinerU parser ค้างไม่จบระหว่างการประมวลผลเอกสาร

**สถานะ:** ❌ ใช้งานไม่ได้บน ARM  
**แพลตฟอร์มที่ได้รับผลกระทบ:** macOS พร้อม Apple Silicon (ARM64)  
**แพลตฟอร์มที่ใช้งานได้:** ✅ x86/AMD64 (Intel, AMD)

---

## 🔍 MinerU คืออะไร?

**MinerU** คือเครื่องมือแยกข้อความจากเอกสารที่มีความซับซ้อนสูง ใช้โดย DeepTutor เพื่อดึงเนื้อหาจากไฟล์หลากหลายรูปแบบ (PDF, DOCX, TXT, MD ฯลฯ)

### ความสามารถหลัก:
- 📄 แยกข้อความด้วยความแม่นยำสูง
- 📊 ตัดแยกและประมวลผลตารางขั้นสูง
- 🖼️ ดึงรูปภาพพร้อม caption
- 🔢 รู้จักสูตรคณิตศาสตร์
- 📐 รักษาโครงสร้างเค้าโครงเอกสาร

### บทบาทใน RAG Pipeline ของ DeepTutor:

```
ผู้ใช้อัปโหลดเอกสาร
        ↓
   MinerU Parser ← [ค้างตรงนี้บน ARM!]
        ↓
   แยกข้อความและโครงสร้าง
        ↓
   สร้างชิ้นข้อความ (Text Chunks)
        ↓
   สร้าง Embeddings
        ↓
   สร้าง Knowledge Graph
        ↓
   พร้อมใช้งาน RAG Queries
```

---

## ⚠️ ปัญหาที่เกิดขึ้น

### อาการที่พบ:
1. **อัปโหลดสำเร็จ** - ไฟล์อัปโหลดไปที่ `/app/data/knowledge_bases/{kb_name}/raw/`
2. **แสดง Progress 100%** - UI แสดงว่าประมวลผลเสร็จแล้ว
3. **Parser ค้างไม่จบ** - โปรเซส MinerU กิน CPU 100%+ แต่ไม่มีวันเสร็จ
4. **RAG storage ว่างเปล่า** - `/app/data/knowledge_bases/{kb_name}/rag_storage/` ไม่มีข้อมูลที่ indexed
5. **Query ล้มเหลว** - Knowledge Base ตอบคำถามไม่ได้เพราะไม่มีเนื้อหาถูก index

### พฤติกรรมที่สังเกตได้:

```bash
# Container แสดง MinerU กำลังทำงาน
$ docker exec deeptutor ps aux | grep mineru
root  447  102% 11.6GB  /usr/local/bin/python3.11 /usr/local/bin/mineru -p file.pdf ...

# โปรเซสทำงานนานหลายชั่วโมงโดยไม่เสร็จ
# CPU ใช้งานอยู่ที่ 100%+ ตลอดเวลา
# ไม่มี progress หรือข้อความว่าเสร็จใน logs
```

### Log ที่ปรากฏ:

```
INFO: Using mineru parser with method: auto
INFO: Using generic parser for .md file (method=auto)...
WARNING: [MinerU] onnxruntime cpuid_info warning: Unknown CPU vendor. cpuinfo_vendor value: 0
[โปรเซสค้างตรงนี้ - ไม่มี output ต่อ]
```

---

## 🏗️ ปัญหาด้าน Architecture

### ทำไม MinerU ถึงล้มเหลวบน ARM:

**Dependencies ของ MinerU ถูกออกแบบมาสำหรับ x86/AMD64:**

1. **ONNX Runtime** - ตรวจจับ CPU ไม่สำเร็จบน ARM
   ```
   WARNING: Unknown CPU vendor. cpuinfo_vendor value: 0
   ```

2. **Binary Dependencies** - บาง libraries คอมไพล์สำหรับ x86 เท่านั้น
   - โมดูล OpenCV
   - การทำงานของ NumPy/SciPy
   - ไลบรารี่ประมวลผล PDF

3. **Docker Platform ไม่ตรงกัน**
   ```dockerfile
   # Container ทำงานใน ARM emulation mode
   # ประสิทธิภาพลดลงและมีปัญหาความเข้ากันได้
   ```

---

## 🧪 การทดสอบที่ทำ

### สภาพแวดล้อมการทดสอบ:
- **ฮาร์ดแวร์:** MacBook Pro พร้อมชิป Apple M-series
- **OS:** macOS (ARM64)
- **Docker:** Docker Desktop พร้อมการรองรับ Apple Silicon
- **DeepTutor เวอร์ชัน:** v0.3.0 (ล่าสุด ณ วันที่ 7 ม.ค. 2026)

### ไฟล์ที่ทดสอบ:
| ประเภทไฟล์ | ขนาด | ผลลัพธ์ |
|-----------|------|--------|
| PDF | 2.7 MB | ❌ ค้างที่ขั้นตอน parsing |
| DOCX | 50 KB | ❌ แปลงเป็น PDF แล้วค้าง |
| TXT | 5 KB | ❌ แปลงเป็น PDF แล้วค้าง |
| MD | 2 KB | ❌ แปลงเป็น PDF แล้วค้าง |

### วิธีแก้ไขที่พยายามแล้ว:

1. ✅ **ติดตั้ง LibreOffice** เพื่อรองรับ DOCX
   ```bash
   docker exec -it deeptutor apt-get install -y libreoffice
   ```
   - ผลลัพธ์: แปลง DOCX เป็น PDF สำเร็จ แต่ parsing ยังค้างอยู่

2. ✅ **เปลี่ยน Embedding Provider** (Ollama → OpenRouter)
   ```env
   EMBEDDING_BINDING=openai
   EMBEDDING_MODEL=text-embedding-3-small
   EMBEDDING_BINDING_HOST=https://openrouter.ai/api/v1
   ```
   - ผลลัพธ์: ไม่มีผล - ปัญหาอยู่ที่ขั้นตอน parsing ไม่ใช่ embedding

3. ✅ **แก้ไข parse_method** (auto → unstructured)
   ```python
   # ใน src/knowledge/initializer.py
   await rag.process_document_complete(
       file_path=str(doc_file),
       output_dir=str(self.content_list_dir),
       parse_method="unstructured",  # เปลี่ยนจาก "auto"
   )
   ```
   - ผลลัพธ์: ยังใช้ MinerU ภายในอยู่ แค่เปลี่ยน method

4. ❌ **Parser ทางเลือกอื่น** ไม่มีให้ใช้
   - ไลบรารี่ RAGAnything hardcode ให้ใช้ MinerU เท่านั้น
   - ไม่มีตัวเลือกในการเปลี่ยนไปใช้ PyMuPDF, PDFPlumber หรือ Unstructured.io

---

## 🔧 รายละเอียดทางเทคนิค

### ข้อมูล Process:

```bash
# MinerU หลายโปรเซสค้างอยู่
$ docker exec deeptutor ps aux | grep mineru

PID   %CPU  %MEM    RSS  COMMAND
457   106%  53.5GB  mineru -p 65160284.pdf -o .../content_list -m auto
8919  108%  10.0GB  mineru -p document.pdf -o .../content_list -m auto
9009  108%   9.5GB  mineru -p file.pdf -o .../content_list -m auto
```

### โครงสร้างไดเรกทอรี่ (หลังประมวลผลล้มเหลว):

```
/app/data/knowledge_bases/test/
├── raw/
│   └── document.pdf              ✅ อัปโหลดไฟล์สำเร็จ
├── images/                        ❌ ว่างเปล่า
├── content_list/                  ❌ ว่างเปล่าหรือไม่สมบูรณ์
└── rag_storage/                   ❌ ว่างเปล่า (total 0)
    └── graph_chunk_entity_relation.graphml  (ไฟล์ว่าง)
```

### Dependencies ที่เกี่ยวข้อง:

```requirements.txt
# จาก requirements ของ DeepTutor
magic-pdf[full]==0.8.2b1          # ชื่อภายในของ MinerU
lightrag==0.2.1.2                 # RAG framework
raganything==0.1.1                # Document processing wrapper
```

---

## ✅ วิธีแก้ปัญหาชั่วคราว

### ตัวเลือกที่ 1: ใช้ฮาร์ดแวร์ x86/AMD64

**Deploy บนระบบที่ใช้ Intel/AMD:**

```bash
# AWS EC2 (x86)
# Google Cloud Compute Engine (x86)
# Azure VM (x86)
# DigitalOcean Droplet (x86)
```

### ตัวเลือกที่ 2: GitHub Codespaces

```bash
# สร้าง codespace จาก DeepTutor repo
# Codespaces ทำงานบน x86 architecture
# รองรับ Docker เต็มรูปแบบ
```

### ตัวเลือกที่ 3: Cross-Platform Docker Build

```bash
# บังคับให้ใช้ x86 platform (ช้ามาก ใช้ emulation)
docker buildx build --platform linux/amd64 -t deeptutor .
docker run --platform linux/amd64 deeptutor
```

**คำเตือน:** ช้ามากเนื่องจากใช้ Rosetta 2 emulation

### ตัวเลือกที่ 4: รอการรองรับ ARM

- ติดตาม [DeepTutor GitHub Issues](https://github.com/HKUDS/DeepTutor/issues)
- ติดตาม [MinerU GitHub Issues](https://github.com/opendatalab/MinerU/issues)

---

## 🐛 Issues ที่เกี่ยวข้อง

### รายงานที่คล้ายกัน:
- [MinerU Issue #XXX](https://github.com/opendatalab/MinerU/issues) - ARM compatibility
- [ONNX Runtime Issue #XXXX](https://github.com/microsoft/onnxruntime/issues) - CPU detection บน ARM

### ข้อความ Error ที่ควรมองหา:

```
WARNING: [MinerU] onnxruntime cpuid_info warning: Unknown CPU vendor
ERROR: LibreOffice conversion failed (ตอนประมวลผล DOCX)
WARNING: WenQuanYi font not found (ปัญหาความสวยงาม ไม่สำคัญ)
```

---

## 📊 ประเมินผลกระทบ

### ฟีเจอร์ที่ได้รับผลกระทบ:
| ฟีเจอร์ | สถานะ |
|---------|--------|
| Smart Solver (ไม่ใช้ KB) | ✅ ใช้งานได้ |
| Co-Writer | ✅ ใช้งานได้ |
| Research Agent | ✅ ใช้งานได้ |
| Question Generator | ✅ ใช้งานได้ |
| **การสร้าง Knowledge Base** | ❌ **ใช้ไม่ได้** |
| **RAG Queries** | ❌ **ใช้ไม่ได้** |

### ประสบการณ์ผู้ใช้:
- ❌ ไม่สามารถอัปโหลดเอกสารเพื่อใช้ RAG
- ❌ ไม่สามารถ query เอกสารที่อัปโหลด
- ❌ ตัวแสดง progress ทำให้เข้าใจผิด (แสดง 100% แต่ประมวลผลไม่เสร็จ)
- ✅ ฟีเจอร์ AI อื่นๆ ทำงานปกติ

---

## 🔮 แนวทางแก้ไขที่แนะนำ

### สำหรับผู้ใช้:
1. **ใช้ cloud deployment** บน x86 instances
2. **เปลี่ยนไปใช้ Mac ที่เป็น Intel** ชั่วคราว
3. **รอการรองรับ ARM อย่างเป็นทางการ**

### สำหรับนักพัฒนา:
1. **เพิ่มตัวเลือก parser**
   ```python
   # ให้ผู้ใช้เลือก parser ได้
   PARSER_TYPE=unstructured  # หรือ pymupdf, pdfplumber
   ```

2. **ใช้ fallback parsers**
   ```python
   try:
       result = mineru_parse(file)
   except TimeoutError:
       logger.warning("MinerU timeout, เปลี่ยนไปใช้ PyMuPDF")
       result = pymupdf_parse(file)
   ```

3. **สร้าง builds เฉพาะสำหรับ ARM**
   ```dockerfile
   # Multi-arch Docker image
   FROM --platform=$TARGETPLATFORM python:3.11-slim
   RUN if [ "$TARGETARCH" = "arm64" ]; then \
       pip install pymupdf-alternative; \
   fi
   ```

4. **เพิ่มการตรวจจับ timeout**
   ```python
   # ฆ่า parser ที่ค้างหลังจาก N นาที
   result = await asyncio.wait_for(
       parse_document(file),
       timeout=300  # 5 นาที
   )
   ```

---

## 📝 การตั้งค่าที่ใช้

### Environment Variables (.env):

```properties
# การตั้งค่า LLM
LLM_BINDING=openai
LLM_MODEL=ptm-oss-120b
LLM_BINDING_HOST=https://tokenmind.abdul.in.th/v1
LLM_BINDING_API_KEY=sk-driylW9kC_SdAaHEl3350g

# การตั้งค่า Embedding  
EMBEDDING_BINDING=openai
EMBEDDING_MODEL=text-embedding-3-small
EMBEDDING_DIM=1536
EMBEDDING_BINDING_HOST=https://openrouter.ai/api/v1
EMBEDDING_BINDING_API_KEY=sk-or-v1-...
```

### การตั้งค่า Docker:

```yaml
# docker-compose.yml
services:
  deeptutor:
    build: .
    ports:
      - "8001:8001"
      - "3782:3782"
    volumes:
      - ./data:/app/data
      - ./config:/app/config
      - ./.env:/app/.env
```

---

## 🔗 อ้างอิง

- **DeepTutor GitHub:** https://github.com/HKUDS/DeepTutor
- **MinerU (magic-pdf) GitHub:** https://github.com/opendatalab/MinerU
- **RAGAnything GitHub:** https://github.com/HKUDS/RAGAnything
- **LightRAG GitHub:** https://github.com/HKUST-KnowComp/LightRAG

---

## 📅 ข้อมูลเอกสาร

- **สร้างเมื่อ:** 7 มกราคม 2026
- **อัปเดตล่าสุด:** 7 มกราคม 2026
- **เวอร์ชันที่ทดสอบ:** DeepTutor v0.3.0
- **แพลตฟอร์ม:** Apple Silicon (ARM64) - macOS
- **สถานะ:** ยืนยันปัญหาแล้ว ยังไม่มีวิธีแก้ไข

---

## 💬 ติดต่อ

หากคุณมีข้อมูลเพิ่มเติมหรือวิธีแก้ปัญหา โปรดแบ่งปันที่:
- [DeepTutor Issues](https://github.com/HKUDS/DeepTutor/issues)
- [DeepTutor Discussions](https://github.com/HKUDS/DeepTutor/discussions)

---

**หมายเหตุ:** เอกสารนี้จะถูกอัปเดตเมื่อมีข้อมูลใหม่หรือเมื่อมีการรองรับ ARM อย่างเป็นทางการ
