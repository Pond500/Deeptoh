# 🎉 Ollama + bge-m3 Integration Summary

## สิ่งที่ได้ทำ

### 1. ✅ อัพเดท docker-compose.yml
เพิ่ม 3 services:
- **ollama**: Ollama service พร้อม API endpoint (port 11434)
- **ollama-init**: Service สำหรับ download โมเดล bge-m3 อัตโนมัติ
- **deeptutor**: เชื่อมต่อกับ Ollama และรอให้ model พร้อมก่อนเริ่มทำงาน

### 2. ✅ อัพเดท .env.example
ปรับ default configuration ให้ใช้ Ollama + bge-m3:
```bash
EMBEDDING_BINDING=openai
EMBEDDING_MODEL=bge-m3
EMBEDDING_DIM=1024
EMBEDDING_BINDING_HOST=http://ollama:11434/v1
EMBEDDING_BINDING_API_KEY=ollama
```

### 3. ✅ สร้างเอกสาร
- **docs/DOCKER_SETUP.md**: คู่มือฉบับเต็มสำหรับการใช้งาน Docker
  - Quick start guide
  - Service management
  - Troubleshooting
  - Resource usage
  - Tips & best practices

### 4. ✅ อัพเดท README.md
- เพิ่มข้อมูลเกี่ยวกับ Ollama + bge-m3 integration
- อัพเดทตาราง environment variables
- เพิ่ม note เกี่ยวกับการติดตั้งอัตโนมัติ

## การใช้งาน

### สำหรับผู้ใช้ใหม่ (แนะนำ)

```bash
# 1. Copy .env file (มี Ollama config อยู่แล้ว)
cp .env.example .env

# 2. แก้ไขใส่ LLM API key เท่านั้น
nano .env
# LLM_BINDING_API_KEY=sk-your-api-key-here

# 3. Build และรัน (ครั้งแรกใช้เวลา 5-10 นาที)
docker-compose up -d

# 4. เข้าใช้งาน
# Frontend: http://localhost:3782
# Backend: http://localhost:8001
# Ollama: http://localhost:11434
```

### สำหรับผู้ใช้เดิม (อัพเดท)

```bash
# 1. Pull latest code
git pull

# 2. อัพเดท .env ของคุณ (ถ้าอยากใช้ Ollama)
# เปลี่ยนจาก:
EMBEDDING_MODEL=text-embedding-3-large
EMBEDDING_DIM=3072
EMBEDDING_BINDING_HOST=https://api.openai.com/v1
EMBEDDING_BINDING_API_KEY=sk-xxx

# เป็น:
EMBEDDING_MODEL=bge-m3
EMBEDDING_DIM=1024
EMBEDDING_BINDING_HOST=http://ollama:11434/v1
EMBEDDING_BINDING_API_KEY=ollama

# 3. Rebuild
docker-compose up -d --build

# Ollama จะ download bge-m3 อัตโนมัติครั้งแรก (~1.5GB)
```

## ข้อดี

### 🎯 ประโยชน์หลัก
1. **ไม่ต้องติดตั้งเพิ่ม**: Ollama + bge-m3 ติดตั้งอัตโนมัติทั้งหมด
2. **ประหยัดค่าใช้จ่าย**: ไม่ต้องใช้ OpenAI embedding API (ฟรี!)
3. **Privacy**: Embedding ทำงานใน local, ไม่ส่งข้อมูลออกไปข้างนอก
4. **Performance**: bge-m3 เป็นโมเดลที่ดีมาก (1024 dims, multilingual)
5. **Zero Config**: Build แล้วใช้ได้เลย ไม่ต้อง config อะไรเพิ่ม

### 📊 ข้อมูลเชิงเทคนิค
- **Model**: BAAI/bge-m3 (1024 dimensions)
- **Size**: ~1.5 GB
- **Language**: Multilingual (รองรับหลายภาษารวมไทย)
- **Performance**: State-of-the-art embedding model
- **Resource**: ~500 MB RAM, minimal CPU when idle

## Architecture

```
┌─────────────────────────────────────────┐
│         Docker Compose Stack            │
├─────────────────────────────────────────┤
│                                         │
│  ┌──────────────┐    ┌──────────────┐  │
│  │   DeepTutor  │───▶│    Ollama    │  │
│  │              │    │   + bge-m3   │  │
│  │  Backend +   │    │              │  │
│  │  Frontend    │    │ Port: 11434  │  │
│  │              │    │              │  │
│  │ Ports:       │    └──────────────┘  │
│  │ 8001, 3782   │           ▲          │
│  └──────────────┘           │          │
│         ▲                   │          │
│         │          ┌────────┴────────┐ │
│         │          │  ollama-init    │ │
│         │          │ (one-time run)  │ │
│         │          │ pulls bge-m3    │ │
│         │          └─────────────────┘ │
│         │                               │
│  ┌──────┴───────────────────────────┐  │
│  │     deeptutor-network            │  │
│  │     (internal communication)     │  │
│  └──────────────────────────────────┘  │
│                                         │
│  Volumes:                               │
│  • ollama-data (persist models)         │
│  • ./data/user (user data)              │
│  • ./data/knowledge_bases (KB)          │
│  • ./config (read-only)                 │
└─────────────────────────────────────────┘
```

## Service Dependencies

```
ollama (service_healthy)
   ↓
ollama-init (service_completed_successfully)
   ↓
deeptutor (starts after Ollama ready + model downloaded)
```

## What Happens During First Build

1. **Build Phase** (~3-5 min)
   - Build DeepTutor image (Python deps + Node.js)
   - Pull Ollama image

2. **Startup Phase** (~2-5 min)
   - Start Ollama service
   - Wait for health check (30s)
   - Run ollama-init to pull bge-m3 (~1.5GB download)
   - Start DeepTutor service

3. **Ready State**
   - All services running
   - bge-m3 loaded in memory
   - Ready to accept requests

**Total First Run**: ~5-10 minutes (depending on internet speed)
**Subsequent Runs**: ~30 seconds (models cached)

## Troubleshooting

### ตรวจสอบ Ollama service
```bash
# ดู logs
docker-compose logs ollama

# Test API
curl http://localhost:11434/api/tags
```

### ตรวจสอบ bge-m3 model
```bash
# เข้าไปใน container
docker exec -it ollama bash

# ดูรายการ models
ollama list

# ควรเห็น:
# NAME      ID            SIZE    MODIFIED
# bge-m3    latest        1.5 GB  2 minutes ago
```

### ถ้า model ไม่ได้ถูก download
```bash
# Pull manually
docker exec ollama ollama pull bge-m3

# Restart DeepTutor
docker-compose restart deeptutor
```

### ล้าง cache และเริ่มใหม่
```bash
# หยุดทุกอย่าง
docker-compose down -v

# ลบ volumes (จะต้อง download models ใหม่)
docker volume rm deeptutor_ollama-data

# Build และรันใหม่
docker-compose up -d --build
```

## Performance Comparison

| Provider | Model | Size | Dims | Cost | Speed |
|:---|:---|:---:|:---:|:---:|:---:|
| **Ollama (Local)** | bge-m3 | 1.5GB | 1024 | Free | Fast |
| OpenAI | text-embedding-3-small | - | 1536 | $0.02/1M | Medium |
| OpenAI | text-embedding-3-large | - | 3072 | $0.13/1M | Medium |

**Recommendation**: ใช้ Ollama + bge-m3 สำหรับ production เพื่อประหยัดค่าใช้จ่ายและเพิ่มความเร็ว

## Next Steps

### ถ้าอยากเพิ่ม models อื่น
```bash
# Pull models เพิ่ม
docker exec ollama ollama pull llama2
docker exec ollama ollama pull mistral
docker exec ollama ollama pull codellama

# ดูรายการ
docker exec ollama ollama list
```

### ถ้าอยากใช้ Ollama เป็น LLM ด้วย
```bash
# .env
LLM_BINDING=openai
LLM_MODEL=llama2  # or mistral, codellama
LLM_BINDING_HOST=http://ollama:11434/v1
LLM_BINDING_API_KEY=ollama
```

## Files Changed

```
docker-compose.yml          # Added ollama services
.env.example               # Updated embedding config
docs/DOCKER_SETUP.md       # New comprehensive guide
README.md                  # Updated documentation
OLLAMA_INTEGRATION.md      # This summary (optional)
```

## Testing

ทดสอบว่า integration ทำงาน:

```bash
# 1. Build
docker-compose up -d --build

# 2. ตรวจสอบ logs
docker-compose logs -f

# 3. ตรวจสอบ services
docker-compose ps
# ควรเห็น 3 services: ollama (running), deeptutor (running), ollama-init (exited 0)

# 4. Test Ollama API
curl http://localhost:11434/api/tags

# 5. Test embedding
curl http://localhost:11434/v1/embeddings \
  -H "Content-Type: application/json" \
  -d '{
    "model": "bge-m3",
    "input": "Hello world"
  }'

# 6. เปิดเบราว์เซอร์
open http://localhost:3782
```

## Summary

✅ **Integration Complete!**

- Docker Compose ติดตั้ง Ollama + bge-m3 อัตโนมัติ
- DeepTutor พร้อมใช้งานทันทีหลัง `docker-compose up -d`
- ประหยัดค่าใช้จ่าย embedding API
- Performance ดี, privacy ปลอดภัย
- Documentation ครบถ้วน

**เพียงแค่**:
```bash
cp .env.example .env
nano .env  # ใส่ LLM_BINDING_API_KEY
docker-compose up -d
```

**พร้อมใช้งาน!** 🚀
