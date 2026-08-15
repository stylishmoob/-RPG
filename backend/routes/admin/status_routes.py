import csv

import psycopg
from flask import Blueprint, jsonify, request

from backend.queries.admin.status_queries import (
    add_master_status,
    delete_master_status,
    edit_master_status,
    get_master_statuses,
    import_status_csv,
)
from backend.utils.decorators import admin_required

admin_status_bp=Blueprint(
    "admin_status",
    __name__,
    url_prefix="/api/admin/statuses"
)

@admin_status_bp.get("")
@admin_required
def api_admin_statuses():
    return jsonify(get_admin_statuses_data())

def get_admin_statuses_data():
    master_statuses=get_master_statuses()

    return {
        "success":True,
        "masterStatuses":[
            {
            "id":row["id"],
            "name":row["status_name"],
            "type":row["status_type"],
            "default_value":row["default_value"],
            "isActive":bool(row["is_active"])
            }
            for row in master_statuses
        ],
    }

@admin_status_bp.post("/add")
@admin_required
def api_admin_add_status():
    data=request.get_json()

    status_name=data["status_name"]
    default_value=data["default_value"]
    status_type=data["status_type"]

    add_master_status(status_name,default_value,status_type)

    return jsonify(get_admin_statuses_data())

@admin_status_bp.post("/edit")
@admin_required
def api_admin_edit_status():
    data=request.get_json()

    status_id=data["status_id"]
    status_name=data["status_name"]
    default_value=data["default_value"]
    status_type=data["status_type"]
    is_active=data["status_is_active"]

    edit_master_status(status_id,
                       status_name,
                       default_value,
                       status_type,
                       is_active)
    
    return jsonify(get_admin_statuses_data())

@admin_status_bp.post("/delete")
@admin_required
def api_admin_delete_status():
    data=request.get_json()
    status_id=data["status_id"]
    result=delete_master_status(status_id)

    return jsonify({
        **get_admin_statuses_data(),
        **result,
    })

@admin_status_bp.post("/import")
@admin_required
def api_admin_import_status():
    csv_file=request.files.get("file")
    
    try:
        result=import_status_csv(csv_file)
        
        status_code=200 if result["success"] else 400

        if result["success"]:
            return jsonify({
                **get_admin_statuses_data(),
                **result,
            }), status_code

        return jsonify(result), status_code 

    except UnicodeDecodeError:
        return jsonify({
            "success": False,
            "message": "文字コードを読み取れませんでした。UTF-8形式で保存してください",
        }), 400

    except csv.Error:
        return jsonify({
            "success": False,
            "message": "CSVの形式が正しくありません",
        }), 400

    except psycopg.Error as error:
        print(error)

        return jsonify({
            "success": False,
            "message": "CSVの取り込みに失敗しました",
        }), 500
