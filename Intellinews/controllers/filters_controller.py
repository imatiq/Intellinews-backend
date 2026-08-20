import numpy as np
from Intellinews.Config.db_config import create_connection
from flask import request, jsonify
from datetime import datetime
from Intellinews.controllers.qa_controller import embedding_model

def get_top_relevant_articles(query, articles, top_k=5):
    if not articles:
        return []
    print("searching...")
    query_emb = embedding_model.encode(query, convert_to_numpy=True)
    article_texts = [a["Title"] + " " + a["Content"]for a in articles]
    article_embs = embedding_model.encode(article_texts, convert_to_numpy=True)
    scores = np.dot(article_embs, query_emb) / (np.linalg.norm(article_embs, axis=1)* np.linalg.norm(query_emb))
    top_indices = np.argsort(scores)[::-1][:top_k]
    print("done...")
    return [articles[i]for i in top_indices if scores[i] > 0.3]

def CategoryDateQuery(category,from_date,to_date,page):
    try:
        query=f"""
            SELECT DISTINCT 
            n.Nid, n.Title, n.Source, n.Date, n.Language,n.Nsid, 
			CASE
                WHEN CHARINDEX('.', LEFT(n.Content, 400)) > 0
                THEN LEFT(
                Content,
                LEN(LEFT(n.Content, 400))
                - CHARINDEX('.', REVERSE(LEFT(n.Content, 400))) + 1)
                ELSE LEFT(n.Content, 400)
                END AS Content,
			c.Cname AS Category
            FROM News n
            INNER JOIN NewsCategory nc ON n.Nid = nc.Nid
            INNER JOIN Category c ON nc.Cid = c.Cid
            WHERE nc.Cid IN ({category})
            AND n.Date BETWEEN '{from_date}' AND '{to_date}'
            ORDER BY n.Date DESC
            OFFSET (({page} - 1) * 20) ROWS  -- Page 1
            FETCH NEXT 20 ROWS ONLY;
            """
        print(query)
        conn=create_connection()
        cursor=conn.cursor()
        cursor.execute(query)
        rows=cursor.fetchall()
        articles = [{"Nid": row[0], "Title": row[1],"Source":row[2],"Date":row[3],"Language":row[4],
                     "Nsid":row[5],"Content":row[6],"CategoryName":row[7]} for row in rows]

        return articles
    except Exception as e:
        print("error",str(e))

def CategoryQuery(category,page):
    try:
            query = f"""
               SELECT DISTINCT  fn.Nid, fn.Title, fn.Source, fn.Date, fn.Language, fn.Nsid,
                CASE
                    WHEN CHARINDEX('.', LEFT(fn.Content, 400)) > 0
                    THEN LEFT(
                        fn.Content,
                        LEN(LEFT(fn.Content, 400))
                        - CHARINDEX('.', REVERSE(LEFT(fn.Content, 400))) + 1
                    )
                    ELSE LEFT(fn.Content, 400)
                END AS Content,
                STRING_AGG(c.Cname, ', ') AS Category
                FROM (
                SELECT n.Nid, n.Title, n.Source, n.Date, n.Language, n.Nsid, n.Content
                FROM News n
                INNER JOIN NewsCategory nc ON n.Nid = nc.Nid
                WHERE nc.Cid IN ({category})  
                ) fn
                INNER JOIN NewsCategory nc ON fn.Nid = nc.Nid
                INNER JOIN Category c ON nc.Cid = c.Cid
                GROUP BY fn.Nid, fn.Title, fn.Source, fn.Date, fn.Language, fn.Nsid, fn.Content
                ORDER BY fn.Date DESC
                OFFSET (({page} - 1) * 20) ROWS  -- Page 1
                FETCH NEXT 20 ROWS ONLY;    -- Page size 20
                """
            print(query)
            conn = create_connection()
            cursor = conn.cursor()
            cursor.execute(query)
            rows = cursor.fetchall()
            articles = [{"Nid": row[0], "Title": row[1], "Source": row[2], "Date": row[3], "Language": row[4],
                         "Nsid":row[5],"Content": row[6], "CategoryName": row[7]} for row in rows]

            return articles
    except Exception as e:
        print("error: ",str(e))

def DateQuery(from_date,to_date,page):
    try:
        query=f"""
			SELECT DISTINCT 
            Nid, Title, Source, Date, Language, Nsid,
            CASE
                WHEN CHARINDEX('.', LEFT(Content, 400)) > 0
                THEN LEFT(
                Content,
                LEN(LEFT(Content, 400))
                - CHARINDEX('.', REVERSE(LEFT(Content, 400))) + 1)
                ELSE LEFT(Content, 400)
            END AS Content
            FROM News where Date BETWEEN '{from_date}' AND '{to_date}'
            ORDER BY Date DESC
            OFFSET (({page} - 1) * 20) ROWS  -- Page 1
            FETCH NEXT 20 ROWS ONLY;"""
        print(query)
        conn=create_connection()
        cursor=conn.cursor()
        cursor.execute(query)
        rows=cursor.fetchall()
        articles = [{"Nid": row[0], "Title": row[1],"Source":row[2],"Date":row[3],"Language":row[4],
                     "Nsid":row[5],"Content":row[6]} for row in rows]

        return articles
    except Exception as e:
        print("error",str(e))

def filter_news():
    try:
        data = request.get_json()  # Expect JSON body
        query = data.get("query", "").strip()
        from_date = data.get("from_date", "").strip()
        to_date = data.get("to_date", "").strip()
        category = data.get("category", "").strip()
        page=data.get("page")


        if category:
            category = f"{data['category']}"
        if from_date:
            from_date = datetime.fromisoformat(from_date)
            print(from_date)
        if to_date:
            to_date = datetime.fromisoformat(to_date)
            print(to_date)
        if from_date and to_date and from_date > to_date:
            return jsonify({"error": "'from_date' cannot be after 'to_date'", "articles": []}), 400

#-----------------------------------------------------------------------------------------------------------------------

        if category and from_date and to_date:
            print("1")
            articles = CategoryDateQuery(category, from_date, to_date,page)
        elif category:
            print("2")
            articles = CategoryQuery(category,page)
        elif from_date and to_date:
            print("3")
            articles=DateQuery(from_date,to_date,page)
        else:
            return jsonify({"error": "Category is required", "articles": []}), 400
        if query and articles:
            articles = get_top_relevant_articles(query, articles)

#-----------------------------------------------------------------------------------------------------------------------

        print(articles)
        return jsonify(articles)
    except Exception as e:
        return jsonify({"error": str(e), "articles": []}), 500