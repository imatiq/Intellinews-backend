import re
from flask import request, jsonify
from Intellinews.Config.db_config import create_connection
from Intellinews.Utiles.ExtractKeyWords import extract_english_keywords, clean_keywords, separate_verbs
from Intellinews.Utiles.Extract_dates import extract_dates

def get_all_news():
    conn = None
    try:
        lang = request.args.get('lang')
        page= request.args.get('page')
        query=(f"""
         SELECT 
               [Nid],
               [Title],
               [Source],
               
                CASE
                WHEN CHARINDEX('.', LEFT(Content, 1000)) > 0
                THEN LEFT(
                Content,
                LEN(LEFT(Content, 1000))
                - CHARINDEX('.', REVERSE(LEFT(Content, 1000))) + 1)
                ELSE LEFT(Content, 1000)
                END AS Content,
                
               [Date],
               [NSid] 
               FROM [Intellinews].[dbo].[News] where language='English'
               ORDER BY Date DESC
               OFFSET (({page} - 1) * 20) ROWS  -- Page 1
               FETCH NEXT 20 ROWS ONLY
               """)

        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute(query)
        rows = cursor.fetchall()

        news_list = []
        for row in rows:news_list.append({
                "Nid": row[0],
                "Title": row[1],
                "Source": row[2],
                "Content": row[3],
                "Date": str(row[4]),
                "NSid":row[5]
            })

        return jsonify(news_list), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500
    finally:
        if conn:
            conn.close()

def get_news_by_date():
    try:
        from_date = request.args.get('from')
        to_date = request.args.get('to')
        lan = request.args.get('lan')

        if not from_date and not to_date:
            return jsonify({"error": "At least one of 'from' or 'to' date must be provided"}), 400

        conn = create_connection()
        cursor = conn.cursor()

        # Build dynamic WHERE clause
        where_clauses = []
        if from_date:
            where_clauses.append(f"Date <= '{from_date}'")
        if to_date:
            where_clauses.append(f"Date >= '{to_date}'")
        if lan:
            where_clauses.append(f"language = '{lan}'")

        where_sql = " AND ".join(where_clauses)

        query = f"""
            SELECT TOP (100)
                Nid,
                Title,
                CASE
                WHEN CHARINDEX('.', LEFT(Content, 800)) > 0
                THEN LEFT(
                Content,
                LEN(LEFT(Content, 800))
                - CHARINDEX('.', REVERSE(LEFT(Content, 800))) + 1)
                ELSE LEFT(Content, 800)
                END AS Content,
                Date,
                Source
            FROM News
            WHERE {where_sql}
            ORDER BY Date DESC
        """
        print(query)
        cursor.execute(query)
        rows = cursor.fetchall()
        columns = [col[0] for col in cursor.description]
        result = [dict(zip(columns, row)) for row in rows]
        return jsonify(result), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()


def clean_question(q):
    q = re.sub(r"\s+", " ", q.strip())
    return q[0].upper() + q[1:] if q else q

def fetch_related_news(keywords,lan, dates=None):
    if not keywords:
        return []
    # First, separate verbs and non-verbs
    verbs, non_verbs = separate_verbs(keywords)

    # Build Full-Text search string
    ft_parts = []

    # Apply FORMSOF(INFLECTIONAL) to verbs
    for v in verbs:
        ft_parts.append(f'FORMSOF(INFLECTIONAL, {v})')

    # Keep non-verbs as exact phrases
    for n in non_verbs:
        ft_parts.append(f'"{n}"')

    # Combine all with AND
    ft_search = " AND ".join(ft_parts)

    # Build date filter
    date_filter = ""
    if dates:
        if "from" in dates and "to" in dates:
            date_filter = f" AND DATE BETWEEN '{dates['from']}' AND '{dates['to']}'"
        elif "date" in dates:
            date_filter = f" AND DATE = '{dates['date']}'"

    # Build final CONTAINSTABLE query
    query = f"""
    SELECT TOP 20 n.Nid, n.Title, n.Source, n.Content, n.Date, ct.RANK
    FROM News AS n
    INNER JOIN CONTAINSTABLE(
        News, (Title, Content), '{ft_search}'
    ) AS ct
        ON n.Nid = ct.[KEY]
    WHERE n.Language = '{lan}' {date_filter}
    """

    print(query)

    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute(query)
    rows = cursor.fetchall()
    conn.close()

    return [
        {"Nid":r[0],"Title": r[1], "Source": r[2], "Content": r[3],"Date":r[4]}
        for r in rows
    ]

def search_news_by_keyword():
    conn = None
    try:
        question = request.args.get("Keyword", "").strip()
        lan=request.args.get("lan")
        if not question:
            return jsonify({"error": "Query parameter is required."}), 400

        question = clean_question(question)
        print(f"\n🧠 Query: {question}")

        keywords = extract_english_keywords(question)
        keywords = clean_keywords(keywords)

        print(f"🔑 Keywords: {keywords}")
        dates = extract_dates(question)
        print(f"📅 Dates: {dates}")

        print("📡 Fetching candidate articles...")
        articles = fetch_related_news(keywords,lan,dates)
        if not articles:
            return jsonify({"answer": "No news articles available in database."})

        return jsonify(articles), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

    finally:
        if conn:
            conn.close()

