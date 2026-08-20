from flask import request, jsonify
from Intellinews.Config.db_config import create_connection

def get_categories():
    conn = None
    try:
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Category")
        rows = cursor.fetchall()

        categories = [{"Cid": row[0], "Cname": row[1]} for row in rows]
        return jsonify(categories), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()

def create_category():
    conn = create_connection()
    if not conn:
        return jsonify({"error": "Database connection failed"}), 500
    try:
        data = request.get_json()
        required_fields = ["Cname"]

        if not all(field in data for field in required_fields):
            return jsonify({"error": f"Missing one or more required fields: {required_fields}"}), 400
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO category (Cname)
            VALUES (?)
        """, (  data["Cname"]))
        conn.commit()
        return jsonify({"message": "Data successfully Added"}), 201
    except Exception as query_error:
        conn.rollback()
        print(f"❌ Query failed: {query_error}")
        return jsonify({"error": str(query_error)}), 500
    finally:
        conn.close()

def delete_category(cid):
    conn = None
    try:
        conn = create_connection()
        cursor = conn.cursor()
        cid = int(cid)  # convert to integer
        query=f"DELETE FROM category WHERE Cid={cid}"
        cursor.execute(query)
        conn.commit()
        return jsonify({"message": "Category deleted successfully"}), 200
    except ValueError:
        return jsonify({"error": "Invalid category id"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if conn:
            conn.close()



def get_news_by_category():
    conn = None
    try:
        category_ids = request.args.get('CategoryIDs')

        if not category_ids:
            return jsonify({"error": "CategoryIDs parameter is required"}), 400

        conn = create_connection()
        cursor = conn.cursor()


        cursor.execute("EXEC GetNewsByCategory  ?", (category_ids))

        rows = cursor.fetchall()

        # If there are no results
        if not rows:
            return jsonify({"message": "No news found for the given categories"}), 404

        # Build response
        news_list = []
        for row in rows:
            news = {
                "Nid": row[0],
                "Title": row[1],
                "Source": row[2],
                "Content": row[3],
                "Date": row[4],
                "NSid": row[5],
                "Language": row[6],
                "Cname":row[7]
            }
            news_list.append(news)

        return jsonify(news_list), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()


