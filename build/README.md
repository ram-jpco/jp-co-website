# Build tools (not published)

GitHub Pages publishes only `site/`. This folder holds the generator and content sources.

- `content/*.md` — page copy (home, about, services, approach, contact, privacy, terms, guides)
- `gen_v5.py` — rebuilds all HTML pages from `content/` (head/JSON-LD is copied from the existing page, so new pages need a seeded head first: see `seed_heads.py`)
- `growth_content.py` — packages, time zones, package FAQ
- `product_art.py` — SVG illustrations for the client-work cards
- `home_schema.py` — rebuilds homepage FAQPage + services JSON-LD from `content/home.md` (run after `gen_v5.py`)
- `styles-body.css` — source copy of the CSS body (site/css/styles.css is the live file; edit both)

Rebuild: `python3 build/gen_v5.py && python3 build/home_schema.py && python3 build/sync_faq_schema.py site` (the last step makes every FAQPage schema match the FAQs visible on the page), then check `site/llm/pages/*.md` and `site/llms.txt` by hand.
