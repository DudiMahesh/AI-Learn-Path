# Deployment Checklist (Render & Vercel)

Follow these steps in the **Render** and **Vercel** dashboards after merging `limitations-fix`.

---

## 1. Database Migrations (NeonDB / PostgreSQL)
Run the additive-only SQL migrations in order against your database before enabling new features:
1. `database/migrations/001_add_rag_feedback_and_unanswered.sql`
   - **Rollback:** `DROP TABLE IF EXISTS rag_feedback; DROP TABLE IF EXISTS rag_unanswered_queries;`
2. `database/migrations/002_add_adaptive_decision_logs.sql`
   - **Rollback:** `DROP TABLE IF EXISTS adaptive_decision_logs;`

*(Note: `db.create_all()` at app startup will also create missing tables automatically, but running the SQL scripts explicitly lets you review them first.)*

---

## 2. Render Dashboard (Backend) — Environment Variables

### Required / Recommended Core Settings
| Variable | Recommended Value | Notes |
|---|---|---|
| `FLASK_ENV` | `production` | Keeps `FLASK_DEBUG=False` |
| `FLASK_DEBUG` | `False` | Never set `True` in production |
| `CORS_ORIGINS` | `https://your-app.vercel.app` | Replace with your exact Vercel URL (comma-separated for multiple) |
| `LLM_PROVIDER` | `xai` | Uses `XaiLLMProvider` |
| `XAI_API_KEY` | `<your-xai-api-key>` | From `console.x.ai` (never commit to git) |
| `XAI_BASE_URL` | `https://api.x.ai/v1` | OpenAI-compatible xAI endpoint |
| `LLM_MODEL` | `grok-3-mini` | Verified against `GET /v1/models` at startup |
| `EMBEDDING_PROVIDER` | `sentence_transformer` | Default local embeddings (no API key needed) |
| `EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | Must match the ChromaDB index |

### Cost Control & Security Settings
| Variable | Default | Notes |
|---|---|---|
| `STRICT_AUTH_ENABLED` | `True` | Rejects unknown emails, wrong passwords, and email-based role elevation |
| `STRONG_PASSWORD_REQUIRED` | `True` | Enforces 8+ chars, upper/lower/number/special & common-password check |
| `AUTH_RATE_LIMIT_ENABLED` | `True` | Enables login/register rate limiting |
| `AUTH_RATE_LIMIT_PER_MIN` | `10` | Max auth attempts per IP per minute |
| `LOGIN_MAX_ATTEMPTS` | `5` | Failed login attempts before temporary lockout |
| `LOGIN_LOCKOUT_SEC` | `900` | Lockout duration in seconds (15 minutes) |
| `RAG_DAILY_LIMIT` | `50` | Max RAG chat calls per user per day |
| `RAG_RATE_LIMIT_PER_MIN` | `15` | Max chat requests per IP per minute |
| `RAG_MAX_TOKENS` / `LLM_MAX_TOKENS` | `2500` | Token cap per completion |
| `RAG_CACHE_TTL_SEC` | `300` | Cache identical stateless queries (seconds) |

### Optional Feature Flags (All `False` / OFF by Default)
- `USE_THOMPSON_SAMPLING=False`
- `USE_HYBRID_RECOMMENDER=False`
- `USE_ENHANCED_SKILL_GAP=False`
- `RAG_RERANK_ENABLED=False`
- `RAG_ASYNC_INGESTION=False`

---

## 3. Render Disk & ChromaDB Index Rebuild Warning
> **IMPORTANT:** On Render's `free` plan, the filesystem is **ephemeral**. Any documents uploaded or reindexed at runtime will be lost when the service sleeps, restarts, or redeploys.
- **Recommended for persistence:** Upgrade to a paid Render plan and attach a Persistent Disk mounted at `/opt/render/project/src/chroma_db`, then set `VECTOR_DB_PATH=/opt/render/project/src/chroma_db`.
- **CRITICAL — Switching Embeddings:** If you change `EMBEDDING_PROVIDER` or `EMBEDDING_MODEL` on the live Render service, you **MUST rebuild the ChromaDB index** (`python rag/rebuild_index.py` in Render Shell, or `POST /api/rag/documents/reindex` as admin). Otherwise, `ChromaVectorStore` will raise an embedding-model mismatch error to protect retrieval quality.

---

## 4. Vercel Dashboard (Frontend)
- Verify `VITE_API_BASE_URL` points to your live Render backend URL (`https://<your-render-service>.onrender.com`).
- Trigger a redeploy after merging so the updated UI (readiness range/disclaimer, RAG confidence banner & feedback buttons, admin KB coverage panel, and NEET source notice) is live.

---

## 5. Verification & Rollback
1. Hit `GET https://<your-render-service>.onrender.com/api/health` and confirm `checks.database.ok === true`, `checks.vector_store.ok === true`, and `checks.llm.key_configured === true`.
2. **Rollback:** If any issue occurs, revert the Render/Vercel deploy to the previous commit and toggle any enabled feature flags back to `False`.
