from Intellinews.Config.db_config import create_connection
def create_user():
    conn = create_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500
    try:
        data = request.get_json()
        required_fields = ["Name", "Email", "Password"]
        # Check for required fields
        if not all(field in data for field in required_fields):
            return jsonify({"error": f"Missing one or more required fields: {required_fields}"}), 400

        cursor = conn.cursor()
        cursor.execute("""
                   EXEC sp_UserSignup @Name=?, @Email=?, @Password=?
               """, data['Name'], data['Email'], data['Password'])

        conn.commit()

        return jsonify({"message": "User created successfully"}), 201

    except Exception as query_error:
        conn.rollback()
        print(f"❌ Query failed: {query_error}")
        return jsonify({"error": str(query_error)}), 500
    finally:
        conn.close()

def user_auth():
    try:
        # Get values from URL query parameters
        email = request.args.get("Email")
        password = request.args.get("Password")

        # Check missing fields
        if not email or not password:
            return jsonify({"error": "Email and Password are required"}), 400

        conn = create_connection()
        cursor = conn.cursor()

        cursor.execute(
            "EXEC AuthincateUser @Email=?, @Password=?",
            (email, password)
        )

        row = cursor.fetchone()

        if row:
            user = {
                "UserID": row[0],
                "Email": row[1],
                "RoleID": row[2]
            }
            return jsonify(user), 200
        else:
            return jsonify({"error": "Invalid email or password"}), 404

    except Exception as e:
        print("Authentication error:", e)
        return jsonify({"error": "Internal server error"}), 500

    finally:
        conn.close()



from flask import request, jsonify
import pyodbc

def get_user_by_email():
    email = request.args.get('Email')
    if not email:
        return jsonify({"error": "Email is required"}), 400

    try:
        conn = create_connection()
        cursor = conn.cursor()

        query = "SELECT TOP 1 Name FROM Users WHERE Email = ?"
        cursor.execute(query, (email,))
        row = cursor.fetchone()

        if row and row[0] is not None:
            return jsonify({"UserName": row[0]}), 200
        else:
            return jsonify({"message": "User not found"}), 404

    except pyodbc.Error as db_err:
        return jsonify({"error": "Database error: " + str(db_err)}), 500

    except Exception as e:
        return jsonify({"error": "Server error: " + str(e)}), 500

    finally:
        conn.close()



def delete_user(email):
    conn=create_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500
    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM [Users] WHERE Email = ?;", (email,))
        rows_deleted = cursor.rowcount
        if rows_deleted == 0:
            conn.rollback()
            return jsonify({"message": f"User with ID {id} not found"}), 404

        conn.commit()
        return jsonify({
            "message": f"User {email} deleted successfully",
            "rows_deleted": rows_deleted
        }), 200
    except Exception as query_error:
        conn.rollback()

        print(f"❌ Query failed: {query_error}")
        return jsonify({"error": str(query_error)}), 500
    finally:
        conn.close()

def update_user(id):
    conn = create_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500

    try:
        data = request.get_json()
        required_fields = ['Name', 'Email', 'Password', 'RoleID']
        if not all(field in data for field in required_fields):
            return jsonify({"error": "Missing required fields"}), 400
        name = data['Name']
        email = data['Email']
        password = data['Password']
        role_id = data['RoleID']
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE [User]
            SET Name = ?, Email = ?, Password = ?, RoleID = ?
            WHERE UserID = ?;
        """, (name, email, password, role_id, id))
        if cursor.rowcount == 0:
            conn.rollback()
            return jsonify({"message": f"No user found with ID {id}"}), 404

        conn.commit()
        return jsonify({"message": f"User {id} updated successfully"}), 200

    except Exception as query_error:
        conn.rollback()
        print(f"❌ Query failed: {query_error}")
        return jsonify({"error": str(query_error)}), 500
    finally:
        conn.close()
