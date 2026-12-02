import json
import time
from collections import Counter

import requests
from bs4 import BeautifulSoup

BASE_URL = "https://quotes.toscrape.com"  # practice site, allowed to scrape
HEADERS = {"User-Agent": "student-learning-project (Python scraper)"}
DELAY = 1  # seconds to wait between requests (polite scraping)

# all CSS selectors in one place, so they are easy to fix if the site changes
QUOTE_BOX = "div.quote"
TEXT = "span.text"
AUTHOR = "small.author"
TAG = "a.tag"
NEXT_LINK = "li.next a"


def get_text(parent, selector):
    """Return the text of one element, or '' if it is missing."""
    element = parent.select_one(selector)
    if element is None:
        return ""
    return element.get_text(strip=True)


def fetch_page(url):
    """Download one page. Return HTML text, or None if the request fails."""
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()  # error for 404, 500 etc.
        return response.text
    except requests.exceptions.RequestException as error:
        print("Request failed:", error)
        return None


def parse_quotes(html):
    """Return (list of quotes on this page, URL of the next page or None)."""
    soup = BeautifulSoup(html, "html.parser")
    quotes = []
    for box in soup.select(QUOTE_BOX):
        quotes.append({
            "text": get_text(box, TEXT),
            "author": get_text(box, AUTHOR),
            "tags": [t.get_text(strip=True) for t in box.select(TAG)],
        })

    next_link = soup.select_one(NEXT_LINK)
    href = next_link.get("href") if next_link else None
    next_url = BASE_URL + href if href else None
    return quotes, next_url


def scrape_all():
    """Follow the Next link until the last page."""
    url = BASE_URL + "/"
    all_quotes = []
    page = 1

    while url:
        print("Fetching page", page)
        html = fetch_page(url)
        if html is None:
            break  # stop if a request fails
        quotes, url = parse_quotes(html)
        all_quotes.extend(quotes)
        page += 1
        time.sleep(DELAY)

    return all_quotes


def save_json(quotes, filename="quotes.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(quotes, f, indent=2, ensure_ascii=False)


def save_text(quotes, filename="quotes.txt"):
    with open(filename, "w", encoding="utf-8") as f:
        for i, q in enumerate(quotes, start=1):
            f.write(f"{i}. {q['text']}\n")
            f.write(f"   - {q['author']}\n")
            f.write(f"   Tags: {', '.join(q['tags'])}\n\n")


def print_report(quotes):
    if not quotes:
        print("No quotes were collected.")
        return

    authors = Counter(q["author"] for q in quotes)
    tags = Counter(tag for q in quotes for tag in q["tags"])

    print("\nTotal quotes:", len(quotes))
    author, count = authors.most_common(1)[0]
    print("Most quoted author:", author, f"({count} quotes)")
    if tags:
        tag, count = tags.most_common(1)[0]
        print("Most common tag:", tag, f"({count} times)")


if __name__ == "__main__":
    data = scrape_all()
    if data:
        save_json(data)
        save_text(data)
        print("Saved quotes.json and quotes.txt")
    print_report(data)
