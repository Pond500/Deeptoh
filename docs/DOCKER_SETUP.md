# 🐳 Docker Setup Guide

## Quick Start

DeepTutor มาพร้อมกับ Ollama และโมเดล embedding bge-m3 ที่ติดตั้งอัตโนมัติ ทำให้คุณไม่ต้องติดตั้งอะไรเพิ่มเติม!

### 1. เตรียมความพร้อม

```bash
# Copy ไฟล์ .env.example เป็น .env
cp .env.example .env

# แก้ไข .env ใส่ LLM API keys (เช่น OpenAI, DeepSeek, Qwen)
# สำหรับ embedding จะใช้ Ollama + bge-m3 ที่ติดตั้งไว้แล้ว
```

### 2. Build และ Run

```bash
# Build และรัน services ทั้งหมด
docker-compose up -d

# ดู logs
docker-compose logs -f
```

### 3. เข้าใช้งาน

- **Frontend**: http://localhost:3782
- **Backend API**: http://localhost:8001
- **Ollama API**: http://localhost:11434

## 📦 Services ที่รวมอยู่

### 1. Ollama Service
- **Image**: `ollama/ollama:latest`
- **Port**: 11434
- **ติดตั้งอัตโนมัติ**: โมเดล `bge-m3` (1024 dimensions)
- **Volume**: `ollama-data` (persist models)

### 2. DeepTutor Service
- **Includes**: FastAPI backend + Next.js frontend
- **Ports**: 8001 (backend), 3782 (frontend)
- **Auto-connects**: เชื่อมต่อกับ Ollama service อัตโนมัติ

## ⚙️ Configuration

### Embedding Configuration (แนะนำ - ใช้ Ollama)

```bash
# .env
EMBEDDING_BINDING=openai
EMBEDDING_MODEL=bge-m3
EMBEDDING_DIM=1024
EMBEDDING_BINDING_HOST=http://ollama:11434/v1
EMBEDDING_BINDING_API_KEY=ollama
```

### LLM Configuration (ต้องใส่ API key ของคุณเอง)

```bash
# .env
LLM_BINDING=openai
LLM_MODEL=gpt-4o-mini
LLM_BINDING_HOST=https://api.openai.com/v1
LLM_BINDING_API_KEY=sk-your-api-key-here
```

## 🔧 Docker Commands

### การจัดการ Services

```bash
# เริ่มต้น services
docker-compose up -d

# หยุด services
docker-compose down

# Rebuild (เมื่อมีการเปลี่ยนแปลง code)
docker-compose up -d --build

# ดู logs
docker-compose logs -f deeptutor
docker-compose logs -f ollama

# Restart service เดียว
docker-compose restart deeptutor
docker-compose restart ollama
```

### การจัดการ Ollama Models

```bash
# เข้าไปใน Ollama container
docker exec -it ollama bash

# ดูรายการ models ที่ติดตั้งแล้ว
docker exec ollama ollama list

# ติดตั้ง model เพิ่มเติม
docker exec ollama ollama pull llama2
docker exec ollama ollama pull mistral

# ลบ model
docker exec ollama ollama rm bge-m3
```

## 🗑️ ทำความสะอาด

### ลบ containers และ networks

```bash
# หยุดและลบ containers
docker-compose down

# ลบทั้ง containers และ volumes (ข้อมูล Ollama จะหายด้วย!)
docker-compose down -v

# ลบ images ที่ build ไว้
docker rmi deeptutor-deeptutor
```

### ลบ Ollama models เพื่อประหยัดพื้นที่

```bash
# ลบ volume ของ Ollama (จะต้อง pull models ใหม่)
docker volume rm deeptutor_ollama-data
```

## 🐛 Troubleshooting

### 1. Ollama service ไม่ทำงาน

```bash
# ตรวจสอบ status
docker ps -a | grep ollama

# ดู logs
docker-compose logs ollama

# Restart
docker-compose restart ollama
```

### 2. Model bge-m3 ยังไม่ถูก download

```bash
# ตรวจสอบว่า ollama-init ทำงานเสร็จหรือยัง
docker-compose logs ollama-init

# ถ้ายังไม่เสร็จ รอสักครู่
# ถ้าเกิด error ให้ลองดึง model ด้วยตนเอง
docker exec ollama ollama pull bge-m3
```

### 3. DeepTutor ไม่เชื่อมต่อกับ Ollama

```bash
# ตรวจสอบว่า services อยู่ใน network เดียวกัน
docker network ls
docker network inspect deeptutor_deeptutor-network

# ตรวจสอบ environment variables
docker exec deeptutor env | grep EMBEDDING
```

### 4. Out of disk space

```bash
# ดูขนาด volumes
docker system df

# ล้าง unused containers, images, volumes
docker system prune -a --volumes
```

## 🔄 Updating

### Update DeepTutor code

```bash
# Pull latest code
git pull

# Rebuild และ restart
docker-compose up -d --build
```

### Update Ollama

```bash
# Pull latest Ollama image
docker pull ollama/ollama:latest

# Recreate ollama service
docker-compose up -d --force-recreate ollama
```

## 📊 Resource Usage

### Ollama + bge-m3
- **Disk**: ~1.5 GB (model size)
- **RAM**: ~500 MB (when running)
- **CPU**: Minimal when idle

### DeepTutor
- **Disk**: ~2 GB (image)
- **RAM**: ~1-2 GB
- **CPU**: Varies based on usage

**Total**: ~4 GB disk, ~2-3 GB RAM

## 🌐 Network Configuration

### ภายใน Docker Network
- DeepTutor → Ollama: `http://ollama:11434/v1`
- Frontend → Backend: `http://deeptutor:8001`

### จากเครื่องของคุณ (localhost)
- Frontend: `http://localhost:3782`
- Backend API: `http://localhost:8001`
- Ollama API: `http://localhost:11434`

## 💡 Tips

1. **First run จะใช้เวลา**: Ollama จะต้อง download bge-m3 model (~1.5GB) ครั้งแรก
2. **Persist data**: ข้อมูลทั้งหมดเก็บใน `./data/` และ Docker volumes
3. **Development mode**: ใช้ `docker-compose.dev.yml` สำหรับ hot reload
4. **Multi-platform**: Docker images รองรับทั้ง AMD64 และ ARM64 (Apple Silicon)

## 🎯 ขั้นตอนสรุป

```bash
# 1. Clone repository
git clone <repo-url>
cd DeepTutor

# 2. Copy และแก้ไข .env
cp .env.example .env
nano .env  # ใส่ LLM_BINDING_API_KEY

# 3. รัน docker-compose
docker-compose up -d

# 4. รอ services พร้อม (~2-5 นาที ครั้งแรก)
docker-compose logs -f

# 5. เปิดเบราว์เซอร์
open http://localhost:3782
```

เท่านี้ก็พร้อมใช้งานแล้วครับ! 🚀
