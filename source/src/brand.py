"""Brand assets and small UI atoms (icons, logo, mock product panels). All mock numbers are SAMPLE data for a
fictional 'Sample Tavern' and are labelled SAMPLE DATA on screen."""

# REAL SPOS brand (copied read-only from https://silentpartneros.com/static/brand/ ; repo path app/static/brand/):
#   apple-touch.png = the app's top-bar and login mark (white rounded tile with the blue SP), favicon-32.png, sp-lockup-dark.png
# The app's wordmark is plain text ".sp-word" = "SILENT PARTNER" (DM Sans 600, +.08em tracking); "OS" is set in the accent ink.
def wordmark(R='@/'):
    return (f'<img class="mark" src="{R}assets/brand/apple-touch.png" width="28" height="28" alt="" decoding="async">'
            '<span class="wm">Silent Partner<span class="os">OS</span></span>')

_P = {
 'sun': '<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
 'chart': '<path d="M3 3v18h18"/><path d="M7 15l4-4 3 3 5-6"/>',
 'moon': '<path d="M21 12.8A9 9 0 1 1 11.2 3a7 7 0 0 0 9.8 9.8z"/>',
 'wallet': '<rect x="2" y="6" width="20" height="14" rx="2"/><path d="M16 13h2M2 10h20M6 6V4h12v2"/>',
 'users': '<circle cx="9" cy="8" r="4"/><path d="M2 21a7 7 0 0 1 14 0M16 4a4 4 0 0 1 0 8M22 21a7 7 0 0 0-4-6.3"/>',
 'clip': '<rect x="5" y="4" width="14" height="18" rx="2"/><path d="M9 4V2h6v2M9 11h6M9 15h6M9 19h3"/>',
 'pct': '<path d="M19 5L5 19"/><circle cx="7" cy="7" r="2.5"/><circle cx="17" cy="17" r="2.5"/>',
 'tag': '<path d="M20.6 13.4l-7.2 7.2a2 2 0 0 1-2.8 0L3 13V3h10l7.6 7.6a2 2 0 0 1 0 2.8z"/><circle cx="8" cy="8" r="1.5"/>',
 'box': '<path d="M21 8l-9-5-9 5 9 5 9-5zM3 8v8l9 5 9-5V8M12 13v8"/>',
 'cal': '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
 'tv': '<rect x="2" y="4" width="20" height="13" rx="2"/><path d="M8 21h8M12 17v4"/>',
 'shield': '<path d="M12 2l8 3v6c0 5-3.4 9.4-8 11-4.6-1.6-8-6-8-11V5l8-3z"/><path d="M9 12l2 2 4-4"/>',
 'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>',
 'check': '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
 'lock': '<rect x="4" y="11" width="16" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
 'star': '<path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9L12 3z"/>',
 'menu': '<path d="M4 7h16M4 12h16M4 17h16"/>',
 'calc': '<rect x="5" y="2" width="14" height="20" rx="2"/><path d="M8 6h8M8 11h2M14 11h2M8 15h2M14 15h2M8 19h2M14 19h2"/>',
 'pulse': '<path d="M3 12h4l3-8 4 16 3-8h4"/>',
 'store': '<path d="M3 9l1.5-5h15L21 9M3 9v11h18V9M3 9h18M9 20v-6h6v6"/>',
 'handshake': '<path d="M8 12l3 3 6-6M3 12l4-4 3 1 2-2 3 1 6 5-7 7-3-1-2 1-6-6"/>',
}

def ico(name, cls=''):
    return (f'<svg class="{cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            f'stroke-linejoin="round" aria-hidden="true" focusable="false">{_P[name]}</svg>')

# ------------------------------------------------------------------ mock product panels (SAMPLE DATA)
def _bar(title):
    return ('<div class="mock-bar"><img src="@/assets/brand/apple-touch.png" alt="" width="22" height="22"><span class="t">SILENT PARTNER</span>'
            f'<span class="sw">Sample Tavern</span><span class="bt">{title}</span><span class="sample">SAMPLE DATA</span></div>')

def _kpi(l, v, d='', cls=''):
    return f'<div class="kpi"><div class="l">{l}</div><div class="v">{v}</div><div class="d {cls}">{d}</div></div>'

def _row(dot, name, val, tag=''):
    return f'<div class="row"><span class="dot {dot}"></span><span class="n">{name}</span>{tag}<span class="v">{val}</span></div>'

def mock_digest(phone=True):
    inner = (_bar('Morning Digest · 7:15 AM') + '<div class="mock-b">'
             '<p class="mini-h">Sample Tavern · last night</p><p class="mini-s">Fictional venue · numbers are illustrative only</p>'
             '<div class="kpis" style="grid-template-columns:repeat(2,1fr)">'
             + _kpi('Net sales', '$8,000', '▲ vs. same night avg', 'up') + _kpi('Guests', '400', 'Ticket avg $20.00', '')
             + _kpi('Labor %', '25.0%', '▲ over target', 'dn') + _kpi('Comps + disc.', '3.0%', 'At target', 'up') + '</div>'
             '<div class="prose"><b>3 things to look at</b><br>1. Labor ran over target from 9–11 PM <span class="own">GM</span><br>'
             '2. Two disposables are under par <span class="own">KM</span><br>3. Cash count at the bar is stale <span class="own">Owner</span></div>'
             '</div>')
    if not phone:
        return f'<div class="mock" role="img" aria-label="Sample morning digest screen with illustrative numbers">{inner}</div>'
    return (f'<div class="phone" role="img" aria-label="Sample morning digest on a phone, illustrative numbers"><div class="scr"><div class="notch"><i></i></div>'
            f'<div class="mock">{inner}</div></div></div>')

def mock_dailyops():
    hs = [38, 52, 61, 70, 88, 100, 74]
    bars = ''.join(f'<span style="height:{h}%"{" class=lo" if h < 45 else ""}></span>' for h in hs)
    labels = ''.join(f'<span>{d}</span>' for d in ['M', 'T', 'W', 'T', 'F', 'S', 'S'])
    return (f'<div class="mock" role="img" aria-label="Sample Daily Ops dashboard, illustrative numbers">{_bar("Daily Ops · Sample Tavern")}<div class="mock-b">'
            '<div class="kpis">' + _kpi('Net', '$8,000', '▲ 4.0%', 'up') + _kpi('Guests', '400', '▼ 2.0%', 'dn') + _kpi('Ticket avg', '$20.00', '▲ 6.0%', 'up')
            + _kpi('Labor %', '25.0%', 'FOH 14 · BOH 11', 'warn') + '</div>'
            f'<div class="bars">{bars}</div><div class="bar-l">{labels}</div>'
            '<div class="rows">' + _row('g', 'Dinner 5–9 PM', '$4,800', '<span class="tag g">on pace</span>')
            + _row('y', 'Late night 9 PM–close', '$2,400', '<span class="tag y">labor high</span>')
            + _row('s', 'Lunch 11 AM–2 PM', '$800', '<span class="tag">slow</span>') + '</div></div></div>')

def mock_night():
    return (f'<div class="mock" role="img" aria-label="Sample night report, illustrative text">{_bar("Night report · Sample Tavern")}<div class="mock-b">'
            '<p class="mini-h">Friday, sample week</p><p class="mini-s">Numbers computed from the POS · words written around them</p>'
            '<div class="prose">Net sales were <b>$8,000</b> on <b>400</b> guests, a <b>$20.00</b> ticket. Labor finished at <b>25.0%</b>, '
            'above the <b>23.0%</b> target, mostly between 9 and 11 PM. Comps and discounts held at <b>3.0%</b> of gross. '
            'Late night carried <b>30%</b> of sales. <br><br><b>Owner question for tomorrow:</b> can the second bartender cut at 10:30?</div>'
            '<div class="rows">' + _row('g', 'Report source', 'POS export · 7:15 AM') + _row('s', 'A number the data lacks', '—') + '</div></div></div>')

def mock_owner():
    return (f'<div class="mock" role="img" aria-label="Sample owner panel and cash view, illustrative numbers">{_bar("Owner panel · Cash")}<div class="mock-b">'
            '<div class="kpis" style="grid-template-columns:repeat(3,1fr)">' + _kpi('Month-to-date net', '$120,000', 'Sample', '')
            + _kpi('Payables due 7 days', '$9,000', 'Sample', 'warn') + _kpi('Cash on hand', '$6,500', 'Counted', 'up') + '</div>'
            '<div class="rows">' + _row('g', 'Safe', '$3,000', '<span class="tag g">counted today</span>')
            + _row('g', 'Tills (3)', '$1,500', '<span class="tag g">counted today</span>')
            + _row('r', 'ATM', '$1,200', '<span class="tag r">count stale · 4 days</span>')
            + _row('y', 'Deposits in transit', '$800', '<span class="tag y">1 pending</span>') + '</div></div></div>')

def mock_leak():
    return (f'<div class="mock" role="img" aria-label="Sample comp and discount leakage view, illustrative numbers">{_bar("Comp & discount leakage")}<div class="mock-b">'
            '<div class="kpis" style="grid-template-columns:repeat(3,1fr)">' + _kpi('Comps % gross', '1.8%', 'Target 1.5%', 'dn')
            + _kpi('Discounts % gross', '2.4%', 'Target 2.0%', 'dn') + _kpi('Over target / wk', '$420', 'Sample', 'warn') + '</div>'
            '<div class="rows">' + _row('r', 'Manager comp · Sat late night', '$160', '<span class="tag r">3× median</span>')
            + _row('y', 'Open discount · no reason code', '$95', '<span class="tag y">review</span>')
            + _row('g', 'Happy hour discount', '$310', '<span class="tag g">planned</span>') + '</div></div></div>')

def mock_scorecard():
    return (f'<div class="mock" role="img" aria-label="Sample manager scorecard, illustrative numbers">{_bar("Manager scorecards · this week")}<div class="mock-b">'
            '<div class="rows">' + _row('g', 'GM · Labor % vs. target', '23.5% / 24%', '<span class="tag g">hit</span>')
            + _row('r', 'GM · Comps % vs. target', '1.8% / 1.5%', '<span class="tag r">miss</span>')
            + _row('g', 'KM · Plate cost vs. target', '29% / 30%', '<span class="tag g">hit</span>')
            + _row('y', 'KM · Disposables under par', '2 items', '<span class="tag y">watch</span>')
            + _row('g', 'FOH · Review replies within 48h', '6 / 6', '<span class="tag g">hit</span>') + '</div></div></div>')

def mock_disposables():
    return (f'<div class="mock" role="img" aria-label="Sample disposables par and reorder list, illustrative numbers">{_bar("Disposables · par & reorder")}<div class="mock-b">'
            '<div class="rows">' + _row('r', '16 oz cups', '2 days left', '<span class="tag r">reorder now</span>')
            + _row('y', 'To-go clamshells', '5 days left', '<span class="tag y">order this week</span>')
            + _row('g', 'Napkins', '18 days left', '<span class="tag g">ok</span>')
            + _row('s', 'Straws', 'count 9 days old', '<span class="tag">stale</span>') + '</div></div></div>')

def mock_margin():
    return (f'<div class="mock" role="img" aria-label="Sample plate cost and vendor price view, illustrative numbers">{_bar("Margins · plate cost")}<div class="mock-b">'
            '<div class="rows">' + _row('r', 'Wings (10)', '36% cost', '<span class="tag r">vendor price ▲</span>')
            + _row('g', 'Burger', '28% cost', '<span class="tag g">ok</span>')
            + _row('y', 'Nachos', '33% cost', '<span class="tag y">watch</span>')
            + _row('g', 'Draft beer (pint)', '22% cost', '<span class="tag g">ok</span>') + '</div></div></div>')

def mock_events():
    return (f'<div class="mock" role="img" aria-label="Sample event calendar and reviews, illustrative">{_bar("Next 90 days · Reviews")}<div class="mock-b">'
            '<div class="rows">' + _row('g', 'Sat · Big game watch party', 'staffed', '<span class="tag g">locked</span>')
            + _row('y', 'Fri · Private party, 40 guests', 'quote sent', '<span class="tag y">pending</span>')
            + _row('s', 'New Google review · 2 days ago', 'reply drafted', '<span class="tag">owner reply</span>') + '</div></div></div>')

def mock_signage():
    return (f'<div class="mock" role="img" aria-label="Sample LED ticker and pre-shift board, illustrative">{_bar("Signage & ticker")}'
            '<div class="ticker">SAMPLE · TONIGHT: TRIVIA 8 PM · <b>KITCHEN OPEN TIL MIDNIGHT</b> · HAPPY HOUR 3–6 · </div><div class="mock-b">'
            '<div class="rows">' + _row('g', 'Pre-shift board · game guide', 'live on screen 2')
            + _row('g', 'BOH sales board', 'live on screen 3') + _row('s', 'Vestibule playlist', '6 slides') + '</div></div></div>')

def mock_investor():
    return (f'<div class="mock" role="img" aria-label="Sample read-only investor seat, illustrative numbers">{_bar("Investor seat · read-only")}<div class="mock-b">'
            '<p class="mini-h">Sample Tavern · this week</p><p class="mini-s">Read-only · no edits, no pay data</p>'
            '<div class="kpis" style="grid-template-columns:repeat(3,1fr)">' + _kpi('Net sales', '$52,000', 'Sample', '')
            + _kpi('Labor %', '24.0%', 'Sample', '') + _kpi('Cash counted', 'Yes', 'Sample', 'up') + '</div>'
            '<div class="prose"><b>Night report</b> is attached every morning. Questions go to the operator inside the app, not by phone.</div></div></div>')

MOCKS = {'digest': mock_digest, 'dailyops': mock_dailyops, 'night': mock_night, 'owner': mock_owner, 'leak': mock_leak,
         'scorecard': mock_scorecard, 'disposables': mock_disposables, 'margin': mock_margin, 'events': mock_events,
         'signage': mock_signage, 'investor': mock_investor}
