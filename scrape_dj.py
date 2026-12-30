import json
import re
from playwright.sync_api import sync_playwright

CATEGORIES = {
    "Women": "https://www.davidjones.com/sale/women?sort=HIGH_TO_LOW&src=fh",
    "Men": "https://www.davidjones.com/sale/men?sort=HIGH_TO_LOW&src=fh",
    "Home": "https://www.davidjones.com/sale/home?sort=HIGH_TO_LOW&src=fh",
    "Beauty": "https://www.davidjones.com/sale/beauty?sort=HIGH_TO_LOW&src=fh",
    "Kids": "https://www.davidjones.com/sale/kids?sort=HIGH_TO_LOW&src=fh",
}


def parse_card(text: str, href: str, category: str):
    price_match = re.search(r"Price is now \$([\d,]+\.?\d*),\s*it was \$([\d,]+\.?\d*)", text)
    if not price_match:
        return None

    sale_price = float(price_match.group(1).replace(",", ""))
    was_price = float(price_match.group(2).replace(",", ""))
    if was_price <= 0 or sale_price >= was_price:
        return None

    # Exact discount percentage so > 50% is strict
    discount_pct = round((1 - sale_price / was_price) * 100, 1)

    lines = [l.strip() for l in text.splitlines() if l.strip()]
    skip_badges = {
        "new in",
        "online only",
        "limited time",
        "clearance",
        "reduced to clear",
        "bestseller",
        "best seller",
    }
    content_lines = [
        l for l in lines
        if l.lower() not in skip_badges and not l.startswith("Price is now")
    ]

    if len(content_lines) < 2:
        return None

    brand = content_lines[0]
    name = content_lines[1]
    extra_offer = next((l for l in lines if "EXTRA" in l.upper() and "OFF" in l.upper()), "")
    url = href if href.startswith("http") else f"https://www.davidjones.com{href}"

    return {
        "brand": brand,
        "name": name,
        "category": category,
        "sale_price": sale_price,
        "was_price": was_price,
        "discount_pct": discount_pct,
        "extra_offer": extra_offer,
        "url": url,
    }


def save_deals(deals):
    deals.sort(key=lambda x: x["was_price"], reverse=True)
    with open("deals.json", "w", encoding="utf-8") as f:
        json.dump(deals, f, indent=2)


def scrape_david_jones(min_discount=50, max_pages=None):
    deals = []
    seen_urls = set()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
        )

        for category, base_url in CATEGORIES.items():
            print(f"\nScanning David Jones: {category}...")
            page_num = 1
            cat_seen_urls = set()

            while True:
                if max_pages is not None and page_num > max_pages:
                    print(f"  Reached safety cap of {max_pages} pages for {category}.")
                    break

                separator = "&" if "?" in base_url else "?"
                url = f"{base_url}{separator}page={page_num}"

                try:
                    page.goto(url, wait_until="domcontentloaded", timeout=30000)
                    page.wait_for_timeout(3000)

                    articles = page.locator("article")
                    count = articles.count()
                    if count == 0:
                        print(f"  Page {page_num}: 0 cards found (end of category)")
                        break

                    new_on_page = 0
                    added_this_page = 0
                    for i in range(count):
                        card = articles.nth(i)
                        text = card.inner_text()
                        link_el = card.locator("a").first
                        href = link_el.get_attribute("href") if link_el.count() > 0 else ""
                        full_url = href if href.startswith("http") else f"https://www.davidjones.com{href}" if href else ""

                        # Track whether this page contains any unseen product URL at all
                        if full_url and full_url not in cat_seen_urls:
                            cat_seen_urls.add(full_url)
                            new_on_page += 1

                        item = parse_card(text, href or "", category)
                        if item and item["discount_pct"] > min_discount and item["url"] not in seen_urls:
                            seen_urls.add(item["url"])
                            deals.append(item)
                            added_this_page += 1

                    # Stop if the site silently repeated a previous page instead of returning 0 cards
                    if new_on_page == 0:
                        print(f"  Page {page_num}: no new products (reached end of {category})")
                        break

                    save_deals(deals)
                    print(f"  Page {page_num}: {count} scanned, {added_this_page} added (> {min_discount}% off) | Total: {len(deals)}")
                    page_num += 1
                except Exception as e:
                    print(f"  Error on {category} page {page_num}: {e}")
                    break

        browser.close()

    print(f"\nDone! Saved {len(deals)} deals (> {min_discount}% off) to deals.json")


if __name__ == "__main__":
    # max_pages=None crawls until the real last page of every category
    scrape_david_jones(min_discount=50, max_pages=None)