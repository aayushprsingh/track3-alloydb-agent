# 📦 LogiQuery — Supply Chain Intelligence Agent

> An AI agent that answers natural language supply chain queries against AlloyDB.
> Part of **Google Cloud Gen AI Academy APAC 2026 — Cohort 1, Track 3**.

[![Track](https://img.shields.io/badge/Track-3%20AlloyDB-4285F4?style=flat-square)](https://vision.hack2skill.com/event/apac-genaiacademy)
[![AlloyDB](https://img.shields.io/badge/AlloyDB-AI%20Ready-4285F4?style=flat-square)](https://cloud.google.com/alloydb)
[![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)

---

## 🎯 What It Does

Ask natural language questions about your supply chain → Agent queries AlloyDB → Gets answers.

**Example interactions:**
> "Which shipments are currently delayed?"
> "Show me inventory levels"
> "What is going to Dubai?"
> "Which suppliers have the most delayed shipments?"

---

## 🏗️ Architecture

```
User NL Query
    │
    ▼
┌──────────────────────────────────────┐
│  Flask Web App (Cloud Run)           │
│  └── ADK Agent (InMemoryRunner)     │
│       └── query_supply_chain tool   │
└──────────────┬──────────────────────┘
               │ psycopg2
               ▼
┌──────────────────────────────────────┐
│  AlloyDB for PostgreSQL              │
│  • google_ml_integration enabled     │
│  • gemini-3-flash registered        │
│  • Supply chain dataset (5 tables)  │
└──────────────────────────────────────┘
```

**Services:** Cloud Run + AlloyDB (managed service)  
**Tech stack:** ADK · Flask · psycopg2 · AlloyDB · gemini-2.5-flash

---

## 📁 Project Structure

```
track3-alloydb-agent/
│
├── sql/
│   ├── schema.sql        ← Create tables + enable AI extensions
│   └── seed.sql         ← Load sample supply chain data
│
├── app/
│   ├── app.py           ← Flask web app (web UI + JSON API)
│   ├── agent.py         ← ADK agent + query_supply_chain tool
│   ├── db.py            ← AlloyDB connection + NL query router
│   ├── requirements.txt
│   ├── .env             ← (gitignored)
│   └── .env.example     ← Template
│
├── Dockerfile            ← Container for Cloud Run
├── deploy.sh / deploy.ps1 ← One-command deploy
├── test_setup.py        ← Test AlloyDB connection
├── README.md
├── LICENSE
├── .gitignore
└── .env.example
```

---

## 🚀 Deployment

### Prerequisites

1. Google Cloud project with billing enabled
2. AlloyDB cluster created (30-day free trial available)
3. GCP project ID noted

### Step 1: Create AlloyDB Cluster

**Option A — One-click script:**
```bash
git clone https://github.com/GoogleCloudPlatform/devrel-demos.git
cd devrel-demos/infrastructure/easy-alloydb-setup
sh run.sh
# Follow prompts to name your cluster and instance
```

**Option B — Manual:**
1. Go to [console.cloud.google.com/alloydb](https://console.cloud.google.com/alloydb)
2. Create cluster → Instance → Note the password
3. Enable Public IP → Add `0.0.0.0/0` to authorized networks (dev only)

### Step 2: Load Schema

Go to **AlloyDB Studio** → SQL Editor, run `sql/schema.sql`

### Step 3: Load Sample Data

In AlloyDB Studio SQL Editor, run `sql/seed.sql`

### Step 4: Deploy to Cloud Run

```bash
# Bash
bash deploy.sh

# PowerShell
.\deploy.ps1
```

### Manual Deployment

```bash
cd app

gcloud run deploy logiquery-supply-chain \
    --source . \
    --region=europe-west1 \
    --allow-unauthenticated \
    --port=8080 \
    --set-env-vars ALLOYDB_HOST=YOUR_IP,ALLOYDB_PORT=5432,ALLOYDB_USER=postgres,ALLOYDB_PASSWORD=YOUR_PASS,ALLOYDB_NAME=postgres,PROJECT_ID=YOUR_PROJECT_ID
```

---

## 🧪 Testing

### Test AlloyDB Connection
```bash
cd app
pip install -r requirements.txt
python test_setup.py
```

### Test Web App Locally
```bash
cd app
# Edit .env with your AlloyDB IP
cp .env.example .env
python app.py
# Visit http://localhost:8080
```

---

## 🔧 Configuration

### app/.env
```env
ALLOYDB_HOST=YOUR_ALLOYDB_PUBLIC_IP
ALLOYDB_PORT=5432
ALLOYDB_USER=postgres
ALLOYDB_PASSWORD=alloydb
ALLOYDB_NAME=postgres
PROJECT_ID=your-gcp-project-id
MODEL=gemini-2.5-flash
```

---

## 📊 Dataset

**Supply Chain / Logistics** — 5 custom tables (NOT lab default):

| Table | Rows | Description |
|-------|------|-------------|
| `suppliers` | 8 | Supplier name, country, contact, category |
| `warehouses` | 7 | Location, region, capacity, occupancy |
| `products` | 9 | SKU, name, category, price, supplier FK |
| `shipments` | 9 | Tracking #, status, origin/dest, dates, value |
| `inventory` | 8 | Stock levels per product per warehouse |

**10 NL query routes supported** — delayed shipments, inventory alerts, supplier performance, warehouse utilization, and more.

---

## ⚠️ Cleanup

```bash
# Delete Cloud Run service
gcloud run services delete logiquery-supply-chain --region=europe-west1 --quiet

# Delete AlloyDB cluster (IMPORTANT — avoid charges!)
# Go to: console.cloud.google.com/alloydb/clusters
# Select cluster → Delete
```

---

**Built for:** Google Cloud Gen AI Academy APAC 2026 — Cohort 1 Track 3  
**Author:** Aayush Pratap Singh
