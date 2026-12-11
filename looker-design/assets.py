"""Generates the Looker Studio background/sidebar images that match looker-redesign-mockup.png.
Coordinates are Looker canvas px (canvas 1440 wide, sidebar 0-240). Rendered at 2x."""
import pathlib, sys
sys.path.insert(0, '.')
from build import icon, INK, INK2, INK3, MUTED, LINE, INDIGO, TEAL, AMBER, VIOLET, CORAL

OUT = pathlib.Path('/home/claude/looker-assets'); OUT.mkdir(exist_ok=True)
CSS = f'''*{{box-sizing:border-box;margin:0;padding:0}}body{{font-family:Roboto,sans-serif;-webkit-font-smoothing:antialiased;position:relative;overflow:hidden}}
.a{{position:absolute}}'''

NAV = [('layout-dashboard', 'Overview', 'overview'), ('trending-up', 'Traffic & sources', 'traffic'), ('shopping-cart', 'Purchase journey', 'purchase'),
       ('wallet', 'Revenue & upsell', 'revenue'), ('monitor-smartphone', 'Audience & devices', 'audience'), ('filter', 'Funnel steps', 'funnel')]
NAV_Y0, NAV_PITCH = 130, 50

def sidebar():
    h = 600
    rows = ''.join(f'<div class="a" style="left:32px;top:{NAV_Y0 + i*NAV_PITCH + 11}px">{icon(ic, 18, "#94A3B8")}</div>' for i, (ic, _, _) in enumerate(NAV))
    html = f'''<style>{CSS}body{{width:240px;height:{h}px;background:#0F172A}}</style>
    <div class="a" style="left:24px;top:24px;width:36px;height:36px;border-radius:9px;background:{INDIGO};display:flex;align-items:center;justify-content:center">{icon('filter', 18, '#fff')}</div>
    <div class="a" style="left:72px;top:24px"><div style="color:#fff;font-size:15px;font-weight:600;line-height:18px">Question Funnel</div><div style="color:#94A3B8;font-size:12px;line-height:18px">Marketing analytics</div></div>
    <div class="a" style="left:20px;right:20px;top:80px;height:1px;background:#1E293B"></div>
    <div class="a" style="left:32px;top:100px;color:#64748B;font-size:11px;font-weight:500;letter-spacing:.08em">REPORTS</div>
    {rows}
    <div class="a" style="left:20px;top:450px;width:200px;height:110px;border-radius:10px;background:#1E293B;padding:14px">
      <div style="color:#E2E8F0;font-size:12px;font-weight:500;margin-bottom:4px">Data sources</div>
      <div style="color:#94A3B8;font-size:12px;line-height:18px">Google Analytics 4 · Shopify ·<br>HubSpot. Refreshes hourly.</div>
      <div style="display:flex;align-items:center;gap:6px;margin-top:10px">{icon('zap', 14, '#A5B4FC')}</div></div>'''
    return 'sidebar', 240, h, html

def active(i):
    ic, label, key = NAV[i]
    html = f'''<style>{CSS}body{{width:220px;height:40px;background:#0F172A}}</style>
    <div class="a" style="left:0;top:8px;width:3px;height:24px;border-radius:0 3px 3px 0;background:#6E8BFF"></div>
    <div class="a" style="left:20px;top:0;width:200px;height:40px;border-radius:8px;background:#1E293B;display:flex;align-items:center;gap:12px;padding-left:12px;color:#fff;font-size:14px;font-weight:500">{icon(ic, 18, '#fff')}<span>{label}</span></div>'''
    return f'active-{key}', 220, 40, html

KPIS = [('users', 'Total visitors', 'Unique users on site', INDIGO, '#EEF2FF'),
        ('mouse-pointer-click', 'Buy clicks', 'Buy button clicks', INDIGO, '#EEF2FF'),
        ('user-plus', 'Sign-up clicks', 'Sign up button clicks', AMBER, '#FEF6E7'),
        ('circle-check', 'Sign-ups', 'HubSpot form fills', CORAL, '#FDECEC'),
        ('shopping-bag', 'Purchases', 'Shopify orders', VIOLET, '#F1EDFC'),
        ('banknote', 'Revenue', 'Incl. upsell revenue', TEAL, '#E7F6F4')]

def box(x, y, w, h, inner=''):
    return (f'<div class="a" style="left:{x-240}px;top:{y}px;width:{w}px;height:{h}px;background:#fff;border:1px solid {LINE};'
            f'border-radius:12px;box-shadow:0 1px 2px rgba(16,24,40,.05)">{inner}</div>')

def card(x, y, w, h, ic, title, sub, extra=''):
    inner = (f'<div class="a" style="left:20px;top:20px;width:28px;height:28px;border-radius:7px;background:#F2F4F7;display:flex;align-items:center;justify-content:center">{icon(ic, 16, INK3)}</div>'
             f'<div class="a" style="left:58px;top:18px"><div style="font-size:15px;font-weight:600;color:{INK};line-height:18px">{title}</div>'
             f'<div style="font-size:12px;color:{INK3};line-height:16px;margin-top:3px">{sub}</div></div>{extra}')
    return box(x, y, w, h, inner)

def sublabel(top, text):
    return f'<div class="a" style="left:20px;top:{top}px;font-size:11px;font-weight:600;color:{INK2};letter-spacing:.06em">{text}</div>'

def page(key, crumb, title, sub, cards, H):
    kpi = ''
    for i, (ic, l, cap, c, bg) in enumerate(KPIS):
        x = 280 + i*190
        kpi += box(x, 170, 170, 110,
            f'<div class="a" style="left:16px;top:16px;width:32px;height:32px;border-radius:8px;background:{bg};display:flex;align-items:center;justify-content:center">{icon(ic, 18, c)}</div>'
            f'<div class="a" style="left:58px;top:24px;font-size:13px;font-weight:500;color:{INK2}">{l}</div>'
            f'<div class="a" style="left:16px;top:88px;font-size:12px;color:{MUTED}">{cap}</div>')
    html = f'''<style>{CSS}body{{width:1200px;height:{H}px;background:#F5F7FA}}</style>
    <div class="a" style="left:0;top:0;width:1200px;height:70px;background:#fff;border-bottom:1px solid {LINE}"></div>
    <div class="a" style="left:40px;top:26px;font-size:13px;color:{INK3}">Reports / <b style="color:{INK};font-weight:500">{crumb}</b></div>
    <div class="a" style="left:700px;top:22px;width:150px;height:26px;border-radius:13px;background:#ECFDF3;border:1px solid #ABEFC6;display:flex;align-items:center;justify-content:center;gap:6px;font-size:12px;color:#067647"><i style="width:6px;height:6px;border-radius:50%;background:#17B26A;display:inline-block"></i>Live · Google Analytics 4</div>
    <div class="a" style="left:40px;top:96px;font-size:24px;font-weight:600;color:{INK};letter-spacing:-.01em">{title}</div>
    <div class="a" style="left:40px;top:132px;font-size:14px;color:{INK3}">{sub}</div>
    {kpi}{''.join(cards)}
    <div class="a" style="left:40px;top:{H-36}px;width:1120px;display:flex;justify-content:space-between;font-size:12px;color:{MUTED}"><span>Source: Google Analytics 4 (GA4), Shopify and HubSpot events.</span><span>GA4 can take a few hours to process new events.</span></div>'''
    return f'bg-{key}', 1200, H, html

funnels = card(1040, 300, 360, 360, 'filter', 'Conversion funnels', 'People who reached each step',
               sublabel(74, 'PURCHASE PATH') + f'<div class="a" style="left:20px;right:20px;top:210px;height:1px;background:{LINE}"></div>' + sublabel(226, 'SIGN-UP PATH'))
R2, R3, R4 = 300, 680, 1000
PAGES = [
  page('overview', 'Overview', 'Funnel overview', 'Click-to-purchase and sign-up performance for the landing page, Shopify store and HubSpot form.', [
    card(280, R2, 740, 360, 'chart-column', 'Funnel actions by hour', 'Every tracked step, stacked per hour'), funnels,
    card(280, R3, 360, 300, 'globe', 'Traffic sources', 'Share of visitors by channel'),
    card(660, R3, 360, 300, 'monitor-smartphone', 'Devices', 'Share of visitors by device'),
    card(1040, R3, 360, 300, 'file-text', 'Top pages', 'Page views in period'),
    card(280, R4, 360, 300, 'trending-up', 'Revenue trend', 'Running total of purchase revenue'),
    card(660, R4, 360, 300, 'package', 'Products sold', 'Main product and upsell'),
    card(1040, R4, 360, 300, 'clock', 'Recent activity', 'Latest funnel events')], 1360),
  page('traffic', 'Traffic & sources', 'Traffic & sources', 'Where visitors come from and which pages they view.', [
    card(280, R2, 740, 360, 'file-text', 'Top pages', 'Page views in period'),
    card(1040, R2, 360, 360, 'globe', 'Traffic sources', 'Share of visitors by channel'),
    card(280, R3, 550, 300, 'map-pin', 'Visitors by location', 'Users by country'),
    card(850, R3, 550, 300, 'link', 'Source / medium', 'Visitors and sessions by source')], 1040),
  page('purchase', 'Purchase journey', 'Purchase journey', 'From Buy click to checkout to completed Shopify order.', [
    card(280, R2, 740, 360, 'chart-column', 'Purchase path by hour', 'Buy, checkout and purchase events per hour'),
    card(1040, R2, 360, 360, 'filter', 'Purchase funnel', 'People who reached each step'),
    card(280, R3, 740, 300, 'clock', 'Purchase activity', 'Latest purchase-path events'),
    card(1040, R3, 360, 300, 'package', 'Products sold', 'Main product and upsell')], 1040),
  page('revenue', 'Revenue & upsell', 'Revenue & upsell', 'Shopify revenue over time and what was sold, including the upsell.', [
    card(280, R2, 740, 360, 'trending-up', 'Revenue trend', 'Running total of purchase revenue'),
    card(1040, R2, 360, 360, 'filter', 'Purchase funnel', 'People who reached each step'),
    card(280, R3, 1120, 300, 'package', 'Products sold', 'Items and revenue, including the upsell')], 1040),
  page('audience', 'Audience & devices', 'Audience & devices', 'Where visitors are and what they browse with.', [
    card(280, R2, 740, 360, 'map-pin', 'Visitors by location', 'Users by country'),
    card(1040, R2, 360, 360, 'monitor-smartphone', 'Devices', 'Share of visitors by device'),
    card(280, R3, 550, 300, 'compass', 'Browsers', 'Visitors by browser'),
    card(850, R3, 550, 300, 'laptop', 'Operating systems', 'Visitors and sessions by OS')], 1040),
  page('funnel', 'Funnel steps', 'Funnel steps', 'Every tracked step for the purchase and sign-up paths.', [
    card(280, R2, 740, 360, 'chart-column', 'Funnel actions by hour', 'Every tracked step, stacked per hour'), funnels,
    card(280, R3, 1120, 300, 'list-ordered', 'Funnel steps', 'People and total actions per step')], 1040),
]

if __name__ == '__main__':
    from playwright.sync_api import sync_playwright
    jobs = [sidebar()] + [active(i) for i in range(6)] + PAGES
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for name, w, h, html in jobs:
            pg = b.new_page(viewport={'width': w, 'height': h}, device_scale_factor=2)
            pg.set_content('<!DOCTYPE html><html><head><meta charset="utf-8"></head><body>' + html.split('</style>', 1)[1] + '</body></html>')
            pg.add_style_tag(content=html.split('</style>', 1)[0].replace('<style>', ''))
            pg.wait_for_timeout(150)
            pg.screenshot(path=str(OUT / f'{name}.png'))
            pg.close()
        b.close()
    for f in sorted(OUT.iterdir()): print(f.name, f.stat().st_size)
