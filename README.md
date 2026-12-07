# RetainIQ

**Predict churn. Retain customers. Grow smarter.**

RetainIQ is an AI-powered customer retention and performance intelligence platform, built with React, FastAPI, and Scikit-Learn.

## Architecture

* **Frontend:** React + Vite + Tailwind CSS + Recharts
* **Backend:** FastAPI (Python)
* **ML:** Scikit-Learn (RandomForestClassifier)

## Quick Start for Development

The simplest way to run the project locally is to use the launcher in the project root:

```bash
start-dev.bat
```

This starts both services together:
- Frontend: http://localhost:5173
- Backend API: http://localhost:8000/docs

### Manual setup

#### 1. Backend & ML Model
```bash
cd backend
pip install -r requirements.txt

# Train the Random Forest Model and generate demo data
python ml/train_model.py

# Run the API server
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

#### 2. Frontend
```bash
cd frontend
npm install
npm start
```

Visit `http://localhost:5173` to view the application!

## Extending Modules
Future marketing modules can be added inside the `frontend/src/pages/` and routing applied in `App.tsx`.

## AI and RAG

The AI workflow is additive; the Random Forest remains responsible for churn probability and risk level.

1. Customer CSV imports keep the existing model fields and prediction flow. Other supplied columns (excluding customer IDs, churn labels, and prediction outputs) are bounded and stored as customer evidence.
2. `backend/main.py` turns each profile/evidence field into a source-tagged document. Documents and sparse vectors are stored in the existing SQLite database alongside tenant, customer, document type, role, and creation-time metadata.
3. `backend/rag_service.py` owns embedding, similarity retrieval, role filtering, context preparation, cache fingerprints, and response generation. Its replaceable `EmbeddingProvider` currently uses local 16,384-dimensional word/bigram hashing vectors. This works offline and is not a pretrained language-model embedding; retrieval is lexical vector similarity, so paraphrase recall is limited compared with a configured semantic embedding service.
4. The authenticated API filters by tenant, customer, and role before passing retrieved context to the optional LLM. Cache keys are isolated by tenant, user, role, customer, and current evidence fingerprint.
5. Without an LLM key, requests return an evidence-only summary and explicitly avoid claiming a cause. With a key, the server calls an OpenAI-compatible chat-completions API. The browser never receives the key.

Available endpoints include `POST /api/customers/{customer_id}/ai`, `GET /api/ai/metrics`, `GET /api/ai/audit-logs` (admin only), and `GET/DELETE /api/ai/history` for a user's private analysis history. Customers can open **My History** in the workspace navigation and clear only their own saved AI analyses. AI audit records include the question, retrieved document IDs, cache status, latency, and request status. Cache response bodies are purged when the corresponding customer is deleted.

Existing SQLite databases are migrated additively at startup. Existing users and customers stay in the `demo` tenant; new self-registrations and first-time customer logins receive an isolated tenant. Customer users can upload CSVs, view their workspace's scored customer rows and dashboard, and ask AI about their own uploaded evidence. Customer IDs are unique within a tenant, not globally. A first-time login requires a syntactically valid email and an eight-character password; email ownership is not verified. This convenience is for local demos, not public production authentication. The single platform administrator is `yug@gmail.com`; the local development password is `12345678`. Set `RETAINIQ_ADMIN_PASSWORD` to a strong secret before deployment, and configure a stable `RETAINIQ_SECRET_KEY`. Existing other admin accounts are demoted to support access at startup. The platform administrator manages demo requests, workspace access, and cross-tenant access/AI audit history. Workspace admins can provision ANALYST and SUPPORT accounts only. Public registration and first-login provisioning remain customer-only.

### Local AI configuration

No external AI service is required to run the app. To enable generated responses, set these variables in the backend process environment (do not commit secrets):

- `OPENAI_API_KEY`: provider credential.
- `OPENAI_BASE_URL`: optional OpenAI-compatible API base URL; defaults to `https://api.openai.com/v1`.
- `OPENAI_MODEL`: optional chat model; defaults to `gpt-4o-mini`.
- `OPENAI_ESTIMATED_COST_PER_1K`: optional approximate price used for dashboard cost estimates; defaults to `0.002`.
- `RETAINIQ_SECRET_KEY`: stable random secret for signed eight-hour JWTs. If omitted, a process-local random secret is generated and sessions expire when the backend restarts.

The current project has no activity, purchase, support, or feedback tables. AI can only use the customer profile and extra columns actually present in an uploaded CSV; it does not fabricate missing history. For repeatable backend checks, run `python -m unittest test_ai_workflow -v` from `backend/`.
