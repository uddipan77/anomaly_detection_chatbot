# 🔍 Anomaly Detection Chatbot

> **Ask questions in plain English, get AI-powered anomaly detection results with PDF reports.**

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green?logo=fastapi&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-blue?logo=postgresql&logoColor=white)
![XGBoost](https://img.shields.io/badge/XGBoost-ML-orange?logo=xgboost)
![Groq](https://img.shields.io/badge/Groq-LLM-purple)
![Docker](https://img.shields.io/badge/Docker-Compose-blue?logo=docker&logoColor=white)

---

## ⚡ Quick Start (TL;DR)

```bash
# 1. Clone and setup
git clone <repo-url> && cd anomaly-chatbot
cp .env.example .env  # Add your GROQ_API_KEY

# 2. Start Postgres
docker compose up -d

# 3. Install dependencies
uv sync

# 4. Prepare data & train model
uv run python scripts/download_kaggle.py
uv run python scripts/add_datetime_and_split.py
uv run python scripts/init_db.py
uv run python scripts/seed_db.py
uv run python scripts/train_xgb.py

# 5. Run the app
uv run uvicorn src.app.main:app --reload --port 8000

# 6. Open browser
# → http://localhost:8000
```

---

## 🎯 What Does This Do?

A **full-stack GenAI application** that lets users ask natural language questions about network traffic anomalies.

### Example Query:
> *"Detect anomalies between 31st Dec 2024 and 1st Jan 2025"*

### What Happens:
1. 🧠 **Groq LLM** extracts the date range from your question
2. 🗄️ **Postgres** fetches network traffic data for those dates
3. 🤖 **XGBoost model** classifies each row as normal/anomaly
4. 📝 **LLM summarizes** the results in plain English
5. 📄 **PDF report** is generated for download

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 💬 **Natural Language Interface** | Ask questions in plain English - no SQL needed |
| 🔮 **AI-Powered Date Extraction** | LLM understands "last week", "Jan 1st to 5th", etc. |
| ⚡ **Real-time Inference** | XGBoost model scores thousands of rows in seconds |
| 📊 **Anomaly Preview** | See top 5 anomalies instantly in the UI |
| 📄 **PDF Reports** | Download detailed reports with all anomaly data |
| 🔌 **REST API** | Full API access for integration with other systems |

---

## 🏗️ Architecture

```mermaid
flowchart LR
    subgraph Frontend
        U[👤 User] --> UI[🌐 Web UI]
    end
    
    subgraph Backend
        UI -->|POST /api/chat| API[⚡ FastAPI]
        API -->|Tool Calling| LLM[🧠 Groq LLM]
        API -->|Query| DB[(🗄️ Postgres)]
        API -->|Predict| ML[🤖 XGBoost]
        API -->|Generate| PDF[📄 PDF Service]
    end
    
    API --> UI
```

---

## 🔄 System Flow

```mermaid
sequenceDiagram
    autonumber
    actor User
    participant UI as 🌐 Web UI
    participant API as ⚡ FastAPI
    participant LLM as 🧠 Groq LLM
    participant DB as 🗄️ Postgres
    participant Model as 🤖 XGBoost

    User->>UI: "Detect anomalies between Dec 31 and Jan 1"
    UI->>API: POST /api/chat
    API->>LLM: Extract dates from message
    LLM->>API: get_anomalies(2024-12-31, 2025-01-01)
    API->>DB: SELECT * WHERE ts BETWEEN dates
    DB-->>API: Network traffic rows
    API->>Model: predict_proba(rows)
    Model-->>API: Anomaly scores
    API->>LLM: Summarize results
    LLM-->>API: "Found 42 anomalies out of 1,500 rows..."
    API-->>UI: Answer + PDF link + preview
```

---

## 📋 Prerequisites

Before you begin, ensure you have:

| Requirement | Version | Installation |
|-------------|---------|--------------|
| Python | 3.10+ | [python.org](https://python.org) |
| Docker | Latest | [docker.com](https://docker.com) |
| uv | Latest | `pip install uv` or `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| Groq API Key | - | [console.groq.com](https://console.groq.com) |

---

## 🚀 Installation

### Step 1: Environment Setup

Create a `.env` file in the project root:

```env
# Application
APP_ENV=local
APP_NAME=anomaly-chatbot
LOG_LEVEL=INFO

# Database
POSTGRES_HOST=localhost
POSTGRES_PORT=5433
POSTGRES_DB=anomalydb
POSTGRES_USER=anomaly
POSTGRES_PASSWORD=anomaly

# AI/ML
GROQ_API_KEY=your_groq_api_key_here    # ← Required!
GROQ_MODEL=llama-3.3-70b-versatile

# Output
REPORTS_DIR=artifacts/reports
```

### Step 2: Start Database

```bash
docker compose up -d
```

Verify it's running:
```bash
docker compose ps
# Should show: anomaly_postgres ... Up
```

### Step 3: Install Dependencies

```bash
uv sync
```

### Step 4: Prepare Data

```bash
# Download the dataset from Kaggle
uv run python scripts/download_kaggle.py

# Add timestamps and split into train/val/serve
uv run python scripts/add_datetime_and_split.py

# Initialize database tables
uv run python scripts/init_db.py

# Load serving data into Postgres
uv run python scripts/seed_db.py
```

### Step 5: Train the Model

```bash
uv run python scripts/train_xgb.py
```

Output: `artifacts/models/xgb_anomaly.joblib`

### Step 6: Run the Application

```bash
uv run uvicorn src.app.main:app --reload --host 0.0.0.0 --port 8000
```

🎉 **Open your browser:** http://localhost:8000

---

## 🔌 API Reference

### Health Check
```http
GET /api/health
```
```json
{"status": "ok"}
```

---

### Chat (Natural Language)
```http
POST /api/chat
Content-Type: application/json

{
  "message": "Detect anomalies between 31st Dec 2024 and 1st Jan 2025"
}
```

**Response:**
```json
{
  "answer": "I analyzed 1,500 rows and found 42 anomalies...",
  "start_date": "2024-12-31",
  "end_date": "2025-01-01",
  "row_count": 1500,
  "anomaly_count": 42,
  "report_url": "/api/report?start_date=2024-12-31&end_date=2025-01-01",
  "anomalies_preview": [...]
}
```

---

### Anomalies (Direct API)
```http
POST /api/anomalies
Content-Type: application/json

{
  "start_date": "2025-01-01",
  "end_date": "2025-01-01"
}
```

---

### PDF Report
```http
GET /api/report?start_date=2024-12-31&end_date=2025-01-01
```
Returns: `anomaly_report_2024-12-31_to_2025-01-01.pdf`

---

## 🗄️ Database Commands

### Check available data
```bash
# Total rows and date range
docker exec -it anomaly_postgres psql -U anomaly -d anomalydb \
  -c "SELECT COUNT(*) AS rows, MIN(ts), MAX(ts) FROM network_traffic;"

# Rows per day
docker exec -it anomaly_postgres psql -U anomaly -d anomalydb \
  -c "SELECT ts::date AS day, COUNT(*) FROM network_traffic GROUP BY day ORDER BY day;"

# Sample rows
docker exec -it anomaly_postgres psql -U anomaly -d anomalydb \
  -c "SELECT id, ts, features FROM network_traffic LIMIT 5;"
```

---

## 📁 Project Structure

```
anomaly-chatbot/
├── 📂 src/app/
│   ├── 📂 api/          # FastAPI routes & schemas
│   ├── 📂 agent/        # LLM orchestrator & tools
│   ├── 📂 db/           # Database connection & queries
│   ├── 📂 services/     # Anomaly detection, LLM, PDF
│   ├── 📂 ui/           # Web interface (index.html)
│   ├── config.py        # Settings management
│   └── main.py          # FastAPI entry point
│
├── 📂 scripts/          # Data pipeline & training scripts
├── 📂 artifacts/        # Trained models & reports
├── 📂 data/             # Raw & processed datasets
├── 📂 config/           # Environment configs (local/prod)
├── 📂 tests/            # Test suite
│
├── docker-compose.yml   # Postgres container
├── pyproject.toml       # Python dependencies
└── .env                 # Environment variables (not committed)
```

---

## 🐛 Troubleshooting

### ❌ "Model not found" error
```bash
# Train the model first
uv run python scripts/train_xgb.py
```

### ❌ "Connection refused" to Postgres
```bash
# Check if container is running
docker compose ps

# Restart if needed
docker compose down && docker compose up -d
```

### ❌ "GROQ_API_KEY is missing"
```bash
# Make sure .env file exists and has your key
echo "GROQ_API_KEY=your_key_here" >> .env
```

### ❌ No data in database
```bash
# Run the full data pipeline
uv run python scripts/download_kaggle.py
uv run python scripts/add_datetime_and_split.py
uv run python scripts/seed_db.py
```

### ❌ Port 8000 already in use
```bash
# Use a different port
uv run uvicorn src.app.main:app --reload --port 8080
```

---

## 🧪 Running Tests

```bash
uv run pytest tests/ -v
```

---

## 🛠️ Optional: Database UI

### pgAdmin (Recommended)

Add to `docker-compose.yml`:
```yaml
pgadmin:
  image: dpage/pgadmin4:latest
  container_name: anomaly_pgadmin
  environment:
    PGADMIN_DEFAULT_EMAIL: admin@example.com
    PGADMIN_DEFAULT_PASSWORD: admin
  ports:
    - "5050:80"
  depends_on:
    - postgres
```

Then open http://localhost:5050 and connect with:
- Host: `postgres` | Port: `5432` | DB: `anomalydb` | User/Pass: `anomaly`

---

## 🚧 Roadmap

- [ ] 📊 Add SHAP explanations for model predictions
- [ ] 📈 Add CSV export endpoint
- [ ] 🔐 Add JWT authentication
- [ ] ⚛️ Upgrade UI to React/Next.js
- [ ] 📉 Add real-time anomaly monitoring dashboard
- [ ] 🐳 Add Kubernetes deployment configs

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is for educational/practice purposes.

---

<p align="center">
  <b>Built with ❤️ using FastAPI, XGBoost, Groq, and PostgreSQL</b>
</p>
