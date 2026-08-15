import csv
import io

import psycopg
from flask import Flask

from backend.db import get_db_connection
from backend.queries.admin.category_queries import (
    get_category_id,
)

app=Flask(__name__)

def get_master_achievements():
    conn=get_db_connection()
    cur=conn.cursor()

    try:
        cur.execute("""
            SELECT 
                master_achievements.id AS id,
                required_category_id AS category_id,
                master_categories.category_name AS category_name,
                master_achievements.required_hours,
                master_achievements.achievement_name,
                master_achievements.title_name,
                master_achievements.is_active AS is_active
            FROM master_achievements
            LEFT JOIN master_categories
            ON master_achievements.required_category_id=master_categories.id""")
        
        master_achievements=cur.fetchall()
        return master_achievements

    except psycopg.Error:
        conn.rollback()
        raise

    finally:
        conn.close()
    
def add_master_achievement(required_category_id,required_hours,achievement_name,title_name):
    conn=get_db_connection()
    cur=conn.cursor()

    try:
        cur.execute("""
            INSERT INTO master_achievements(
            required_category_id,required_hours,achievement_name,title_name)
            VALUES(%s,%s,%s,%s)
        """,(required_category_id,required_hours,achievement_name,title_name))

        conn.commit()

    except psycopg.Error:
        conn.rollback()

    finally:
        conn.close()

def edit_master_achievement(achievement_id,required_category_id,
                            required_hours,achievement_name,title_name,is_active):
    conn=get_db_connection()
    cur=conn.cursor()

    try:
        cur.execute("""
            UPDATE master_achievements
            SET required_category_id=%s,
                required_hours=%s,
                achievement_name=%s,
                title_name=%s,
                is_active=%s
            WHERE id=%s
            """,(required_category_id,required_hours,achievement_name,
                title_name,int(is_active),achievement_id))
        
        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()

def delete_master_achievement(achievement_id):
    conn=get_db_connection()
    cur=conn.cursor()

    try:
        cur.execute("""
            SELECT id
            FROM master_achievements
            WHERE id=%s
            """,(achievement_id,))

        achievement = cur.fetchone()

        if achievement is None:
            conn.rollback()
            return {
                "deleted": False,
                "achievement_id": achievement_id,
            }

        cur.execute("""
            DELETE FROM user_achievements
            WHERE achievement_id=%s
            """,(achievement_id,))
        deleted_user_achievements = cur.rowcount

        cur.execute("""
            DELETE FROM master_achievements
            WHERE id=%s
            """,(achievement_id,))
        deleted_achievements = cur.rowcount

        conn.commit()

        return {
            "deleted": deleted_achievements > 0,
            "achievement_id": achievement_id,
            "deleted_user_achievements": deleted_user_achievements,
        }

    except psycopg.Error:
        conn.rollback()
        raise

    finally:
        conn.close()

def import_achievement_csv(csv_file):
    if csv_file is None:
        return ({
            "success": False,
            "message": "CSVファイルがありません",
        })

    if csv_file.filename == "":
        return ({
            "success": False,
            "message": "ファイルが選択されていません",
        })

    if not csv_file.filename.lower().endswith(".csv"):
        return ({
            "success": False,
            "message": "CSVファイルを選択してください",
        })
    
    text_file = io.TextIOWrapper(
            csv_file.stream,
            encoding="utf-8-sig",
            newline="",
        )

    reader = csv.DictReader(text_file)

    required_columns = {
        "category_name",
        "required_hours",
        "achievement_name",
        "title_name",
    }

    if reader.fieldnames is None:
        return ({
            "success": False,
            "message": "CSVのヘッダーがありません",
        })

    missing_columns = required_columns - set(reader.fieldnames)

    if missing_columns:
        return ({
            "success": False,
            "message": "必要な列がありません",
            "missing_columns": list(missing_columns),
        })

    valid_rows = []
    errors = []

    for line_number, row in enumerate(reader, start=2):
        category_name = row["category_name"].strip()
        required_hours = row["required_hours"].strip()
        achievement_name = row["achievement_name"].strip()
        title_name=row["title_name"].strip()

        if not category_name:
            errors.append({
                "line": line_number,
                "message": "category_nameが空です",
            })
            continue

        if not required_hours:
            errors.append({
                "line": line_number,
                "message": "required_hoursが空です",
            })
            continue

        if not achievement_name:
            errors.append({
                "line": line_number,
                "message": "achievement_nameが空です",
            })
            continue

        if not title_name:
            errors.append({
                "line": line_number,
                "message": "title_nameが空です",
            })
            continue

        category_id=get_category_id(category_name)

        if category_id is None:
            errors.append({
                "line":line_number,
                "message": "category_idが空です",
            })
            continue
            
        valid_rows.append({
            "category_id":category_id,
            "required_hours":required_hours,
            "achievement_name":achievement_name,
            "title_name":title_name,        
        })

    if errors:
        return ({
            "success": False,
            "message": "CSVの内容にエラーがあります",
            "imported_count": 0,
            "errors": errors,
        })
    
    if not valid_rows:
        return ({
            "success": False,
            "message": "追加できるデータがありません",
        })

        
    conn=get_db_connection()
    cur=conn.cursor()

    try:
        for row in valid_rows:
            import_master_achievement(
                cur,
                row["category_id"],
                row["required_hours"],
                row["achievement_name"],
                row["title_name"],
            )

        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()

    import_count = len(valid_rows)
    
    return ({
        "success": True,
        "message": f"{import_count}件追加しました",
        "imported_count": import_count,
        "errors": [],
    })

def import_master_achievement(cur,category_id,required_hours,achievement_name,title_name):
    cur.execute("""
        INSERT INTO master_achievements
        (required_category_id,required_hours,achievement_name,title_name)
        VALUES(%s,%s,%s,%s)
            """,(category_id,required_hours,achievement_name,title_name))
    

    
