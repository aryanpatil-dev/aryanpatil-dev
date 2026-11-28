#!/usr/bin/env python3
"""Turns your GitHub contribution calendar into an animated night sky.
Every contribution is a star, streaks become constellations, and a comet follows your real commit journey.

  python scripts/constellation.py            # uses GITHUB_TOKEN (GraphQL) if set, else scrapes the public graph
  python scripts/constellation.py --static   # final-frame render (preview tools that ignore SMIL)
env: GH_USER (default: aryanpatil-dev), GITHUB_TOKEN (optional)"""
import os, re, sys, json, random, urllib.request, datetime as dt

USER = os.environ.get('GH_USER', 'aryanpatil-dev')
STATIC = '--static' in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = '/tmp/prev/constellation.svg' if STATIC else os.path.join(HERE, '..', 'assets', 'constellation.svg')
os.makedirs(os.path.dirname(OUT), exist_ok=True)
UA = {'User-Agent': 'constellation-readme'}

def from_graphql(token):
    q = 'query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount weekday contributionLevel}}}}}}'
    req = urllib.request.Request('https://api.github.com/graphql', data=json.dumps({'query': q, 'variables': {'u': USER}}).encode(),
                                 headers={**UA, 'Authorization': f'bearer {token}', 'Content-Type': 'application/json'})
    weeks = json.load(urllib.request.urlopen(req, timeout=30))['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
    lv = {'NONE': 0, 'FIRST_QUARTILE': 1, 'SECOND_QUARTILE': 2, 'THIRD_QUARTILE': 3, 'FOURTH_QUARTILE': 4}
    return [dict(date=d['date'], col=c, row=d['weekday'], level=lv[d['contributionLevel']], count=d['contributionCount'])
            for c, w in enumerate(weeks) for d in w['contributionDays']]

def from_scrape():
    h = urllib.request.urlopen(urllib.request.Request(f'https://github.com/users/{USER}/contributions', headers=UA), timeout=30).read().decode()
    cells = re.findall(r'data-date="(\d{4}-\d\d-\d\d)"\s+id="contribution-day-component-(\d)-(\d+)"\s+data-level="(\d)"', h)
    tips = dict(re.findall(r'for="(contribution-day-component-\d-\d+)"[^>]*>([^<]*)</tool-tip>', h))
    days = []
    for d, r, c, l in cells:
        m = re.match(r'(\d+) contribution', tips.get(f'contribution-day-component-{r}-{c}', ''))
        days.append(dict(date=d, col=int(c), row=int(r), level=int(l), count=int(m.group(1)) if m else 0))
    if not days: raise RuntimeError('no cells found')
    return days

def get_days():
    tok = os.environ.get('GITHUB_TOKEN')
    if tok:
        try: return from_graphql(tok)
        except Exception as e: print('graphql failed, falling back to scrape:', e, file=sys.stderr)
    return from_scrape()

def stats(days):
    ds = sorted(days, key=lambda d: d['date']); total = sum(d['count'] for d in ds); active = [d for d in ds if d['count'] > 0]
    best = max(ds, key=lambda d: d['count']); longest = cur = 0; prev = None
    for d in ds:
        day = dt.date.fromisoformat(d['date'])
        cur = cur + 1 if d['count'] > 0 and prev and (day - prev).days == 1 and prev_active else (1 if d['count'] > 0 else 0)
        longest = max(longest, cur); prev, prev_active = day, d['count'] > 0
    now = 0
    for d in reversed(ds):
        if d['count'] > 0: now += 1
        elif d is ds[-1]: continue
        else: break
    return total, len(active), longest, now, best

def render(days):
    W, H = 900, 360; L, Rm, T, B = 46, 46, 112, 52
    days = sorted(days, key=lambda d: d['date']); cols = max(d['col'] for d in days) + 1
    dx = (W - L - Rm) / (cols - 1); dy = (H - T - B) / 6
    for d in days:
        r = random.Random(d['date']); d['x'] = L + d['col'] * dx + r.uniform(-4.5, 4.5); d['y'] = T + d['row'] * dy + r.uniform(-8, 8)
    act = [d for d in days if d['count'] > 0]; total, nact, longest, now, best = stats(days)
    col = {1: '#67e8f9', 2: '#22d3ee', 3: '#a78bfa', 4: '#f472b6'}; rad = {1: 1.9, 2: 2.7, 3: 3.5, 4: 4.2}
    A = lambda **k: '' if STATIC else k.pop('tag', None) or ''
    def an(attr, frm=None, to=None, values=None, dur=1, begin=0, freeze=False, repeat=False):
        if STATIC: return ''
        a = f'<animate attributeName="{attr}"' + (f' values="{values}"' if values else f' from="{frm}" to="{to}"') + f' dur="{dur}s" begin="{begin}s"'
        return a + (' fill="freeze"' if freeze else '') + (' repeatCount="indefinite"' if repeat else '') + '/>'
    ini = lambda f, i: f if STATIC else i
    o = ['<defs><radialGradient id="bg" cx=".3" cy=".2" r="1.1"><stop offset="0" stop-color="#1a1244"/><stop offset=".55" stop-color="#0d1030"/><stop offset="1" stop-color="#070b16"/></radialGradient>'
         '<linearGradient id="jg" gradientUnits="userSpaceOnUse" x1="0" x2="900" y1="0" y2="0"><stop offset="0" stop-color="#22d3ee"/><stop offset=".5" stop-color="#a78bfa"/><stop offset="1" stop-color="#f472b6"/></linearGradient>'
         '<linearGradient id="acc" x1="0" x2="1"><stop offset="0" stop-color="#22d3ee"/><stop offset=".55" stop-color="#a78bfa"/><stop offset="1" stop-color="#f472b6"/></linearGradient>'
         '<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="40"/></filter>'
         '<filter id="glow" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>',
         f'<rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/>',
         '<g filter="url(#blur)" opacity=".5"><ellipse cx="220" cy="300" rx="200" ry="50" fill="#22d3ee" opacity=".25"/><ellipse cx="640" cy="120" rx="240" ry="50" fill="#a78bfa" opacity=".3"/><ellipse cx="820" cy="320" rx="160" ry="44" fill="#f472b6" opacity=".25"/></g>']
    MONO = "font-family=\"'Fira Code','JetBrains Mono',Consolas,'Courier New',monospace\""
    o.append(f'<rect x="40" y="30" width="5" height="21" rx="2" fill="url(#acc)"/><text x="56" y="47" font-size="21" font-weight="700" letter-spacing="3" fill="#fff" {MONO}>CONSTELLATION OF COMMITS</text>')
    o.append(f'<text x="{W-40}" y="47" text-anchor="end" font-size="12" letter-spacing="1" fill="#8b95bf" {MONO}>LAST 12 MONTHS</text>')
    bd = dt.date.fromisoformat(best['date']).strftime('%b %-d')
    o.append(f'<text x="40" y="82" font-size="13" fill="#8b95bf" {MONO}><tspan fill="#22d3ee" font-weight="700">{total}</tspan> contributions  ·  <tspan fill="#a78bfa" font-weight="700">{nact}</tspan> lit days  ·  longest streak <tspan fill="#f472b6" font-weight="700">{longest}</tspan>  ·  current <tspan fill="#fbbf24" font-weight="700">{now}</tspan>  ·  best day <tspan fill="#22d3ee" font-weight="700">{best["count"]}</tspan> ({bd})</text>')
    # month labels
    last = None; lastx = -99
    for d in days:
        if d['row'] == 0:
            m = d['date'][5:7]
            if m != last and d['x'] < W - 60 and d['x'] - lastx > 38:
                o.append(f'<text x="{d["x"]:.0f}" y="{H-24}" font-size="10" fill="#5b6592" {MONO}>{dt.date.fromisoformat(d["date"]).strftime("%b").upper()}</text>'); last = m; lastx = d['x']
    # empty sky
    o.append('<g fill="#3d4780" opacity=".65">' + ''.join(f'<circle cx="{d["x"]:.1f}" cy="{d["y"]:.1f}" r=".8"/>' for d in days if d['count'] == 0) + '</g>')
    # journey (all active days in order) + streak segments
    if len(act) > 1:
        pd = 'M' + ' L'.join(f'{d["x"]:.1f},{d["y"]:.1f}' for d in act)
        o.append(f'<path d="{pd}" fill="none" stroke="url(#jg)" stroke-width=".9" stroke-opacity=".38" stroke-linejoin="round" pathLength="1" stroke-dasharray="{ini("none","1")}" stroke-dashoffset="{ini(0,1)}">{an("stroke-dashoffset",1,0,dur=7,begin=.6,freeze=True)}</path>'.replace(' stroke-dasharray="none"', ''))
        for a, b in zip(act, act[1:]):
            if (dt.date.fromisoformat(b['date']) - dt.date.fromisoformat(a['date'])).days == 1:
                bg = round(.6 + a['x'] / W * 7, 2)
                o.append(f'<line x1="{a["x"]:.1f}" y1="{a["y"]:.1f}" x2="{b["x"]:.1f}" y2="{b["y"]:.1f}" stroke="url(#jg)" stroke-width="1.8" stroke-linecap="round" opacity="{ini(.9,0)}">{an("opacity",0,.9,dur=.5,begin=bg,freeze=True)}</line>')
    # stars
    for d in act:
        l = d['level'] or 1; x, y = d['x'], d['y']; c = col[l]; r = rad[l]; bg = round(.5 + x / W * 7, 2); tw = round(2.4 + (x * 7 % 3), 1)
        g = f'<g opacity="{ini(1,0)}">{an("opacity",0,1,dur=.5,begin=bg,freeze=True)}'
        g += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r*3.4:.1f}" fill="{c}" opacity=".14">{an("opacity",values=".07;.26;.07",dur=tw,repeat=True)}</circle>'
        g += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}" filter="url(#glow)"/>'
        if l == 4:
            s = 11; g += (f'<g transform="translate({x:.1f} {y:.1f})"><path d="M0,{-s} L2,-2 {s},0 2,2 0,{s} -2,2 {-s},0 -2,-2 Z" fill="#fff" opacity=".9">'
                          + ('' if STATIC else '<animateTransform attributeName="transform" type="rotate" values="0;90" dur="10s" repeatCount="indefinite"/>') + '</path></g>')
        o.append(g + '</g>')
    # comet along the journey
    if len(act) > 1 and not STATIC:
        for i, (r, op) in enumerate([(3.4, 1), (2.6, .55), (1.9, .3), (1.3, .18)]):
            o.append(f'<circle r="{r}" fill="#fff" opacity="{op}" filter="url(#glow)"><animateMotion dur="16s" begin="{round(8+i*.14,2)}s" repeatCount="indefinite" path="{pd}"/></circle>')
    # legend
    lx = W - 46; ly = 78
    o.append(f'<text x="{lx-118}" y="{ly+4}" text-anchor="end" font-size="10" fill="#5b6592" {MONO}>QUIET</text>' + ''.join(f'<circle cx="{lx-104+i*20}" cy="{ly}" r="{rad[l]}" fill="{col[l]}"/>' for i, l in enumerate((1, 2, 3, 4)))
             + f'<text x="{lx-30}" y="{ly+4}" font-size="10" fill="#5b6592" {MONO}>BRIGHT</text>')
    o.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="17" fill="none" stroke="#2a3160"/>')
    svg = f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">\n' + '\n'.join(o) + '\n</svg>'
    return svg if not STATIC else svg.replace(' stroke-dasharray="1"', '')

if __name__ == '__main__':
    days = get_days(); open(OUT, 'w').write(render(days)); print('wrote', os.path.abspath(OUT), len(days), 'days')
