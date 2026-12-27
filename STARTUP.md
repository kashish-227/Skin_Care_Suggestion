# 📦 SkinMatch AI – Local Development Startup Guide

This document walks you through the **complete process** to get the SkinMatch AI demo running on a Windows machine (Docker Desktop, FastAPI backend, React 19 + Vite frontend, and the LangGraph orchestrator).

---

## Prerequisites

- **Docker Desktop** – running.
- **Python 3.13** (virtual-env at `backend/.venv`).
- **Node.js & npm** (Node 22+).

---

## 1️⃣ Start Docker Stack (Postgres, MinIO, Redis, Qdrant)

```powershell
# From project root (D:\ksproject)
docker compose -f docker-compose.yml up -d
```

---

## 2️⃣ Apply Database Migrations (Alembic)

```powershell
.\backend\.venv\Scripts\alembic.exe -c alembic.ini upgrade head
```

---

## 3️⃣ Start FastAPI Backend

```powershell
cd D:\ksproject\backend
& .\ .venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

- Health Check: `http://127.0.0.1:8000/health`
- Swagger UI Documentation: `http://127.0.0.1:8000/docs`

---

## 4️⃣ Start Frontend (React 19 + Vite)

In a new terminal window:

```powershell
cd D:\ksproject\frontend
npm run dev
```

- Open in browser: **`http://localhost:5173`**

---

## 5️⃣ Verify AI Orchestrator Pipeline

```powershell
cd D:\ksproject\backend
& .\ .venv\Scripts\python.exe scripts\run_product_research.py
```

---

## 🛑 Stop All Services

```powershell
docker compose -f docker-compose.yml down
```
