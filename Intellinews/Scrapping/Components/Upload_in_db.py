from Intellinews.Config.db_config import create_connection

def Upload_to_db(title, Date, source, content, category_ids, baseUrl,language):
    try:
        conn = create_connection()
        cursor = conn.cursor()

        # 🔹 1️⃣ Get NSid from NewsSites table
        cursor.execute("SELECT NSid FROM NewsSites WHERE Link = ?", (baseUrl,))
        row = cursor.fetchone()

        if row:
            Nsid = row[0]
        else:
            # If site not found → insert automatically
            cursor.execute("INSERT INTO NewsSites (Name, Link) VALUES (?, ?)", (source, baseUrl))
            cursor.execute("SELECT SCOPE_IDENTITY()")
            Nsid = cursor.fetchone()[0]

        # 🔹 2️⃣ Insert News and get its ID
        cursor.execute("""
            INSERT INTO News (Title, Source, Content, Date, NSid,Language)
            OUTPUT INSERTED.Nid
            VALUES (?, ?, ?, ?, ?,?);
        """, (title, source, content, Date, Nsid,language))

        news_id_row = cursor.fetchone()
        if news_id_row:
            news_id = news_id_row[0]
        else:
            raise ValueError("Failed to retrieve NewsID after insert.")

        # 🔹 3️⃣ Map categories
        if category_ids:
            insert_mapping_query = "INSERT INTO NewsCategory (Nid, Cid) VALUES (?, ?)"
            for cid in category_ids:
                cursor.execute(insert_mapping_query, (news_id, cid))
        conn.commit()
        print(f"{news_id} --> News inserted successfully")

    except Exception as e:
        print("❌ Error inserting news:", e)
        conn.rollback()

    finally:
        cursor.close()
        conn.close()
