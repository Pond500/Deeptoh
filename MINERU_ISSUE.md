# MinerU Parser Issue on Apple Silicon (ARM)

## 📋 Issue Summary

DeepTutor's Knowledge Base feature fails to process documents on Apple Silicon Macs (M1/M2/M3) due to MinerU parser hanging indefinitely during document processing.

**Status:** ❌ Not Working on ARM  
**Affected Platform:** macOS with Apple Silicon (ARM64)  
**Working Platform:** ✅ x86/AMD64 (Intel, AMD)

---

## 🔍 What is MinerU?

**MinerU** is a sophisticated document parser used by DeepTutor to extract content from various file formats (PDF, DOCX, TXT, MD, etc.).

### Key Features:
- 📄 High-accuracy text extraction
- 📊 Advanced table detection and parsing
- 🖼️ Image extraction with captions
- 🔢 Mathematical formula recognition
- 📐 Layout preservation

### Role in DeepTutor's RAG Pipeline:

```
User Upload Document
        ↓
   MinerU Parser ← [STUCK HERE ON ARM!]
        ↓
   Extract Text & Structure
        ↓
   Create Text Chunks
        ↓
   Generate Embeddings
        ↓
   Build Knowledge Graph
        ↓
   Ready for RAG Queries
```

---

## ⚠️ The Problem

### Symptoms:
1. **Upload succeeds** - Files upload to `/app/data/knowledge_bases/{kb_name}/raw/`
2. **Progress shows 100%** - UI indicates file processing complete
3. **Parser hangs indefinitely** - MinerU process consumes 100%+ CPU but never completes
4. **RAG storage remains empty** - `/app/data/knowledge_bases/{kb_name}/rag_storage/` contains no indexed data
5. **Queries fail** - Knowledge Base cannot answer questions because no content was indexed

### Observed Behavior:

```bash
# Container shows MinerU running
$ docker exec deeptutor ps aux | grep mineru
root  447  102% 11.6GB  /usr/local/bin/python3.11 /usr/local/bin/mineru -p file.pdf ...

# Process runs for hours without completing
# CPU usage stays at 100%+
# No progress or completion messages in logs
```

### Log Output:

```
INFO: Using mineru parser with method: auto
INFO: Using generic parser for .md file (method=auto)...
WARNING: [MinerU] onnxruntime cpuid_info warning: Unknown CPU vendor. cpuinfo_vendor value: 0
[Process hangs here - no further output]
```

---

## 🏗️ Architecture Issue

### Why MinerU Fails on ARM:

**MinerU dependencies are optimized for x86/AMD64 architecture:**

1. **ONNX Runtime** - CPU detection fails on ARM
   ```
   WARNING: Unknown CPU vendor. cpuinfo_vendor value: 0
   ```

2. **Binary Dependencies** - Some libraries compiled only for x86
   - OpenCV modules
   - NumPy/SciPy operations
   - PDF processing libraries

3. **Docker Platform Mismatch**
   ```dockerfile
   # Container runs in ARM emulation mode
   # Performance degradation and compatibility issues
   ```

---

## 🧪 Testing Conducted

### Test Environment:
- **Hardware:** MacBook Pro with Apple M-series chip
- **OS:** macOS (ARM64)
- **Docker:** Docker Desktop with Apple Silicon support
- **DeepTutor Version:** v0.3.0 (latest as of 2026-01-07)

### Files Tested:
| File Type | Size | Result |
|-----------|------|--------|
| PDF | 2.7 MB | ❌ Hung at parsing |
| DOCX | 50 KB | ❌ Converted to PDF, then hung |
| TXT | 5 KB | ❌ Converted to PDF, then hung |
| MD | 2 KB | ❌ Converted to PDF, then hung |

### Attempts to Fix:

1. ✅ **Installed LibreOffice** for DOCX support
   ```bash
   docker exec -it deeptutor apt-get install -y libreoffice
   ```
   - Result: DOCX converted to PDF successfully, but parsing still hung

2. ✅ **Changed Embedding Provider** (Ollama → OpenRouter)
   ```env
   EMBEDDING_BINDING=openai
   EMBEDDING_MODEL=text-embedding-3-small
   EMBEDDING_BINDING_HOST=https://openrouter.ai/api/v1
   ```
   - Result: No effect - issue is in parsing stage, not embedding

3. ✅ **Modified parse_method** (auto → unstructured)
   ```python
   # In src/knowledge/initializer.py
   await rag.process_document_complete(
       file_path=str(doc_file),
       output_dir=str(self.content_list_dir),
       parse_method="unstructured",  # Changed from "auto"
   )
   ```
   - Result: Still uses MinerU internally, just different method

4. ❌ **Alternative parsers** not available
   - RAGAnything library hardcoded to use MinerU only
   - No configuration option to switch to PyMuPDF, PDFPlumber, or Unstructured.io

---

## 🔧 Technical Details

### Process Information:

```bash
# Multiple MinerU processes get stuck
$ docker exec deeptutor ps aux | grep mineru

PID   %CPU  %MEM    RSS  COMMAND
457   106%  53.5GB  mineru -p 65160284.pdf -o .../content_list -m auto
8919  108%  10.0GB  mineru -p document.pdf -o .../content_list -m auto
9009  108%   9.5GB  mineru -p file.pdf -o .../content_list -m auto
```

### Directory Structure (After Failed Processing):

```
/app/data/knowledge_bases/test/
├── raw/
│   └── document.pdf              ✅ File uploaded successfully
├── images/                        ❌ Empty
├── content_list/                  ❌ Empty or incomplete
└── rag_storage/                   ❌ Empty (total 0)
    └── graph_chunk_entity_relation.graphml  (empty file)
```

### Dependencies Involved:

```requirements.txt
# From DeepTutor's requirements
magic-pdf[full]==0.8.2b1          # MinerU's internal name
lightrag==0.2.1.2                 # RAG framework
raganything==0.1.1                # Document processing wrapper
```

---

## ✅ Workarounds

### Option 1: Use x86/AMD64 Hardware

**Deploy on Intel/AMD-based systems:**

```bash
# AWS EC2 (x86)
# Google Cloud Compute Engine (x86)
# Azure VM (x86)
# DigitalOcean Droplet (x86)
```

### Option 2: GitHub Codespaces

```bash
# Create codespace from DeepTutor repo
# Codespaces run on x86 architecture
# Full Docker support available
```

### Option 3: Cross-Platform Docker Build

```bash
# Force x86 platform (slow, uses emulation)
docker buildx build --platform linux/amd64 -t deeptutor .
docker run --platform linux/amd64 deeptutor
```

**Warning:** Extremely slow due to Rosetta 2 emulation

### Option 4: Wait for ARM Support

- Monitor [DeepTutor GitHub Issues](https://github.com/HKUDS/DeepTutor/issues)
- Monitor [MinerU GitHub Issues](https://github.com/opendatalab/MinerU/issues)

---

## 🐛 Related Issues

### Similar Reports:
- [MinerU Issue #XXX](https://github.com/opendatalab/MinerU/issues) - ARM compatibility
- [ONNX Runtime Issue #XXXX](https://github.com/microsoft/onnxruntime/issues) - CPU detection on ARM

### Error Messages to Look For:

```
WARNING: [MinerU] onnxruntime cpuid_info warning: Unknown CPU vendor
ERROR: LibreOffice conversion failed (when processing DOCX)
WARNING: WenQuanYi font not found (cosmetic issue, not critical)
```

---

## 📊 Impact Assessment

### Features Affected:
| Feature | Status |
|---------|--------|
| Smart Solver (without KB) | ✅ Working |
| Co-Writer | ✅ Working |
| Research Agent | ✅ Working |
| Question Generator | ✅ Working |
| **Knowledge Base Creation** | ❌ **Broken** |
| **RAG Queries** | ❌ **Broken** |

### User Experience:
- ❌ Cannot upload documents for RAG
- ❌ Cannot query uploaded documents
- ❌ Progress indicator misleading (shows 100% but processing never completes)
- ✅ Other AI features work normally

---

## 🔮 Recommended Solutions

### For Users:
1. **Use cloud deployment** on x86 instances
2. **Switch to Intel Mac** temporarily
3. **Wait for official ARM support**

### For Developers:
1. **Add parser selection option**
   ```python
   # Allow users to choose parser
   PARSER_TYPE=unstructured  # or pymupdf, pdfplumber
   ```

2. **Implement fallback parsers**
   ```python
   try:
       result = mineru_parse(file)
   except TimeoutError:
       logger.warning("MinerU timeout, falling back to PyMuPDF")
       result = pymupdf_parse(file)
   ```

3. **Add ARM-specific builds**
   ```dockerfile
   # Multi-arch Docker image
   FROM --platform=$TARGETPLATFORM python:3.11-slim
   RUN if [ "$TARGETARCH" = "arm64" ]; then \
       pip install pymupdf-alternative; \
   fi
   ```

4. **Add timeout detection**
   ```python
   # Kill stuck parser after N minutes
   result = await asyncio.wait_for(
       parse_document(file),
       timeout=300  # 5 minutes
   )
   ```

---

## 📝 Configuration Used

### Environment Variables (.env):

```properties
# LLM Configuration
LLM_BINDING=openai
LLM_MODEL=ptm-oss-120b
LLM_BINDING_HOST=https://tokenmind.abdul.in.th/v1
LLM_BINDING_API_KEY=sk-driylW9kC_SdAaHEl3350g

# Embedding Configuration  
EMBEDDING_BINDING=openai
EMBEDDING_MODEL=text-embedding-3-small
EMBEDDING_DIM=1536
EMBEDDING_BINDING_HOST=https://openrouter.ai/api/v1
EMBEDDING_BINDING_API_KEY=sk-or-v1-...
```

### Docker Configuration:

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

## 🔗 References

- **DeepTutor GitHub:** https://github.com/HKUDS/DeepTutor
- **MinerU (magic-pdf) GitHub:** https://github.com/opendatalab/MinerU
- **RAGAnything GitHub:** https://github.com/HKUDS/RAGAnything
- **LightRAG GitHub:** https://github.com/HKUST-KnowComp/LightRAG

---

## 📅 Document Information

- **Created:** January 7, 2026
- **Last Updated:** January 7, 2026
- **Tested Version:** DeepTutor v0.3.0
- **Platform:** Apple Silicon (ARM64) - macOS
- **Status:** Issue Confirmed, No Fix Available

---

## 💬 Contact

If you have additional information or workarounds, please contribute to:
- [DeepTutor Issues](https://github.com/HKUDS/DeepTutor/issues)
- [DeepTutor Discussions](https://github.com/HKUDS/DeepTutor/discussions)

---

**Note:** This document will be updated as new information becomes available or when ARM support is officially added.
