from flask import Blueprint, request, jsonify
from utils.auth import require_auth, require_admin, get_current_user
from utils.response import success_response, error_response
from models import db
from models.rag_models import RAGConversation, RAGMessage, RAGDocument, RAGFeedback, RAGUnansweredQuery
from services.rag_service import chat as rag_chat, ingest_document as rag_ingest, delete_document_from_store, reindex_all
from datetime import datetime

rag_bp = Blueprint('rag', __name__)
MAX_USER_CHAT_HISTORY = 5


def _prune_user_conversations(user_id: int, max_history: int = MAX_USER_CHAT_HISTORY):
    """Keep only the most recent `max_history` conversations for a user; delete older ones."""
    convs = (
        RAGConversation.query
        .filter_by(user_id=user_id)
        .order_by(RAGConversation.created_at.desc(), RAGConversation.id.desc())
        .all()
    )
    if len(convs) > max_history:
        for old_conv in convs[max_history:]:
            RAGMessage.query.filter_by(conversation_id=old_conv.id).delete()
            db.session.delete(old_conv)
        return True
    return False

@rag_bp.route('/chat', methods=['POST'])
def do_chat():
    from flask import current_app
    from utils.rate_limit import check_rate_limit
    from services.rag_cost_control import (
        check_and_increment_daily_limit,
        record_token_usage,
        make_cache_key,
        get_cached_response,
        set_cached_response,
    )

    data = request.get_json(silent=True) or {}
    message = (data.get('message') or '').strip()[:4000]
    if not message:
        return error_response("Message cannot be empty", 400)

    # Per-IP rate limit on /api/rag/chat
    ip = request.headers.get('X-Forwarded-For', request.remote_addr or 'unknown').split(',')[0].strip()
    rag_rpm = int(current_app.config.get('RAG_RATE_LIMIT_PER_MIN', 15))
    if rag_rpm > 0:
        allowed, retry_after = check_rate_limit(f"rag_chat:{ip}", rag_rpm, 60)
        if not allowed:
            return error_response(f"Chat rate limit exceeded. Try again in {retry_after}s.", 429)

    conversation_id = data.get('conversation_id')
    user_context = data.get('context', {}) or {}
    if data.get('depth'):
        user_context['depth'] = data.get('depth')
    if data.get('subject'):
        user_context['subject'] = data.get('subject')
    if data.get('tutor_mode'):
        user_context['tutor_mode'] = data.get('tutor_mode')
    if data.get('language'):
        user_context['language'] = data.get('language')
    
    user = None
    try:
        from flask_jwt_extended import verify_jwt_in_request
        verify_jwt_in_request(optional=True)
        user = get_current_user()
    except Exception:
        user = None

    if not user:
        from models.user import User
        user = User.query.filter_by(role='student').first() or User.query.first()
        if not user:
            user = User(name='NEET Student', email='student@ailearnpath.com', role='student')
            db.session.add(user)
            db.session.commit()

    # Per-user daily quota
    daily_limit = int(current_app.config.get('RAG_DAILY_LIMIT', 50))
    ok_quota, _remaining = check_and_increment_daily_limit(user.id, daily_limit)
    if not ok_quota:
        return error_response("Daily AI tutor limit reached. Please try again tomorrow.", 429)

    # Check response cache when no conversation history is required
    cache_ttl = int(current_app.config.get('RAG_CACHE_TTL_SEC', 300))
    cache_key = make_cache_key(message, user_context) if not conversation_id else None
    if cache_key:
        cached = get_cached_response(cache_key)
        if cached:
            return success_response(cached)
        
    conv = None
    if conversation_id:
        conv = RAGConversation.query.filter_by(id=conversation_id, user_id=user.id).first()
        
    if not conv:
        conv = RAGConversation(user_id=user.id, title=message[:45] + ('...' if len(message) > 45 else ''))
        db.session.add(conv)
        db.session.flush()
        
    # Get recent conversation history
    past_messages = RAGMessage.query.filter_by(conversation_id=conv.id).order_by(RAGMessage.created_at.asc()).limit(10).all()
    history = [{'role': m.role, 'content': m.content} for m in past_messages]
    
    # Add user message
    user_msg = RAGMessage(conversation_id=conv.id, role='user', content=message)
    db.session.add(user_msg)
    db.session.flush()
    
    # Add user career context if available
    if user.career_id and not user_context.get('career_goal'):
        try:
            from models.career import Career
            career = Career.query.get(user.career_id)
            if career:
                user_context['career_goal'] = career.name
        except Exception:
            pass
            
    # Run RAG Chat
    result = rag_chat(user.id, conv.id, message, history, user_context)
    record_token_usage(message, result.get('answer', ''))

    # Generate syllabus-grounded educational visual metadata (separate module)
    visual_data = None
    try:
        from services.visual_learning_service import generate_educational_visual
        from services.rag_service import get_pipeline
        retrieved_chunks = []
        try:
            pipeline = get_pipeline()
            retrieved_chunks = pipeline.retriever.retrieve_with_context(message, user_context, top_k=4)
        except Exception:
            retrieved_chunks = []
        visual_data = generate_educational_visual(
            question=message,
            explicit_subject=user_context.get('subject'),
            retrieved_chunks=retrieved_chunks,
            rag_answer=result.get('answer', '')
        )
    except Exception:
        visual_data = None
    
    ai_msg = RAGMessage(
        conversation_id=conv.id,
        role='assistant',
        content=result.get('answer', '')
    )
    db.session.add(ai_msg)

    if not result.get('retrieval_used') or result.get('low_confidence'):
        reason = 'no_retrieval_hits' if not result.get('retrieval_used') else 'low_groundedness'
        db.session.add(RAGUnansweredQuery(user_id=user.id, query=message[:500], reason=reason))

    _prune_user_conversations(user.id)
    db.session.commit()
    
    payload = {
        'conversation_id': conv.id,
        'answer': result.get('answer'),
        'sources': result.get('sources', []),
        'retrieval_used': result.get('retrieval_used', False),
        'groundedness': result.get('groundedness'),
        'low_confidence': result.get('low_confidence', False),
        'confidence_note': result.get('confidence_note'),
        'message_id': ai_msg.id,
        'visual': visual_data
    }
    if cache_key and result.get('answer'):
        set_cached_response(cache_key, payload, cache_ttl)
    return success_response(payload)

@rag_bp.route('/conversations', methods=['GET'])
@require_auth
def get_conversations():
    user = get_current_user()
    if not user:
        return error_response("User not found", 401)

    if _prune_user_conversations(user.id):
        db.session.commit()

    convs = (
        RAGConversation.query
        .filter_by(user_id=user.id)
        .order_by(RAGConversation.created_at.desc(), RAGConversation.id.desc())
        .limit(MAX_USER_CHAT_HISTORY)
        .all()
    )
    return success_response([c.to_dict() for c in convs])

@rag_bp.route('/conversations', methods=['POST'])
@require_auth
def create_conversation():
    user = get_current_user()
    if not user:
        return error_response("User not found", 401)
        
    data = request.get_json(silent=True) or {}
    title = data.get('title', 'New Chat')
    
    conv = RAGConversation(user_id=user.id, title=title)
    db.session.add(conv)
    db.session.flush()
    _prune_user_conversations(user.id)
    db.session.commit()
    return success_response(conv.to_dict())

@rag_bp.route('/conversations/<int:id>', methods=['GET'])
@require_auth
def get_conversation(id):
    user = get_current_user()
    if not user:
        return error_response("User not found", 401)
        
    conv = RAGConversation.query.filter_by(id=id, user_id=user.id).first()
    if not conv:
        return error_response("Conversation not found", 404)
        
    messages = RAGMessage.query.filter_by(conversation_id=conv.id).order_by(RAGMessage.created_at.asc()).all()
    d = conv.to_dict()
    d['messages'] = [m.to_dict() for m in messages]
    return success_response(d)

@rag_bp.route('/conversations/<int:id>', methods=['DELETE'])
@require_auth
def delete_conversation(id):
    user = get_current_user()
    if not user:
        return error_response("User not found", 401)
        
    conv = RAGConversation.query.filter_by(id=id, user_id=user.id).first()
    if not conv:
        return error_response("Conversation not found", 404)
        
    RAGMessage.query.filter_by(conversation_id=conv.id).delete()
    db.session.delete(conv)
    db.session.commit()
    return success_response({"message": "Conversation deleted"})

@rag_bp.route('/conversations/<int:id>/rename', methods=['PUT'])
@require_auth
def rename_conversation(id):
    user = get_current_user()
    if not user:
        return error_response("User not found", 401)
        
    data = request.get_json(silent=True) or {}
    title = data.get('title', '').strip()
    if not title:
        return error_response("Title required", 400)
        
    conv = RAGConversation.query.filter_by(id=id, user_id=user.id).first()
    if not conv:
        return error_response("Conversation not found", 404)
        
    conv.title = title
    db.session.commit()
    return success_response(conv.to_dict())

@rag_bp.route('/documents', methods=['GET'])
@require_admin
def get_documents():
    docs = RAGDocument.query.order_by(RAGDocument.created_at.desc()).all()
    return success_response([d.to_dict() for d in docs])

@rag_bp.route('/documents/upload', methods=['POST'])
@require_admin
def upload_document():
    from flask import current_app
    import os, threading, uuid
    from werkzeug.utils import secure_filename

    title = (request.form.get('title') or 'Uploaded Document').strip()
    file = request.files.get('file')
    if not file or not file.filename:
        return error_response("No file provided", 400)

    upload_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'uploads')
    os.makedirs(upload_dir, exist_ok=True)
    safe_name = secure_filename(file.filename) or f"doc_{uuid.uuid4().hex[:8]}.txt"
    filepath = os.path.join(upload_dir, safe_name)
    file.save(filepath)

    doc = RAGDocument(title=title, file_path=filepath)
    db.session.add(doc)
    db.session.commit()

    if current_app.config.get('RAG_ASYNC_INGESTION', False):
        job_id = _start_background_job('upload', rag_ingest, doc.id, filepath, title)
        res = doc.to_dict()
        res['job_id'] = job_id
        res['status'] = 'queued'
        return success_response(res)

    rag_ingest(doc.id, filepath, title)
    return success_response(doc.to_dict())

@rag_bp.route('/documents/<int:id>', methods=['DELETE'])
@require_admin
def delete_document(id):
    doc = RAGDocument.query.get(id)
    if not doc:
        return error_response("Document not found", 404)

    delete_document_from_store(doc.id)
    db.session.delete(doc)
    db.session.commit()
    return success_response({"message": "Document deleted"})

@rag_bp.route('/documents/reindex', methods=['POST'])
@require_admin
def do_reindex():
    from flask import current_app
    if current_app.config.get('RAG_ASYNC_INGESTION', False):
        job_id = _start_background_job('reindex', reindex_all)
        return success_response({"job_id": job_id, "status": "queued"})
    res = reindex_all()
    return success_response(res)


_INGEST_JOBS = {}


def _start_background_job(kind: str, fn, *args):
    import threading, uuid
    job_id = str(uuid.uuid4())[:12]
    _INGEST_JOBS[job_id] = {"job_id": job_id, "kind": kind, "status": "running", "result": None, "error": None}

    def _runner():
        try:
            result = fn(*args)
            _INGEST_JOBS[job_id]["status"] = "completed"
            _INGEST_JOBS[job_id]["result"] = result
        except Exception as exc:
            _INGEST_JOBS[job_id]["status"] = "failed"
            _INGEST_JOBS[job_id]["error"] = str(exc)

    threading.Thread(target=_runner, daemon=True).start()
    return job_id


@rag_bp.route('/documents/jobs/<job_id>', methods=['GET'])
@require_admin
def get_ingestion_job_status(job_id):
    job = _INGEST_JOBS.get(job_id)
    if not job:
        return error_response("Job not found", 404)
    return success_response(job)


@rag_bp.route('/feedback', methods=['POST'])
@require_auth
def submit_feedback():
    user = get_current_user()
    data = request.get_json(silent=True) or {}
    rating = data.get('rating')
    if rating not in (1, -1):
        return error_response("Rating must be 1 (thumbs up) or -1 (thumbs down)", 400)
    fb = RAGFeedback(
        user_id=user.id if user else None,
        message_id=data.get('message_id'),
        rating=rating,
        comment=(data.get('comment') or '')[:500] or None,
    )
    db.session.add(fb)
    db.session.commit()
    return success_response(fb.to_dict())


@rag_bp.route('/kb-coverage', methods=['GET'])
@require_admin
def kb_coverage():
    from rag.kb_coverage import compute_kb_coverage
    from models.skill import Skill
    from models.topic import Topic
    from models.career import Career
    skills = [s.name for s in Skill.query.all()] or None
    topics = [t.title for t in Topic.query.all()] or None
    careers = [c.name for c in Career.query.all()] or None
    return success_response(compute_kb_coverage(skills=skills, topics=topics, careers=careers))


@rag_bp.route('/unanswered', methods=['GET'])
@require_admin
def list_unanswered_queries():
    rows = RAGUnansweredQuery.query.order_by(RAGUnansweredQuery.created_at.desc()).limit(100).all()
    return success_response([r.to_dict() for r in rows])
