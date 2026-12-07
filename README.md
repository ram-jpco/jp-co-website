# JP & Co. Technologies website

This is the website for **JP & Co. Technologies**, live at https://www.jpandcotech.com. It is semantic HTML5, one hand-written stylesheet and one vanilla JavaScript file. There is no framework, no Tailwind, no npm and no build step. Every page is a complete HTML file, so search engines and AI assistants read all of the content straight from the page.

The design follows **Hero Wave Brand Guidelines v5.0** (30 November 2026). The guidelines and website brief are in `brand-source/v5/`.

## Structure

```
site/                        ← everything in here is published
├─ index.html                Home (cinematic hero with the wave video)
├─ services/index.html       Services hub
├─ services/<slug>/          One page per service
├─ approach/index.html       Approach
├─ about/index.html          About
├─ contact/index.html        Contact (Google Apps Script enquiry form)
├─ privacy/, terms/          Privacy Policy and Terms of Service
├─ 404.html                  Not-found page (noindex)
├─ css/styles.css            All styles: v5 light tokens and components
├─ js/main.js                Header, mobile menu, hero video, pause control, contact form, footer year
├─ fonts/                    Self-hosted Inter + Playfair Display (font-display: swap)
├─ assets/hero/              Original wave video (MP4), poster (PNG master + WebP copy)
├─ assets/brand/             Logo lockups (on light, on dark) and gold monogram
├─ llms.txt, sitemap.md, llm/   Markdown versions of every page for AI assistants
├─ robots.txt, sitemap.xml, CNAME, favicons, og-image
brand-source/                Approved originals and the v5 brand kit (not published)
docs/ASSETS.md               How the logo and hero files were derived
.github/workflows/deploy.yml Publishes /site to GitHub Pages on every push to main
```

## Colours

- The site uses the v5 light theme only. Colours are native CSS custom properties at the top of `css/styles.css` (`--bg`, `--surface`, `--raised`, `--text`, `--muted`, `--border`, `--control-border`, `--accent`, `--gold`, `--cta`, `--cta-text`, `--focus`), with values from the v5 token table.
- The hero and the footer use the brand midnight navy, as the guidelines recommend.
- Small gold text on light backgrounds uses `--accent` (`#876022`), never the decorative gold.
- The v5 dark-theme values are in the brand brief (`brand-source/v5/`) if a dark theme is wanted later.

## Hero video

- The hero uses the original `JP_Co_Smooth_Hero_Wave_1080p.mp4` (unchanged, 12 s loop, no audio) over the original poster. The poster is always rendered first; the PNG master is the fallback and a WebP copy is offered to browsers that support it.
- `main.js` attaches the video source only when motion is allowed: no `prefers-reduced-motion: reduce`, a screen at least 768 px wide, and no data-saver flag. Otherwise the static poster stays.
- The video pauses when the hero is off screen or the tab is hidden. The **Pause/Play background animation** button (bottom right of the hero) stops it until the visitor resumes; it only appears when the video can play.
- Inner pages use the same poster as a static header image. No wave is redrawn, recoloured or animated in code.

## Editing content

- **Header and footer are repeated in every page.** If you change navigation or contact details, make the same edit in every HTML file (find-and-replace across `site/`).
- **Each page's `<head>` has its own SEO tags and JSON-LD.** If you edit an FAQ answer or service text, make the same edit in that page's JSON-LD and in its Markdown file under `site/llm/pages/`.
- **Styling** uses readable component classes (`.section`, `.card`, `.btn-primary`, `.faq`, `.facts` and so on) defined in `css/styles.css`.
- **Keep internal links ending in `/`** (for example `/services/`) to avoid a redirect on GitHub Pages. After adding or removing a page, update `sitemap.xml`, `sitemap.md` and `llms.txt`.

## Contact form

The form posts to **Google Apps Script** (source in `docs/contact-form.gs`, deployed as a web app under the info@jpandcotech.com Google account), which emails each enquiry to info@jpandcotech.com. `main.js` validates the fields, shows errors next to each field and in a summary, and shows "received" only after Google Apps Script confirms the send. Without JavaScript the form still posts directly to Google Apps Script. To switch services, change `data-endpoint` and `action` on the `<form>` in `site/contact/index.html`.

## Preview and deploy

Run a local server from the `site` folder (pages use root paths such as `/css/styles.css`):

```bash
cd site
python3 -m http.server 8000   # then open http://localhost:8000
```

Every push to `main` publishes `site/` through GitHub Actions. The custom domain `www.jpandcotech.com` is set in **Settings → Pages**. Because paths start at `/`, the site expects to be served from the domain root, which is how it is hosted.

## Launch checklist

- [x] Semantic HTML, one `<h1>` per page, skip link, visible focus rings, labelled form fields with inline errors
- [x] v5 light theme with CSS custom properties
- [x] Hero video with poster fallback, reduced-motion and data-saver handling, pause control, offscreen pause
- [x] Responsive at 1440, 1024, 820, 390 and 320 px with no horizontal scroll
- [x] Unique titles, descriptions, canonical URLs, JSON-LD, sitemap.xml, robots.txt, llms.txt
- [ ] Approved transparent/vector logo masters (the current lockups are trimmed rasters from the approved banner)
- [ ] Confirm the legal company name before printing it anywhere as a registered entity
- [ ] Turn on **Enforce HTTPS** in Settings → Pages (if not already on)
