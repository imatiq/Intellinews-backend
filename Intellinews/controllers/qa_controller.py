########################################################################################################################
import re
import numpy as np
from flask import request, jsonify
from difflib import SequenceMatcher
from Intellinews.Config.db_config import create_connection
from Intellinews.Utiles.ExtractKeyWords import (
    extract_english_keywords,
    clean_keywords
)
from Intellinews.Utiles.Extract_dates import extract_dates
from Intellinews.models.Load_models import summarizer
from Intellinews.models.Load_models import generator
from Intellinews.models.Load_models import embedding_model
# -------------------- MODELS --------------------

generator.tokenizer.pad_token = generator.tokenizer.eos_token

# -------------------- HELPERS --------------------

def clean_question(question: str) -> str:
    question = re.sub(r"\s+", " ", question.strip())
    return question[0].upper() + question[1:] if question else question


def fetch_related_news(keywords, dates=None, limit=10):
    if not keywords:
        return []

    like_clause = " AND ".join(
        f"(Title LIKE N'%{k}%' OR Content LIKE N'%{k}%')"
        for k in keywords
    )

    date_filter = ""
    if dates:
        if "from" in dates and "to" in dates:
            date_filter = (
                f" AND CAST(Date AS DATE) "
                f"BETWEEN '{dates['from']}' AND '{dates['to']}'"
            )
        elif "date" in dates:
            date_filter = f" AND CAST(Date AS DATE) = '{dates['date']}'"

    query = f"""
        SELECT TOP({limit}) Title, Content, Source
        FROM News
        WHERE {like_clause}
        {date_filter}
        ORDER BY Date DESC
    """

    print("📋 SQL Query:\n", query)

    conn = create_connection()
    cursor = conn.cursor()
    cursor.execute(query)
    rows = cursor.fetchall()
    conn.close()

    return [
        {"title": r[0], "content": r[1], "source": r[2]}
        for r in rows
    ]


def get_top_relevant_articles(query, articles, top_k=3):
    if not articles:
        return []

    query_emb = embedding_model.encode(
        query, convert_to_numpy=True
    )

    article_texts = [
        a["title"] + " " + a["content"]
        for a in articles
    ]

    article_embs = embedding_model.encode(
        article_texts, convert_to_numpy=True
    )

    scores = np.dot(article_embs, query_emb) / (
        np.linalg.norm(article_embs, axis=1)
        * np.linalg.norm(query_emb)
    )

    top_indices = np.argsort(scores)[::-1][:top_k]

    return [
        articles[i]
        for i in top_indices
        if scores[i] > 0.2
    ]


def similarity(a, b):
    return SequenceMatcher(None, a, b).ratio()


# -------------------- MAIN API --------------------

def ask_question():
    try:
        question = request.args.get("Query", "").strip()
        use_llm = request.args.get("useLLM", "true").lower() == "true"
        user_id = request.args.get("UserID")

        print(f"👤 UserID: {user_id} | useLLM: {use_llm}")

        if not question:
            return jsonify({"error": "Query parameter is required"}), 400

        question = clean_question(question)

        # 🔑 Keywords
        keywords = clean_keywords(
            extract_english_keywords(question)
        )
        print("🔑 Keywords:", keywords)

        # 📅 Dates
        dates = extract_dates(question)
        print("📅 Dates:", dates)

        # 📰 Fetch news
        all_articles = fetch_related_news(
            keywords, dates, limit=20
        )

        if not all_articles:
            return jsonify({
                "answer": "No news articles available in database.",
                "sources": [],
                "keywords": keywords
            })

        # 🔍 Semantic ranking
        relevant_articles = get_top_relevant_articles(
            question, all_articles, top_k=3
        )

        if not relevant_articles:
            return jsonify({
                "answer": "No related news found in the database.",
                "sources": [],
                "keywords": keywords
            })

        sources = list({
            a["source"] for a in relevant_articles
        })

        # 🧠 Combine content safely
        combined_text = " ".join(
            a["content"] for a in relevant_articles
        )[:2000]

        # 🚫 If LLM disabled → raw text

        if not use_llm:
            summary=summarizer(combined_text)
            return jsonify({
                "answer": summary,
                "sources": sources,
                "keywords": keywords
            })

        # 🤖 Prompt
        prompt = f"""
        You are a news assistant.
        Answer the question using ONLY the information below.
        Do not add assumptions or external knowledge.

        News Articles:
        {combined_text}
        
        Question:
        {question}
        
        Answer:
        """

        print("🧮 Generating answer...")

        output = generator(
            prompt,
            max_new_tokens=250,
            temperature=0.2,
            do_sample=False,
            num_return_sequences=1  # generate multiple outputs
        )
        def similarity(a, b):
            return SequenceMatcher(None, a, b).ratio()

        best_output = max(output, key=lambda x: similarity(question, x["generated_text"]))
        answer = best_output["generated_text"]
        print("✅ Answer Generated")

        return jsonify({
            "answer": answer,
            "sources": sources,
            "keywords": keywords
        })

    except Exception as e:
        print("⚠️ Error:", str(e))
        return jsonify({"error": str(e)}), 500
