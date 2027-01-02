# FastAPI practice

**[Live Demo](https://ishank-fastapi-practice.vercel.app/)** · [API and database health](https://ishank-fastapi-practice.vercel.app/api/health)

The owner-only record API starts with an empty table. The hosted client reads actual GET responses and supports creating and deleting fictional practice labels. Never upload patient files. Set PRACTICE_KEY to a unique secret of at least 40 characters in each backend environment. Enter the matching key at the owner prompt. Do not place it in frontend code. Set DATABASE_URL to the Neon connection string over TLS. Server startup creates the required table. Use independent deployments and storage for testing.

## Full-stack setup

Use Python 3.12. From `hosted/`, run `python -m pip install -r requirements.txt uvicorn`, then `python -m uvicorn main:app --no-access-log`. Deploy only the prepared `hosted/` directory. The FastAPI client and API use the same origin. Keep credentials outside Git.

## Next-stage engineering plan

[Engineering roadmap](ROADMAP.md) · Planned work and release checks

1. **Harden** — Handle storage failures and expose a stable record-list contract.
2. **Deliver** — Build and release only the hosted application.
3. **Measure** — Benchmark SQL operations and verify private inputs stay out of logs.
4. **Expand** — Add a guided editing exercise with conflict handling.

## Earlier static edition and development notes

The previous Pages address redirects to the protected service. The local API and the offline files below are separate learning materials.

**Local offline edition**

Inspect the three GET routes, a 503 error and the generated OpenAPI schema. The files under `demo/` are examples captured with FastAPI’s TestClient and a synthetic record. Run the original API from the repository root to generate them.

## Run with Python 3.11

Install `python -m pip install -r requirements.txt httpx`, run `python -m unittest`, then start `python -m uvicorn main:app --host 127.0.0.1`. Open [the local API docs](http://127.0.0.1:8000/docs). No environment variables are needed.

Use synthetic records only. The local service has no authentication. Keep the file and development server private.

## Update the examples

Run `python export_demo.py` and preview with `python -m http.server 8000 --directory demo`. Keep these examples local and preserve the Pages redirect.

## Learning notes

# ⚡ FastAPI Learning & ML Applications Repository

> A structured repository dedicated to learning, building, and experimenting with FastAPI, REST APIs, AI systems, and Machine Learning applications.

---

# 🚀 About This Repository

This repository is designed as a hands-on learning workspace for:

- FastAPI fundamentals
- REST API development
- Backend engineering
- Machine Learning API deployment
- AI-powered applications
- Production-ready backend systems

The goal is to progressively build from beginner FastAPI projects to advanced AI/ML systems.

---

# 🧠 What You Will Learn

## Backend Development

- FastAPI fundamentals
- REST API architecture
- Request/response lifecycle
- API routing
- CRUD operations
- Authentication & authorization
- Async programming
- Middleware
- Dependency injection

---

## AI & ML Deployment

- Deploying ML models with FastAPI
- Building inference APIs
- Serving LLMs
- Model pipelines
- Vector databases
- RAG systems
- AI automation systems

---

## Production Engineering

- Docker
- GitHub Actions
- PostgreSQL
- Redis
- Background workers
- CI/CD
- Cloud deployment
- API optimization

---

# 🛠️ Curriculum topics

These are learning goals. The running services and dependencies are listed above.

## Backend

- FastAPI
- Uvicorn
- Pydantic

## AI/ML

- Scikit-learn
- PyTorch
- TensorFlow
- LangChain
- Transformers

## Databases

- PostgreSQL
- SQLite
- ChromaDB

## Deployment

- Docker
- GitHub Actions
- Render
- Railway

---

## Repository structure

- `hosted/main.py` and `hosted/index.html` serve the PostgreSQL-backed app and its owner interface.
- `main.py`, `test_main.py` and `patients.json` support the local, unauthenticated learning example.
- `export_demo.py` generates the offline files in `demo/`.
- `requirements.txt` and `hosted/requirements.txt` belong to the local and hosted services respectively.

# ⚡ Getting Started

# 1️⃣ Clone Repository

```bash
git clone https://github.com/Ishank2301/FastAPI_-Mastery.git

cd FastAPI_-Mastery
```

---

# 2️⃣ Create Virtual Environment

## Windows

```bash
python -m venv venv

venv\\Scripts\\activate
```

## macOS/Linux

```bash
python3 -m venv venv

source venv/bin/activate
```

---

# 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

---

# 4️⃣ Run FastAPI Server

```bash
uvicorn main:app --reload
```

Server runs at:

```text
http://127.0.0.1:8000
```

---

# 📚 FastAPI Automatic Docs

One of FastAPI's best features is automatic API documentation.

## Swagger UI

```text
http://127.0.0.1:8000/docs
```

## ReDoc

```text
http://127.0.0.1:8000/redoc
```

---

# 🧪 Example FastAPI App

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def home():
    return {
        "message": "FastAPI Server Running"
    }

@app.get("/hello/{name}")
def hello(name: str):
    return {
        "message": f"Hello {name}"
    }
```

---

# 🔥 Learning Roadmap

# Beginner

* FastAPI basics
* Routing
* Query parameters
* Path parameters
* Request bodies
* Pydantic models

---

# Intermediate

* CRUD APIs
* Database integration
* SQLAlchemy
* Authentication
* JWT tokens
* Async APIs

---

# Advanced

* AI APIs
* ML model serving
* RAG systems
* Docker deployment
* Background tasks
* Distributed systems

---

# 🤖 Planned Projects

## FastAPI Basics

* Notes API
* Todo API
* Blog API
* Authentication System

## ML APIs

* House Price Prediction API
* Spam Detection API
* Sentiment Analysis API
* Resume Classifier API

## AI Projects

* PDF Q&A Chatbot
* AI Resume Analyzer
* YouTube Summarizer
* AI Job Application Agent
* AI Study Assistant

---

# 🌐 Deployment Goals

This repository will also explore:

* Docker deployment
* VPS hosting
* GitHub Actions CI/CD
* Render deployment
* Railway deployment
* Nginx reverse proxy
* HTTPS setup

---

# 📈 Why FastAPI?

FastAPI is one of the most popular modern Python backend frameworks because it offers:

✅ High performance
✅ Async support
✅ Automatic docs
✅ Type safety
✅ Excellent AI/ML integration
✅ Easy deployment
✅ Production readiness

---

# 📖 Resources

## Official Documentation

* [https://fastapi.tiangolo.com/](https://fastapi.tiangolo.com/)

## Uvicorn

* [https://www.uvicorn.org/](https://www.uvicorn.org/)

## Pydantic

* [https://docs.pydantic.dev/](https://docs.pydantic.dev/)

---

# 🎯 Goals of This Repository

* Learn backend engineering properly
* Build production-grade APIs
* Deploy ML models efficiently
* Understand AI system architecture
* Create portfolio-quality projects
* Explore scalable backend systems

---

# 📜 License

MIT License

---

# 🙌 Acknowledgements

Special thanks to:

* FastAPI
* Uvicorn
* Pydantic
* LangChain
* Open Source Community

for building the ecosystem powering modern AI applications.


## Hosted record contract

Authenticated GET /view returns an items array and next cursor. Pass both marker and before from next as query parameters until next is null. Pages contain at most 100 records, newest first, with UUID tie breaking. Database errors return 503. For the isolated integration tests, install pytest and httpx with the hosted requirements, set PRACTICE_TEST_DATABASE_URL to a disposable local PostgreSQL database, then run `python -m pytest -q test_hosted.py` inside hosted. The suite creates and drops its own schema.

## Containers and release checks

Build only the hosted app with `docker compose up --build --wait` after exporting fresh hexadecimal values for `PG_TEST_PASSWORD` (24 random bytes) and `PRACTICE_KEY` (40 random bytes). Browse to http://127.0.0.1:8000. The database runs in memory. An API restart retains labels but stopping the database erases them. Use only synthetic labels.

The workflow separates the original examples from the hosted suite, checks the OpenAPI contract and tests browser writes and deletion across a restart. For Vercel releases, publish only the application files under hosted. Check the isolated preview key and database before writing and keep the previous release available. Roll back by restoring the previous deployment with the same label schema.

## Environment isolation

Production uses DATABASE_URL. For the API project, Vercel preview and development require a distinct ISOLATED_DATABASE_URL and a stage-specific owner key. If this binding is absent or identical to production, startup fails. Keep the original shared integration restricted to trusted builds until its connection is scoped only to production. Never expose server variables to a browser build. For rollback, keep each stage on a revision that enforces this same isolation policy.
