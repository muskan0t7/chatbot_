from email.mime import text
import json
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

BASE_URL = "https://phoenixdigitaltech.net/"


def get_page(url):
    """Download a webpage and return its HTML."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.text
    except requests.RequestException as e:
        print(f"Error fetching {url}: {e}")
        return None


def extract_text(html):
    """Extract useful text from a webpage."""
    soup = BeautifulSoup(html, "html.parser")

    # Remove unwanted tags
    skip_words = [
    "home",
    "business services",
    "digital transformation",
    "cloud service",
    "solutions",
    "blogs",
    "careers",
    "contact us"
]
    
    for tag in soup(["script", "style", "noscript", "footer", "nav", "header"]):
        tag.decompose()
    lines = []

    # Extract headings
    # Keep only H1
    h1 = soup.find("h1")

    if h1:
        text = h1.get_text(" ", strip=True)
        if text and text not in lines:
            lines.append(text)

    # Extract paragraphs
    for para in soup.find_all("p"):
        text = para.get_text(" ", strip=True)

        if text.lower() in skip_words:
            continue

        if text and text not in lines:
            lines.append(text)

    # Extract list items
    for item in soup.find_all("li"):
        text = item.get_text(" ", strip=True)

        if text.lower() in skip_words:
            continue

        if text and text not in lines:
            lines.append(text)

    return "\n".join(lines)


def get_internal_links(html):
    """Find all useful internal links."""
    soup = BeautifulSoup(html, "html.parser")

    links = set()

    for a in soup.find_all("a", href=True):
        href = a.get("href")

        if not isinstance(href, str):
            continue

        full_url = urljoin(BASE_URL, href)

        if not full_url.startswith(BASE_URL):
            continue

        if "#" in full_url:
            continue

        if "cdn-cgi" in full_url:
            continue

        if "/blog" in full_url:
            continue

        links.add(full_url)

    return sorted(links)


def scrape_all_pages():
    """Scrape all important pages and store their data."""
    home_html = get_page(BASE_URL)

    if not home_html:
        return []

    links = get_internal_links(home_html)

    pages = []

    for link in links:
        print(f"Scraping: {link}")

        page_html = get_page(link)

        if not page_html:
            continue

        soup = BeautifulSoup(page_html, "html.parser")

        # Prefer H1 over HTML title
        h1 = soup.find("h1")

        if h1:
            title = h1.get_text(" ", strip=True)
        elif soup.title:
            title = soup.title.get_text(" ", strip=True)
        else:
            title = "No Title"

        content = extract_text(page_html)

        pages.append({
            "url": link,
            "title": title,
            "content": content
        })

    return pages


def save_json(data):
    """Save scraped data to JSON."""
    with open("website_data.json", "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)


def main():
    print("Starting website scraping...\n")

    pages = scrape_all_pages()

    save_json(pages)

    print(f"\nScraping completed successfully!")
    print(f"Total pages scraped: {len(pages)}")
    print("Data saved to website_data.json")


if __name__ == "__main__":
    main()