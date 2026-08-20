import asyncio
import concurrent.futures
from tqdm.asyncio import tqdm_asyncio
from Intellinews.Scrapping.Components.NewsClassification import classify
from Intellinews.Config.db_config import create_connection

# ------------------------------------
# THREADPOOL FOR HEAVY WORK
# ------------------------------------
executor = concurrent.futures.ThreadPoolExecutor(max_workers=2)

# ------------------------------------
# CLASSIFICATION ASYNC
# ------------------------------------
async def async_classify(title: str):
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(executor, lambda: classify(title))

# ------------------------------------
# FETCH NEWS (SYNC)
# ------------------------------------
def fetch_pending_news(conn):
    query = """
        SELECT N.Nid, N.Title, N.Content,
               (SELECT COUNT(*) FROM NewsCategory NC WHERE NC.Nid = N.Nid) AS CatCount
        FROM News N
        WHERE N.Content IS NOT NULL;
    """
    cursor = conn.cursor()
    cursor.execute(query)
    return cursor.fetchall()

# ------------------------------------
# INSERT CATEGORY
# ------------------------------------
def insert_news_category(conn, nid, cid):
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO NewsCategory (Nid, Cid) VALUES (?, ?);",
        (nid, cid)
    )
    conn.commit()

# ------------------------------------
# PROCESS A SINGLE NEWS ASYNC
# ------------------------------------
async def process_single_news(conn, nid, title, cat_count):
    if cat_count > 0:
        # Already classified → skip
        return None

    # ---- CLASSIFICATION ----
    cids = await async_classify(title)
    if not cids:
        cids = [45]  # default category

    for cid in cids:
        insert_news_category(conn, nid, cid)

    return nid  # for progress tracking

# ------------------------------------
# MAIN ASYNC PIPELINE WITH PROGRESS
# ------------------------------------
async def process_uncategorized_news_async():
    print("🔌 Connecting to SQL Server...")
    conn = create_connection()
    if conn is None:
        print("❌ DB connection failed.")
        return

    print("📥 Fetching news list...")
    news_list = fetch_pending_news(conn)
    uncategorized = [row for row in news_list if row[3] == 0]  # only uncategorized
    total_news = len(uncategorized)
    print(f"📌 Total Uncategorized News Found: {total_news}\n")

    tasks = [
        process_single_news(conn, nid, title, cat_count)
        for nid, title, content, cat_count in uncategorized
    ]

    if total_news == 0:
        print("✅ No uncategorized news found. Exiting.")
        return

    print("⚡ Starting classification...")
    for _ in tqdm_asyncio.as_completed(tasks, total=total_news):
        await _

    print("\n🎉 DONE! Classification completed.")

# ------------------------------------
# RUN
# ------------------------------------
if __name__ == "__main__":
    asyncio.run(process_uncategorized_news_async())
