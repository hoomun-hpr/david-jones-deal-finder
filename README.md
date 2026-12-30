# David Jones Deal Finder v2 (True Savings & Market Check)

## What's New in v2
1. **Market Reality Check Badge on Every Item:** Automatically compares David Jones's clearance price against outside Australian retailers (`marketLowest`), flagging:
   - **✓ Real Outlier Deal:** Genuine deep clearance that beats other Australian stores.
   - **≈ Standard Market Sale:** A fake "exclusive" discount where everyone else is selling it for the exact same sale price (common with house brands or brand-wide seasonal sales).
   - **✕ Cheaper Elsewhere:** Items still cheaper at the brand's own outlet or competitors.
2. **1-Click Live Outside Check Buttons:** Every card has direct search links for **Google Shopping AU**, **THE ICONIC**, and **Myer AU** with the item name pre-filled so you can verify live prices in one click.
3. **Quick Hunt Presets & Shortlisting:** Filter instantly by *True Steals (Beats Market + 75% Off)*, *Beats Outside Retailers*, or *Under A$30*, star your favorites (`★`), and export your shortlist.

## Running Locally
1. Unzip and double-click **`index.html`**.
2. To refresh with live data + automated outside price checks:
```bash
pip install playwright
playwright install chromium
python scrape_dj.py
```
Then click **Load Live deals.json** inside `index.html`.
