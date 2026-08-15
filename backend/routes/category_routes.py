from flask import Blueprint, jsonify, request

from backend.queries.categories_queries import (
    add_user_category,
    delete_user_category,
    get_user_categories,
    get_user_master_categories,
)
from backend.utils.auth_utils import get_current_user_id
from backend.utils.decorators import user_required

category_bp = Blueprint("category", __name__)

def _format_user_category(row):
    if row is None:
        return None

    return {
        "id":row["category_id"],
        "name":row["category_name"],
    }

def _format_master_category(row):
    return {
        "id":row["id"],
        "name":row["category_name"],
    }

@category_bp.get("/api/category")
@user_required
def api_category():
    user_id=get_current_user_id()
    
    user_categories=get_user_categories(user_id)
    master_categories=get_user_master_categories()

    return jsonify({
        "success":True,

        "user_categories": [
        _format_user_category(row)
        for row in user_categories
        ],

        "master_categories": [
        _format_master_category(row)
        for row in master_categories
        ],
    })

@category_bp.delete("/api/category/<int:category_id>")
@user_required
def api_category_delete(category_id):
    user_id = get_current_user_id()
    deleted_category = delete_user_category(user_id, category_id)

    if deleted_category is None:
        return jsonify({"error": "category not found"}), 404

    return jsonify({
        "deleted_category_id": deleted_category["category_id"]
    }), 200
    
@category_bp.post("/api/category/add")
@user_required
def api_category_add():
    data= request.get_json()

    user_id=get_current_user_id()
    master_category_id=data["master_category_id"]
    user_category=add_user_category(user_id,master_category_id)

    return jsonify({
        "success":True,
        "user_category":_format_user_category(user_category),
    })
