"""Silent Partner OS marketing site: the ONE place for third-party IDs and endpoints.

NOTHING is sent and NOTHING fires while these are blank. Blank values produce no <script> tags and no network
calls; every page only carries an inert JSON config (<script id="sp-config" type="application/json">) that the
site's JavaScript reads.

PREVIEW = True  -> every page gets <meta name="robots" content="noindex,nofollow">, a visible preview ribbon, and
                   robots.txt disallows everything. Flip to False only at launch, on the production domain.

Go-live order (do not do this until Dylan approves where leads land AND the privacy policy is attorney-reviewed):
  1. Fill in SITE_URL with the production domain (canonical / OG / sitemap URLs are built from it).
  2. Fill in the CRM / endpoint values below.
  3. python3 src/build.py   (regenerates /site)
  4. Commit and deploy.

Placeholders only, not real IDs:
  HUBSPOT_PORTAL_ID  = '12345678'            # HubSpot > Settings > Account > Account ID
  HUBSPOT_REGION     = 'na1'
  HUBSPOT_FORM_GUIDS = {'trial-signup': '<guid>', 'demo-request': '<guid>', ...}
  GA4_MEASUREMENT_ID = 'G-XXXXXXXXXX'
  GTM_CONTAINER_ID   = 'GTM-XXXXXXX'         # use GTM or GA4, not both
  DEMO_CALENDAR_URL  = 'https://<your calendar tool>/<booking page>'   # embedded in an iframe on /demo/
"""

PREVIEW = True

# Public base URL of the PREVIEW (GitHub Pages). Replace with the production domain at launch.
SITE_URL = 'https://plexmanagement.github.io/spos-site-preview/'

# Trial signup wizard (/start/). Receives JSON: {fields..., form_id, utm_*, landing_page, referrer, submitted_at}.
# Could be a HubSpot form-submission URL, a Zapier/Make webhook, or a future SPOS intake API.
SPOS_ONBOARDING_ENDPOINT = ''

# All other lead forms (demo, lead magnets, quiz, partners). Same JSON shape. Blank = preview mode.
LEAD_FORM_ENDPOINT = ''

# HubSpot (recommended CRM). If PORTAL_ID + a GUID for a form_id are set, that form posts to HubSpot's
# Forms API v3 instead of the endpoints above.
HUBSPOT_PORTAL_ID = ''
HUBSPOT_REGION = ''
HUBSPOT_FORM_GUIDS = {}   # keys: trial-signup, demo-request, scorecard-template, leakage-calculator, health-check, partner-interest, newsletter

GA4_MEASUREMENT_ID = ''
GTM_CONTAINER_ID = ''

# Demo booking calendar (any scheduling tool's embeddable booking URL). Blank = a visible placeholder box.
DEMO_CALENDAR_URL = ''

# Support / contact address shown on the site. Blank = visible placeholder.
CONTACT_EMAIL = ''


def config_json():
    import json
    return json.dumps({'preview': PREVIEW, 'onboardingEndpoint': SPOS_ONBOARDING_ENDPOINT, 'leadEndpoint': LEAD_FORM_ENDPOINT,
                       'hubspotPortalId': HUBSPOT_PORTAL_ID, 'hubspotRegion': HUBSPOT_REGION, 'hubspotFormGuids': HUBSPOT_FORM_GUIDS,
                       'ga4Id': GA4_MEASUREMENT_ID, 'gtmId': GTM_CONTAINER_ID, 'demoCalendarUrl': DEMO_CALENDAR_URL},
                      separators=(',', ':'))


def head_html():
    """Inert config always; tracking tags only when the matching ID is filled in."""
    out = ('<!-- Endpoints, CRM and analytics IDs live in src/site_config.py. Blank = PREVIEW MODE: nothing loads, nothing is sent. -->'
           f'<script id="sp-config" type="application/json">{config_json()}</script>'
           '<script>window.dataLayer=window.dataLayer||[];</script>')
    if GTM_CONTAINER_ID:
        out += (f"<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s);"
                f"j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM_CONTAINER_ID}');</script>")
    elif GA4_MEASUREMENT_ID:
        out += (f'<script async src="https://www.googletagmanager.com/gtag/js?id={GA4_MEASUREMENT_ID}"></script>'
                f"<script>function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','{GA4_MEASUREMENT_ID}');</script>")
    if HUBSPOT_PORTAL_ID:
        out += f'<script id="hs-script-loader" async defer src="https://js.hs-scripts.com/{HUBSPOT_PORTAL_ID}.js"></script>'
    return out
