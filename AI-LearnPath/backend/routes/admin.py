from flask import Blueprint
from utils.auth import require_admin
from utils.response import success_response
from services.rag_cost_control import get_usage_stats

admin_bp = Blueprint('admin', __name__)


@admin_bp.route('/stats', methods=['GET'])
@require_admin
def stats():
    from models import User, Course
    try:
        user_count = User.query.count()
        course_count = Course.query.count()
    except Exception:
        user_count = 0
        course_count = 0
    return success_response({
        "users": user_count,
        "courses": course_count,
        "llm_usage": get_usage_stats(),
    })


# Simple mocks for CRUD
@admin_bp.route('/<resource>', methods=['GET'])
@require_admin
def list_resource(resource):
    return success_response([])


@admin_bp.route('/<resource>', methods=['POST'])
@require_admin
def create_resource(resource):
    return success_response({"id": 1})


@admin_bp.route('/<resource>/<id>', methods=['PUT', 'DELETE'])
@require_admin
def update_delete_resource(resource, id):
    return success_response(message="Success")
