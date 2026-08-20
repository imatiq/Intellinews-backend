import asyncio
import concurrent.futures
from transformers import pipeline
from Intellinews.Config.db_config import create_connection
from tqdm import tqdm

# ------------------------------------
# THREADPOOL FOR HEAVY WORK
# ------------------------------------
executor = concurrent.futures.ThreadPoolExecutor(max_workers=8)
# ------------------------------------
# LOAD SUMMARIZER ONCE
# ------------------------------------
summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
# ------------------------------------
# ASYNC SUMMARIZER
# ------------------------------------

async def async_summarize(text: str) -> str:
    if not text:
        return ""

    if len(text.split()) < 50:
        return text

    loop = asyncio.get_event_loop()
    try:
        result = await loop.run_in_executor(
            executor,
            lambda: summarizer(
                text,
                max_length=150,
                min_length=50,
                do_sample=False
            )
        )
        return result[0]["summary_text"]

    except Exception as e:
        print(f"   ⚠️ Summarization failed: {e}")
        return text   # fallback

# ------------------------------------
# FETCH ONLY NEWS WITHOUT SUMMARY
# ------------------------------------
def fetch_news_without_summary(conn):
    query = """
        SELECT Nid, Title, Content
        FROM News
        WHERE Content IS NOT NULL
          AND (Summary IS NULL OR LTRIM(RTRIM(Summary)) = '');
    """
    try:
        cursor = conn.cursor()
        cursor.execute(query)
        return cursor.fetchall()
    except Exception as e:
        print(f"❌ DB fetch error: {e}")
        return []

# ------------------------------------
# UPDATE SUMMARY
# ------------------------------------
def update_summary(conn, nid, summary):
    try:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE News SET Summary = ? WHERE Nid = ?;",
            (summary, nid)
        )
        conn.commit()
    except Exception as e:
        print(f"❌ DB update failed for NID {nid}: {e}")

# ------------------------------------
# PROCESS A SINGLE NEWS
# ------------------------------------
async def process_single_news(conn, nid, title, content):
    try:
        new_summary = await async_summarize(content)
        await update_summary(conn, nid, new_summary)
    except Exception as e:
        print(f"❌ Error processing NID {nid}: {e}")

# ------------------------------------
# MAIN ASYNC PIPELINE WITH PROGRESS BAR
# ------------------------------------
async def summarize_all_news_async():
    print("🔌 Connecting to SQL Server...")
    conn = create_connection()

    if conn is None:
        print("❌ DB connection failed.")
        return

    print("📥 Fetching news with missing summaries...")
    news_list = fetch_news_without_summary(conn)
    total = len(news_list)
    print(f"📌 Total News To Summarize: {total}\n")

    # Create tqdm progress bar
    progress = tqdm(total=total, desc="Summarizing", unit="news")

    async def wrapped_task(nid, title, content):
        """Wrap each task to update progress bar when done."""
        await process_single_news(conn, nid, title, content)
        progress.update(1)

    tasks = [
        wrapped_task(nid, title, content)
        for (nid, title, content) in news_list
    ]

    # Use return_exceptions=True to avoid crash
    results = await asyncio.gather(*tasks, return_exceptions=True)

    progress.close()

    # Optional: print exceptions
    for r in results:
        if isinstance(r, Exception):
            print(f"⚠️ Task exception: {r}")

    print("\n🎉 DONE! All possible summaries generated.")

# ------------------------------------
# RUN
# ------------------------------------
if __name__ == "__main__":
    asyncio.run(summarize_all_news_async())
