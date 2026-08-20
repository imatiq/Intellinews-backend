
from urllib.parse import urljoin

def get_links(soup, current_url,base_url):
    links = set()
    for a in soup.find_all("a", href=True):
        href = a['href']
        full_url = urljoin(current_url, href).split('#')[0]
        if full_url.startswith(base_url):
            links.add(full_url)
    return links
