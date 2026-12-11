# Slide: Device & Software Implementation

**PCOS Patient Assistance Chatbot**

| Device & Deployment | Software Stack |
|---|---|
| Windows host + WSL2 Ubuntu 24.04 | **Frontend:** React 18 + TypeScript + Vite PWA |
| Intel i5-11320H, 8 threads, 8 GB RAM | **Backend:** FastAPI + Uvicorn (REST + SSE) |
| **CPU-only** — no GPU, no sensors/wearables | **AI:** LangChain + OpenRouter (Gemma 3 27B) |
| Client: any browser or installable PWA | **RAG:** ChromaDB + MiniLM embeddings, MMR top-5 |
| Outbound HTTPS: OpenRouter, Google OAuth | **Clinical ML:** 2 Keras MLPs + LogitBoost, 23 features |
| Model footprint < 1.2 MB | **Home ML:** Gradient Boosting + SMOTE, 15 features |
| | **Storage:** SQLite (auth, weight, symptoms) + ChromaDB |
| | **Security:** PBKDF2 600k, HttpOnly session cookie, Google OAuth |

**Data flow:** PWA → FastAPI → LLM/RAG · ML models · SQLite/ChromaDB

**One-line takeaway:** A lightweight, CPU-only, browser-accessible system combining RAG-based chat, dual risk prediction, and longitudinal symptom/weight tracking.

---

*Speaker note:* Emphasise no specialised hardware is required — the full stack runs on a standard 8 GB laptop, and the PWA gives mobile-app-like access without a native build.
