from flask import Blueprint
from utils.auth import require_admin, get_current_user
from utils.response import success_response, error_response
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


@admin_bp.route('/users', methods=['GET'])
@require_admin
def list_users():
    from models import User
    users = User.query.order_by(User.created_at.desc()).all()
    return success_response([u.to_dict() for u in users])


@admin_bp.route('/users/<int:user_id>', methods=['DELETE'])
@require_admin
def delete_user(user_id):
    from models import User
    from routes.profile import delete_user_and_records

    current_user = get_current_user()
    if current_user and current_user.id == user_id:
        return error_response("Cannot delete your own account", 400)

    target = User.query.get(user_id)
    if not target:
        return error_response("User not found", 404)

    if target.role == 'super_admin' and (not current_user or current_user.role != 'super_admin'):
        return error_response("Super Admin privileges required", 403)

    delete_user_and_records(target)
    return success_response({"deleted": True, "user_id": user_id}, message="User account removed")


# Simple mocks for CRUD
@admin_bp.route('/<resource>', methods=['GET'])
@require_admin
def list_resource(resource):
    if resource == 'courses':
        from models import Course
        courses = Course.query.all()
        return success_response([c.to_dict() for c in courses])
    return success_response([])


@admin_bp.route('/<resource>', methods=['POST'])
@require_admin
def create_resource(resource):
    return success_response({"id": 1})


@admin_bp.route('/<resource>/<id>', methods=['PUT', 'DELETE'])
@require_admin
def update_delete_resource(resource, id):
    return success_response(message="Success")
