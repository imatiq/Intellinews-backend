from flask import request, jsonify
from Intellinews.Config.db_config import create_connection

def get_all_news_sites():
    conn = None
    try:
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM NewsSites")
        rows = cursor.fetchall()
        sites = [{"NSid": row[0], "Name": row[1], "Link": row[2],"isActive":row[3]} for row in rows]
        return jsonify(sites), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if conn:
            conn.close()

# Create news site
def create_news_site():
    conn = None
    try:
        data = request.get_json()
        required_fields = ["Name", "Link"]

        # Check for required fields
        if not all(field in data for field in required_fields):
            return jsonify({"error": f"Missing one or more required fields: {required_fields}"}), 400

        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO NewsSites (Name, Link) VALUES (?, ?)", (data['Name'], data['Link']))
        conn.commit()

        return jsonify({"message": "News site created"}), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if conn:
            conn.close()

# Update news site
def update_news_site(NSid,isActive):
    conn = None
    try:

        if not NSid:
            return jsonify({"error": "Name and Link are required"}), 400
        NSid = int(NSid)
        isActive=int(isActive)
        conn = create_connection()
        cursor = conn.cursor()
        query=  f"update Newssites set isActive={isActive} where Nsid = {NSid}"
        print(query)
        cursor.execute(query)
        if cursor.rowcount == 0:
            return jsonify({"message": "News site not found"}), 404
        conn.commit()
        return jsonify({"message": "News site updated"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if conn:
            conn.close()

