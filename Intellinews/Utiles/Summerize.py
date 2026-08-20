from Intellinews.Config.db_config import create_connection
from Intellinews.models.Load_models import summarizer

# -----------------------------------
# INIT SUMMARIZER
# -----------------------------------
def generate_summary(text: str) -> str:
    if not text:
        return ""
    if len(text.split()) < 50:
        return text

    try:
        res = summarizer(text, max_length=150, min_length=50, do_sample=False)
        return res[0]['summary_text']
    except:
        return text


# -----------------------------------
# FETCH NEWS WITH EMPTY SUMMARY
# -----------------------------------
def fetch_unsummarized_news(conn):
    query = """
        SELECT Nid, Content
        FROM News
        WHERE (Summary IS NULL OR Summary = '')
          AND Content IS NOT NULL;
    """
    cursor = conn.cursor()
    cursor.execute(query)
    return cursor.fetchall()


# -----------------------------------
# UPDATE SUMMARY
# -----------------------------------
def update_summary(conn, nid, summary):
    q = "UPDATE News SET Summary = ? WHERE Nid = ?;"
    cursor = conn.cursor()
    cursor.execute(q, (summary, nid))
    conn.commit()


# -----------------------------------
# MAIN SCRIPT
# -----------------------------------
def summarize_news():
    print("🔌 Connecting to SQL Server...")
    conn = create_connection()
    if conn is None:
        print("❌ Database connection failed.")
        return

    print("📥 Fetching unsummarized news...")
    news_list = fetch_unsummarized_news(conn)
    print(f"📌 Unsummarized News Count: {len(news_list)}\n")

    for nid, content in news_list:
        print(f"➡ Summarizing News ID: {nid}")

        summary = generate_summary(content)
        update_summary(conn, nid, summary)

        print("   ✔ Summary saved.\n")

    print("\n🎉 DONE! Summarization Completed.")


if __name__ == "__main__":
    summarize_news()
