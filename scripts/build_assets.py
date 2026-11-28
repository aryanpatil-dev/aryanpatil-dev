#!/usr/bin/env python3
"""Rebuilds the animated SVGs in /assets.  Edit CONFIG below, then:  python scripts/build_assets.py
(--static renders final frames to /tmp/prev, for previewing in tools that ignore SMIL animation)"""
import sys, json, math, random, os
from html import escape as esc

STATIC = '--static' in sys.argv
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = '/tmp/prev' if STATIC else os.path.join(HERE, '..', 'assets')
os.makedirs(OUT, exist_ok=True)
ICONS = json.load(open(os.path.join(HERE, 'icons.json')))

# ───────────────────────── CONFIG: edit me (keep it honest!) ─────────────────────────
CONFIG = {
    'level': 18, 'xp': 72,
    'class': 'Web Dev / Novelist', 'realm': 'Mumbai, India',
    'skills': [('Frontend', 85), ('UI Design', 78), ('Storytelling', 90),
               ('JS / TS', 65), ('DSA', 55), ('Outreach', 70)],
    'achievements': [('Best Speaker', 'ACE MUN 2025'),
                     ('Published Author', 'Skylet: The Fractured Key'),
                     ('Freelance Builder', 'Sites for local Mumbai businesses')],
    'quests': [('Skylet: The Fractured Key', 'Launch push · Kindle, Play Books, Reddit, LinkedIn', 75, 'LAUNCH PHASE'),
               ('EntrancePro', 'JEE prep flashcards · Practice Ladder UI', 60, 'BUILDING'),
               ('Freelance Studio', 'Cold outreach · gyms, cafes, bakeries', 45, 'PROSPECTING'),
               ('Year 1 · B.E. Computer Engineering', 'Mumbai University · NEP curriculum', 35, 'IN SEMESTER')],
    'repos': [('AP', 'HTML'), ('I-E', 'JavaScript'), ('Cake', 'TypeScript'),
              ('Gym', 'HTML'), ('momo-junction', 'CSS'), ('JARVIS', 'TypeScript')],
    'tools': ['siHtml5', 'siCss', 'siJavascript', 'siTypescript', 'siGit', 'siGithub', 'siNetlify', 'siNotion'],
}
# ──────────────────────────────────────────────────────────────────────────────────────

C = dict(bg0='#070b16', bg1='#0e1230', card='#111633', line='#2a3160', ink='#e6ecff', mut='#8b95bf',
         cy='#22d3ee', vi='#a78bfa', pk='#f472b6', am='#fbbf24')
MONO = "font-family=\"'Fira Code','JetBrains Mono',Consolas,'Courier New',monospace\""
SANS = "font-family=\"'Segoe UI',Inter,Helvetica,Arial,sans-serif\""

def anim(attr, frm=None, to=None, values=None, dur=1, begin=0, freeze=False, repeat=False, kt=None, spline=False):
    if STATIC: return ''
    a = f'<animate attributeName="{attr}"'
    if values is not None:
        a += f' values="{values}"' + (f' keyTimes="{kt}"' if kt else '')
    else:
        a += f' from="{frm}" to="{to}"'
        if spline: a += ' calcMode="spline" keyTimes="0;1" keySplines="0.22 1 0.36 1"'
    a += f' dur="{dur}s" begin="{begin}s"' + (' fill="freeze"' if freeze else '') + (' repeatCount="indefinite"' if repeat else '')
    return a + '/>'

def animT(typ, frm=None, to=None, values=None, dur=1, begin=0, freeze=False, repeat=False, name='transform'):
    if STATIC: return ''
    a = f'<animateTransform attributeName="{name}" type="{typ}"'
    a += f' values="{values}"' if values is not None else f' from="{frm}" to="{to}"'
    a += f' dur="{dur}s" begin="{begin}s"' + (' fill="freeze"' if freeze else '') + (' repeatCount="indefinite"' if repeat else '')
    return a + '/>'

def ini(final, initial): return final if STATIC else initial
def r1(x): return round(x, 1)
def kv(pairs):
    out = []
    for p in pairs:
        if not out or out[-1] != p: out.append(p)
    return ';'.join(f'{t:.4f}' for t, _ in out), ';'.join(str(v) for _, v in out)
def wr(name, s): open(os.path.join(OUT, name), 'w').write(s)
def svg(w, h, body):
    if STATIC: body = body.replace(' stroke-dasharray="1"', '')
    return f'<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">\n{body}\n</svg>'
def lum(hexc):
    h = hexc.lstrip('#'); r, g, b = [int(h[i:i+2], 16) / 255 for i in (0, 2, 4)]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b

GLOW = '<filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="3.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
def card_bg(w, h, rid='bg'):
    return (f'<linearGradient id="{rid}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{C["bg0"]}"/><stop offset="1" stop-color="#150f2e"/></linearGradient>')
def frame(w, h): return f'<rect width="{w}" height="{h}" rx="18" fill="url(#bg)"/><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="17" fill="none" stroke="{C["line"]}"/>'
def title(w, left, right):
    return (f'<rect x="40" y="35" width="5" height="21" rx="2" fill="url(#acc)"/><text x="56" y="52" font-size="21" font-weight="700" letter-spacing="3" fill="#fff" {MONO}>{esc(left)}</text>'
            f'<text x="{w-40}" y="52" font-size="12" text-anchor="end" fill="{C["mut"]}" letter-spacing="1" {MONO}>{esc(right)}</text>'
            f'<rect x="40" y="66" width="{ini(w-80,0)}" height="2" rx="1" fill="url(#acc)">{anim("width",0,w-80,dur=1.2,freeze=True)}</rect>')
ACC = f'<linearGradient id="acc" x1="0" x2="1"><stop offset="0" stop-color="{C["cy"]}"/><stop offset=".55" stop-color="{C["vi"]}"/><stop offset="1" stop-color="{C["pk"]}"/></linearGradient>'

# ═════════════════════════════════ HERO ═════════════════════════════════
def hero():
    W, H = 900, 360; rnd = random.Random(11); o = []
    lines = ['Computer Engineering @ Mumbai', 'Websites for local Mumbai businesses',
             'Author of Skylet: The Fractured Key', 'Code likhta hoon, kahaniyan bhi.']
    cw = 10.8; X0 = 396
    defs = [f'<radialGradient id="bg" cx="0.75" cy="0.2" r="1"><stop offset="0" stop-color="#1b1245"/><stop offset=".6" stop-color="{C["bg1"]}"/><stop offset="1" stop-color="{C["bg0"]}"/></radialGradient>',
            ACC, GLOW,
            '<filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="38"/></filter>',
            f'<linearGradient id="nm" x1="0" x2="1" spreadMethod="reflect"><stop offset="0" stop-color="{C["cy"]}"/><stop offset=".5" stop-color="{C["vi"]}"/><stop offset="1" stop-color="{C["pk"]}"/>{animT("translate",values="0 0;0.7 0;0 0",dur=9,repeat=True,name="gradientTransform")}</linearGradient>',
            f'<linearGradient id="kg" x1="0" x2="1"><stop offset="0" stop-color="{C["cy"]}"/><stop offset="1" stop-color="{C["vi"]}"/></linearGradient>']
    for k, t in enumerate(lines):
        Wk = len(t) * cw; s = k / 4; u = 1 / 20
        on, off = Wk, 0
        seq = ([(0, off)] if s > 0 else []) + [(s, off), (s + 1.2*u, on), (s + 4.2*u, on), (s + 4.8*u, off), (1, off)]
        kt, vals = kv(seq)
        defs.append(f'<clipPath id="tw{k}"><rect x="{X0}" y="228" height="32" width="{ini(Wk if k==0 else 0,0)}">{anim("width",values=vals,kt=kt,dur=20,repeat=True)}</rect></clipPath>')
    o.append('<defs>' + ''.join(defs) + '</defs>')
    o.append(f'<rect width="{W}" height="{H}" rx="18" fill="url(#bg)"/>')
    o.append('<g filter="url(#blur)" opacity=".55">'
             f'<ellipse cx="640" cy="50" rx="260" ry="64" fill="{C["cy"]}" opacity=".35">{anim("cx",values="540;740;540",dur=14,repeat=True)}</ellipse>'
             f'<ellipse cx="780" cy="320" rx="240" ry="70" fill="{C["vi"]}" opacity=".4">{anim("cx",values="700;860;700",dur=17,repeat=True)}</ellipse>'
             f'<ellipse cx="260" cy="330" rx="220" ry="56" fill="{C["pk"]}" opacity=".28">{anim("cx",values="200;340;200",dur=19,repeat=True)}</ellipse></g>')
    for _ in range(80):
        x, y = rnd.uniform(10, 890), rnd.uniform(10, 350); r = rnd.choice([.6, .8, 1, 1.3, 1.8]); d = rnd.uniform(2, 6); b = rnd.uniform(0, 5)
        col = rnd.choice(['#ffffff', '#a5f3fc', '#ddd6fe', '#fbcfe8'])
        o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{col}" opacity=".5">{anim("opacity",values=".12;.95;.12",dur=r1(d),begin=r1(b),repeat=True)}</circle>')
    # fractured key
    shards = [('0,0 9,2 4,11', C['pk'], (58, 50), (40, 18), 3.6, 2.7), ('0,0 7,1 2,9', C['cy'], (80, 84), (104, 114), 4.2, 3.0),
              ('0,0 6,3 1,8', C['vi'], (66, 100), (48, 132), 3.9, 3.3)]
    sh = ''.join(f'<g transform="translate({a[0]} {a[1]})"{" opacity=\".9\"" if STATIC else " opacity=\"0\""}><polygon points="{p}" fill="{c}"/>'
                 f'{animT("translate",values=f"{a[0]} {a[1]};{b[0]} {b[1]}",dur=d,begin=bg,repeat=True)}{anim("opacity",values="0;1;0",dur=d,begin=bg,repeat=True)}</g>'
                 for p, c, a, b, d, bg in shards)
    o.append(f'<g>{animT("translate",values="0 0;0 -7;0 0",dur=5,repeat=True)}'
             f'<g transform="translate(50,96) scale(1.15)" filter="url(#glow)">'
             f'<circle cx="70" cy="70" r="42" fill="none" stroke="url(#kg)" stroke-width="6" pathLength="1" stroke-dasharray="1" stroke-dashoffset="{ini(0,1)}">{anim("stroke-dashoffset",1,0,dur=1.6,freeze=True)}</circle>'
             f'<circle cx="70" cy="70" r="16" fill="none" stroke="{C["vi"]}" stroke-width="3" pathLength="1" stroke-dasharray="1" stroke-dashoffset="{ini(0,1)}">{anim("stroke-dashoffset",1,0,dur=1.2,begin=.4,freeze=True)}</circle>'
             f'<path d="M112 70 H250 V96 M228 70 V90 M206 70 V94" fill="none" stroke="url(#kg)" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="{ini(0,1)}">{anim("stroke-dashoffset",1,0,dur=1.6,begin=.5,freeze=True)}</path>'
             f'<circle cx="70" cy="70" r="6" fill="{C["pk"]}" opacity="0">{anim("r",values="6;36",dur=2.4,begin=2.6,repeat=True)}{anim("opacity",values=".6;0",dur=2.4,begin=2.6,repeat=True)}</circle>'
             f'<polyline points="60,30 74,54 60,66 82,86 70,110" fill="none" stroke="{C["pk"]}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="{ini(0,1)}">{anim("stroke-dashoffset",1,0,dur=.7,begin=2,freeze=True)}{anim("opacity",values="1;.35;1",dur=2.2,begin=2.7,repeat=True)}</polyline>'
             f'{sh}</g></g>')
    # text
    o.append(f'<text x="372" y="168" font-size="96" font-weight="800" letter-spacing="6" fill="url(#nm)" {SANS} opacity="{ini(1,0)}">ARYAN'
             f'{anim("opacity",0,1,dur=1,begin=.8,freeze=True)}{animT("translate",frm="-34 0",to="0 0",dur=1,begin=.8,freeze=True)}</text>')
    o.append(f'<text x="376" y="204" font-size="14" letter-spacing="5" fill="{C["mut"]}" {MONO} opacity="{ini(1,0)}">CE STUDENT · WEB DEV · NOVELIST{anim("opacity",0,1,dur=1,begin=1.6,freeze=True)}</text>')
    o.append(f'<text x="{X0-22}" y="252" font-size="18" font-weight="700" fill="{C["pk"]}" {MONO}>&gt;</text>')
    for k, t in enumerate(lines):
        o.append(f'<text x="{X0}" y="252" font-size="18" fill="{C["ink"]}" textLength="{r1(len(t)*cw)}" lengthAdjust="spacing" clip-path="url(#tw{k})" {MONO}>{esc(t)}</text>')
    # cursor
    s0 = []
    for k, t in enumerate(lines):
        pass
    cur_pairs_x, cur_pairs_o = [], []
    for k, t in enumerate(lines):
        Wk = len(t) * cw; s = k / 4; u = 1 / 20; e = 0.0004
        px = ([(0, X0)] if s > 0 else []) + [(s, X0), (s + 1.2*u, X0 + Wk), (s + 4.2*u, X0 + Wk), (s + 4.8*u, X0)]
        po = ([(0, 0)] if s > 0 else []) + [(s, 0), (s + e, 1), (s + 4.8*u, 1), (s + 4.8*u + e, 0)]
        cur_pairs_x += px; cur_pairs_o += po
    # merge slots: later slots override; build one timeline sorted by time
    def merge(pairs, default):
        pairs = sorted(set(pairs), key=lambda p: p[0]); res = []
        for t, v in pairs:
            if res and abs(res[-1][0] - t) < 1e-9: res[-1] = (t, v)
            else: res.append((t, v))
        if res[0][0] > 0: res.insert(0, (0, default))
        if res[-1][0] < 1: res.append((1, default))
        return res
    # simpler & robust: explicit timeline (cursor hops between slots)
    tx, vx, to_, vo = [], [], [], []
    seq_x, seq_o = [], []
    for k, t in enumerate(lines):
        Wk = len(t) * cw; s = k / 4; u = 1 / 20; e = 0.0004
        seq_x += [(s, X0), (s + 1.2*u, X0 + Wk), (s + 4.2*u, X0 + Wk), (s + 4.8*u - e, X0 + Wk)]
        seq_o += [(s, 0), (s + e, 1), (s + 4.8*u - e, 1), (s + 4.8*u, 0)]
    seq_x = [(0, X0)] + seq_x + [(1, X0)]; seq_o = [(0, 0)] + seq_o + [(1, 0)]
    kx, vx = kv(seq_x); ko, vo = kv(seq_o)
    o.append(f'<g opacity="{ini(1,0)}">{anim("opacity",values=vo,kt=ko,dur=20,repeat=True)}'
             f'<rect x="{ini(X0+len(lines[0])*cw,X0)}" y="234" width="9" height="20" fill="{C["cy"]}">{anim("x",values=vx,kt=kx,dur=20,repeat=True)}{anim("opacity",values="1;0;1",dur=.9,repeat=True)}</rect></g>')
    o.append(f'<text x="{X0}" y="318" font-size="10" letter-spacing="3" fill="{C["mut"]}" {MONO}>BOOTING NEXT CHAPTER</text>'
             f'<rect x="{X0}" y="326" width="468" height="4" rx="2" fill="#1a2040"/>'
             f'<rect x="{X0}" y="326" width="{ini(340,0)}" height="4" rx="2" fill="url(#acc)">{anim("width",values="0;468;468",kt="0;0.75;1",dur=7,repeat=True)}</rect>')
    o.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="17" fill="none" stroke="{C["line"]}"/>')
    wr('hero.svg', svg(W, H, '\n'.join(o)))

# ═════════════════════════════════ DIVIDER / BUTTON / FOOTER ═════════════════════════════════
def divider():
    W, H = 900, 40
    b = (f'<defs><linearGradient id="ln" x1="0" x2="1"><stop offset="0" stop-color="{C["cy"]}" stop-opacity="0"/><stop offset=".25" stop-color="{C["cy"]}"/><stop offset=".5" stop-color="{C["vi"]}"/><stop offset=".75" stop-color="{C["pk"]}"/><stop offset="1" stop-color="{C["pk"]}" stop-opacity="0"/></linearGradient>'
         '<linearGradient id="pl" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient></defs>'
         f'<rect x="60" y="19" width="780" height="2" rx="1" fill="url(#ln)"/>'
         f'<rect x="{ini(420,60)}" y="19" width="140" height="2" fill="url(#pl)" opacity=".85">{anim("x",values="60;700;700",kt="0;0.7;1",dur=5,repeat=True)}</rect>'
         f'<g transform="translate(450 20)"><g>{animT("rotate",values="45;405",dur=14,repeat=True)}<rect x="-6" y="-6" width="12" height="12" fill="#0b1020" stroke="{C["vi"]}" stroke-width="2"/>'
         f'<rect x="-2.5" y="-2.5" width="5" height="5" fill="{C["pk"]}">{anim("opacity",values="1;.25;1",dur=2.4,repeat=True)}</rect></g></g>'
         f'<circle cx="426" cy="20" r="2" fill="{C["cy"]}">{anim("opacity",values=".2;1;.2",dur=2,repeat=True)}</circle><circle cx="474" cy="20" r="2" fill="{C["pk"]}">{anim("opacity",values="1;.2;1",dur=2,repeat=True)}</circle>')
    wr('divider.svg', svg(W, H, b))

def button():
    W, H = 300, 60
    b = (f'<defs><linearGradient id="bd" x1="0" x2="1" spreadMethod="reflect"><stop offset="0" stop-color="{C["cy"]}"/><stop offset=".5" stop-color="{C["vi"]}"/><stop offset="1" stop-color="{C["pk"]}"/>{animT("translate",values="0 0;1 0",dur=3,repeat=True,name="gradientTransform")}</linearGradient>'
         '<filter id="bl" x="-30%" y="-80%" width="160%" height="260%"><feGaussianBlur stdDeviation="9"/></filter></defs>'
         f'<rect x="12" y="10" width="276" height="40" rx="20" fill="url(#bd)" filter="url(#bl)" opacity=".45">{anim("opacity",values=".25;.6;.25",dur=2.6,repeat=True)}</rect>'
         f'<rect x="8" y="8" width="284" height="44" rx="22" fill="{C["bg1"]}" stroke="url(#bd)" stroke-width="2"/>'
         f'<text x="150" y="36" text-anchor="middle" font-size="14" font-weight="700" letter-spacing="3" fill="#fff" {MONO}>VISIT PORTFOLIO'
         f'<tspan fill="{C["cy"]}" dx="8">→{anim("opacity",values="1;.3;1",dur=1.6,repeat=True)}</tspan></text>')
    wr('button.svg', svg(W, H, b))

def wave(base, amp, k, ph, w=900, step=15):
    pts = [(x, base + amp * math.sin(k * x + ph)) for x in range(0, w + step, step)]
    return 'M' + ' L'.join(f'{x},{y:.1f}' for x, y in pts) + f' L{w},150 L0,150 Z'
def footer():
    W, H = 900, 150
    ws = [(C['cy'], 76, 10, .011, 0, 9, .30), (C['vi'], 88, 12, .0085, 2, 12, .34), (C['pk'], 102, 9, .0125, 4, 15, .36)]
    o = [f'<defs><clipPath id="cl"><rect width="{W}" height="{H}" rx="18"/></clipPath><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C["bg0"]}"/><stop offset="1" stop-color="#1a1040"/></linearGradient></defs>',
         f'<g clip-path="url(#cl)"><rect width="{W}" height="{H}" fill="url(#bg)"/>']
    for col, base, amp, k, ph, dur, op in ws:
        ds = [wave(base, amp, k, ph + i * 2.1) for i in range(3)]
        o.append(f'<path d="{ds[0]}" fill="{col}" opacity="{op}">{anim("d",values=";".join([ds[0],ds[1],ds[2],ds[0]]),dur=dur,repeat=True)}</path>')
    o.append(f'<text x="450" y="52" text-anchor="middle" font-size="13" letter-spacing="3" textLength="600" lengthAdjust="spacing" fill="{C["ink"]}" {MONO}>THANKS FOR SCROLLING <tspan fill="{C["pk"]}">·</tspan> SEE YOU IN THE NEXT CHAPTER</text></g>')
    o.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="17" fill="none" stroke="{C["line"]}"/>')
    wr('footer.svg', svg(W, H, '\n'.join(o)))

# ═════════════════════════════════ CHARACTER SHEET ═════════════════════════════════
def sheet():
    W, H = 860, 450; sk = CONFIG['skills']; n = len(sk); cx, cy, R = 225, 250, 128
    ang = lambda i: -math.pi / 2 + i * 2 * math.pi / n
    rel = lambda i, p: (R * p / 100 * math.cos(ang(i)), R * p / 100 * math.sin(ang(i)))
    o = [f'<defs>{card_bg(W,H)}{ACC}{GLOW}<radialGradient id="rad"><stop offset="0" stop-color="{C["cy"]}" stop-opacity=".55"/><stop offset="1" stop-color="{C["vi"]}" stop-opacity=".45"/></radialGradient></defs>',
         frame(W, H), title(W, 'CHARACTER SHEET', f'LVL {CONFIG["level"]} · {CONFIG["realm"].split(",")[0].upper()}')]
    for p in (25, 50, 75, 100):
        pts = ' '.join(f'{cx+rel(i,p)[0]:.1f},{cy+rel(i,p)[1]:.1f}' for i in range(n))
        o.append(f'<polygon points="{pts}" fill="{"#0f1430" if p==100 else "none"}" stroke="{C["line"]}" stroke-width="1"/>')
    for i in range(n):
        x, y = rel(i, 100); o.append(f'<line x1="{cx}" y1="{cy}" x2="{cx+x:.1f}" y2="{cy+y:.1f}" stroke="{C["line"]}"/>')
    poly = ' '.join(f'{rel(i,p)[0]:.1f},{rel(i,p)[1]:.1f}' for i, (_, p) in enumerate(sk))
    dots = ''.join(f'<circle cx="{rel(i,p)[0]:.1f}" cy="{rel(i,p)[1]:.1f}" r="4.5" fill="#fff" stroke="{C["cy"]}" stroke-width="2"/>' for i, (_, p) in enumerate(sk))
    o.append(f'<g transform="translate({cx} {cy})"><g filter="url(#glow)">{animT("scale",frm="0",to="1",dur=1.5,begin=.4,freeze=True)}'
             f'<polygon points="{poly}" fill="url(#rad)" stroke="{C["cy"]}" stroke-width="2.5" stroke-linejoin="round"/>{dots}</g></g>')
    for i, (nm, p) in enumerate(sk):
        a = ang(i); lx, ly = cx + (R + 34 + 24 * abs(math.cos(a))) * math.cos(a), cy + (R + 34) * math.sin(a)
        o.append(f'<g opacity="{ini(1,0)}"><text x="{lx:.1f}" y="{ly-3:.1f}" text-anchor="middle" font-size="13" font-weight="600" fill="{C["ink"]}" {SANS}>{esc(nm)}</text>'
                 f'<text x="{lx:.1f}" y="{ly+13:.1f}" text-anchor="middle" font-size="12" fill="{C["cy"]}" {MONO}>{p}</text>{anim("opacity",0,1,dur=.6,begin=1.2+.1*i,freeze=True)}</g>')
    X = 490
    o.append(f'<text x="{X}" y="118" font-size="36" font-weight="800" letter-spacing="3" fill="url(#acc)" {SANS}>ARYAN</text>'
             f'<text x="{X}" y="144" font-size="12" letter-spacing="2" fill="{C["mut"]}" {MONO}>CLASS<tspan dx="12" fill="{C["ink"]}">{esc(CONFIG["class"])}</tspan></text>'
             f'<text x="{X}" y="164" font-size="12" letter-spacing="2" fill="{C["mut"]}" {MONO}>REALM<tspan dx="12" fill="{C["ink"]}">{esc(CONFIG["realm"])}</tspan></text>')
    rx, ry, rr = 770, 124, 36; xp = CONFIG['xp'] / 100
    o.append(f'<circle cx="{rx}" cy="{ry}" r="{rr}" fill="none" stroke="#1a2040" stroke-width="7"/>'
             f'<circle cx="{rx}" cy="{ry}" r="{rr}" fill="none" stroke="url(#acc)" stroke-width="7" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="{ini(1-xp,1)}" transform="rotate(-90 {rx} {ry})" filter="url(#glow)">{anim("stroke-dashoffset",1,1-xp,dur=1.8,begin=.6,freeze=True,spline=True)}</circle>'
             f'<text x="{rx}" y="{ry-7}" text-anchor="middle" font-size="10" letter-spacing="2" fill="{C["mut"]}" {MONO}>LVL</text>'
             f'<text x="{rx}" y="{ry+17}" text-anchor="middle" font-size="26" font-weight="800" fill="#fff" {SANS}>{CONFIG["level"]}</text>'
             f'<text x="{rx}" y="{ry+54}" text-anchor="middle" font-size="10" letter-spacing="1" fill="{C["mut"]}" {MONO}>{CONFIG["xp"]}% TO {CONFIG["level"]+1}</text>')
    o.append(f'<text x="{X}" y="212" font-size="11" letter-spacing="3" fill="{C["mut"]}" {MONO}>ACHIEVEMENTS UNLOCKED</text><rect x="{X+190}" y="208" width="{W-40-X-190}" height="1" fill="{C["line"]}"/>')
    for i, (a, b) in enumerate(CONFIG['achievements']):
        y = 226 + i * 66; bg = 1.0 + .35 * i
        o.append(f'<g opacity="{ini(1,0)}">{anim("opacity",0,1,dur=.6,begin=bg,freeze=True)}{animT("translate",frm="26 0",to="0 0",dur=.6,begin=bg,freeze=True)}'
                 f'<rect x="{X}" y="{y}" width="{W-40-X}" height="54" rx="12" fill="{C["card"]}" stroke="{C["line"]}"/>'
                 f'<circle cx="{X+30}" cy="{y+27}" r="16" fill="#1c1a3a" stroke="{C["am"]}" stroke-width="1.5"/>'
                 f'<path d="M{X+30} {y+17} l3.2 6.6 7.2 1 -5.2 5.1 1.2 7.2 -6.4 -3.4 -6.4 3.4 1.2 -7.2 -5.2 -5.1 7.2 -1z" fill="{C["am"]}">{anim("opacity",values="1;.45;1",dur=2.4,begin=i*.5,repeat=True)}</path>'
                 f'<text x="{X+58}" y="{y+24}" font-size="14" font-weight="700" fill="#fff" {SANS}>{esc(a)}</text>'
                 f'<text x="{X+58}" y="{y+42}" font-size="11.5" fill="{C["mut"]}" {MONO}>{esc(b)}</text></g>')
    wr('sheet.svg', svg(W, H, '\n'.join(o)))

# ═════════════════════════════════ QUESTS ═════════════════════════════════
def quests():
    W = 860; qs = CONFIG['quests']; rows = (len(qs) + 1) // 2; H = 90 + rows * 138 + 8
    grads = [(C['cy'], C['vi']), (C['vi'], C['pk']), (C['pk'], C['am']), (C['am'], C['cy'])]
    defs = [card_bg(W, H), ACC, GLOW,
            f'<pattern id="st" width="16" height="16" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="8" height="16" fill="#fff" opacity=".2"/>{anim("x",0,16,dur=.9,repeat=True)}</pattern>']
    o = []
    for i, (t, s, p, st) in enumerate(qs):
        a, b = grads[i % 4]; col, row = i % 2, i // 2; x = 40 + col * 400; y = 90 + row * 138; bw = 340; w = r1(bw * p / 100); bg = r1(.5 + .35 * i)
        defs.append(f'<linearGradient id="g{i}" x1="0" x2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>')
        defs.append(f'<clipPath id="c{i}"><rect x="{x+20}" y="{y+72}" width="{ini(w,0)}" height="12" rx="6">{anim("width",0,w,dur=1.8,begin=bg,freeze=True,spline=True)}</rect></clipPath>')
        o.append(f'<g opacity="{ini(1,0)}">{anim("opacity",0,1,dur=.6,begin=r1(bg-.3),freeze=True)}{animT("translate",frm="0 14",to="0 0",dur=.6,begin=r1(bg-.3),freeze=True)}'
                 f'<rect x="{x}" y="{y}" width="380" height="120" rx="14" fill="{C["card"]}" stroke="{C["line"]}"/>'
                 f'<text x="{x+20}" y="{y+32}" font-size="15" font-weight="700" fill="#fff" {SANS}>{esc(t)}</text>'
                 f'<text x="{x+20}" y="{y+52}" font-size="11" fill="{C["mut"]}" {MONO}>{esc(s)}</text>'
                 f'<text x="{x+360}" y="{y+108}" text-anchor="end" font-size="13" font-weight="700" fill="{b}" {MONO}>{p}%</text>'
                 f'<rect x="{x+20}" y="{y+72}" width="{bw}" height="12" rx="6" fill="#1a2040"/>'
                 f'<rect x="{x+20}" y="{y+72}" width="{bw}" height="12" rx="6" fill="url(#g{i})" clip-path="url(#c{i})"/>'
                 f'<rect x="{x+20}" y="{y+72}" width="{bw}" height="12" rx="6" fill="url(#st)" clip-path="url(#c{i})"/>'
                 f'<circle cx="{x+26}" cy="{y+104}" r="3.5" fill="{a}">{anim("opacity",values="1;.2;1",dur=1.4,repeat=True)}</circle>'
                 f'<text x="{x+38}" y="{y+108}" font-size="10.5" letter-spacing="2" fill="{C["mut"]}" {MONO}>{esc(st)}</text></g>')
    wr('quests.svg', svg(W, H, f'<defs>{"".join(defs)}</defs>' + frame(W, H) + title(W, 'ACTIVE QUESTS', 'STATUS: IN PROGRESS') + '\n'.join(o)))

# ═════════════════════════════════ INVENTORY ═════════════════════════════════
def inventory():
    W = 860; tools = [t for t in CONFIG['tools'] if t in ICONS]; n = len(tools); H = 216
    sp = (780 - 88) / (n - 1) if n > 1 else 0; o = []
    for i, k in enumerate(tools):
        ic = ICONS[k]; col = '#' + ic['hex']; col = col if lum(col) > .22 else C['ink']
        x = 40 + i * sp; y = 92; bg = r1(.4 + .12 * i)
        o.append(f'<g>{animT("translate",values="0 0;0 -4;0 0",dur=r1(3.4+.25*i),begin=r1(1.5+.2*i),repeat=True)}'
                 f'<g opacity="{ini(1,0)}">{anim("opacity",0,1,dur=.5,begin=bg,freeze=True)}{animT("translate",frm="0 16",to="0 0",dur=.5,begin=bg,freeze=True)}'
                 f'<rect x="{r1(x)}" y="{y}" width="88" height="94" rx="16" fill="{C["card"]}" stroke="{col}" stroke-opacity=".35">{anim("stroke-opacity",values=".2;.8;.2",dur=r1(3+.3*i),repeat=True)}</rect>'
                 f'<g transform="translate({r1(x+26)} {y+16}) scale(1.5)"><path d="{ic["path"]}" fill="{col}"/></g>'
                 f'<text x="{r1(x+44)}" y="{y+80}" text-anchor="middle" font-size="11" fill="#aeb8de" {MONO}>{esc(ic["title"].replace("Next.js","Next"))}</text></g></g>')
    wr('inventory.svg', svg(W, H, f'<defs>{card_bg(W,H)}{ACC}</defs>' + frame(W, H) + title(W, 'INVENTORY', f'{n} ITEMS EQUIPPED') + '\n'.join(o)))

# ═════════════════════════════════ REPO CARDS ═════════════════════════════════
LANG = {'HTML': '#e34c26', 'JavaScript': '#f1e05a', 'TypeScript': '#3178c6', 'CSS': '#8b5cf6'}
def repo_cards():
    for name, lang in CONFIG['repos']:
        W, H = 280, 100; lc = LANG.get(lang, C['vi']); rnd = random.Random(name); o = []
        o.append(f'<defs>{card_bg(W,H)}{ACC}<linearGradient id="sc" x1="0" x2="1"><stop offset="0" stop-color="{C["cy"]}" stop-opacity="0"/><stop offset=".5" stop-color="{C["cy"]}" stop-opacity=".35"/><stop offset="1" stop-color="{C["cy"]}" stop-opacity="0"/></linearGradient><clipPath id="cl"><rect width="{W}" height="{H}" rx="14"/></clipPath></defs>')
        o.append(f'<rect width="{W}" height="{H}" rx="14" fill="url(#bg)"/><g clip-path="url(#cl)">')
        for _ in range(5):
            x, y = rnd.uniform(150, 270), rnd.uniform(25, 90); d = rnd.uniform(3, 6)
            o.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="1.4" fill="{rnd.choice([C["cy"],C["vi"],C["pk"]])}" opacity=".5">{anim("cy",values=f"{y:.0f};{y-28:.0f}",dur=r1(d),repeat=True)}{anim("opacity",values="0;.9;0",dur=r1(d),repeat=True)}</circle>')
        o.append(f'<rect x="{ini(120,-60)}" y="0" width="60" height="{H}" fill="url(#sc)">{anim("x",values="-60;280;280",kt="0;.6;1",dur=4.5,repeat=True)}</rect>')
        o.append(f'<rect width="{W}" height="3" fill="url(#acc)"/></g>')
        o.append(f'<rect x="20" y="26" width="30" height="30" rx="8" fill="#161b3d" stroke="{C["line"]}"/><text x="35" y="46" text-anchor="middle" font-size="13" font-weight="700" fill="{C["cy"]}" {MONO}>&lt;/&gt;</text>')
        o.append(f'<text x="62" y="47" font-size="{20 if len(name)<10 else 17}" font-weight="700" fill="#fff" {SANS}>{esc(name)}</text>')
        o.append(f'<circle cx="26" cy="79" r="5" fill="{lc}"/><text x="38" y="83" font-size="12" fill="{C["mut"]}" {MONO}>{lang}</text>')
        o.append(f'<text x="{W-22}" y="83" text-anchor="end" font-size="11" letter-spacing="2" fill="{C["pk"]}" {MONO}>OPEN <tspan>↗{anim("opacity",values="1;.3;1",dur=1.6,repeat=True)}</tspan></text>')
        o.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="13" fill="none" stroke="{C["line"]}"/>')
        wr(f'repo-{name}.svg', svg(W, H, '\n'.join(o)))

hero(); divider(); button(); footer(); sheet(); quests(); inventory(); repo_cards()
print('built ->', os.path.abspath(OUT))
