import aiohttp
import asyncio
from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning
from datetime import datetime
import warnings
from Intellinews.Scrapping.Components.CheckIneternet import wait_for_internet
from Intellinews.Scrapping.Components.LastScrapedDate import Last_scraped_date
from Intellinews.Scrapping.Urdu.DailyAusaf import visited
from Intellinews.Scrapping.Components.NewsClassification import classify
from Intellinews.Scrapping.Components.Upload_in_db import Upload_to_db
from Intellinews.Scrapping.Components.get_Links import get_links

warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)

base_url = ""
cutoff_date: None
visited=set()

def is_valid(url: str) -> bool:
    return url.startswith(base_url) and "/latest/" in url

def parse_date(date_text: str):
    try:
        return datetime.strptime(date_text.strip(), "%B %d, %Y")
    except Exception:
        return None

def extract_article_data(soup: BeautifulSoup, url: str):
    try:
        # Title
        title_tag = soup.select_one("div.heading_H > h1")
        if not title_tag:
            return
        title_text = title_tag.get_text(strip=True)

        date_tag = soup.select_one("p.post-date-time")
        date_text = date_tag.get_text(strip=True) if date_tag else None

        publish_date = parse_date(date_text) if date_text else None


        if not publish_date or publish_date < cutoff_date:
            return

        paragraphs = soup.select("div.content-area p")
        content = "\n".join(
            p.get_text(strip=True)
            for p in paragraphs
            if p.get_text(strip=True)
        )

        if not content:
            return

        print(f"📰 {title_text} | {date_text} | geotv")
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
        print(f"❌ Error extracting article from {url}: {e}")

async def scrape_page(session: aiohttp.ClientSession, url: str):
    """Fetch and parse a single page."""
    try:
        async with session.get(url, timeout=15) as response:
            if response.status != 200:
                return set()

            content_type = response.headers.get("Content-Type", "")
            if "xml" in content_type.lower():
                print(f"⚠️ Skipping XML page: {url}")
                return set()

            html = await response.text()
            soup = BeautifulSoup(html, "html.parser")

            if is_valid(url):
                extract_article_data(soup, url)

            return get_links(soup, url, base_url)

    except Exception as e:
        print(f"⚠️ Error scraping {url}: {e}")
        return set()


async def geo_crawl(start_url: str):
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

