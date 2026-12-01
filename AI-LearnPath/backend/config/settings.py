import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()


def _env_bool(name: str, default: bool = False) -> bool:
    val = os.getenv(name)
    if val is None:
        return default
    return val.strip().lower() in ('1', 'true', 'yes', 'on')


class Config:
    _raw_db_url = os.getenv('DATABASE_URL', 'sqlite:///ailearnpath.db')
    if _raw_db_url.startswith('postgres://'):
        _raw_db_url = _raw_db_url.replace('postgres://', 'postgresql://', 1)
    SQLALCHEMY_DATABASE_URI = _raw_db_url
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "pool_pre_ping": True,
        "pool_recycle": 60,        # Recycle connections every 60s for Neon serverless
        "pool_size": 2,
        "max_overflow": 3,
        "pool_timeout": 30,
        "connect_args": {"sslmode": "require", "connect_timeout": 10} if "neon.tech" in os.getenv("DATABASE_URL", "") else {}
    }

    # Security & JWT
    SECRET_KEY = os.getenv('SECRET_KEY', os.getenv('JWT_SECRET', 'dev-secret-key-change-in-prod'))
    JWT_SECRET_KEY = os.getenv('JWT_SECRET', 'super-secret-key')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=int(os.getenv('JWT_ACCESS_HOURS', '24')))
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=int(os.getenv('JWT_REFRESH_DAYS', '30')))

    # Flask environment & debug (default False outside development)
    FLASK_ENV = os.getenv('FLASK_ENV', 'production').strip().lower()
    FLASK_DEBUG = _env_bool('FLASK_DEBUG', default=(FLASK_ENV == 'development'))

    # Auth & Rate Limiting (strong security enabled by default)
    STRICT_AUTH_ENABLED = _env_bool('STRICT_AUTH_ENABLED', default=True)
    AUTH_RATE_LIMIT_ENABLED = _env_bool('AUTH_RATE_LIMIT_ENABLED', default=True)
    AUTH_RATE_LIMIT_PER_MIN = int(os.getenv('AUTH_RATE_LIMIT_PER_MIN', '10'))
    LOGIN_MAX_ATTEMPTS = int(os.getenv('LOGIN_MAX_ATTEMPTS', '5'))
    LOGIN_LOCKOUT_SEC = int(os.getenv('LOGIN_LOCKOUT_SEC', '900'))
    STRONG_PASSWORD_REQUIRED = _env_bool('STRONG_PASSWORD_REQUIRED', default=True)

    # LLM & xAI Grok Configuration
    LLM_PROVIDER = os.getenv('LLM_PROVIDER', 'xai')
    LLM_MODEL = os.getenv('LLM_MODEL') or os.getenv('GROK_MODEL') or 'grok-3-mini'
    LLM_MAX_TOKENS = int(os.getenv('LLM_MAX_TOKENS', '2500'))
    LLM_TIMEOUT_SEC = int(os.getenv('LLM_TIMEOUT_SEC', '30'))
    LLM_MAX_RETRIES = int(os.getenv('LLM_MAX_RETRIES', '2'))
    XAI_API_KEY = os.getenv('XAI_API_KEY') or os.getenv('GROK_API_KEY') or ''
    XAI_BASE_URL = os.getenv('XAI_BASE_URL') or os.getenv('GROK_BASE_URL') or 'https://api.x.ai/v1'
    GROQ_API_KEY = os.getenv('GROQ_API_KEY') or os.getenv('LLM_API_KEY', '')
    GROQ_MODEL = os.getenv('GROQ_MODEL', 'openai/gpt-oss-120b')
    GROK_API_KEY = XAI_API_KEY
    GROK_MODEL = LLM_MODEL
    LLM_API_KEY = XAI_API_KEY or GROQ_API_KEY or os.getenv('LLM_API_KEY', '')

    # Cost control & RAG settings
    RAG_DAILY_LIMIT = int(os.getenv('RAG_DAILY_LIMIT', '50'))
    RAG_RATE_LIMIT_PER_MIN = int(os.getenv('RAG_RATE_LIMIT_PER_MIN', '15'))
    RAG_CACHE_TTL_SEC = int(os.getenv('RAG_CACHE_TTL_SEC', '300'))
    RAG_MAX_CONTEXT_CHARS = int(os.getenv('RAG_MAX_CONTEXT_CHARS', '6000'))
    RAG_CHUNK_SIZE = int(os.getenv('RAG_CHUNK_SIZE', '512'))
    RAG_CHUNK_OVERLAP = int(os.getenv('RAG_CHUNK_OVERLAP', '50'))
    RAG_TOP_K = int(os.getenv('RAG_TOP_K', '5'))
    RAG_MIN_SCORE = float(os.getenv('RAG_MIN_SCORE', '0.3'))
    RAG_RERANK_ENABLED = _env_bool('RAG_RERANK_ENABLED', default=False)
    RAG_ASYNC_INGESTION = _env_bool('RAG_ASYNC_INGESTION', default=False)

    # Embeddings & Vector Store
    EMBEDDING_PROVIDER = os.getenv('EMBEDDING_PROVIDER', 'sentence_transformer')
    EMBEDDING_MODEL = os.getenv('EMBEDDING_MODEL', 'all-MiniLM-L6-v2')
    EMBEDDING_API_KEY = os.getenv('EMBEDDING_API_KEY', '')
    VECTOR_DB_PATH = os.getenv('VECTOR_DB_PATH', './rag/chroma_db')

    # ML & Adaptive Feature Flags (all OFF by default)
    USE_THOMPSON_SAMPLING = _env_bool('USE_THOMPSON_SAMPLING', default=False)
    USE_HYBRID_RECOMMENDER = _env_bool('USE_HYBRID_RECOMMENDER', default=False)
    USE_ENHANCED_SKILL_GAP = _env_bool('USE_ENHANCED_SKILL_GAP', default=False)

    # Admin credentials (no hardcoded production secrets; env vars expected)
    ADMIN_EMAIL = os.getenv('ADMIN_EMAIL', 'admin@ailearnpath.com').strip().lower()
    ADMIN_PASSWORD = os.getenv('ADMIN_PASSWORD', 'admin123')
    SUPER_ADMIN_EMAIL = os.getenv('SUPER_ADMIN_EMAIL', 'superadmin@ailearnpath.com').strip().lower()
    SUPER_ADMIN_PASSWORD = os.getenv('SUPER_ADMIN_PASSWORD', 'superadmin123')
