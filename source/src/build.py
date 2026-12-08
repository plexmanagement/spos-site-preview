#!/usr/bin/env python3
"""Static generator for the Silent Partner OS marketing site.  python3 src/build.py  ->  writes /workspace/spos-site/site/
Edit this file / content.py / brand.py, never the generated HTML."""
import html, json, os, shutil, sys
from urllib.parse import urljoin
sys.path.insert(0, os.path.dirname(__file__))
import site_config as SC
import brand as B
import content as C

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'site')
STATIC = os.path.join(ROOT, 'static')
esc = html.escape
PAGES = []          # (path, title, in_sitemap)
BRAND = 'Silent Partner OS'
VER = '20261208'

def url(path):
    return urljoin(SC.SITE_URL, path)

# ------------------------------------------------------------------ atoms
def btn(href, text, kind='p', cta='', track='cta_click', cls='', arrow=False):
    a = B.ico('arrow') if arrow else ''
    return f'<a class="btn btn-{kind} {cls}" href="{href}" data-track="{track}" data-cta="{cta}">{text}{a}</a>'

def trial(cta, text='Start free trial', kind='p', cls=''):
    return btn('@/start/', text, kind, cta, cls=cls, arrow=True)

def demo(cta, text='Book a demo', kind='g', cls=''):
    return btn('@/demo/', text, kind, cta, cls=cls)

def chip(kind):
    return f'<span class="chip chip-{kind}">{C.LIVE_LABEL if kind == "live" else C.SOON_LABEL}</span>'

def ph(text, inline=False):
    return f'<span class="ph-i">[{text}]</span>' if inline else f'<div class="ph">{text}</div>'

def sec_head(eyebrow, h2, lede='', center=False, hid=''):
    c = ' center' if center else ''
    i = f' id="{hid}"' if hid else ''
    l = f'<p class="lede{c}">{lede}</p>' if lede else ''
    return f'<div class="sec-h{c}"><p class="eyebrow">{eyebrow}</p><h2{i}>{h2}</h2>{l}</div>'

def faq_html(items, title='Questions owners ask', eyebrow='FAQ', dark=False):
    qs = ''.join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q, a in items)
    return (f'<section class="sec{" paper" if not dark else ""}" aria-labelledby="faq-h"><div class="wrap">'
            f'{sec_head(eyebrow, title, hid="faq-h")}<div class="faq">{qs}</div></div></section>')

def faq_ld(items):
    return {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items]}

def final_cta(cta, h='See last night <span class="hl">without being there.</span>',
              lede='Start a 14-day free trial on your own Toast data, or book a short walkthrough with our team.'):
    return (f'<section class="final" aria-labelledby="fc-h"><div class="wrap narrow"><h2 id="fc-h">{h}</h2><p class="lede">{lede}</p>'
            f'<div class="cta-row">{trial(cta + "_final_trial")}{demo(cta + "_final_demo")}</div>'
            '<p class="micro">14-day free trial · No card to start · Our setup team helps you connect</p></div></section>')

def hidden_fields():
    keys = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content', 'utm_term', 'gclid', 'fbclid', 'msclkid', 'ref',
            'first_utm_source', 'first_utm_campaign', 'landing_page', 'referrer', 'page_url']
    hp = '<div class="hp" aria-hidden="true"><label>Company website<input type="text" name="company_website" tabindex="-1" autocomplete="off"></label></div>'
    return ''.join(f'<input type="hidden" name="{k}" value="">' for k in keys) + hp

def field(id_, name, label, type_='text', req=True, ac='', full=False, hint='', err='This field is required', opt=False, extra=''):
    o = ' <span class="opt">(optional)</span>' if opt else ''
    r = ' required' if req else ''
    a = f' autocomplete="{ac}"' if ac else ''
    h = f'<span class="hint" id="{id_}-h">{hint}</span>' if hint else ''
    return (f'<div class="field{" full" if full else ""}"><label for="{id_}">{label}{o}</label>'
            f'<input id="{id_}" name="{name}" type="{type_}"{r}{a}{extra} aria-describedby="{id_}-e{" " + id_ + "-h" if hint else ""}">{h}'
            f'<span class="err" id="{id_}-e" role="alert">{err}</span></div>')

def select(id_, name, label, opts, req=True, full=True, ph_='Select one'):
    o = ''.join(f'<option value="{esc(x)}">{esc(x)}</option>' for x in opts)
    return (f'<div class="field{" full" if full else ""}"><label for="{id_}">{label}</label><select id="{id_}" name="{name}"{" required" if req else ""} aria-describedby="{id_}-e">'
            f'<option value="">{ph_}</option>{o}</select><span class="err" id="{id_}-e" role="alert">Please choose one</span></div>')

def consent(id_):
    return (f'<div class="field full"><label class="consent"><input type="checkbox" id="{id_}" name="consent" required> '
            '<span>I agree to be contacted about Silent Partner OS and accept the <a href="@/privacy/">privacy policy</a>. Unsubscribe anytime.</span></label>'
            '<span class="err" role="alert">Please tick the box so we can reply.</span></div>')

def ok_panel(id_, title, body):
    return (f'<div class="ok-panel form-card" id="{id_}" hidden><h3>{B.ico("check")}{title}</h3><p>{body}</p>'
            '<span class="pv-note" data-pv>PREVIEW MODE — nothing was sent. This form goes live when an endpoint is set in src/site_config.py.</span></div>')

def lead_form(form_id, button, fields_html, ok_title, ok_body, note=''):
    n = f'<p class="micro" style="color:var(--muted)">{note}</p>' if note else ''
    return (f'<form class="form-card" data-lead-form="{form_id}" data-ok="ok-{form_id}" novalidate>'
            f'<p class="form-sum" role="alert" hidden></p><div class="fgrid">{fields_html}</div>{hidden_fields()}'
            f'<div style="margin-top:18px"><button class="btn btn-p" type="submit">{button}{B.ico("arrow")}</button></div>{n}</form>'
            + ok_panel(f'ok-{form_id}', ok_title, ok_body))

# ------------------------------------------------------------------ shell
NAV_AUD = ''.join(f'<a href="@/for/{a["slug"]}/">{a["nav"]}<small>{esc(a["card"])}</small></a>' for a in C.AUDIENCES)

def header(active):
    def cur(k):
        return ' aria-current="page"' if k == active else ''
    feats = ''.join(f'<a href="@/features/{f["slug"]}/">{f["name"]}</a>' for f in C.FEATURES)
    auds = ''.join(f'<a href="@/for/{a["slug"]}/">{a["nav"]}</a>' for a in C.AUDIENCES)
    tools = ''.join(f'<a href="@/tools/{t["slug"]}/">{t["name"]}</a>' for t in C.TOOLS)
    return (f'<a class="skip" href="#main">Skip to content</a>'
            + ('<div class="ribbon" role="note"><b>PREVIEW</b> · Not live · Forms send nothing · Not indexed by search engines · Sample data is labelled</div>' if SC.PREVIEW else '')
            + '<header class="hd"><div class="wrap">'
            f'<a class="brand" href="@/" aria-label="{BRAND} home">{B.wordmark()}</a>'
            '<nav class="nav" aria-label="Main">'
            f'<a href="@/features/"{cur("features")}>Product</a>'
            f'<details class="dd"><summary{cur("for")}>Who it’s for ▾</summary><div class="dd-p">{NAV_AUD}</div></details>'
            f'<a href="@/tools/"{cur("tools")}>Free tools</a><a href="@/story/"{cur("story")}>Our story</a><a href="@/security/"{cur("security")}>Security</a></nav>'
            f'<div class="hd-cta">{btn("@/demo/", "Book a demo", "g", "nav_demo", cls="btn-s")}{btn("@/start/", "Start free trial", "p", "nav_trial", cls="btn-s")}</div>'
            f'<details class="mnav"><summary aria-label="Menu">{B.ico("menu")}</summary><div class="mnav-p">'
            f'<p class="k">Product</p><a href="@/features/">All features</a>{feats}'
            f'<p class="k">Who it’s for</p>{auds}<p class="k">Free tools</p>{tools}'
            '<p class="k">Company</p><a href="@/story/">Our story</a><a href="@/security/">Security</a><a href="@/partners/">Partners</a>'
            f'{btn("@/start/", "Start free trial", "p", "mnav_trial")}{btn("@/demo/", "Book a demo", "g", "mnav_demo")}</div></details>'
            '</div></header>')

def footer():
    col = lambda t, items: f'<div><h4>{t}</h4><ul>' + ''.join(f'<li><a href="{h}">{x}</a></li>' for h, x in items) + '</ul></div>'
    email = SC.CONTACT_EMAIL or None
    contact = (f'<a href="mailto:{email}">{email}</a>' if email else ph('Contact email — pending decision', inline=True))
    news = ('<form class="news" data-lead-form="newsletter" data-ok="ok-newsletter" novalidate aria-label="Owner notes newsletter">'
            '<label class="sr" for="nl-email">Email</label><input id="nl-email" name="email" type="email" required placeholder="you@yourbar.com" autocomplete="email">'
            f'{hidden_fields()}<button class="btn btn-p btn-s" type="submit">Subscribe</button></form>'
            '<p id="ok-newsletter" hidden tabindex="-1" style="color:#4ED39A;margin-top:10px;font-weight:600">Thanks — you are on the list. <span data-pv style="color:#FF9AD9">(Preview: nothing sent.)</span></p>')
    return ('<footer class="ft"><div class="wrap"><div class="ft-g">'
            f'<div><a class="brand" href="@/" style="margin-bottom:14px">{B.wordmark()}</a><p>See last night without being there. Owner and investor visibility for independent bars and restaurants on Toast.</p>'
            f'<p style="margin:14px 0 4px;color:#fff;font-weight:700">Owner notes, twice a month</p><p style="margin:0;font-size:14px">Short, practical, no spam.</p>{news}</div>'
            + col('Product', [('@/features/', 'All features')] + [(f'@/features/{f["slug"]}/', f['name']) for f in C.FEATURES[:6]])
            + col('Who it’s for', [(f'@/for/{a["slug"]}/', a['nav']) for a in C.AUDIENCES])
            + col('Free tools', [(f'@/tools/{t["slug"]}/', t['name']) for t in C.TOOLS])
            + col('Company', [('@/story/', 'Our story'), ('@/security/', 'Security'), ('@/partners/', 'Partners'), ('@/demo/', 'Book a demo'),
                              ('@/start/', 'Start free trial'), ('@/privacy/', 'Privacy (draft)'), ('@/terms/', 'Terms (placeholder)')])
            + f'</div><div class="ft-b"><span>© 2026 {ph("Legal entity name — pending decision", inline=True)} · Silent Partner OS™ {ph("trademark status — pending", inline=True)}</span>'
            f'<span>Contact: {contact}</span><span>Toast and QuickBooks are trademarks of their owners; no endorsement implied.</span></div></div></footer>')

def mcta(cta):
    return f'<div class="mcta" role="region" aria-label="Get started">{btn("@/demo/", "Demo", "g", cta + "_sticky_demo")}{btn("@/start/", "Start free trial", "p", cta + "_sticky_trial")}</div>'

def write(path, title, desc, body, active='', schema=None, scripts=(), sitemap=True, cta='page', og_type='website'):
    depth = path.count('/') if path not in ('', '404.html') else 0
    R = '../' * depth if depth else './'
    if path == '404.html':
        from urllib.parse import urlparse
        R = urlparse(SC.SITE_URL).path or '/'
    full = title if title.endswith(BRAND) or BRAND in title else f'{title} | {BRAND}'
    canon = url(path if path != '404.html' else '')
    robots = '<meta name="robots" content="noindex,nofollow">' if (SC.PREVIEW or path in ('404.html',) or not sitemap) else '<meta name="robots" content="index,follow">'
    org = {'@type': 'Organization', '@id': url('') + '#org', 'name': BRAND, 'url': url(''), 'logo': url('assets/img/logo-512.png')}
    graph = [org] + (schema or [])
    ld = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('</', '<\\/')
    js = ''.join(f'<script src="@/assets/js/{s}.js?v={VER}" defer></script>' for s in ('site',) + tuple(scripts))
    doc = (f'<!doctype html><html lang="en" class="no-js"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
           f'<title>{esc(full)}</title><meta name="description" content="{esc(desc)}">{robots}'
           f'<link rel="canonical" href="{canon}"><meta name="theme-color" content="#0B0F14">'
           f'<meta property="og:type" content="{og_type}"><meta property="og:site_name" content="{BRAND}"><meta property="og:title" content="{esc(full)}">'
           f'<meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{canon}"><meta property="og:image" content="{url("assets/img/og.png")}">'
           '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">'
           f'<meta name="twitter:title" content="{esc(full)}"><meta name="twitter:description" content="{esc(desc)}"><meta name="twitter:image" content="{url("assets/img/og.png")}">'
           '<link rel="icon" href="@/assets/img/favicon.svg" type="image/svg+xml"><link rel="apple-touch-icon" href="@/assets/img/apple-touch-icon.png">'
           '<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
           '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,700;12..96,800&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@600;700;800&display=swap">'
           f'<link rel="stylesheet" href="@/assets/css/site.css?v={VER}">'
           f'<script type="application/ld+json">{ld}</script>{SC.head_html()}</head><body>'
           f'{header(active)}<main id="main">{body}</main>{footer()}{mcta(cta) if cta != "start" else ""}{js}</body></html>')
    doc = doc.replace('"@/', '"' + R)
    out = os.path.join(OUT, path, 'index.html') if not path.endswith('.html') else os.path.join(OUT, path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8') as fh:
        fh.write(doc)
    PAGES.append((path, full, sitemap))

def crumbs(items):
    parts = ['<a href="@/">Home</a>'] + [f'<a href="{h}">{t}</a>' if h else f'<span aria-current="page">{t}</span>' for t, h in items]
    return '<nav class="crumbs" aria-label="Breadcrumb">' + ' / '.join(parts) + '</nav>'

def crumbs_ld(items):
    els = [{'@type': 'ListItem', 'position': 1, 'name': 'Home', 'item': url('')}]
    for i, (t, p) in enumerate(items, 2):
        els.append({'@type': 'ListItem', 'position': i, 'name': t, 'item': url(p)})
    return {'@type': 'BreadcrumbList', 'itemListElement': els}

APP_LD = {'@type': 'SoftwareApplication', 'name': BRAND, 'applicationCategory': 'BusinessApplication', 'applicationSubCategory': 'Restaurant and bar management',
          'operatingSystem': 'Web', 'url': None, 'publisher': {'@id': None},
          'description': 'Owner and investor visibility platform for independent bars and restaurants: Toast and QuickBooks data turned into a morning digest, night report, owner panel, cash view, investor seats, manager scorecards and comp & discount leakage.',
          'featureList': [f['name'] for f in C.FEATURES]}

# ------------------------------------------------------------------ HOME
def page_home():
    hero = ('<section class="hero" aria-labelledby="h1"><div class="wrap"><div>'
            '<p class="eyebrow">For owners of independent bars & restaurants on Toast</p>'
            '<h1 id="h1">Know how your bar is doing <em>without being there.</em></h1>'
            '<p class="lede">Silent Partner OS turns your Toast and QuickBooks data into a 7:15 AM morning digest, a written night report and one owner view of sales, labor, cash and leakage — so every problem has an owner before lunch.</p>'
            '<form class="quick" data-quick="hero_quick_trial" action="@/start/" role="search" aria-label="Start a free trial">'
            '<label class="sr" for="q-venue">Your venue’s name</label><input id="q-venue" name="venue" type="text" placeholder="Your bar or restaurant’s name" autocomplete="organization">'
            f'<button class="btn btn-p" type="submit">Start free trial{B.ico("arrow")}</button></form>'
            f'<div class="cta-row" style="margin-top:14px">{demo("hero_demo", "Or book a 20-minute demo")}</div>'
            '<div class="trust-row">'
            f'<span>{B.ico("check")}14-day free trial</span><span>{B.ico("check")}No card to start</span><span>{B.ico("check")}Our setup team connects you</span>'
            '</div></div>'
            f'<div>{B.mock_digest()}</div></div></section>')
    strip = ('<section class="sec-s paper"><div class="wrap" style="display:flex;flex-wrap:wrap;gap:14px 32px;align-items:center;justify-content:space-between">'
             '<p style="margin:0;font:700 18px var(--f-h)">Built inside a working sports bar — and run there every single day.</p>'
             f'<div class="cta-row"><span class="chip chip-live">{C.LIVE_LABEL}</span><span style="color:var(--muted);font-size:15px">Varsity Ice House · Grand Forks, ND</span>'
             f'<a class="more" href="@/story/" data-track="cta_click" data-cta="home_strip_story">Read the story {B.ico("arrow")}</a></div></div></section>')
    pains = [('Last night', 'You hear about it from a manager’s text — or you don’t. Either way it is late, and missing the part you would have asked about.'),
             ('Last month', 'The books close weeks after month-end. By the time the P&L shows labor creep, it has been costing you for a month.'),
             ('The leaks', 'Comps, discounts, labor on slow nights, out-of-stocks and stale cash counts. You only find them after they have cost money.')]
    prob = ('<section class="sec" aria-labelledby="pr-h"><div class="wrap">'
            + sec_head('The problem', 'If you are not on the floor, <span style="color:#B0232A">you find out too late.</span>', 'Owners and silent partners of independent bars cannot see their business unless they are standing in it.', hid='pr-h')
            + '<div class="grid g3">' + ''.join(f'<div class="pain"><h3>{t}</h3><p>{p}</p></div>' for t, p in pains) + '</div>'
            '<p class="callout">The POS shows sales. The books show the P&L weeks late. <em>Neither tells you what to do today.</em> Silent Partner OS answers one question every morning: how did we do, what is off, and who owns the fix.</p>'
            '</div></section>')
    tour_keys = ['morning-digest', 'daily-ops', 'owner-panel', 'comp-discount-leakage', 'manager-scorecards', 'investor-seats']
    tabs = ''.join(f'<button class="tab" role="tab" id="t-{k}" aria-controls="p-{k}" data-key="{k}">{C.FMAP[k]["name"]}</button>' for k in tour_keys)
    panels = ''
    for k in tour_keys:
        f = C.FMAP[k]
        mock = B.MOCKS[f['mock']]
        m = mock(phone=False) if f['mock'] == 'digest' else mock()
        panels += (f'<div class="panel" role="tabpanel" id="p-{k}" aria-labelledby="t-{k}"><div><p>{chip("live")}</p><h3 style="font-size:1.7rem">{f["h1"]}</h3>'
                   f'<p class="lede" style="font-size:1.05rem">{f["sub"]}</p><ul class="ticks">' + ''.join(f'<li>{w}</li>' for w in f['what'][:3]) + '</ul>'
                   f'<a class="more" href="@/features/{k}/" data-track="cta_click" data-cta="tour_{k}">More on {f["name"]} {B.ico("arrow")}</a></div><div>{m}</div></div>')
    tour = ('<section class="sec paper" aria-labelledby="tour-h"><div class="wrap">'
            + sec_head('Product tour', 'Everything an absent owner needs. <span class="hl" style="color:#B57200">Nothing they don’t.</span>', 'Every screen below shows sample data for a fictional venue.', hid='tour-h')
            + f'<div data-tabs><div class="tabs" role="tablist" aria-label="Product features">{tabs}</div>{panels}</div>'
            f'<p style="margin-top:34px"><a class="more" href="@/features/" data-track="cta_click" data-cta="tour_all">See all {len(C.FEATURES)} features and what is coming soon {B.ico("arrow")}</a></p></div></section>')
    how = ('<section class="sec" aria-labelledby="how-h"><div class="wrap">'
           + sec_head('How it works', 'Three steps. <span style="color:#B57200">Our team does the heavy lifting.</span>', hid='how-h')
           + '<div class="steps">'
           '<div class="step"><h3>Tell us about your venue</h3><p>Two minutes: your venue, your role (you run it, or you’re an investor), your POS and your books.</p></div>'
           f'<div class="step"><h3>Connect Toast and QuickBooks</h3><p>Our setup team connects your Toast account and maps your QuickBooks accounts with you. Read-only — nothing in your POS changes.</p>{chip("soon")} <span style="font-size:14px;color:var(--muted)">Guided self-serve connection</span></div>'
           '<div class="step"><h3>Get your first morning digest</h3><p>Our goal: your first digest within 24 hours of connecting — last night, what is off, and who owns it — then every morning at 7:15.</p></div>'
           f'</div><div class="cta-row" style="margin-top:34px">{trial("how_trial")}{demo("how_demo", kind="o")}</div></div></section>')
    who = ('<section class="sec dark" aria-labelledby="who-h"><div class="wrap">'
           + sec_head('Who it’s for', 'One platform, four seats at the table.', hid='who-h') + '<div class="grid g4">'
           + ''.join(f'<a class="card" href="@/for/{a["slug"]}/" data-track="cta_click" data-cta="who_{a["slug"]}"><div class="ico">{B.ico(a["icon"])}</div><h3>{a["nav"]}</h3><p>{a["card"]}</p><span class="more">See how {B.ico("arrow")}</span></a>' for a in C.AUDIENCES)
           + '</div></div></section>')
    rules = [('Numbers from code, not AI', 'Every figure is computed from your own POS and books. The AI only writes the sentences.'),
             ('A dash, never a guess', 'If the data does not have a number, you see a dash — not an estimate dressed up as a fact.'),
             ('Counts are re-counted, not edited', 'Cash and inventory history stays honest. Nobody quietly fixes a number.'),
             ('Your venue sees only your venue', 'Each venue only ever sees its own data. Investor seats are read-only.')]
    trust = ('<section class="sec dark" style="padding-top:0" aria-labelledby="tr-h"><div class="wrap">'
             + sec_head('Numbers you can trust', 'Four rules the product never breaks.', hid='tr-h')
             + '<div class="rules">' + ''.join(f'<div class="rule"><h4>{t}</h4><p>{p}</p></div>' for t, p in rules) + '</div>'
             f'<p style="margin-top:30px"><a class="more" href="@/security/" data-track="cta_click" data-cta="home_security">How we handle your data {B.ico("arrow")}</a></p></div></section>')
    story = ('<section class="sec" aria-labelledby="st-h"><div class="wrap story"><div>'
             '<p class="eyebrow">Our story</p><h2 id="st-h">Built in a sports bar, not a lab.</h2>'
             '<p class="lede">Silent Partner OS started as the system one owner built to run Varsity Ice House, a sports bar in Grand Forks, North Dakota — from Texas.</p>'
             '<p>He needed one answer every morning: how did we do, what is off, and who owns the fix. The POS could not give it to him, and the books gave it to him a month late. So he built the morning digest, the night report, the scorecards and the disposables watch — and the bar runs on them every day.</p>'
             f'<a class="more" href="@/story/" data-track="cta_click" data-cta="home_story">Read the full story {B.ico("arrow")}</a></div>'
             '<div class="grid" style="gap:14px">'
             + ph('Case study: Varsity Ice House — results pending Dylan’s approval. Allowed source: Varsity 2025 Year-End Board (net sales, guests, adjusted net income). Do NOT claim the software caused any result; no before/after data exists.')
             + ph('Owner quote — needs written permission before use. No invented quotes.')
             + ph('Second venue / design-partner quote — only after a design partner agrees in writing.')
             + '</div></div></section>')
    tools = ('<section class="sec paper" aria-labelledby="tl-h"><div class="wrap">'
             + sec_head('Free owner tools', 'Find your leaks before you talk to anyone.', 'No sign-up needed to use them. Email yourself the results if you want a copy.', hid='tl-h')
             + '<div class="grid g3">' + ''.join(
                 f'<a class="card tool" href="@/tools/{t["slug"]}/" data-track="cta_click" data-cta="home_tool_{t["slug"]}"><div class="ico">{B.ico(t["icon"])}</div><span class="k">{t["k"]}</span><h3>{t["name"]}</h3><p>{t["blurb"]}</p><span class="more">Open {B.ico("arrow")}</span></a>'
                 for t in C.TOOLS) + '</div></div></section>')
    body = hero + strip + prob + tour + how + who + trust + story + tools + faq_html(C.HOME_FAQ, dark=True) + final_cta('home')
    app = dict(APP_LD, url=url(''), publisher={'@id': url('') + '#org'})
    write('', f'{BRAND} — See how your bar is doing without being there',
          'Silent Partner OS gives bar and restaurant owners and silent partners a 7:15 AM morning digest, night report, owner panel, cash view and comp & discount leakage from Toast and QuickBooks. Start a 14-day free trial.',
          body, schema=[app, {'@type': 'WebSite', 'name': BRAND, 'url': url('')}, faq_ld(C.HOME_FAQ)], cta='home')

# ------------------------------------------------------------------ AUDIENCES
def page_audience(a):
    mockk = C.FMAP[a['feats'][0]]['mock']
    mock = B.MOCKS[mockk]()
    hero = (f'<section class="hero hero-alt" aria-labelledby="h1"><div class="wrap"><div>{crumbs([("Who it’s for", ""), (a["nav"], "")])}'
            f'<p class="eyebrow">{a["title"]}</p><h1 id="h1">{a["h1"]}</h1><p class="lede">{a["sub"]}</p>'
            f'<div class="cta-row">{btn("@/start/?role=" + ("Investor" if a["slug"] == "investors" else ("Manager" if a["slug"] == "managers" else "Owner")), "Start free trial", "p", a["cta"] + "_hero_trial", arrow=True)}{demo(a["cta"] + "_hero_demo")}</div>'
            f'<p class="micro">14-day free trial · No card to start · Our setup team helps you connect</p></div><div>{mock}</div></div></section>')
    pains = ('<section class="sec" aria-labelledby="pa-h"><div class="wrap">' + sec_head('Sound familiar?', 'What it costs you today.', hid='pa-h')
             + '<div class="grid g3">' + ''.join(f'<div class="pain"><h3>{t}</h3><p>{p}</p></div>' for t, p in a['pains']) + '</div></div></section>')
    feats = ('<section class="sec paper" aria-labelledby="fe-h"><div class="wrap">' + sec_head('What you get', 'Built for how you actually run it.', hid='fe-h')
             + '<div class="grid g3">' + ''.join(
                 f'<a class="card" href="@/features/{k}/" data-track="cta_click" data-cta="{a["cta"]}_feat_{k}"><div class="ico">{B.ico(C.FMAP[k]["icon"])}</div><h3>{C.FMAP[k]["name"]}</h3><p>{C.FMAP[k]["sub"]}</p><p style="margin-top:12px">{chip("live")}</p></a>'
                 for k in a['feats']) + '</div></div></section>')
    day = ('<section class="sec dark" aria-labelledby="dy-h"><div class="wrap">' + sec_head('A day with Silent Partner OS', 'What changes on day one.', hid='dy-h')
           + '<div class="grid g4">' + ''.join(f'<div class="card"><p class="eyebrow" style="margin-bottom:10px">{t}</p><p style="color:#E9EDF2">{d}</p></div>' for t, d in a['day']) + '</div></div></section>')
    proof = ('<section class="sec-s"><div class="wrap narrow">' + ph(f'Social proof for {a["nav"].lower()}: a quote or result from a real customer in this role — only with written permission. Until then this block stays empty.') + '</div></section>')
    tool = C.TOOLS[0] if a['slug'] in ('owners', 'multi-unit') else (C.TOOLS[1] if a['slug'] == 'investors' else C.TOOLS[2])
    magnet = ('<section class="sec-s paper"><div class="wrap" style="display:flex;flex-wrap:wrap;gap:18px;align-items:center;justify-content:space-between">'
              f'<div><p class="eyebrow" style="margin-bottom:8px">{tool["k"]}</p><h3 style="margin:0">{tool["name"]}</h3><p style="margin:6px 0 0;color:var(--muted)">{tool["blurb"]}</p></div>'
              f'{btn("@/tools/" + tool["slug"] + "/", "Open the free tool", "d", a["cta"] + "_magnet", arrow=True)}</div></section>')
    body = hero + pains + feats + day + proof + magnet + faq_html(a['faq'], 'Questions we hear') + final_cta(a['cta'])
    p = f'for/{a["slug"]}/'
    write(p, f'{a["title"]} — {BRAND}', a['sub'][:155], body, active='for', cta=a['cta'],
          schema=[faq_ld(a['faq']), crumbs_ld([(a['nav'], p)])])

# ------------------------------------------------------------------ FEATURES
def page_features_index():
    cards = ''.join(f'<a class="card" href="@/features/{f["slug"]}/" data-track="cta_click" data-cta="features_{f["slug"]}"><div class="ico">{B.ico(f["icon"])}</div>'
                    f'<h3>{f["name"]}</h3><p>{f["sub"]}</p><p style="margin-top:12px">{chip("live")}</p></a>' for f in C.FEATURES)
    soon = ''.join(f'<div class="card"><h3>{t}</h3><p>{d}</p><p style="margin-top:12px">{chip("soon")}</p></div>' for t, d in C.COMING_SOON)
    hero = ('<section class="hero hero-alt" aria-labelledby="h1"><div class="wrap"><div>' + crumbs([('Product', '')])
            + '<p class="eyebrow">Product</p><h1 id="h1">One morning read. Every number that matters.</h1>'
            '<p class="lede">Every module below runs every day inside Varsity Ice House. What is still being built for outside venues is marked coming soon — we would rather tell you than surprise you.</p>'
            f'<div class="cta-row">{trial("features_hero_trial")}{demo("features_hero_demo")}</div></div><div>{B.mock_dailyops()}</div></div></section>')
    body = (hero + '<section class="sec" aria-labelledby="l-h"><div class="wrap">' + sec_head(C.LIVE_LABEL, 'What you get', hid='l-h') + f'<div class="grid g3">{cards}</div></div></section>'
            '<section class="sec paper" aria-labelledby="s-h"><div class="wrap">' + sec_head(C.SOON_LABEL, 'What we are finishing for outside venues', 'Until these ship, our setup team does the same work by hand — so you get the result now.', hid='s-h')
            + f'<div class="grid g3">{soon}</div></div></section>' + final_cta('features'))
    write('features/', f'Features — Morning digest, Daily Ops, cash, leakage & more | {BRAND}',
          'Morning digest, Daily Ops, night reports, owner panel and cash, investor seats, manager scorecards, comp & discount leakage, margins, disposables, events and signage for bars and restaurants.',
          body, active='features', cta='features', schema=[dict(APP_LD, url=url('features/'), publisher={'@id': url('') + '#org'}), crumbs_ld([('Product', 'features/')])])

def page_feature(f):
    mock = B.MOCKS[f['mock']]
    m = mock(phone=False) if f['mock'] == 'digest' else mock()
    soon = ''
    if f['soon']:
        soon = '<div style="margin-top:18px">' + ''.join(f'<p style="margin:0 0 8px">{chip("soon")} <span style="color:#B5BFCC;font-size:15px">{s}</span></p>' for s in f['soon']) + '</div>'
    hero = (f'<section class="hero hero-alt" aria-labelledby="h1"><div class="wrap"><div>{crumbs([("Product", "@/features/"), (f["name"], "")])}'
            f'<p class="eyebrow">{f["name"]}</p><h1 id="h1">{f["h1"]}</h1><p class="lede">{f["sub"]}</p><p>{chip("live")}</p>'
            f'<div class="cta-row" style="margin-top:20px">{trial("feat_" + f["slug"] + "_trial")}{demo("feat_" + f["slug"] + "_demo")}</div>{soon}</div><div>{m}</div></div></section>')
    what = ('<section class="sec" aria-labelledby="w-h"><div class="wrap panel" style="align-items:start"><div>'
            f'<p class="eyebrow">What it shows</p><h2 id="w-h">What you see</h2><ul class="ticks">' + ''.join(f'<li>{w}</li>' for w in f['what']) + '</ul></div>'
            f'<div class="card"><div class="ico">{B.ico(f["icon"])}</div><h3>Why it matters</h3><p style="font-size:1.08rem">{f["why"]}</p></div></div></section>')
    rel = [x for x in C.FEATURES if x['slug'] != f['slug']][:3] if f['slug'] not in ('morning-digest',) else [C.FMAP['night-report'], C.FMAP['daily-ops'], C.FMAP['owner-panel']]
    related = ('<section class="sec paper" aria-labelledby="r-h"><div class="wrap">' + sec_head('Works with', 'Related features', hid='r-h') + '<div class="grid g3">'
               + ''.join(f'<a class="card" href="@/features/{x["slug"]}/" data-track="cta_click" data-cta="related_{x["slug"]}"><div class="ico">{B.ico(x["icon"])}</div><h3>{x["name"]}</h3><p>{x["sub"]}</p></a>' for x in rel)
               + '</div></div></section>')
    body = hero + what + related + final_cta('feat_' + f['slug'])
    p = f'features/{f["slug"]}/'
    write(p, f'{f["name"]} for bars & restaurants | {BRAND}', f['sub'][:155], body, active='features', cta='feat_' + f['slug'],
          schema=[crumbs_ld([('Product', 'features/'), (f['name'], p)])])

# ------------------------------------------------------------------ TOOLS
def page_tools_index():
    cards = ''.join(f'<a class="card tool" href="@/tools/{t["slug"]}/" data-track="cta_click" data-cta="tools_{t["slug"]}"><div class="ico">{B.ico(t["icon"])}</div><span class="k">{t["k"]}</span><h3>{t["name"]}</h3><p>{t["blurb"]}</p><span class="more">Open {B.ico("arrow")}</span></a>' for t in C.TOOLS)
    body = ('<section class="hero hero-alt" aria-labelledby="h1"><div class="wrap" style="grid-template-columns:1fr"><div>' + crumbs([('Free tools', '')])
            + '<p class="eyebrow">Free owner tools</p><h1 id="h1">Free tools for owners who are not on the floor.</h1><p class="lede">Use them without signing up. Email yourself a copy if you want one.</p></div></div></section>'
            f'<section class="sec"><div class="wrap"><div class="grid g3">{cards}</div></div></section>' + final_cta('tools'))
    write('tools/', f'Free tools for bar & restaurant owners | {BRAND}', 'Free comp & discount leakage calculator, bar health check quiz, and an owner’s weekly scorecard template for independent bars and restaurants.',
          body, active='tools', cta='tools', schema=[crumbs_ld([('Free tools', 'tools/')])])

def page_calculator():
    t = C.TOOLS[0]
    inp = lambda id_, name, label, val, hint, step='1', mx='', unit='$': (
        f'<div class="field full"><label for="{id_}">{label}</label><input id="{id_}" name="{name}" type="number" inputmode="decimal" min="0" step="{step}"{(" max=" + chr(34) + mx + chr(34)) if mx else ""} value="{val}" aria-describedby="{id_}-h">'
        f'<span class="hint" id="{id_}-h">{hint}</span></div>')
    form = ('<form id="calc-form" class="form-card" novalidate aria-label="Leakage calculator inputs"><p class="pv-note" style="margin:0 0 16px">SAMPLE INPUTS shown — replace them with your own numbers from your POS sales summary for one month.</p><div class="fgrid">'
            + inp('c-net', 'net_sales', 'Net sales for the month ($)', '150000', 'After comps and discounts. From your POS sales summary.')
            + inp('c-comps', 'comps', 'Comps for the month ($)', '3000', 'Manager comps, spills, staff meals rung as comps — whatever your POS reports as comps.')
            + inp('c-disc', 'discounts', 'Discounts for the month ($)', '4500', 'All discounts: promos, happy hour, open discounts, employee discounts.')
            + inp('c-tgt', 'target_pct', 'Your target: comps + discounts as % of gross', '3', 'Set your own. The calculator does not assume an industry number.', step='0.1', mx='50')
            + inp('c-locs', 'locations', 'Locations with similar numbers', '1', 'Multiplies the yearly figure. Use 1 for a single venue.')
            + f'</div><div style="margin-top:16px"><button class="btn btn-d" type="submit">Recalculate</button></div></form>')
    result = ('<div class="result" aria-live="polite"><p class="l">Over your target, per year</p><p class="big" id="r-gap-year">$0</p><p id="r-verdict" style="color:#B5BFCC;margin:0"></p>'
              '<div class="meter" aria-hidden="true"><i id="r-meter-i"></i><b id="r-meter-t"></b></div><p style="font-size:12.5px;color:#8D97A6;margin:0">Bar = your leakage rate (0–12% scale) · white line = your target</p>'
              '<table><tbody><tr><td>Gross sales (net + comps + discounts)</td><td id="r-gross"></td></tr><tr><td>Comps + discounts</td><td id="r-leak"></td></tr>'
              '<tr><td>Leakage rate (of gross)</td><td id="r-rate"></td></tr><tr><td>· Comps % of gross</td><td id="r-comp"></td></tr><tr><td>· Discounts % of gross</td><td id="r-disc"></td></tr>'
              '<tr><td>Your target, in dollars</td><td id="r-target"></td></tr><tr><td>Over target, per month</td><td id="r-gap-month"></td></tr>'
              '<tr><td>Across <span id="r-locs">1</span> location(s), per year</td><td id="r-all"></td></tr></tbody></table>'
              '<p class="l" style="margin-top:6px">If you closed part of the gap (per location, per year)</p><table><tbody><tr><td>Close 25%</td><td id="r-25"></td></tr><tr><td>Close 50%</td><td id="r-50"></td></tr><tr><td>Close 100%</td><td id="r-100"></td></tr></tbody></table>'
              f'<div class="cta-row">{trial("calc_result_trial", "Track this daily — free trial")}{demo("calc_result_demo", "Book a demo")}</div></div>')
    math = ('<div class="math"><h3>The math, in plain sight</h3><ol>'
            '<li><code>Gross = Net sales + Comps + Discounts</code> — comps and discounts are taken off before net, so we add them back.</li>'
            '<li><code>Leakage rate = (Comps + Discounts) ÷ Gross</code></li>'
            '<li><code>Target dollars = Gross × your target %</code></li>'
            '<li><code>Over target per month = max(0, Comps + Discounts − Target dollars)</code></li>'
            '<li><code>Per year = Over target per month × 12</code>, then × locations.</li>'
            '<li>The 25% / 50% / 100% lines show what closing part of that gap would be worth.</li></ol>'
            '<p style="margin:14px 0 0;color:var(--muted)">What this does not do: it does not know which discounts bring guests in (a planned happy hour may pay for itself), it ignores voids and refunds, and it treats every recovered dollar as margin. Use it to size the problem, then look at the detail by manager and by night. Nothing you type leaves your browser unless you choose to email yourself the result.</p></div>')
    capture = lead_form('leakage-calculator', 'Email me my result + worksheet',
                        field('lc-email', 'email', 'Work email', 'email', ac='email', full=True, err='Enter a valid email') + field('lc-venue', 'venue_name', 'Venue name', opt=True, req=False, full=True, ac='organization') + consent('lc-consent'),
                        'Check your inbox', 'Your result and the leakage worksheet are on the way. Want to see this number every morning instead of once? Start a free trial.',
                        note='We send the result and one follow-up. Unsubscribe anytime.')
    body = ('<section class="hero hero-alt" aria-labelledby="h1"><div class="wrap" style="grid-template-columns:1fr"><div>' + crumbs([('Free tools', '@/tools/'), (t['name'], '')])
            + f'<p class="eyebrow">{t["k"]}</p><h1 id="h1">What are comps and discounts really costing you?</h1><p class="lede">{t["blurb"]} Free, no sign-up, and the math is shown below.</p></div></div></section>'
            f'<section class="sec"><div class="wrap calc"><div>{form}<div style="margin-top:22px">{math}</div></div><div>{result}</div></div></section>'
            f'<section class="sec paper"><div class="wrap calc"><div><p class="eyebrow">Keep a copy</p><h2>Email yourself the result.</h2><p class="lede">Plus a one-page worksheet for finding the comps and discounts behind the number — by manager, by night, by reason.</p></div><div>{capture}</div></div></section>'
            + final_cta('calc', h='See leakage <span class="hl">every morning</span>, not once a year.', lede='Silent Partner OS tracks comps and discounts against your own targets per location and calls out the outliers in your 7:15 AM digest.'))
    p = f'tools/{t["slug"]}/'
    write(p, f'Free comp & discount leakage calculator for bars & restaurants | {BRAND}', 'Free calculator: enter net sales, comps, discounts and your target to see what leakage over target costs your bar or restaurant per year. Transparent math, no sign-up.',
          body, active='tools', scripts=('tools',), cta='calc',
          schema=[{'@type': 'WebApplication', 'name': t['name'], 'url': url(p), 'applicationCategory': 'BusinessApplication', 'operatingSystem': 'Web', 'isAccessibleForFree': True}, crumbs_ld([('Free tools', 'tools/'), (t['name'], p)])])

QUIZ = [
 ('How do you find out how last night went?', ['I don’t, unless I ask', 'A manager texts me', 'I log into the POS myself', 'A written report is waiting for me every morning'],
  'You find out about nights late or not at all.', 'A 7:15 AM digest and night report fix this.', 'features/morning-digest/'),
 ('How soon after month-end do you see your P&L?', ['More than 4 weeks', '3–4 weeks', '1–2 weeks', 'I track prime cost weekly'],
  'Your P&L arrives too late to act on.', 'Weekly owner numbers from your POS and books close the gap.', 'features/owner-panel/'),
 ('Do you know last week’s comps and discounts as a % of gross?', ['No idea', 'Roughly', 'Yes, monthly', 'Yes, weekly, against a target'],
  'Comp and discount leakage is invisible to you.', 'Leakage per location against your own target.', 'features/comp-discount-leakage/'),
 ('Do you know labor % by daypart, including slow nights?', ['No', 'Overall labor % only', 'Monthly, by daypart', 'Every day, by daypart'],
  'Labor creep on slow dayparts goes unseen.', 'Daily Ops shows labor by daypart, every morning.', 'features/daily-ops/'),
 ('How are till, safe and deposit counts tracked?', ['Not consistently', 'On paper', 'In a spreadsheet', 'Logged, with stale counts flagged'],
  'Cash counts are not reliable when you are away.', 'Cash tracked by till, safe, ATM and deposit, with stale counts flagged.', 'features/owner-panel/'),
 ('Does each manager have a written scorecard with targets?', ['No', 'Informal goals', 'Yes, reviewed monthly', 'Yes, reviewed weekly'],
  'Managers are not playing to a score.', 'Manager scorecards tied to what each manager controls.', 'features/manager-scorecards/'),
 ('In the last month, how often did you run out of cups, to-go boxes or other disposables?', ['Several times', 'A couple of times', 'Once', 'Never — pars and reorder points are set'],
  'Out-of-stocks are costing you on busy nights.', 'Par levels, run-out dates and reorder flags.', 'features/disposables/'),
 ('How do your partners or investors get numbers?', ['They call or text and ask', 'I send them when asked', 'A monthly email or spreadsheet', 'They have their own read-only view — or I have no partners'],
  'Partners rely on phone calls for numbers.', 'Read-only investor seats with the morning numbers.', 'features/investor-seats/'),
 ('When did you last update plate costs from current vendor prices?', ['Never / not sure', 'Over a year ago', 'In the last 6 months', 'Automatically, from invoices'],
  'Menu margins are based on old vendor prices.', 'Plate cost from your invoices, with price changes flagged.', 'features/margins/'),
 ('Could you be away for a week and still know what is off?', ['No', 'Only if I call every day', 'Mostly', 'Yes'],
  'The business depends on you being there.', 'A daily rhythm that comes to you — wherever you are.', 'features/morning-digest/'),
]

def page_quiz():
    t = C.TOOLS[1]
    qs = ''
    for i, (q, opts, gap, fix, u) in enumerate(QUIZ, 1):
        ch = ''.join(f'<label class="choice"><input type="radio" name="q{i}" value="{v}"><span>{esc(o)}</span></label>' for v, o in enumerate(opts))
        qs += f'<fieldset class="q" data-gap="{esc(gap)}" data-fix="{esc(fix)}" data-url="@/{u}"><legend><span class="qn">QUESTION {i} OF {len(QUIZ)}</span>{esc(q)}</legend><div class="choices">{ch}</div></fieldset>'
    form = (f'<form id="quiz-form" novalidate aria-label="Bar health check">{qs}<p class="form-sum" id="quiz-sum" role="alert" hidden></p>'
            '<button class="btn btn-p" type="submit" data-track="cta_click" data-cta="quiz_submit">See my score' + B.ico('arrow') + '</button></form>')
    capture = lead_form('health-check', 'Email me my results',
                        field('hc-email', 'email', 'Work email', 'email', ac='email', full=True, err='Enter a valid email') + field('hc-venue', 'venue_name', 'Venue name', req=False, opt=True, full=True, ac='organization') + consent('hc-consent'),
                        'Results on the way', 'We sent your score and your top gaps. When you are ready, start a free trial or book a short walkthrough.')
    res = (f'<section class="sec dark" id="quiz-result" tabindex="-1" hidden aria-live="polite"><div class="wrap calc"><div><p class="eyebrow">Your bar health score</p>'
           '<p class="score"><span id="q-score">0</span><span style="font-size:28px;color:#8D97A6">/100</span></p><h2 id="q-band" style="margin-top:6px"></h2><p class="lede" id="q-msg"></p>'
           f'<h3 style="margin-top:22px">Your top gaps</h3><ul class="gaps" id="q-gaps" data-sc="@/tools/owners-weekly-scorecard/"></ul>'
           '<div class="cta-row" style="margin-top:22px"><a class="btn btn-p" id="q-primary" href="@/start/" data-trial="@/start/" data-demo="@/demo/" data-track="cta_click" data-cta="quiz_primary">Start your free trial</a>'
           '<a class="btn btn-g" id="q-secondary" href="@/demo/" data-trial="@/start/" data-demo="@/demo/" data-track="cta_click" data-cta="quiz_secondary">Or book a demo</a></div>'
           '<p class="micro">How it is scored: each answer is worth 0–3 points (more visibility = more points), totalled and scaled to 100. Under 50 = flying blind, 50–74 = partial view, 75+ = strong rhythm. Answers stay in your browser.</p></div>'
           f'<div>{capture}</div></div></section>')
    body = ('<section class="hero hero-alt" aria-labelledby="h1"><div class="wrap" style="grid-template-columns:1fr"><div>' + crumbs([('Free tools', '@/tools/'), (t['name'], '')])
            + f'<p class="eyebrow">{t["k"]}</p><h1 id="h1">How well can you see your bar when you are not there?</h1><p class="lede">{t["blurb"]} No sign-up to see your score.</p></div></div></section>'
            f'<section class="sec paper"><div class="wrap narrow">{form}</div></section>{res}' + final_cta('quiz'))
    p = f'tools/{t["slug"]}/'
    write(p, f'Bar health check — free 2-minute quiz for owners | {BRAND}', 'Ten questions on how well you see your bar or restaurant when you are not there. Get a score out of 100 and your top three gaps. Free, no sign-up.',
          body, active='tools', scripts=('tools',), cta='quiz', schema=[crumbs_ld([('Free tools', 'tools/'), (t['name'], p)])])

SCORECARD = [
 ('Sales', [('Net sales', 'Your weekly target'), ('Guests', 'Your weekly target'), ('Ticket average', 'Your target'), ('Best / worst daypart', '—')]),
 ('Labor', [('Labor % of net (overall)', 'Your target'), ('Front-of-house labor %', 'Your target'), ('Back-of-house labor %', 'Your target'), ('Overtime hours', '0')]),
 ('Leakage', [('Comps % of gross', 'Your target'), ('Discounts % of gross', 'Your target'), ('Voids / refunds', 'Your target'), ('Largest single comp + who', '—')]),
 ('Cost', [('Prime cost % (if books are current)', 'Your target'), ('Vendor price changes this week', '—'), ('Items over target plate cost', '0')]),
 ('Cash & stock', [('Cash variance (tills + safe)', '$0'), ('Counts older than 2 days', '0'), ('Disposables under par', '0')]),
 ('Guests', [('New reviews / average', '—'), ('Reviews replied to within 48h', 'All'), ('Next 2 weeks: events booked', '—')]),
]

def page_scorecard():
    t = C.TOOLS[2]
    rows = ''
    for g, items in SCORECARD:
        rows += f'<tr class="grp"><td colspan="6">{g}</td></tr>'
        for n, tgt in items:
            rows += f'<tr><td>{n}</td><td>{tgt}</td><td class="b">___</td><td class="b">___</td><td class="b">___</td><td class="b">___</td></tr>'
    rows += '<tr class="grp"><td colspan="6">Top 3 actions this week</td></tr>' + ''.join(f'<tr><td>Action {i}</td><td>—</td><td class="b" colspan="2">Owner: ___</td><td class="b" colspan="2">Due: ___</td></tr>' for i in (1, 2, 3))
    table = (f'<div id="sc-lock" class="locked"><div class="sc-wrap"><table class="sc" id="sc-table"><thead><tr><th>Line</th><th>Target</th><th>This week</th><th>Last week</th><th>Owner</th><th>Note</th></tr></thead>'
             f'<tbody>{rows}</tbody></table></div></div>'
             '<div class="cta-row no-print" style="margin-top:16px"><button class="btn btn-o" type="button" id="sc-print">Print / save as PDF</button><button class="btn btn-o" type="button" id="sc-csv">Download as spreadsheet (CSV)</button></div>')
    capture = lead_form('scorecard-template', 'Unlock the template',
                        field('st-name', 'first_name', 'First name', ac='given-name') + field('st-email', 'email', 'Work email', 'email', ac='email', err='Enter a valid email')
                        + select('st-role', 'role', 'You are…', ['Owner', 'Silent partner or investor', 'General manager or manager', 'Bookkeeper or advisor', 'Other']) + consent('st-consent'),
                        'Unlocked', 'The full template is open above — print it, save it as PDF or download it as a spreadsheet. We also emailed you a copy.')
    body = ('<section class="hero hero-alt" aria-labelledby="h1"><div class="wrap" style="grid-template-columns:1fr"><div>' + crumbs([('Free tools', '@/tools/'), (t['name'], '')])
            + f'<p class="eyebrow">{t["k"]}</p><h1 id="h1">The Owner’s Weekly Scorecard.</h1><p class="lede">{t["blurb"]} Fill it in by hand every Monday — or let Silent Partner OS fill it in for you every morning.</p></div></div></section>'
            f'<section class="sec"><div class="wrap">{table}</div></section>'
            f'<section class="sec paper no-print"><div class="wrap calc"><div><p class="eyebrow">Free</p><h2>Unlock the full template.</h2><ul class="ticks"><li>21 lines across sales, labor, leakage, cost, cash and guests</li><li>A target column you set from your own history</li><li>Top 3 actions with an owner and a due date</li><li>Print, PDF or spreadsheet</li></ul></div><div>{capture}</div></div></section>'
            + final_cta('scorecard', h='Stop filling it in <span class="hl">by hand.</span>', lede='Silent Partner OS builds these numbers from your POS and books every morning at 7:15.'))
    p = f'tools/{t["slug"]}/'
    write(p, f'Free Owner’s Weekly Scorecard template for bars & restaurants | {BRAND}', 'Free weekly scorecard template for bar and restaurant owners: sales, labor, comps and discounts, prime cost, cash, stock and reviews, with targets and owners. Print, PDF or CSV.',
          body, active='tools', scripts=('tools',), cta='scorecard', schema=[crumbs_ld([('Free tools', 'tools/'), (t['name'], p)])])

# ------------------------------------------------------------------ START (trial wizard)
def choices(name, opts, c1=False, req=True, multi=False):
    typ = 'checkbox' if multi else 'radio'
    rq = ' required' if (req and not multi) else ''
    out = ''
    for o in opts:
        v, lab, sm = (o + ('',)) if len(o) == 2 else o
        s = f'<small>{sm}</small>' if sm else ''
        out += f'<label class="choice"><input type="{typ}" name="{name}" value="{esc(v)}"{rq}><span><span>{lab}{s}</span></span></label>'
    return f'<div class="choices{" c1" if c1 else ""}">{out}</div>'

def page_start():
    STEPS = ['Your venue', 'Size & type', 'Your tools', 'First wins', 'Create your trial']
    names = ''.join(f'<li>{s}</li>' for s in STEPS)
    s1 = ('<div class="wstep" data-label="Your venue"><h2 tabindex="-1">Let’s start with your venue.</h2><p class="sub">Two minutes, five short screens. You can go back anytime.</p><div class="fgrid">'
          + field('w-venue', 'venue_name', 'Venue name', ac='organization', full=True, err='Please enter your venue’s name')
          + '<fieldset class="field full"><legend>You are…</legend>'
          + choices('role', [('Owner', 'I run it', 'Owner or owner-operator'), ('Investor', 'I’m an investor', 'Silent partner or minority owner'), ('Manager', 'I manage it', 'GM or kitchen manager'), ('Other', 'Something else', 'Bookkeeper, advisor, other')])
          + '<span class="err" role="alert">Please choose one</span></fieldset></div></div>')
    s2 = ('<div class="wstep" data-label="Size & type" hidden><h2 tabindex="-1">How big is the operation?</h2><p class="sub">Plans are per location, so this helps us set up the right number of venues.</p><div class="fgrid">'
          '<fieldset class="field full"><legend>Locations</legend>' + choices('locations', [('1', 'One venue'), ('2–3', 'Two or three'), ('4–10', 'Four to ten'), ('11+', 'Eleven or more')]) + '<span class="err" role="alert">Please choose one</span></fieldset>'
          + select('w-type', 'venue_type', 'Type of venue', ['Sports bar', 'Bar or tavern', 'Full-service restaurant', 'Brewery or taproom', 'Nightclub or music venue', 'Other'], full=False)
          + select('w-state', 'state', 'State', ['North Dakota', 'South Dakota', 'Minnesota', 'Texas', 'Another state'], full=False) + '</div></div>')
    s3 = ('<div class="wstep" data-label="Your tools" hidden><h2 tabindex="-1">What do you run today?</h2><p class="sub">Read-only connections. Nothing in your POS or books changes.</p><div class="fgrid">'
          + select('w-pos', 'pos', 'Point of sale (POS)', ['Toast', 'Square', 'Clover', 'Aloha / NCR', 'Lightspeed', 'SpotOn', 'Another POS', 'No POS yet'])
          + '<div class="field full"><p class="note-pos" id="pos-note" role="status">Straight answer: Toast is the POS we connect to today. Leave your details anyway — we will tell you plainly when yours is supported, and nothing is set up until it is.</p></div>'
          + select('w-acct', 'accounting', 'Accounting', ['QuickBooks Online', 'QuickBooks Desktop', 'Xero', 'Another system', 'Spreadsheets only', 'None yet'])
          + '<fieldset class="field full"><legend>Also using <span class="opt">(optional)</span></legend>'
          + choices('also', [('xtraCHEF', 'xtraCHEF (invoices)'), ('Google Business Profile', 'Google Business Profile'), ('Scheduling tool', 'A scheduling tool'), ('Screens in the venue', 'TVs / screens in the venue')], multi=True)
          + '</fieldset></div></div>')
    s4 = ('<div class="wstep" data-label="First wins" hidden><h2 tabindex="-1">What do you want to see first?</h2><p class="sub">Pick any. We set these up first.</p><div class="fgrid">'
          '<fieldset class="field full" data-need-one><legend>First wins</legend>'
          + choices('goals', [('Morning digest', 'Last night, every morning'), ('Labor', 'Labor % by daypart'), ('Comps & discounts', 'Comp & discount leakage'), ('Cash', 'Cash counts and payables'),
                              ('Investor seats', 'Seats for my partners'), ('Scorecards', 'Manager scorecards'), ('Disposables', 'Disposables par & reorder'), ('Signage', 'Signage & ticker')], multi=True)
          + '<span class="err" role="alert">Pick at least one</span></fieldset>'
          '<fieldset class="field full"><legend>How do you want to get connected?</legend>'
          + choices('setup', [('Setup team', 'Have your setup team do it with me', 'Recommended today. A short call; we connect Toast and map QuickBooks with you.'),
                              ('Self-serve when ready', 'I’ll connect it myself', 'We’ll send the guided setup as soon as it opens.')], c1=True)
          + '<span class="err" role="alert">Please choose one</span></fieldset></div></div>')
    s5 = ('<div class="wstep" data-label="Create your trial" hidden><h2 tabindex="-1">Where should we send your first digest?</h2><p class="sub">14-day free trial. No card to start.</p><div class="fgrid">'
          + field('w-name', 'full_name', 'Your name', ac='name') + field('w-email', 'email', 'Work email', 'email', ac='email', err='Enter a valid email')
          + field('w-phone', 'phone', 'Mobile', 'tel', req=False, opt=True, ac='tel', hint='Only so our setup team can reach you faster.', err='Enter a valid phone number')
          + field('w-best', 'best_time', 'Best time to reach you', req=False, opt=True, hint='e.g. weekday mornings')
          + consent('w-consent') + '</div></div>')
    form = (f'<form id="trial-form" class="form-card" novalidate aria-label="Start your free trial"><p class="form-sum" role="alert" hidden></p>{s1}{s2}{s3}{s4}{s5}{hidden_fields()}'
            '<div class="wiz-nav"><button class="btn btn-o" type="button" data-back hidden>Back</button><span class="sp"></span>'
            f'<button class="btn btn-d" type="button" data-next>Continue{B.ico("arrow")}</button><button class="btn btn-p" type="submit" data-submit hidden>Start my free trial{B.ico("arrow")}</button></div></form>')
    done = ('<div class="form-card ok-panel" id="wiz-done" tabindex="-1" hidden><h3>' + B.ico('check') + 'You’re in. Here is what happens next.</h3>'
            '<ol style="padding-left:20px"><li><b>Our setup team reaches out</b> ' + ph('response time — pending decision (plan suggests next business day)', inline=True) + ' to connect Toast and map your QuickBooks accounts. Read-only.</li>'
            '<li><b>We build your dashboards</b> from your own history — targets come from your numbers, not a benchmark.</li>'
            '<li><b>Your first morning digest</b> — our goal is within 24 hours of connecting — then every morning at 7:15.</li></ol>'
            '<p style="font-weight:700;margin:16px 0 4px">What you told us</p><dl class="recap" id="wiz-recap"></dl>'
            '<span class="pv-note" data-pv>PREVIEW MODE — nothing was sent. The wizard posts to SPOS_ONBOARDING_ENDPOINT (or HubSpot) in src/site_config.py once Dylan approves where sign-ups go.</span>'
            '<div class="cta-row" style="margin-top:16px"><a class="btn btn-o" href="@/demo/" data-track="cta_click" data-cta="wiz_done_demo">Want to talk first? Book a demo</a><button class="btn btn-o" type="button" data-restart>Start over</button></div></div>'
            '<div class="form-card" id="wiz-fail" tabindex="-1" hidden><h3>That didn’t go through.</h3><p>Nothing was lost — your answers are still here.</p><button class="btn btn-p" type="button" data-retry>Try again</button></div>')
    side = ('<div class="dark" style="border-radius:18px;padding:28px"><p class="eyebrow">What you get in the trial</p><ul class="side-list">'
            '<li><span class="side-n">1</span><div><b>Morning digest</b><span>Last night at 7:15 AM, with owners on every fix.</span></div></li>'
            '<li><span class="side-n">2</span><div><b>Daily Ops & night report</b><span>Sales, guests, labor by daypart — written up for you.</span></div></li>'
            '<li><span class="side-n">3</span><div><b>Owner panel & cash</b><span>Payables and cash counts, stale counts flagged.</span></div></li>'
            '<li><span class="side-n">4</span><div><b>Seats for your partners</b><span>Read-only investor seats.</span></div></li></ul>'
            '<p style="color:#8D97A6;font-size:14px;margin:18px 0 0">14 days free · No card to start · Toast + QuickBooks Online today</p></div>')
    body = ('<section class="sec paper" style="padding-top:48px" aria-labelledby="h1"><div class="wrap"><div class="wiz-head">' + crumbs([('Start free trial', '')]).replace('#C9D1DC', 'inherit')
            + '<h1 id="h1" style="font-size:clamp(2rem,4vw,3rem)">Start your free trial.</h1><p class="lede">See your own last night tomorrow morning.</p>'
            '<div class="wiz-top"><span id="wiz-count">Step 1 of 5</span><span>About 2 minutes</span></div>'
            '<div class="prog" role="progressbar" aria-label="Sign-up progress" aria-valuemin="1" aria-valuemax="5" aria-valuenow="1"><i></i></div>'
            f'<ol class="wiz-names" aria-hidden="true">{names}</ol></div>'
            f'<div class="wiz-grid"><div class="wiz">{form}{done}</div><div>{side}</div></div></div></section>')
    write('start/', f'Start your free trial | {BRAND}', 'Start a 14-day free trial of Silent Partner OS: morning digest, Daily Ops, owner panel and cash from your Toast and QuickBooks data. No card to start.',
          body, scripts=('start',), cta='start', sitemap=True)

# ------------------------------------------------------------------ DEMO
def page_demo():
    cal = (f'<div id="cal-slot">{ph("Demo calendar embed — set DEMO_CALENDAR_URL in src/site_config.py once Dylan picks a scheduling tool. Until then, the request form on this page is the path.")}</div>')
    form = lead_form('demo-request', 'Request a demo time',
                     field('d-name', 'full_name', 'Your name', ac='name') + field('d-email', 'email', 'Work email', 'email', ac='email', err='Enter a valid email')
                     + field('d-venue', 'venue_name', 'Venue name', ac='organization') + field('d-phone', 'phone', 'Mobile', 'tel', req=False, opt=True, ac='tel', err='Enter a valid phone number')
                     + select('d-role', 'role', 'You are…', ['Owner', 'Silent partner or investor', 'Multi-unit operator', 'General manager or manager', 'Bookkeeper, CPA or advisor', 'Other'], full=False)
                     + select('d-locs', 'locations', 'Locations', ['1', '2–3', '4–10', '11+'], full=False)
                     + select('d-pos', 'pos', 'POS', ['Toast', 'Square', 'Clover', 'Aloha / NCR', 'Lightspeed', 'SpotOn', 'Other', 'None yet'], full=False)
                     + select('d-when', 'preferred_time', 'Best time', ['Weekday morning', 'Weekday afternoon', 'Weekday evening', 'Weekend'], full=False)
                     + '<div class="field full"><label for="d-q">What should we focus on? <span class="opt">(optional)</span></label><textarea id="d-q" name="notes" maxlength="1000"></textarea></div>'
                     + consent('d-consent'),
                     'Request received', 'Our team will reply to confirm a time. In the meantime, try the free leakage calculator on your own numbers.')
    body = ('<section class="hero hero-alt" aria-labelledby="h1"><div class="wrap"><div>' + crumbs([('Book a demo', '')])
            + '<p class="eyebrow">Book a demo</p><h1 id="h1">See it on a real bar’s rhythm — in 20 minutes.</h1>'
            '<p class="lede">A short walkthrough with our team: the morning digest, Daily Ops, the owner panel and cash, and how setup works for your venue.</p>'
            '<ul class="ticks" style="color:#E9EDF2"><li>What a morning looks like for an owner who is not there</li><li>How we connect Toast and QuickBooks (read-only)</li><li>Which plan fits your locations</li><li>Straight answers on what is live and what is coming soon</li></ul></div>'
            f'<div>{B.mock_owner()}</div></div></section>'
            f'<section class="sec paper"><div class="wrap calc"><div><p class="eyebrow">Pick a time</p><h2>Choose a time that works.</h2>{cal}</div><div><p class="eyebrow">Or tell us when</p><h2>Request a time.</h2>{form}</div></div></section>'
            + final_cta('demo', h='Rather just try it?', lede='Start a 14-day free trial. Our setup team still helps you connect.'))
    write('demo/', f'Book a demo | {BRAND}', 'Book a 20-minute demo of Silent Partner OS: morning digest, Daily Ops, owner panel and cash for bars and restaurants on Toast and QuickBooks.',
          body, cta='demo')

# ------------------------------------------------------------------ PRICING (DRAFT, unlinked)
def page_pricing():
    rows = [('Owner View', '$149', 'per location / month', ['Toast + QuickBooks connected', 'Daily Ops', 'Morning digest', 'Night & period reports', 'Owner panel & cash', '2 investor seats included']),
            ('Operator', '$299', 'per location / month', ['Everything in Owner View', 'Manager scorecards', 'Comp & discount leakage', 'Margins & plate cost (xtraCHEF)', 'Disposables par & reorder', 'Event calendar & reviews', 'Unlimited staff seats'])]
    plans = ''.join(f'<div class="plan{" feat" if i else ""}"><h3>{n}</h3><p class="price">{p}<small> {u}</small></p><p style="color:var(--muted)">14-day free trial</p><ul class="ticks">'
                    + ''.join(f'<li>{x}</li>' for x in feats) + f'</ul>{trial("pricing_" + n.lower().replace(" ", "_"), "Start free trial", "p" if i else "d")}</div>' for i, (n, p, u, feats) in enumerate(rows))
    extras = [('Signage & Ticker add-on', '$79 / location / month', 'Software only. Screens and players at cost.'),
              ('Extra investor seats', '$19 / seat / month', 'After the 2 included in Owner View. Read-only.'),
              ('Annual prepay', '15% off', 'Pay yearly instead of monthly.'),
              ('Self-serve setup', '$0', 'With the 14-day free trial.'),
              ('White-glove setup by our setup team', '$1,500 / location, one time', '30 days: connections, account mapping, targets, scorecards, screens, staff training.'),
              ('Silent Partner Review', '$750 / month', 'A monthly 60-minute review of your numbers with three owned action items, plus a quarterly walk-through.')]
    tbl = '<table class="tbl"><thead><tr><th>Item</th><th>Price</th><th>What it is</th></tr></thead><tbody>' + ''.join(f'<tr><td><b>{a}</b></td><td class="num">{b}</td><td>{c}</td></tr>' for a, b, c in extras) + '</tbody></table>'
    body = ('<div class="draft-banner" role="note">DRAFT – PENDING APPROVAL · Working prices from the 2027 plan · Not linked from navigation · Not for publication</div>'
            '<section class="sec paper" aria-labelledby="h1"><div class="wrap"><div class="sec-h center"><p class="eyebrow">Pricing (draft)</p><h1 id="h1">Simple, per-location pricing.</h1>'
            '<p class="lede center">Every plan starts with a 14-day free trial. No card to start.</p></div>'
            f'<div class="plans">{plans}</div><div style="max-width:900px;margin:40px auto 0"><h2 style="font-size:1.6rem">Add-ons and services</h2>{tbl}'
            '<div style="margin-top:22px">' + ph('Pricing, plan names, seat price, annual discount, setup and review fees are working assumptions from the 2027 plan — Dylan must approve before this page is linked or indexed. Contract terms (month-to-month?) and SaaS sales tax (CPA) also pending.') + '</div></div></div></section>'
            + final_cta('pricing'))
    write('pricing/', f'Pricing (draft) | {BRAND}', 'Draft pricing — pending approval.', body, cta='pricing', sitemap=False)

# ------------------------------------------------------------------ STORY
def page_story():
    body = ('<section class="hero hero-alt" aria-labelledby="h1"><div class="wrap"><div>' + crumbs([('Our story', '')])
            + '<p class="eyebrow">Our story</p><h1 id="h1">Built in a sports bar, not a lab.</h1>'
            '<p class="lede">Silent Partner OS is the system one owner built to run a sports bar in North Dakota from Texas. It still runs that bar every day.</p></div>'
            f'<div>{B.mock_digest()}</div></div></section>'
            '<section class="sec"><div class="wrap narrow legal" style="max-width:780px">'
            '<h2>The question every absent owner asks</h2>'
            '<p>Varsity Ice House is a sports bar in Grand Forks, North Dakota. One of its owners lives in Texas. Every morning he needed the same answer: <b>how did we do last night, what is off, and who owns the fix?</b></p>'
            '<p>The POS showed sales. The books showed the P&L weeks after the month closed. Managers texted when they remembered. None of it told him what to do <i>today</i>.</p>'
            '<h2>So he built the answer</h2>'
            '<p>A morning digest at 7:15. Daily Ops broken down by daypart and labor. A written night report — with every number computed from the POS, never invented. Manager scorecards. A disposables watch so the bar stops running out of cups on a Saturday. Cash counts that flag themselves when they go stale. Signage and pre-shift boards so the plan is where the team looks.</p>'
            '<p>It runs the bar every day. Now we are opening it to other owners and silent partners who have the same problem.</p>'
            '<h2>What we believe</h2><ul><li><b>Numbers come from your data, not from an AI.</b> The AI writes sentences; code computes figures.</li>'
            '<li><b>A dash is better than a guess.</b> If the data does not have it, we do not make it up.</li>'
            '<li><b>Every problem gets an owner.</b> A number nobody owns is just trivia.</li>'
            '<li><b>Tell people what is not built yet.</b> That is why you see “coming soon” labels on this site.</li></ul>'
            '<h2>Varsity Ice House, in numbers</h2>'
            + ph('Case study figures — pending Dylan’s approval. Allowed source: Varsity 2025 Year-End Board only (e.g. 2025 net sales, guests, adjusted net income). Must not claim Silent Partner OS caused any result: no before/after data exists.')
            + '<h2 style="margin-top:1.6em">The team</h2>'
            + ph('Founder name, photo and short bio — pending Dylan’s approval. Setup team / customer success contact — pending.')
            + '</div></section>' + final_cta('story'))
    write('story/', f'Our story — built inside a working sports bar | {BRAND}', 'Silent Partner OS was built by an owner to run Varsity Ice House, a sports bar in Grand Forks, ND, from Texas — and it runs there every day.',
          body, active='story', cta='story', schema=[crumbs_ld([('Our story', 'story/')])])

# ------------------------------------------------------------------ SECURITY
def page_security():
    today = [('Numbers are computed, not generated', 'Every figure in a report is computed in code from your own data. The AI only writes the sentences around them.'),
             ('Missing data shows as a dash', 'No estimates presented as facts. If the data does not have a number, you see “—”.'),
             ('Counts are re-counted, never edited', 'Cash and inventory history cannot be quietly changed.'),
             ('Each venue only sees its own data', 'Data is kept per venue. People are given access per venue.'),
             ('Access by invitation, with roles', 'Nobody signs themselves up to your numbers. Invitation links expire after 72 hours, and each person sets their own password, stored only as a salted hash.'),
             ('View-as never writes', 'When an owner previews what a manager sees, nothing can be changed from that view.'),
             ('Read-only toward your POS', 'We read your sales and labor data. We do not change anything in your POS.'),
             ('Automated tests on every change', 'The code runs an automated test suite on every change.')]
    before = [('US cloud hosting, isolated per customer', 'Your venue runs in a US cloud region in its own isolated instance, with TLS on every connection and uptime monitoring.'),
              ('Encrypted connection keys', 'Toast and QuickBooks credentials encrypted at rest and scoped read-only.'),
              ('Encrypted, tested backups', 'Nightly encrypted off-site backups with a regular restore test.'),
              ('Multi-factor sign-in', 'MFA for owner and investor seats, and an audit log per venue.'),
              ('Releases only after tests pass', 'Only changes that pass the full test suite are released, with automatic rollback and no releases during service hours.'),
              ('Your data stays yours in AI reports', 'Only your own venue’s numbers go into your reports — never another customer’s.'),
              ('Written security policies', 'Access, change management, incident response, vendor list and data retention; least-privilege keys; secret scanning.'),
              ('Incident response', 'A named on-call person, a status note to affected owners within one hour, and a written review within five business days.')]
    li = lambda items: '<ul class="sec-list">' + ''.join(f'<li><b>{t}</b><span>{d}</span></li>' for t, d in items) + '</ul>'
    body = ('<section class="hero hero-alt" aria-labelledby="h1"><div class="wrap" style="grid-template-columns:1fr"><div>' + crumbs([('Security', '')])
            + '<p class="eyebrow">Security & data</p><h1 id="h1">What is true today, and what we finish before your data arrives.</h1>'
            '<p class="lede">We would rather show you the list than make a promise we cannot back. Nothing on the right-hand list is claimed as done.</p></div></div></section>'
            f'<section class="sec"><div class="wrap sec-cols"><div class="card"><p>{chip("live")}</p><h2 style="font-size:1.6rem;margin-top:12px">True today</h2>{li(today)}</div>'
            f'<div class="card"><p>{chip("soon")}</p><h2 style="font-size:1.6rem;margin-top:12px">Committed before any outside venue connects</h2>{li(before)}</div></div>'
            '<div class="wrap" style="margin-top:28px">' + ph('Security page wording must be reviewed by Dylan and the contract engineer before launch; every “before you connect” item must be done before the first outside venue is onboarded. Security contact email — pending.') + '</div></section>'
            + final_cta('security', h='Questions about your data?', lede='Book a demo and ask us anything. We will tell you exactly where each item stands.'))
    write('security/', f'Security & data handling | {BRAND}', 'How Silent Partner OS handles your bar or restaurant data: what is true today and what is completed before any outside venue connects.',
          body, active='security', cta='security', schema=[crumbs_ld([('Security', 'security/')])])

# ------------------------------------------------------------------ PARTNERS
def page_partners():
    who = [('Bookkeepers & CPAs', 'You already see the books late. Give your bar clients a daily view — and a reason to call you about the right things.', 'clip'),
           ('Foodservice & beverage reps', 'You walk into bars every week. Bring them something that helps them run tighter.', 'box'),
           ('POS consultants', 'Your clients ask “now what?” after the install. This is the answer.', 'store'),
           ('Brokers & lenders', 'Investors in bars want visibility. An investor seat is an easy yes.', 'handshake')]
    form = lead_form('partner-interest', 'Talk about partnering',
                     field('p-name', 'full_name', 'Your name', ac='name') + field('p-email', 'email', 'Work email', 'email', ac='email', err='Enter a valid email')
                     + field('p-co', 'company', 'Company', ac='organization')
                     + select('p-type', 'partner_type', 'You are a…', ['Bookkeeper or CPA', 'Foodservice or beverage rep', 'POS consultant', 'Broker or lender', 'Other'], full=False)
                     + '<div class="field full"><label for="p-n">How many bar or restaurant clients do you work with? <span class="opt">(optional)</span></label><input id="p-n" name="client_count" type="text"></div>'
                     + consent('p-consent'),
                     'Thanks — we will be in touch', 'Our team will reach out to talk about how referrals and co-hosted owner workshops work.')
    body = ('<section class="hero hero-alt" aria-labelledby="h1"><div class="wrap" style="grid-template-columns:1fr"><div>' + crumbs([('Partners', '')])
            + '<p class="eyebrow">Partners</p><h1 id="h1">You meet bar owners every week. Help them see their business.</h1>'
            '<p class="lede">A referral program for the people restaurant owners already trust — plus co-hosted owner workshops like “Run your bar from your phone.”</p></div></div></section>'
            '<section class="sec"><div class="wrap"><div class="grid g4">' + ''.join(f'<div class="card"><div class="ico">{B.ico(i)}</div><h3>{t}</h3><p>{d}</p></div>' for t, d, i in who) + '</div>'
            '<div style="margin-top:26px">' + ph('Referral terms — pending Dylan’s approval (plan assumption: one month of subscription per paying location referred). Not shown publicly until approved.') + '</div></div></section>'
            f'<section class="sec paper"><div class="wrap calc"><div><p class="eyebrow">Get in touch</p><h2>Let’s talk.</h2><p class="lede">Tell us a little about you and the owners you work with.</p></div><div>{form}</div></div></section>')
    write('partners/', f'Partner & referral program | {BRAND}', 'Bookkeepers, CPAs, foodservice reps, POS consultants, brokers and lenders: refer bar and restaurant owners to Silent Partner OS and co-host owner workshops.',
          body, cta='partners', schema=[crumbs_ld([('Partners', 'partners/')])])

# ------------------------------------------------------------------ LEGAL
def page_privacy():
    body = ('<div class="draft-banner" role="note">DRAFT · FOR ATTORNEY REVIEW · NOT IN EFFECT</div><section class="sec"><div class="wrap legal">' + crumbs([('Privacy policy (draft)', '')]).replace('#C9D1DC', 'inherit')
            + '<h1 style="font-size:2.4rem">Privacy policy</h1><p><i>Draft prepared for attorney review. Effective date: ' + ph('date', inline=True) + '. Company: ' + ph('legal entity name and address', inline=True) + '.</i></p>'
            '<h2>1. Who we are</h2><p>Silent Partner OS (“we”, “us”) provides software that helps owners, investors and managers of bars and restaurants see their business. This policy explains what we collect on this website and in the product, why, and your choices.</p>'
            '<h2>2. What we collect on this website</h2><ul><li><b>Information you give us</b> in forms: name, email, phone, venue name, role, number of locations, the systems you use, and anything you type in a notes field.</li>'
            '<li><b>Attribution information</b>: the page you landed on, the referring site, and campaign tags in the link you followed (for example utm_source, utm_campaign, gclid). These are stored in your browser and sent with a form only when you submit it.</li>'
            '<li><b>Analytics</b>: if enabled, ' + ph('analytics tool — e.g. Google Analytics 4', inline=True) + ' collects usage data such as pages viewed and device type using cookies or similar technologies.</li>'
            '<li><b>Free tools</b>: numbers you type into the calculator or quiz are processed in your browser and are not sent to us unless you submit the email form, in which case your result is sent with it.</li></ul>'
            '<h2>3. What we collect in the product</h2><p>When a venue connects, we receive read-only business data from its systems (for example sales, labor, discounts and comps from the POS; accounts and totals from accounting; invoices; reviews). We use it only to provide the service to that venue and the people it invites.</p>'
            '<h2>4. How we use information</h2><ul><li>To respond to you, set up trials and provide the service.</li><li>To send the emails you asked for, and occasional product updates (you can unsubscribe anytime).</li><li>To understand which pages and campaigns are useful.</li><li>To keep the service secure and to meet legal obligations.</li></ul>'
            '<h2>5. Who we share it with</h2><p>Service providers that help us run the site and product, under contract: ' + ph('CRM (recommended: HubSpot), hosting provider, email provider, AI provider used to write report text, scheduling tool', inline=True) + '. We do not sell personal information.</p>'
            '<h2>6. AI-written reports</h2><p>Report text may be drafted by an AI service using that venue’s own numbers. Numbers are computed by our software, not by the AI. ' + ph('Provider name and data-retention terms', inline=True) + '</p>'
            '<h2>7. Retention</h2><p>' + ph('Retention periods for leads, trial accounts, and venue data after cancellation', inline=True) + '</p>'
            '<h2>8. Your choices and rights</h2><p>You can ask to see, correct or delete your information, and unsubscribe from emails at any time. Depending on your state, you may have additional rights. Contact: ' + ph('privacy contact email', inline=True) + '.</p>'
            '<h2>9. Children</h2><p>The site and product are for businesses and are not directed to children under 13.</p>'
            '<h2>10. Changes</h2><p>We will post changes here and update the effective date.</p></div></section>')
    write('privacy/', f'Privacy policy (draft) | {BRAND}', 'Draft privacy policy for Silent Partner OS — for attorney review.', body, cta='privacy', sitemap=True)

def page_terms():
    body = ('<div class="draft-banner" role="note">PLACEHOLDER · TERMS OF SERVICE NOT YET WRITTEN</div><section class="sec"><div class="wrap legal">' + crumbs([('Terms (placeholder)', '')]).replace('#C9D1DC', 'inherit')
            + '<h1 style="font-size:2.4rem">Terms of service</h1>'
            + ph('Terms of service and subscription agreement — to be drafted by counsel. Should cover: trial terms, per-location subscription and billing, cancellation, data ownership (the venue owns its data), acceptable use, AI-written content disclaimer, uptime/support commitments, limitation of liability, governing law, and the white-glove setup and Silent Partner Review service terms.')
            + '</div></section>')
    write('terms/', f'Terms of service (placeholder) | {BRAND}', 'Terms of service placeholder.', body, cta='terms', sitemap=False)

def page_404():
    body = ('<section class="hero" style="min-height:60vh"><div class="wrap" style="grid-template-columns:1fr"><div><p class="eyebrow">404</p><h1>That page took the night off.</h1>'
            f'<p class="lede">The link may be old. Try the home page, or start a free trial.</p><div class="cta-row">{btn("@/", "Go home", "p", "404_home")}{trial("404_trial", kind="g")}</div></div></div></section>')
    write('404.html', f'Page not found | {BRAND}', 'Page not found.', body, sitemap=False, cta='404')

# ------------------------------------------------------------------ static + seo files
def copy_static():
    if os.path.isdir(OUT):
        for n in os.listdir(OUT):
            p = os.path.join(OUT, n)
            if n in ('.git',):
                continue
            shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
    os.makedirs(OUT, exist_ok=True)
    shutil.copytree(STATIC, os.path.join(OUT, 'assets'))
    with open(os.path.join(OUT, 'assets', 'img', 'favicon.svg'), 'w') as fh:
        fh.write(B.FAVICON_SVG)
    with open(os.path.join(OUT, 'assets', 'img', 'logo.svg'), 'w') as fh:
        fh.write(B.FAVICON_SVG)
    open(os.path.join(OUT, '.nojekyll'), 'w').close()

def seo_files():
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for p, _, inc in PAGES:
        if inc:
            pr = '1.0' if p == '' else ('0.9' if p in ('start/', 'demo/') else '0.7')
            sm.append(f'  <url><loc>{url(p)}</loc><lastmod>2026-12-08</lastmod><priority>{pr}</priority></url>')
    sm.append('</urlset>')
    with open(os.path.join(OUT, 'sitemap.xml'), 'w') as fh:
        fh.write('\n'.join(sm) + '\n')
    rb = ('# PREVIEW: block everything. At launch set PREVIEW=False in src/site_config.py and rebuild.\nUser-agent: *\nDisallow: /\n' if SC.PREVIEW
          else f'User-agent: *\nAllow: /\nDisallow: /pricing/\nDisallow: /terms/\nSitemap: {url("sitemap.xml")}\n')
    with open(os.path.join(OUT, 'robots.txt'), 'w') as fh:
        fh.write(rb)

def main():
    copy_static()
    page_home()
    for a in C.AUDIENCES:
        page_audience(a)
    page_features_index()
    for f in C.FEATURES:
        page_feature(f)
    page_tools_index(); page_calculator(); page_quiz(); page_scorecard()
    page_start(); page_demo(); page_pricing(); page_story(); page_security(); page_partners(); page_privacy(); page_terms(); page_404()
    seo_files()
    with open(os.path.join(OUT, 'pages.json'), 'w') as fh:
        json.dump([{'path': p or '/', 'title': t, 'in_sitemap': s} for p, t, s in PAGES], fh, indent=1)
    print(f'built {len(PAGES)} pages -> {OUT}')

if __name__ == '__main__':
    main()
