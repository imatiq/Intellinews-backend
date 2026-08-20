import aiohttp
import asyncio
from bs4 import BeautifulSoup
from datetime import datetime

from Intellinews.Scrapping.Components.CheckIneternet import wait_for_internet
from Intellinews.Scrapping.Components.NewsClassification import classify
from Intellinews.Scrapping.Components.Upload_in_db import Upload_to_db
from Intellinews.Scrapping.Components.get_Links import  get_links
from Intellinews.Scrapping.Components.LastScrapedDate import Last_scraped_date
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
        title_tag = soup.find("h1", class_="post-title")
        if not title_tag:
            return
        title_text = title_tag.get_text(strip=True)
        print(f"📰 {title_text}")

        skip_keywords = [
            "Art Corner", "Poet's Corner", "Story time", "Quiz", "Spotlight", "Mailbox",
            "The weekly weird", "Young World", "Contact Us", "Career Opportunity", "Cartoon"
        ]
        if any(kw.lower() in title_text.lower() for kw in skip_keywords):
            return

        date_tag = soup.find("span", class_="date meta-item tie-icon")
        date_text = date_tag.get_text(strip=True) if date_tag else None
        publish_date = parse_date(date_text) if date_text else None
        if not publish_date or publish_date < cutoff_date:
            return

        content_parts = []
        entry_div = soup.find("div", class_="entry-content")
        if entry_div:
            paragraphs = entry_div.find_all("p")
            entry_text = "\n".join([p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True)])
            content_parts.append(entry_text)

        markdown_div = soup.find("div", class_="markdown")
        if markdown_div:
            paragraphs = markdown_div.find_all("p")
            markdown_text = "\n".join([p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True)])
            content_parts.append(markdown_text)

        full_content = "\n\n".join(content_parts)
        print(title_text)
        classify(title_text)
        matched_cats = classify(title_text)


        if matched_cats:
            summary = summarizer(full_content)
            Upload_to_db(title_text, publish_date, url, full_content, matched_cats, base_url, 'English',summary)

    except Exception as e:
        print(f"❌ Error extracting article: {e}")

async def scrape_page(session, url):
    print(f"🔍 Scraping: {url}")
    try:
        async with session.get(url, timeout=10) as response:
            if response.status != 200:
                return set()
            html = await response.text()
            soup = BeautifulSoup(html, "html.parser")

            if is_valid(url):
                extract_article_data(soup, url)

            return get_links(soup, url)
    except Exception as e:
        print(f"⚠️ Error scraping {url}: {e}")
        return set()

async def pamir_crawl(start_url):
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