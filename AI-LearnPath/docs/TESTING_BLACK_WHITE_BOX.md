# Black-Box Testing, White-Box Testing & Responsive Design Report

## 1. White-Box Testing (Internal Logic, Branches & State Transitions)
Implemented in `tests/test_black_and_white_box.py`, `tests/test_ml_group1.py`, `tests/test_rag_group2.py`, and `tests/test_xai_grok.py`:
- **Circuit Breaker (`rag/llm/grok_llm.py`):** Verified `closed -> open -> half-open -> closed` transitions.
- **Rate Limiter (`backend/utils/rate_limit.py`):** Verified sliding-window allow/block branches and `retry_after` calculation.
- **Schema Validator (`backend/utils/validators.py`):** Verified non-dict, missing required fields, type mismatch, and max-length branches.
- **Adaptive Engine (`ml/adaptive_engine.py`):** Verified exact boundary conditions (`49.9 -> reinforce`, `50.0 -> continue`, `75.0 -> continue`, `75.1 -> advance`) and Thompson-sampling Beta prior updates.
- **Groundedness & Item Analysis (`rag_pipeline_service.py`, `ml/item_analysis.py`):** Verified empty-input edge cases, difficulty `p`, discrimination `D`, and `low_confidence` flagging.

## 2. Black-Box Testing (HTTP API Contracts & Equivalence Partitioning)
Implemented in `tests/test_black_and_white_box.py` and `tests/test_security_and_hardening.py`:
- **Registration (`POST /api/auth/register`):** Tested invalid email (`400`), password `< 8` chars (`400`), valid 8-char boundary (`200` + `token` + `refresh_token`), and duplicate email (`400`).
- **Strict Login (`POST /api/auth/login`):** Tested wrong password (`401`) vs valid credentials (`200`).
- **RBAC (`403`):** Verified student tokens receive `403 Forbidden` on `/api/admin/*` and `/api/rag/documents/*`.
- **Feedback & Error Contracts:** Verified invalid rating (`400`), valid rating (`200`), missing routes (`404`), and unsupported methods (`405` JSON).

## 3. Website Responsiveness (Mobile, Tablet, Laptop & Desktop)
| Viewport | Breakpoint | Layout Behavior Verified & Fixed |
|---|---|---|
| **Mobile** (`375px` / `<640px`) | Default (`<sm`) | `MainLayout` & `AdminLayout` collapse sidebars into slide-over drawers with backdrop & close button; `AILearningAssistantPage` defaults conversation drawer closed on `<768px` and uses `-m-4` to prevent horizontal overflow. |
| **Tablet** (`768px` / `md:`) | `md:` | `MainLayout` reveals hover/pinned sidebar; `AdminLayout` switches to fixed `w-60` sidebar; `AILearningAssistantPage` shows side-by-side conversation drawer + chat. |
| **Laptop** (`1024px–1280px` / `lg:`) | `lg:` | Multi-column grids (`lg:grid-cols-2`, `lg:grid-cols-3`) and `lg:p-8` content spacing activate cleanly. |
| **Desktop** (`1440px+` / `xl:`–`2xl:`) | `max-w-7xl` / `max-w-4xl` | Centered max-width containers prevent overly wide line lengths while preserving full-height chat/analytics views. |
