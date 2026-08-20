import asyncio
import schedule
import time
from datetime import datetime
from urllib.parse import urlparse

# ------------------------- Imports -------------------------
from Intellinews.Scrapping.Components.CheckIneternet import wait_for_internet
from Intellinews.Config.db_config import create_connection

# ------------------------- Scrapers -------------------------
from Intellinews.Scrapping.English.TheNationScraper import the_nation_crawl
from Intellinews.Scrapping.English.GeoNewsScraper import geo_crawl
# from Intellinews.Scrapping.English.DownNewsScrapper import dawn_crawl
from Intellinews.Scrapping.English.tribunescraper import tribune_crawl
from Intellinews.Scrapping.English.PmairTimesScraper import pamir_crawl
from Intellinews.Scrapping.Urdu.jung import jung_crawl
from Intellinews.Scrapping.Urdu.Express import express_crawl
from Intellinews.Scrapping.Urdu.DailyAusaf import ausaf_crawl

# ------------------------- Helper Logging -------------------------
def log(msg):
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}")

SCRAPERS = {
    "nation.com.pk": the_nation_crawl,
    "geo.tv": geo_crawl,
    # "dawn.com": dawn_crawl,
    "tribune.com.pk": tribune_crawl,
    "pamirtimes.net": pamir_crawl,
    "jang.com.pk": jung_crawl,
    "express.pk": express_crawl,
    "dailyausaf.com": ausaf_crawl,
}

# ------------------------- Fetch URLs -------------------------
def fetch_active_urls():
    conn = create_connection()
    if not conn:
        log("❌ Failed to connect to database.")
        return []

    cursor = conn.cursor()
    cursor.execute("SELECT Link FROM NewsSites WHERE IsActive = 1")
    rows = cursor.fetchall()
    urls = [row.Link for row in rows]
    conn.close()

    log(f"✅ Loaded {len(urls)} active URLs from DB.")
    return urls

# ------------------------- Domain Extractor -------------------------
def get_domain(url):
    return urlparse(url).netloc.replace("www.", "")

# ------------------------- Async Scraping Runner -------------------------
async def run_all_scrapers():
    await wait_for_internet()
    urls = fetch_active_urls()
    if not urls:
        log("⚠️ No active news URLs found in DB.")
        return

    tasks = []

    for url in urls:
        domain = get_domain(url)
        scraper = SCRAPERS.get(domain)

        if scraper:
            log(f"🕷️ Starting crawler for {domain} (no timeout)")

            async def run_scraper(scraper_func=scraper, u=url, d=domain):
                try:
                    await scraper_func(u)
                    log(f"✅ {d} finished successfully")
                except Exception as e:
                    log(f"❌ Error in {d}: {e}")

            tasks.append(asyncio.create_task(run_scraper()))
        else:
            log(f"⚠️ No scraper available for domain: {domain}")

    if tasks:
        await asyncio.gather(*tasks, return_exceptions=True)

    log("🎯 All crawlers finished.")

def run_scrapers():
    asyncio.run(run_all_scrapers())

# ------------------------- Scheduler -------------------------
def schedule_scrapers():
    log("⏳ Scraping will start in 1 minute and repeat every 5 minutes.")
    schedule.every(24).hours.do(run_scrapers)

    while True:
        schedule.run_pending()
        time.sleep(60)
