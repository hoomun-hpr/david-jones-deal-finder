from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    page = b.new_page(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    )
    page.goto("https://www.davidjones.com/sale/clearance", wait_until="domcontentloaded", timeout=30000)
    page.wait_for_timeout(5000)

    samples = page.evaluate("""() => {
        const els = Array.from(document.querySelectorAll('a, div, article, li')).filter(el => {
            const t = el.innerText || '';
            return (t.includes('You save') || t.includes('was $') || t.includes('NOW $')) && t.length < 300;
        });
        return els.slice(0, 5).map(el => ({
            tag: el.tagName,
            cls: el.className,
            text: el.innerText.split('\\n').join(' | ')
        }));
    }""")

    print("FOUND:", len(samples))
    for s in samples:
        print(s)
    b.close()
