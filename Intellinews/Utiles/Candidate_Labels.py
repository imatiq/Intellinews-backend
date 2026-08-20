from Intellinews.Config.db_config import create_connection
def candidate_labels():
    conn = None
    try:
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Category")
        rows = cursor.fetchall()
        categories = [{"Cid": row[0], "Cname": row[1]} for row in rows]
        Candidate_labels=[]
        for item in categories:
           Candidate_labels.append(item["Cname"])

        return Candidate_labels,categories
    except Exception as e:
         print({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()
