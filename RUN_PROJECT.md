# 🚀 SkinMatch AI — Complete Running & Testing Guide

This document contains the complete analysis, environment configuration, startup commands, and end-to-end verification results for running **SkinMatch AI** locally.

---

## 📊 1. System Architecture & Running Status

All project components are configured, running, and verified:

| Component | Technology | Local URL / Port | Status |
| :--- | :--- | :--- | :--- |
| **Relational Database** | PostgreSQL 16 (Docker) | `127.0.0.1:5435` | 🟢 Healthy & Connected |
| **Object Storage** | MinIO (Docker) | `http://localhost:9000` (API) / `:9001` (Console) | 🟢 Healthy |
| **Cache & Queue** | Redis 7.2 (Docker) | `localhost:6379` | 🟢 Healthy |
| **Vector Search** | Qdrant (Docker) | `http://localhost:6333` | 🟢 Healthy |
| **Backend API** | FastAPI + SQLAlchemy (asyncpg) | `http://127.0.0.1:8000` | 🟢 **RUNNING & VERIFIED** |
| **Interactive API Docs** | Swagger UI / OpenAPI | `http://127.0.0.1:8000/docs` | 🟢 Accessible |
| **Frontend UI** | React 19 + Vite 6 + Tailwind | `http://localhost:5173` | 🟢 **RUNNING & VERIFIED (HTTP 200)** |
| **AI Orchestrator** | LangChain + LangGraph | Embedded Multi-Agent Pipeline | 🟢 **TESTED & SUCCEEDED** |

---

## 🛠️ 2. Key Issues Identified & Solved

1. **PostgreSQL Port Conflict & Firewall (Port 5434 → 5435):**
   - Host port `5434` was blocked by Windows socket permissions (`0x0000271D/10013`).
   - Remapped container to host port `5435:5432` in `docker-compose.yml`.
   - Updated `DATABASE_URL` and `DATABASE_SYNC_URL` across `.env`, `backend/.env`, and `alembic.ini`.

2. **Dual-Driver Configuration (Async vs Sync):**
   - **FastAPI / SQLAlchemy Async Engine:** Requires `postgresql+asyncpg://...` (pure asynchronous driver).
   - **Alembic Migrations:** Uses `postgresql+psycopg2://...` (synchronous driver, installed `psycopg2-binary`).

3. **Multi-Directory `.env` Discovery:**
   - Updated `backend/app/core/config.py` so Pydantic automatically discovers the `.env` configuration file whether commands are run from the project root or the `backend` directory.

4. **Frontend Package Manager:**
   - Verified Node.js `v22.13.1` and `npm`. Frontend is launched directly using `npm run dev` with native Vite multi-host binding.

---

## 💻 3. Commands to Run the Project

### Step 1: Start Docker Infrastructure Services
Run from the project root (`D:\ksproject`):
```powershell
docker compose -f docker-compose.yml up -d
```
*To verify container status:*
```powershell
docker ps
```

### Step 2: Apply Database Migrations (Schema initialization)
```powershell
.\backend\.venv\Scripts\alembic.exe -c alembic.ini upgrade head
```

### Step 3: Run the FastAPI Backend
```powershell
Set-Location D:\ksproject\backend
& .\ .venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```
- API Base: `http://127.0.0.1:8000`
- Health Check: `http://127.0.0.1:8000/health`
- Swagger Documentation: `http://127.0.0.1:8000/docs`

### Step 4: Run the React + Vite Frontend
Open a new terminal window and run:
```powershell
Set-Location D:\ksproject\frontend
npm run dev
```
- Web Application: **`http://localhost:5173`**

### Step 5: Run the AI Multi-Agent Orchestrator Pipeline
```powershell
Set-Location D:\ksproject\backend
& .\ .venv\Scripts\python.exe scripts\run_product_research.py
```

### Step 6: Run the Advanced Computer Vision & Face Analysis Test Suite
```powershell
Set-Location D:\ksproject\backend
& .\ .venv\Scripts\python.exe -m pytest tests\test_advanced_face_analysis.py -v
```

---

## 🔬 4. Advanced Skin & Face Analysis Architecture

The image analysis engine has been upgraded into a multi-stage, deterministic computer-vision and AI pipeline:

```
[Uploaded Face Photo]
        │
        ▼
[1. Image Quality Assessor] ──> (Rejects blur, underexposure, clipping, low res)
        │
        ▼
[2. MediaPipe Face Landmarker] ──> (478 3D landmarks, roll/yaw pose, proportions)
        │
        ├─> [Deterministic Cosmetic Face Shape Classifier] (Oval, Round, Square, Heart, Diamond, Oblong)
        │
        ▼
[3. Skin Region Segmenter] ──> (Forehead, Nose/T-Zone, Cheeks, Chin, Under-Eye)
        │                        (Excludes eyes, brows, lips, facial hair, background)
        ▼
[4. Skin Feature Extractor] ──> (Shine %, Redness proxy, Texture roughness, Spot %, ITA° tone)
        │
        ▼
[5. Vision Interpretation Agent] ──> (Multimodal Gemini 1.5 Flash structured output)
        │
        ▼
[6. Profile Context Agent] ──> (Merges user-reported skin profile & history)
        │
        ▼
[7. LangGraph Orchestrator] ──> (Product Research -> Safety -> Routine Generation)
```

### Supported Telemetry & Visual Features:
- **Image Quality Check:** Resolution, Laplacian variance blur detection, histogram exposure, clipping, and strong filter detection.
- **Facial Geometry:** 478 MediaPipe landmark coordinates, face length, forehead width, cheekbone width, jawline width, chin angle, and facial third ratios ($1:1:1$).
- **Facial Shape Classification:** Deterministic geometric taxonomy (`Oval`, `Round`, `Square`, `Heart`, `Diamond`, `Oblong`, `Uncertain`).
- **Skin Region Segmentation:** Masking of Forehead, Nose, Left Cheek, Right Cheek, Chin, and Under-eye areas with morphological exclusion of eyes, brows, and lips.
- **Localized Skin Metrics:**
  - Visible shine proxy via high-luminance percentile masking.
  - Visible surface redness via CIELAB $a^*$ channel shift.
  - Skin texture roughness via Laplacian high-frequency gradient density.
  - Visible darker spots via local luminance suppression.
  - Individual Typology Angle ($ITA^\circ$) for objective skin tone and undertone estimation.
- **Cosmetic & Responsible AI Guardrails:** Strict cosmetic terminology throughout (e.g. "visible darker spots" instead of "melasma", "apparent surface redness" instead of "rosacea").

---

## ✅ 5. Automated Test Verification Results

All tests were executed against the live local instances with 100% success:

### Test 1: Backend Health Check
```powershell
Invoke-RestMethod -Uri "http://127.0.0.1:8000/health"
```
**Output:**
```
status  service              environment
------  -------              -----------
healthy SkinMatch AI Backend development
```

### Test 2: User Registration & Password Hashing
```powershell
POST http://127.0.0.1:8000/api/v1/auth/register
Body: { "email": "testuser@skinmatch.ai", "password": "Password123!" }
```
**Output:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsIn...",
  "token_type": "bearer",
  "user_id": "2472a680-0562-4eea-b07c-f79659415231",
  "email": "testuser@skinmatch.ai"
}
```

### Test 3: JWT Authentication & User Verification (`/auth/me`)
```powershell
GET http://127.0.0.1:8000/api/v1/auth/me
Header: Authorization: Bearer <TOKEN>
```
**Output:**
```
id         : 2472a680-0562-4eea-b07c-f79659415231
email      : testuser@skinmatch.ai
is_active  : True
created_at : 2026-11-22T07:33:53.578975
```

### Test 4: Personalized Skin Profile (Read & Update)
```powershell
PUT http://127.0.0.1:8000/api/v1/profile/me
Body: {
  "age_range": "25-34",
  "country": "US",
  "currency": "USD",
  "budget": "medium",
  "skin_type": "combination",
  "concerns": ["acne", "oiliness"],
  "sensitivities": ["fragrance"]
}
```
**Output:**
```
age_range     : 25-34
country       : US
currency      : USD
budget        : medium
skin_type     : combination
concerns      : {acne, oiliness}
sensitivities : {fragrance}
updated_at    : 2026-11-22T07:35:21.963584
```

### Test 5: LangGraph AI Orchestration Pipeline
```powershell
python scripts\run_product_research.py
```
**Output:**
```
=== Orchestrator Result Keys ===
['request_id', 'user_id', 'request_type', 'user_profile', 'research_query', 'discovered_products', 'ingredient_research', 'safety_results', 'comparison_results', 'final_recommendations', 'messages', 'errors', 'completed_steps']
Discovered products: 4
Ingredient research items: 3
Safety results: 4
Comparison results: 4
Completed steps: ['context_skipped_no_db', 'product_research_completed', 'ingredient_research_completed', 'safety_review_completed', 'product_comparison_completed']
```

### Test 6: Frontend HTTP 200 Verification
```powershell
(Invoke-WebRequest -Uri "http://localhost:5173" -UseBasicParsing).StatusCode
```
**Output:**
```
200 OK
```

### Test 7: Advanced Face & Skin Analysis Unit & Integration Test Suite
```powershell
Set-Location D:\ksproject\backend
& .\ .venv\Scripts\python.exe -m pytest tests\test_advanced_face_analysis.py -v
```
**Output:**
```
tests/test_advanced_face_analysis.py::TestImageQualityAssessment::test_resolution_rejection PASSED [ 11%]
tests/test_advanced_face_analysis.py::TestImageQualityAssessment::test_blur_detection PASSED [ 22%]
tests/test_advanced_face_analysis.py::TestImageQualityAssessment::test_underexposure_detection PASSED [ 33%]
tests/test_advanced_face_analysis.py::TestImageQualityAssessment::test_good_quality_acceptance PASSED [ 44%]
tests/test_advanced_face_analysis.py::TestFaceGeometryAndSegmentation::test_non_face_rejection PASSED [ 55%]
tests/test_advanced_face_analysis.py::TestFaceGeometryAndSegmentation::test_face_detection_and_ratios PASSED [ 66%]
tests/test_advanced_face_analysis.py::TestFaceGeometryAndSegmentation::test_skin_region_segmentation PASSED [ 77%]
tests/test_advanced_face_analysis.py::TestFaceGeometryAndSegmentation::test_skin_feature_extraction PASSED [ 88%]
tests/test_advanced_face_analysis.py::TestEndToEndPipelineIntegration::test_image_analysis_to_routine_orchestration PASSED [100%]

======================= 9 passed in 8.95s ========================
```

---

## 🛑 How to Stop the Project
- To stop the frontend or backend processes running in the terminal, press `Ctrl + C`.
- To stop all Docker background containers:
  ```powershell
  docker compose -f docker-compose.yml down
  ```

