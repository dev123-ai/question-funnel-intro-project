import re, math, pathlib
ICON_DIR = pathlib.Path('node_modules/lucide-static/icons')

def icon(name, size=18, color='currentColor', sw=2):
    s = (ICON_DIR / f'{name}.svg').read_text()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    s = re.sub(r'width="\d+"', f'width="{size}"', s, 1)
    s = re.sub(r'height="\d+"', f'height="{size}"', s, 1)
    s = s.replace('stroke="currentColor"', f'stroke="{color}"').replace('stroke-width="2"', f'stroke-width="{sw}"')
    s = re.sub(r'class="[^"]*"', '', s)
    return s.strip()

# ---------- palette ----------
INK = '#101828'; INK2 = '#475467'; INK3 = '#667085'; MUTED = '#98A2B3'; LINE = '#EAECF0'; GRID = '#F2F4F7'
INDIGO = '#3355D6'; TEAL = '#12A594'; AMBER = '#F2A20C'; VIOLET = '#7C5CDB'; CORAL = '#E5484D'
SERIES = [('Clicked Sign Up', AMBER), ('Completed sign-up', CORAL), ('Clicked Buy', INDIGO), ('Started checkout', TEAL), ('Purchased', VIOLET)]

# ---------- real data from the GA4 report (1–11 Dec 2026) ----------
hours = ['10 Dec 05:00', '10 Dec 07:00', '10 Dec 08:00', '10 Dec 09:00', '10 Dec 13:00', '11 Dec 00:00']
stack = {  # per hour, by funnel step
    'Clicked Sign Up':   [6, 1, 1, 0, 1, 2],
    'Completed sign-up': [5, 1, 0, 0, 0, 0],
    'Clicked Buy':       [2, 1, 3, 0, 1, 1],
    'Started checkout':  [3, 1, 1, 2, 1, 0],
    'Purchased':         [1, 0, 0, 0, 0, 0],
}

def stacked_columns(w, h):
    pl, pr, pt, pb = 34, 8, 10, 30
    cw, ch = w - pl - pr, h - pt - pb
    ymax = 20
    out = [f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}">']
    for v in range(0, ymax + 1, 5):
        y = pt + ch - v / ymax * ch
        out.append(f'<line x1="{pl}" x2="{w-pr}" y1="{y:.1f}" y2="{y:.1f}" stroke="{GRID if v else "#D0D5DD"}" stroke-width="1"/>')
        out.append(f'<text x="{pl-10}" y="{y+4:.1f}" text-anchor="end" class="ax">{v}</text>')
    n = len(hours); slot = cw / n; bw = 34
    for i, lab in enumerate(hours):
        x = pl + slot * i + (slot - bw) / 2
        base = pt + ch
        segs = [(c, stack[name][i]) for name, c in SERIES if stack[name][i]]
        for k, (c, v) in enumerate(segs):
            hh = v / ymax * ch
            top = base - hh
            gap = 2 if k < len(segs) - 1 else 0
            if k == len(segs) - 1:
                r = 4
                out.append(f'<path d="M{x},{base} V{top+r} Q{x},{top} {x+r},{top} H{x+bw-r} Q{x+bw},{top} {x+bw},{top+r} V{base} Z" fill="{c}"/>')
            else:
                out.append(f'<rect x="{x}" y="{top+gap:.1f}" width="{bw}" height="{max(hh-gap,1):.1f}" fill="{c}"/>')
            base = top
        tot = sum(v for _, v in segs)
        out.append(f'<text x="{x+bw/2}" y="{base-6:.1f}" text-anchor="middle" class="lbl">{tot}</text>')
        d, t = lab.split(' ')[0] + ' ' + lab.split(' ')[1], lab.split(' ')[2]
        out.append(f'<text x="{x+bw/2}" y="{h-14}" text-anchor="middle" class="ax">{d}</text>')
        out.append(f'<text x="{x+bw/2}" y="{h-1}" text-anchor="middle" class="ax2">{t}</text>')
    out.append('</svg>')
    return ''.join(out)

def funnel_bars(steps, color, w):
    top = steps[0][1]
    rows = []
    for i, (name, v) in enumerate(steps):
        pct = v / top * 100
        rows.append(f'''<div class="fr"><div class="fl"><span>{name}</span><span><b>{v}</b> <em>· {pct:.0f}%</em></span></div>
        <div class="ft"><div class="fb" style="width:{max(pct,3):.0f}%;background:{color};opacity:{1 - i*0.22:.2f}"></div></div></div>''')
    return ''.join(rows)

def donut(parts, size=150, th=22):
    r = (size - th) / 2; cx = cy = size / 2; C = 2 * math.pi * r
    out = [f'<svg width="{size}" height="{size}" viewBox="0 0 {size} {size}" style="transform:rotate(-90deg)">']
    off = 0
    for _, v, c in parts:
        L = v / 100 * C
        out.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{c}" stroke-width="{th}" stroke-dasharray="{max(L-2,0):.1f} {C:.1f}" stroke-dashoffset="{-off:.1f}"/>')
        off += L
    out.append('</svg>')
    return ''.join(out)

def donut_card(parts, center_val, center_lab):
    leg = ''.join(f'<div class="lg"><i style="background:{c}"></i><span>{n}</span><b>{v:g}%</b></div>' for n, v, c in parts)
    return f'''<div class="dwrap"><div class="dchart">{donut(parts)}<div class="dc"><b>{center_val}</b><span>{center_lab}</span></div></div>
    <div class="dleg">{leg}</div></div>'''

def revenue_line(w, h):
    pl, pr, pt, pb = 40, 22, 10, 24
    cw, ch = w - pl - pr, h - pt - pb
    days = list(range(1, 12)); vals = [0]*9 + [28, 28]
    ymax = 30
    pts = [(pl + (d-1)/10*cw, pt + ch - v/ymax*ch) for d, v in zip(days, vals)]
    out = [f'<svg width="{w}" height="{h}">']
    for v in (0, 10, 20, 30):
        y = pt + ch - v/ymax*ch
        out.append(f'<line x1="{pl}" x2="{w-pr}" y1="{y}" y2="{y}" stroke="{GRID if v else "#D0D5DD"}"/>')
        out.append(f'<text x="{pl-8}" y="{y+4}" text-anchor="end" class="ax">${v}</text>')
    area = f'M{pts[0][0]},{pt+ch} ' + ' '.join(f'L{x:.1f},{y:.1f}' for x, y in pts) + f' L{pts[-1][0]},{pt+ch} Z'
    out.append(f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{INDIGO}" stop-opacity=".18"/><stop offset="1" stop-color="{INDIGO}" stop-opacity="0"/></linearGradient></defs>')
    out.append(f'<path d="{area}" fill="url(#g)"/>')
    out.append('<polyline fill="none" stroke="%s" stroke-width="2" points="%s"/>' % (INDIGO, ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts)))
    x, y = pts[9]
    out.append(f'<circle cx="{x}" cy="{y}" r="4.5" fill="{INDIGO}" stroke="#fff" stroke-width="2"/>')
    out.append(f'<text x="{x-8}" y="{y-10}" text-anchor="end" class="lbl">$28.00 · first order</text>')
    for d in (1, 3, 5, 7, 9, 11):
        out.append(f'<text x="{pl+(d-1)/10*cw:.1f}" y="{h-4}" text-anchor="middle" class="ax">{d} Dec</text>')
    out.append('</svg>')
    return ''.join(out)

def table(cols, rows, aligns, bar_col=None, bar_max=None):
    th = ''.join(f'<th style="text-align:{a}">{c}</th>' for c, a in zip(cols, aligns))
    trs = ''
    for r in rows:
        tds = ''
        for j, (v, a) in enumerate(zip(r, aligns)):
            if j == bar_col:
                pct = float(str(v).replace('$', '')) / bar_max * 100
                tds += f'<td style="text-align:{a}"><div class="tb"><div style="width:{pct:.0f}%"></div><span>{v}</span></div></td>'
            else:
                tds += f'<td style="text-align:{a}">{v}</td>'
        trs += f'<tr>{tds}</tr>'
    return f'<table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table>'

def card(title, sub, body, cls='', ic=None):
    ich = f'<span class="cic">{icon(ic, 16, INK3)}</span>' if ic else ''
    return f'<section class="card {cls}"><header>{ich}<div><h3>{title}</h3><p>{sub}</p></div></header>{body}</section>'

# ---------- KPI ----------
kpis = [
    ('users', 'Total visitors', '10', 'Unique users on site', INDIGO, '#EEF2FF'),
    ('mouse-pointer-click', 'Buy clicks', '8', '5 people clicked Buy', INDIGO, '#EEF2FF'),
    ('user-plus', 'Sign-up clicks', '11', '4 people clicked Sign up', AMBER, '#FEF6E7'),
    ('circle-check', 'Sign-ups', '6', 'HubSpot form fills', CORAL, '#FDECEC'),
    ('shopping-bag', 'Purchases', '1', 'Shopify orders', VIOLET, '#F1EDFC'),
    ('banknote', 'Revenue', '$28.00', 'Incl. $9 upsell', TEAL, '#E7F6F4'),
]
kpi_html = ''.join(f'''<div class="kpi"><div class="kt"><span class="ki" style="background:{bg}">{icon(ic, 18, c)}</span><span class="kl">{l}</span></div>
<div class="kv">{v}</div><div class="kc">{cap}</div></div>''' for ic, l, v, cap, c, bg in kpis)

nav = [('layout-dashboard', 'Overview', True), ('trending-up', 'Traffic & sources', False), ('shopping-cart', 'Purchase journey', False),
       ('wallet', 'Revenue & upsell', False), ('monitor-smartphone', 'Audience & devices', False), ('filter', 'Funnel steps', False)]
nav_html = ''.join(f'<a class="nv{" on" if on else ""}">{icon(ic, 18, "#FFFFFF" if on else "#94A3B8")}<span>{t}</span></a>' for ic, t, on in nav)

legend = ''.join(f'<span class="lgi"><i style="background:{c}"></i>{n}</span>' for n, c in SERIES)

html = f'''<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1440px;font-family:Roboto,sans-serif;background:#F5F7FA;color:{INK};-webkit-font-smoothing:antialiased}}
.page{{display:flex;min-height:1420px}}
aside{{width:240px;background:#0F172A;padding:24px 16px;display:flex;flex-direction:column;flex:none}}
.brand{{display:flex;align-items:center;gap:12px;padding:0 8px 28px;border-bottom:1px solid #1E293B;margin-bottom:20px}}
.logo{{width:36px;height:36px;border-radius:9px;background:{INDIGO};display:flex;align-items:center;justify-content:center}}
.brand b{{color:#fff;font-size:15px;font-weight:600;display:block}}.brand span{{color:#94A3B8;font-size:12px}}
.sec{{color:#64748B;font-size:11px;font-weight:500;letter-spacing:.08em;padding:0 12px 10px}}
.nv{{display:flex;align-items:center;gap:12px;height:40px;padding:0 12px;border-radius:8px;color:#CBD5E1;font-size:14px;margin-bottom:4px;position:relative}}
.nv.on{{background:#1E293B;color:#fff;font-weight:500}}
.nv.on:before{{content:"";position:absolute;left:-16px;top:8px;bottom:8px;width:3px;border-radius:0 3px 3px 0;background:#6E8BFF}}
.side-foot{{margin-top:auto;background:#1E293B;border-radius:10px;padding:14px}}
.side-foot p{{color:#94A3B8;font-size:12px;line-height:1.5}}.side-foot b{{color:#E2E8F0;font-size:12px;font-weight:500;display:block;margin-bottom:4px}}
.side-foot a{{display:flex;align-items:center;gap:6px;color:#A5B4FC;font-size:12px;font-weight:500;margin-top:10px}}
main{{flex:1;padding:0 32px 32px}}
.top{{height:72px;display:flex;align-items:center;justify-content:space-between;border-bottom:1px solid {LINE};margin:0 -32px 24px;padding:0 32px;background:#fff}}
.crumb{{font-size:13px;color:{INK3}}}.crumb b{{color:{INK};font-weight:500}}
.tr{{display:flex;gap:12px;align-items:center}}
.chip{{display:flex;align-items:center;gap:6px;font-size:12px;color:#067647;background:#ECFDF3;border:1px solid #ABEFC6;border-radius:16px;padding:5px 10px}}
.chip i{{width:6px;height:6px;border-radius:50%;background:#17B26A}}
.date{{display:flex;align-items:center;gap:10px;height:38px;border:1px solid #D0D5DD;border-radius:8px;padding:0 12px;font-size:13px;color:{INK2};background:#fff}}
.hd{{display:flex;justify-content:space-between;align-items:flex-end;margin-bottom:20px}}
h1{{font-size:24px;font-weight:600;letter-spacing:-.01em}}.hd p{{color:{INK3};font-size:14px;margin-top:4px}}
.kpis{{display:grid;grid-template-columns:repeat(6,1fr);gap:16px;margin-bottom:20px}}
.kpi{{background:#fff;border:1px solid {LINE};border-radius:12px;padding:16px;box-shadow:0 1px 2px rgba(16,24,40,.04)}}
.kt{{display:flex;align-items:center;gap:10px}}.ki{{width:32px;height:32px;border-radius:8px;display:flex;align-items:center;justify-content:center}}
.kl{{font-size:13px;color:{INK2};font-weight:500}}
.kv{{font-size:30px;font-weight:500;margin:12px 0 4px;letter-spacing:-.01em}}.kc{{font-size:12px;color:{MUTED}}}
.grid{{display:grid;gap:20px;margin-bottom:20px}}.g21{{grid-template-columns:2fr 1fr}}.g3{{grid-template-columns:1fr 1fr 1fr}}
.card{{background:#fff;border:1px solid {LINE};border-radius:12px;padding:20px;box-shadow:0 1px 2px rgba(16,24,40,.04)}}
.card header{{display:flex;gap:10px;align-items:flex-start;margin-bottom:16px}}
.cic{{width:28px;height:28px;border-radius:7px;background:#F2F4F7;display:flex;align-items:center;justify-content:center;flex:none}}
.card h3{{font-size:15px;font-weight:600}}.card header p{{font-size:12px;color:{INK3};margin-top:2px}}
.legend{{display:flex;flex-wrap:wrap;gap:16px;font-size:12px;color:{INK2};margin-bottom:8px}}
.lgi{{display:flex;align-items:center;gap:6px}}.lgi i,.lg i{{width:10px;height:10px;border-radius:3px;display:inline-block}}
svg text.ax{{font-size:11px;fill:{INK3}}}svg text.ax2{{font-size:10px;fill:{MUTED}}}svg text.lbl{{font-size:11px;fill:{INK2};font-weight:500}}
.fsub{{font-size:12px;font-weight:600;color:{INK2};text-transform:uppercase;letter-spacing:.06em;margin:4px 0 10px;display:flex;justify-content:space-between}}
.fsub span{{text-transform:none;letter-spacing:0;font-weight:500;color:#067647;background:#ECFDF3;border-radius:10px;padding:1px 8px}}
.fr{{margin-bottom:12px}}.fl em{{font-style:normal;color:#98A2B3;font-size:12px}}
.fl{{display:flex;justify-content:space-between;font-size:13px;color:{INK2};margin-bottom:4px}}.fl b{{color:{INK};font-weight:500}}
.ft{{height:10px;background:{GRID};border-radius:5px;overflow:hidden}}.fb{{height:100%;border-radius:5px}}
.fp{{font-size:12px;color:{INK3};text-align:right;margin-top:-3px}}
.divider{{height:1px;background:{LINE};margin:14px 0}}
.dwrap{{display:flex;align-items:center;gap:24px;padding:8px 0 4px}}.dchart{{position:relative;width:150px;height:150px}}
.dc{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center}}
.dc b{{font-size:22px;font-weight:500}}.dc span{{font-size:11px;color:{INK3}}}
.dleg{{flex:1}}.lg{{display:flex;align-items:center;gap:8px;font-size:13px;color:{INK2};padding:8px 0;border-bottom:1px solid {GRID}}}
.lg span{{flex:1}}.lg b{{font-weight:500;color:{INK}}}
table{{width:100%;border-collapse:collapse;font-size:13px}}
th{{font-size:11px;font-weight:500;color:{INK3};text-transform:uppercase;letter-spacing:.05em;padding:8px 10px;background:#F9FAFB;border-bottom:1px solid {LINE}}}
td{{padding:10px;border-bottom:1px solid {GRID};color:{INK2}}}td:first-child{{color:{INK}}}
.tb{{position:relative;height:22px;display:flex;align-items:center;justify-content:flex-end}}
.tb div{{position:absolute;left:0;top:3px;bottom:3px;background:#E0E7FF;border-radius:4px}}.tb span{{position:relative;font-weight:500;color:{INK}}}
.pill{{font-size:11px;padding:2px 8px;border-radius:10px;font-weight:500}}
.note{{display:flex;justify-content:space-between;color:{MUTED};font-size:12px;padding-top:4px}}
</style></head><body><div class="page">
<aside>
 <div class="brand"><div class="logo">{icon('filter', 18, '#fff')}</div><div><b>Question Funnel</b><span>Marketing analytics</span></div></div>
 <div class="sec">REPORTS</div>
 {nav_html}
 <div class="side-foot"><b>Data sources</b><p>Google Analytics 4 · Shopify · HubSpot. Refreshes hourly.</p>
 <a>{icon('zap', 14, '#A5B4FC')}Open live dashboard{icon('arrow-up-right', 14, '#A5B4FC')}</a></div>
</aside>
<main>
 <div class="top"><div class="crumb">Reports / <b>Overview</b></div>
  <div class="tr"><span class="chip"><i></i>Live · Google Analytics 4</span>
  <div class="date">{icon('calendar', 16, INK3)}1 Dec 2026 – 11 Dec 2026{icon('chevron-down', 16, INK3)}</div></div></div>
 <div class="hd"><div><h1>Funnel overview</h1><p>Click-to-purchase and sign-up performance for the landing page, Shopify store and HubSpot form.</p></div></div>
 <div class="kpis">{kpi_html}</div>
 <div class="grid g21">
  {card('Funnel actions by hour', 'Every tracked step, stacked per hour', f'<div class="legend">{legend}</div>' + stacked_columns(690, 250), ic='chart-column')}
  {card('Conversion funnels', 'People who reached each step', '<div class="fsub">Purchase path<span>20% convert</span></div>' + funnel_bars([('Clicked Buy',5),('Started checkout',4),('Purchased',1)], INDIGO, 300) + '<div class="divider"></div><div class="fsub">Sign-up path<span>75% convert</span></div>' + funnel_bars([('Clicked Sign Up',4),('Completed sign-up',3)], AMBER, 300), ic='filter')}
 </div>
 <div class="grid g3">
  {card('Traffic sources', 'Share of visitors by channel', donut_card([('Direct',76.9,INDIGO),('Unassigned',23.1,'#A3B5F0')], '2', 'channels'), ic='globe')}
  {card('Devices', 'Share of visitors by device', donut_card([('Desktop',90,TEAL),('Mobile',10,'#9ADBD2')], '10', 'visitors'), ic='monitor-smartphone')}
  {card('Top pages', 'Page views in period', table(['Page','Views'], [['Landing page – The Question Funnel',26],['intro-project.devhubstagings.com',4],['Checkout – Question Funnel Test',2],['Thank you for your purchase',0]], ['left','right'], bar_col=1, bar_max=26), ic='file-text')}
 </div>
 <div class="grid g3">
  {card('Revenue trend', 'Running total of purchase revenue', revenue_line(326, 190), ic='trending-up')}
  {card('Products sold', 'Main product and upsell', table(['Item','Qty','Revenue'], [['The Question Funnel (Hardcover + eBook)',1,'$19.00'],['Survey Templates Pack <span class="pill" style="background:#F1EDFC;color:#5B3FC4">Upsell</span>',1,'$9.00']], ['left','right','right']), ic='package')}
  {card('Recent activity', 'Latest funnel events', table(['Time','Step','Events'], [['11 Dec, 00:00','Clicked Sign Up',2],['11 Dec, 00:00','Clicked Buy',1],['10 Dec, 13:00','Started checkout',1],['10 Dec, 13:00','Clicked Buy',1]], ['left','left','right']), ic='clock')}
 </div>
 <div class="note"><span>Source: Google Analytics 4 (GA4). Figures are real test-period data, 1–11 Dec 2026.</span><span>GA4 can take a few hours to process new events.</span></div>
</main></div></body></html>'''
pathlib.Path('mockup.html').write_text(html)
print('written')
