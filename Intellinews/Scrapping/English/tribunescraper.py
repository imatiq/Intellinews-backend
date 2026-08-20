import aiohttp
import asyncio
from bs4 import BeautifulSoup
from datetime import datetime

from Intellinews.Scrapping.Components.CheckIneternet import wait_for_internet
from Intellinews.Scrapping.Components.LastScrapedDate import Last_scraped_date
from Intellinews.Scrapping.Components.get_Links import get_links
from Intellinews.Scrapping.Components.Upload_in_db import Upload_to_db
from Intellinews.Scrapping.Components.NewsClassification import classify

base_url=""
cutoff_date = None
visited = set()

def is_valid(url):
    return url.startswith(base_url) and "/story/" in url

def parse_date(date_text):
    try:
        return datetime.strptime(date_text, "%B %d, %Y")
    except:
        return None

def extract_article_data(soup, url):
    try:
        # -------- TITLE --------
        title_tag = soup.find("h1")
        if not title_tag:
            return
        title_text = title_tag.get_text(strip=True)

        # -------- DATE --------
        date_text = None
        publish_date = None

        author_box = soup.find("div", class_="left-authorbox")
        if author_box:
            spans = author_box.find_all("span")
            for span in reversed(spans):
                content = span.get_text(strip=True)
                if "," in content:
                    date_text = content
                    parsed_date = parse_date(date_text)
                    if parsed_date:
                        # convert to datetime
                        publish_date = datetime.combine(parsed_date.date(), datetime.min.time())
                    break

        # Skip if invalid or before cutoff
        if not publish_date or publish_date < cutoff_date:
            return

        # -------- CONTENT --------
        story_text = soup.find("span", class_="story-text")
        if not story_text:
            return

        paragraphs = story_text.find_all("p")
        content = "\n".join(
            p.get_text(strip=True)
            for p in paragraphs
            if p.get_text(strip=True)
        )

        if not content.strip():
            return

        print(f"{title_text} | {date_text} | Express Tribune")

        matched_cats = classify(title_text)
        if matched_cats:
            Upload_to_db(title_text, publish_date, url, content, matched_cats, base_url, "English")

    except Exception as e:
        print(f"❌ Error extracting article: {e}")

async def scrape_page(session, url):
    try:
        async with session.get(url, timeout=10) as response:
            if response.status != 200:
                return set()

            html = await response.text()
            soup = BeautifulSoup(html, "html.parser")

            if is_valid(url):
                extract_article_data(soup, url)

            return get_links(soup, url, base_url)

    except Exception as e:
        print(f"⚠️ Error scraping {url}: {e}")
        return set()


async def tribune_crawl(start_url):
    global base_url,cutoff_date
    cutoff_date = Last_scraped_date(start_url)
    print("Start UTL: ",start_url,"| CUTTOFF DATE: ",cutoff_date)
    base_url=start_url
    await wait_for_internet()
    queue = [start_url]
    async with aiohttp.ClientSession() as session:
        while queue:
            url = queue.pop(0)
            if url in visited:
                continue
            visited.add(url)

            new_links = await scrape_page(session, url)
            queue.extend(new_links - visited)

            await asyncio.sleep(1)
