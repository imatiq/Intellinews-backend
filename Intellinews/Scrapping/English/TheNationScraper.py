import aiohttp
import asyncio
from bs4 import BeautifulSoup
from datetime import datetime

from Intellinews.Scrapping.Components.CheckIneternet import wait_for_internet
from Intellinews.Scrapping.Components.LastScrapedDate import Last_scraped_date
from Intellinews.Scrapping.Components.get_Links import get_links
from Intellinews.Scrapping.Components.Upload_in_db import Upload_to_db
from Intellinews.Scrapping.Components.NewsClassification import classify
from Intellinews.models.Load_models import summarizer

base_url=""
cutoff_date = None

visited=set()
def is_valid(url):
    return url.startswith(base_url)

def parse_date(date_text):
    try:
        return datetime.strptime(date_text, "%B %d, %Y")
    except:
        return None

def extract_article_data(soup, url):
    try:
        # 📰 Extract title
        title_tag = soup.find("h1", class_="jeg_post_title")
        if not title_tag:
            print(f"⚠️ No title found at {url}")
            return
        title_text = title_tag.get_text(strip=True)

        # 📅 Extract publish date (handle multiple classes properly)
        date_tag = soup.find("div", class_=["jeg_meta_date", "jeg_meta_date_dp"])
        date_text = date_tag.get_text(strip=True) if date_tag else None
        publish_date = parse_date(date_text) if date_text else None

        # Skip old or missing dates
        if not publish_date or publish_date < cutoff_date:
            print(f"⏭️ Skipping old article: {title_text}")
            return

        # 🧾 Extract content (handle multiple possible classes)
        content_div = (
            soup.find("div", class_=["content-inner", "news-detail-content-class"])
            or soup.find("div", class_="content-inner")
        )
        if not content_div:
            print(f"⚠️ No content section found at {url}")
            return

        # 🧩 Extract paragraphs cleanly
        paragraphs = content_div.find_all("p")
        content = "\n".join(
            [p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True)]
        )

        # Ensure non-empty content
        if not content.strip():
            print(f"⚠️ Empty content in {url}")
            return

        # 🧠 Classify and upload
        print(f"✅ {title_text} | {date_text} | nation")
        matched_cats = classify(title_text)
        if matched_cats:

            Upload_to_db(
                title_text,
                publish_date,
                url,
                content,
                matched_cats,
                base_url,
                "English",
            )

    except Exception as e:
        print(f"❌ Error extracting article ({url}): {type(e).__name__} - {e}")



async def scrape_page(session, url):
    try:
        async with session.get(url, timeout=10) as response:
            if response.status != 200:
                return set()
            html = await response.text()
            soup = BeautifulSoup(html, 'html.parser')

            if is_valid(url):
                extract_article_data(soup, url)

            return get_links(soup, url,base_url)
    except Exception as e:
        print(f"⚠️ Error scraping {url}: {e}")
        return set()


async def the_nation_crawl(start_url):
    global base_url,cutoff_date
    cutoff_date = Last_scraped_date(start_url)
    print("Start UTL: ",start_url,"| CUTTOFF DATE: ",cutoff_date)
    base_url=start_url
    await wait_for_internet()
    queue = [start_url]

    async with aiohttp.ClientSession() as session:
        while queue:
            await wait_for_internet()
            url = queue.pop(0)
            if url in visited:
                continue
            visited.add(url)

            new_links = await scrape_page(session, url)
            queue.extend(new_links - visited)

            await asyncio.sleep(1)

