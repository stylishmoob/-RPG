import csv

import psycopg
from flask import Blueprint, jsonify, request

from backend.queries.admin.job_queries import (
    add_admin_job,
    delete_admin_job,
    delete_job_requirement,
    edit_admin_job,
    get_job_requirements,
    get_master_jobs,
    import_jobs_csv,
)
from backend.queries.admin.status_queries import (
    get_master_statuses,
)
from backend.utils.decorators import admin_required

admin_job_bp=Blueprint(
    "admin_job",
    __name__,
    url_prefix="/api/admin/jobs"
)

@admin_job_bp.get("")
@admin_required
def api_admin_jobs():
    return jsonify(get_admin_jobs_data())

def get_admin_jobs_data():
    master_statuses=get_master_statuses()
    master_jobs=get_master_jobs()
    job_requirements=get_job_requirements()

    return {
        "success":True,

        "masterJobs":[{
            "id":row["id"],
            "jobName":row["job_name"],
            "isActive":bool(row["is_active"]),
            "isDefault":bool(row["is_default"]),
         } for row in master_jobs 
        ],
        "jobRequirements":[{
            "id":row["id"],
            "jobId":row["job_id"],
            "statusId":row["required_status_id"],
            "statusName":row["required_status_name"],
            "requiredValue":row["required_status_value"],
            "isActive":bool(row["is_active"]),
        } for row in job_requirements
        ],
         "masterStatuses":[
            { 
            "id":row["id"],
            "name":row["status_name"],
            "type":row["status_type"],
            "is_active":bool(row["is_active"])
            }
        for row in master_statuses
        ],
    }
    
@admin_job_bp.post("/add")
@admin_required
def api_admin_add_job():
    data=request.get_json()

    job_name=data.get("jobName", data.get("job_name"))
    requirements=data["requirements"]

    add_admin_job(job_name,requirements)

    return jsonify(get_admin_jobs_data())

@admin_job_bp.post("/delete")
@admin_required
def api_admin_delete_job():
    data=request.get_json()

    job_id=data.get("jobId", data.get("job_id"))

    if job_id is None:
        return jsonify({
            "success":False,
            "message":"jobIdがありません",
        }), 400

    try:
        result=delete_admin_job(job_id)
    except ValueError as error:
        return jsonify({
            "success":False,
            "message":str(error),
        }), 400

    return jsonify({
        **get_admin_jobs_data(),
        **result,
    })

@admin_job_bp.post("/requirements/delete")
@admin_required
def api_admin_delete_job_requirement():
    data=request.get_json()

    requirement_id=data.get("requirementId", data.get("requirement_id"))

    if requirement_id is None:
        return jsonify({
            "success":False,
            "message":"requirementIdがありません",
        }), 400

    result=delete_job_requirement(requirement_id)

    return jsonify({
        **get_admin_jobs_data(),
        **result,
    })

@admin_job_bp.post("/edit")
@admin_required
def api_admin_edit_job():
    data=request.get_json()

    job_id=data.get("jobId", data.get("job_id"))
    job_name=data.get("jobName", data.get("job_name"))
    is_active=data.get("isActive", data.get("is_active"))
    is_default=data.get("isDefault", data.get("is_default"))
    requirements=data["requirements"]
    
    edit_admin_job(job_id,job_name,is_active,is_default,requirements)

    return jsonify(get_admin_jobs_data())

@admin_job_bp.post("/import")
@admin_required
def api_admin_import_jobs():
    csv_file=request.files.get("file")
    
    try:
        result=import_jobs_csv(csv_file)
        
        status_code=200 if result["success"] else 400

        if result["success"]:
            return jsonify({
                **get_admin_jobs_data(),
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
