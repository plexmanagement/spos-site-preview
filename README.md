# Silent Partner OS — marketing site (PREVIEW)

**Preview only.** Not a production site: every page is `noindex,nofollow`, `robots.txt` disallows all, and every form runs in
PREVIEW MODE (validates, shows its confirmation, **sends nothing**) until an endpoint is set in `source/src/site_config.py`.
All product screens show labelled SAMPLE DATA for a fictional venue. Pink dashed boxes are placeholders awaiting approval.

- Live preview: https://plexmanagement.github.io/spos-site-preview/
- Brand: the real Silent Partner OS brand (tokens, DM Sans, mark) read from the app's public `/static/brand/` assets; see `source/static/brand/`.
- Static HTML/CSS/vanilla JS, no framework. Generator: `source/src/build.py`.
- Draft pricing page (`/pricing/`) is intentionally **not linked** and not in the sitemap.
