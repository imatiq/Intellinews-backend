from flask import jsonify
from Intellinews.Config.db_config import create_connection

def get_total_users():
    conn = create_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500
    try:
        cursor = conn.cursor()
        cursor.execute("""
        SELECT COUNT(*) FROM [User] WHERE RoleID = 
        (SELECT RoleID FROM [UserRole] WHERE RoleName = 'user');""")
        total_users = cursor.fetchone()[0]
        return jsonify({"total_users": total_users}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()


def get_total_admins():
    conn = create_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500
    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT COUNT(*) FROM [User] 
            WHERE RoleID = (SELECT RoleID FROM [UserRole] WHERE RoleName = 'admin');
        """)
        total_admins = cursor.fetchone()[0]
        return jsonify({"total_admins": total_admins}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()


def get_all_users():
    conn = create_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        cursor = conn.cursor()
        cursor.execute(""" SELECT * FROM [User] 
            WHERE RoleID = (SELECT RoleID FROM [UserRole] WHERE RoleName = 'user');
            """)
        users = cursor.fetchall()
        if not users:
            return jsonify({"message": "No users found"}), 404
        columns = [column[0] for column in cursor.description]
        users_list = [dict(zip(columns, user)) for user in users]
        return jsonify({"users": users_list}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()


def get_all_admins():
    conn = create_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM [User] 
            WHERE RoleID = (SELECT RoleID FROM [UserRole] WHERE RoleName = 'admin');
        """)
        admins = cursor.fetchall()

        if not admins:
            return jsonify({"message": "No admins found"}), 404

        columns = [column[0] for column in cursor.description]
        admins_list = [dict(zip(columns, admin)) for admin in admins]

        return jsonify({"admins": admins_list}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        conn.close()
