from flask import request, jsonify
from Intellinews.Config.db_config import create_connection

def add_bookmark():
    data = request.json
    user_id = data.get("user_id")
    nid = data.get("nid")

    print("User ID:", user_id)
    print("News ID:", nid)

    if not user_id or not nid:
        return jsonify({"error": "Missing user_id or nid"}), 400

    try:
        conn = create_connection()
        cursor = conn.cursor()

        # Check if bookmark exists
        cursor.execute("SELECT 1 FROM BookMark WHERE UserID=? AND NID=?", (user_id, nid))
        if cursor.fetchone():
            return jsonify({"message": "Already bookmarked"}), 200

        # Add new bookmark
        cursor.execute("INSERT INTO BookMark (UserID, NID) VALUES (?, ?)", (user_id, nid))
        conn.commit()

        return jsonify({"message": "News bookmarked successfully"}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        conn.close()



# ------------------ Remove Bookmark ------------------
def remove_bookmark():
    data = request.json
    user_id = data.get('user_id')
    nid = data.get('nid')

    if not user_id or not nid:
        return jsonify({"error": "Missing user_id or nid"}), 400

    try:
        conn = create_connection()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM BookMark WHERE UserID=? AND NID=?", (user_id, nid))
        conn.commit()

        if cursor.rowcount == 0:
            return jsonify({"error": "Bookmark not found"}), 404

        return jsonify({"message": "Bookmark removed successfully"}), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        conn.close()



def get_bookmarks():
    try:
        user_id = request.args.get('user_id')
        conn = create_connection()
        cursor = conn.cursor()

        if not user_id:
            return jsonify({"error": "user_id query parameter is required"}), 400

        # Join BookMark with News table to get full news info
        query=f"""SELECT 
    N.Nid,
    N.Title,
    N.Source,
    N.Date,
    N.Language,
    N.Content
FROM bookMark B
JOIN News N ON B.Nid = N.Nid
WHERE B.UserID = {user_id};"""
        cursor.execute(query)

        rows = cursor.fetchall()

        # Convert rows to a list of dictionaries
        bookmarks = []
        for row in rows:
            news_item = {
                "Nid": row.Nid,
                "Title": row.Title,
                "Source": row.Source,
                "Date": row.Date,
                "Language": row.Language,
                "Content": row.Content,
            }
            bookmarks.append(news_item)

        return jsonify(bookmarks), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        conn.close()
