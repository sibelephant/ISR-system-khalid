# ISR Academic Research Search System

> **Information Storage & Retrieval** — 50 landmark research papers, three search modes, live IR evaluation metrics, and a modern React + TypeScript frontend backed by a modular Flask API.

---

## ✨ What Was Built

| Layer | Tech | Description |
|---|---|---|
| **Database** | SQLite | 50 real papers · 5 categories · 1957–2021 |
| **Backend** | Flask 3 (modular) | REST JSON API — blueprint architecture |
| **Frontend** | React 18 + TypeScript + Vite | SPA with 4 pages, dark glassmorphism UI |
| **Evaluation** | Pure Python | P@5, P@10, Recall, F1, AP, MAP, nDCG@10 |

---

## 📁 Project Structure

```
ISR-system-khalid/
├── run.py                      # ← start the Flask server from here
├── seed_db.py                  # seed the SQLite database (run once)
├── requirements.txt
│
├── backend/                    # modular Flask package
│   ├── app_factory.py          # create_app() factory — registers blueprints & CORS
│   ├── db.py                   # SQLite helpers: get_db, query, query_one, scalar
│   ├── search.py               # keyword_search, boolean_search, ranked_search, run_search
│   ├── metrics.py              # precision_at_k, recall, f1, average_precision, ndcg_at_k
│   └── routes/
│       ├── papers.py           # GET /api/papers/  GET /api/papers/<id>  GET /api/papers/stats
│       ├── search.py           # GET /api/search/?q=…&mode=…&category=…&year_from=…&year_to=…
│       └── evaluate.py         # GET /api/evaluate/  — runs all metrics live
│
├── database/
│   └── papers.db               # SQLite DB (created by seed_db.py)
│
└── frontend/                   # Vite + React + TypeScript SPA
    ├── vite.config.ts          # /api proxy → localhost:5000 (dev)
    ├── src/
    │   ├── main.tsx            # entry — BrowserRouter
    │   ├── App.tsx             # route declarations
    │   ├── index.css           # global dark design system
    │   ├── api.ts              # typed fetch wrappers for all endpoints
    │   ├── types.ts            # shared TypeScript interfaces
    │   ├── components/
    │   │   └── Navbar.tsx      # fixed navbar with active-link highlighting
    │   └── pages/
    │       ├── HomePage.tsx    # hero search, stats cards, category browser
    │       ├── SearchPage.tsx  # query bar, mode tabs, filters, result cards
    │       ├── PaperDetailPage.tsx  # full paper + related sidebar
    │       └── EvaluatePage.tsx    # animated metric gauges + per-query table
    └── ...
```

---

## 🚀 Quick Start

### 1 — Backend (Flask API)

```bash
# Create a virtual environment and install dependencies
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt  # Flask + flask-cors; SQLite is built-in

# Seed the database once (creates database/papers.db)
python seed_db.py

# Start the API server on http://localhost:5000
python run.py
```

> Entry-point is **`run.py`** which uses the Flask application factory pattern.
> All `python` / `pip` commands below assume the virtual environment is activated.

### 2 — Frontend (React + TypeScript)

```bash
cd frontend
npm install
npm run dev       # starts Vite dev server on http://localhost:5173
```

Open **http://localhost:5173** — the Vite proxy forwards all `/api/*` calls to Flask.

---

## 🔌 API Reference

All endpoints return JSON. Base URL: `http://localhost:5000`

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/health` | Health check — `{"status":"ok"}` |
| GET | `/api/papers/stats` | Collection statistics (totals, categories, year histogram) |
| GET | `/api/papers/` | All papers (lightweight — no abstract) |
| GET | `/api/papers/<id>` | Single paper + up to 5 related papers |
| GET | `/api/search/?q=…` | Search with optional `mode`, `category`, `year_from`, `year_to` |
| GET | `/api/evaluate/` | Live IR metrics over all benchmark queries |

### Search Query Parameters

| Param | Values | Default | Description |
|---|---|---|---|
| `q` | string | — | Search query (required) |
| `mode` | `keyword` \| `boolean` \| `ranked` | `keyword` | Search strategy |
| `category` | string | — | Filter to one category |
| `year_from` | int | — | Lower year bound (inclusive) |
| `year_to` | int | — | Upper year bound (inclusive) |

---

## 🔍 Search Modes

| Mode | Mechanism | Example |
|---|---|---|
| **Keyword** | LIKE on title, abstract, keywords, authors. Ordered by citations. | `deep learning` |
| **Boolean** | AND / OR / NOT operators with parentheses and normal precedence. | `neural AND (network OR transformer) NOT image` |
| **Ranked** | TF-IDF: title 3×, keywords 2×, abstract 1×, plus log-citation boost. | `attention mechanism` |

---

## 📊 Evaluation Metrics

Relevance judgements for **5 benchmark queries** are stored in the `relevance_judgments` table.
The system retrieves the top-20 results via `keyword_search` and computes:

| Metric | Formula | Result |
|---|---|---|
| **P@5** | hits in top 5 / 5 | per query |
| **P@10** | hits in top 10 / 10 | **Mean = 0.30** |
| **Recall** | hits / total relevant | per query |
| **F1** | 2 × P@10 × Recall / (P@10 + Recall) | per query |
| **AP** | Σ(precision at each hit rank) / \|relevant\| | per query |
| **MAP** | mean of AP over all queries | **0.2649** |
| **nDCG@10** | DCG@10 / IDCG@10 (binary relevance) | **Mean = 0.4277** |

---

## 🧩 Backend Architecture

```
create_app()  ←  backend/app_factory.py
  │
  ├── close_db (teardown)         ←  backend/db.py
  ├── CORS (flask-cors)
  │
  ├── /api/papers  Blueprint      ←  backend/routes/papers.py
  ├── /api/search  Blueprint      ←  backend/routes/search.py
  │       └── run_search()        ←  backend/search.py
  └── /api/evaluate Blueprint     ←  backend/routes/evaluate.py
          ├── keyword_search()    ←  backend/search.py
          └── evaluate_query()   ←  backend/metrics.py
```

Each module has a single responsibility:
- **`db.py`** — connection lifecycle, `query()`, `query_one()`, `scalar()` helpers
- **`search.py`** — three pure search strategies + `run_search()` dispatcher
- **`metrics.py`** — stateless metric functions (no Flask dependency)
- **`routes/`** — thin HTTP layer that calls search/metrics and serialises JSON

---

## 🎨 Frontend Pages

| Route | Component | Description |
|---|---|---|
| `/` | `HomePage` | Hero search bar, stats cards, category browser, search-mode explainers |
| `/search` | `SearchPage` | Query input, mode tabs, filters, animated result cards, URL sync |
| `/paper/:id` | `PaperDetailPage` | Full paper, keyword tags linking to search, related papers sidebar |
| `/evaluate` | `EvaluatePage` | Animated metric gauges, per-query table, metric definitions |

---

## 🛠 Technology Stack

**Backend**
- Python 3.12
- Flask 3.0 (application factory, Blueprints)
- flask-cors 4.0
- SQLite3 (stdlib)

**Frontend**
- React 18 + TypeScript
- Vite 5
- React Router v6
- Vanilla CSS (no Tailwind — hand-crafted dark design system)
- Google Fonts: Inter + JetBrains Mono

---

## 📖 Paper Collection

50 landmark papers spanning:

| Category | Count | Example Papers |
|---|---|---|
| Machine Learning | 10 | AlexNet, ResNet, Dropout, Batch Norm… |
| NLP | 10 | Attention Is All You Need, BERT, Word2Vec… |
| Databases | 10 | B-Trees, LSM-Trees, Consistent Hashing… |
| Computer Vision | 10 | YOLO, Fast R-CNN, DeepFace… |
| Algorithms | 10 | Quicksort, Dijkstra, FFT, MapReduce… |

Years covered: **1957 – 2021**
