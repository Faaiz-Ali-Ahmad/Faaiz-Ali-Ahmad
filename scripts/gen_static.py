#!/usr/bin/env python3
"""Generates the static animated assets (hero, about terminal, project cards, footer)."""
import random, html, os, sys
sys.path.insert(0, os.path.dirname(__file__))
from build_stats import pixel_path, text_width, PAL, MONO

random.seed(7)
OUT = os.path.join(os.path.dirname(__file__), '..', 'assets')
os.makedirs(OUT, exist_ok=True)

def save(name, s):
    open(os.path.join(OUT, name), 'w').write(s)

# ============================================================ HERO
SKIES = {  # top, mid, bottom, building, star count
    'night': ('#070a14', '#140f2e', '#2a1445', '#0d0b1f', 90),
    'dawn':  ('#1e1b4b', '#7c3aed', '#fb923c', '#1a1433', 25),
    'day':   ('#0c2a5b', '#1d4ed8', '#38bdf8', '#14213d', 0),
    'dusk':  ('#1e1033', '#9d174d', '#f97316', '#170d26', 30),
}

def hero(env=None, out=None):
    """env: {phase: night|dawn|day|dusk, weather: clear|clouds|rain|snow|storm|fog, temp: int, time: '4:32 PM', city: 'TORONTO'}"""
    env = env or {}
    phase = env.get('phase', 'night'); weather = env.get('weather', 'clear')
    top, mid, bot, bcol, nstars = SKIES.get(phase, SKIES['night'])
    random.seed(7)
    W, H = 1000, 380
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="Faaiz Ali Ahmad — web developer, game designer, cloud and cybersecurity">']
    o.append(f'''<defs>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset=".65" stop-color="{mid}"/><stop offset="1" stop-color="{bot}"/></linearGradient>
<linearGradient id="name" x1="0" x2="1"><stop offset="0" stop-color="#67e8f9"/><stop offset=".5" stop-color="#a78bfa"/><stop offset="1" stop-color="#f472b6"/>
<animate attributeName="x1" values="0;-1;0" dur="8s" repeatCount="indefinite"/><animate attributeName="x2" values="1;2;1" dur="8s" repeatCount="indefinite"/></linearGradient>
<filter id="glow" x="-10%" y="-30%" width="120%" height="160%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<filter id="soft"><feGaussianBlur stdDeviation="14"/></filter>
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".22"/></pattern>
<clipPath id="screen"><rect x="742" y="168" width="156" height="92"/></clipPath>
<clipPath id="frame"><rect width="{W}" height="{H}" rx="16"/></clipPath>
</defs>
<style>
.tw{{animation:tw 3s ease-in-out infinite}}
@keyframes tw{{0%,100%{{opacity:.15}}50%{{opacity:1}}}}
.win{{animation:win 7s steps(1) infinite}}
@keyframes win{{0%,100%{{opacity:1}}40%{{opacity:.15}}70%{{opacity:1}}}}
.code{{animation:code 9s linear infinite}}
@keyframes code{{from{{transform:translateY(0)}}to{{transform:translateY(-180px)}}}}
.lamp{{animation:lamp 4s ease-in-out infinite}}
@keyframes lamp{{0%,100%{{opacity:.35}}50%{{opacity:.6}}}}
.steam{{animation:steam 2.6s ease-in infinite}}
@keyframes steam{{0%{{transform:translateY(0);opacity:0}}20%{{opacity:.8}}100%{{transform:translateY(-22px);opacity:0}}}}
.ship{{animation:ship 11s linear infinite}}
@keyframes ship{{0%{{transform:translate(-80px,0)}}55%{{transform:translate(1080px,-30px)}}100%{{transform:translate(1080px,-30px)}}}}
.laser{{animation:laser .9s linear infinite}}
@keyframes laser{{0%{{transform:translateX(0);opacity:1}}100%{{transform:translateX(90px);opacity:0}}}}
.rise{{animation:rise .8s cubic-bezier(.2,.8,.2,1) both}}
@keyframes rise{{from{{opacity:0;transform:translateY(14px)}}}}
.chip{{animation:rise .6s ease-out both}}
.blink{{animation:blink 1s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
.float{{animation:float 5s ease-in-out infinite}}
@keyframes float{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-4px)}}}}
.glitch{{animation:glitch 6s steps(1) infinite}}
@keyframes catblink{{0%,92%,100%{{transform:scaleY(1)}}94%{{transform:scaleY(.15)}}}}
@keyframes tail{{0%,100%{{transform:rotate(-12deg)}}50%{{transform:rotate(14deg)}}}}
@keyframes rain{{from{{transform:translate(0,-60px)}}to{{transform:translate(-30px,420px)}}}}
@keyframes snow{{from{{transform:translate(0,-20px)}}to{{transform:translate(-40px,400px)}}}}
@keyframes cloud{{from{{transform:translateX(-260px)}}to{{transform:translateX(1060px)}}}}
@keyframes bolt{{0%,88%,92%,100%{{opacity:0}}89%,91%{{opacity:.85}}}}
@keyframes fog{{0%,100%{{transform:translateX(0)}}50%{{transform:translateX(-80px)}}}}
@keyframes glitch{{0%,93%,100%{{transform:translate(0,0)}}94%{{transform:translate(3px,-1px)}}95%{{transform:translate(-3px,1px)}}96%{{transform:translate(1px,0)}}}}
</style>
<g clip-path="url(#frame)">
<rect width="{W}" height="{H}" fill="url(#sky)"/>''')
    # aurora blobs
    if phase in ('night', 'dusk'): o.append('<g filter="url(#soft)" opacity=".35"><ellipse cx="200" cy="60" rx="260" ry="40" fill="#22d3ee"><animate attributeName="cx" values="200;320;200" dur="14s" repeatCount="indefinite"/></ellipse>'
             '<ellipse cx="700" cy="40" rx="240" ry="34" fill="#f472b6"><animate attributeName="cx" values="700;560;700" dur="17s" repeatCount="indefinite"/></ellipse></g>')
    # stars
    for _i in range(90):
        x, y = random.randint(0, W), random.randint(0, 220)
        if _i >= nstars or weather in ('clouds', 'rain', 'storm', 'fog', 'snow') and _i % 2: continue
        s = random.choice([2, 2, 2, 3])
        c = random.choice(['#fff', '#c4f1ff', '#ffd6f2'])
        o.append(f'<rect class="tw" style="animation-delay:{random.uniform(0,3):.2f}s;animation-duration:{random.uniform(2,5):.1f}s" x="{x}" y="{y}" width="{s}" height="{s}" fill="{c}"/>')
    # moon (pixel)
    mx, my, r = 640, 70, 6
    moon = []
    for i in range(-r, r + 1):
        for j in range(-r, r + 1):
            if i * i + j * j <= r * r and not ((i - 3) ** 2 + (j + 2) ** 2 <= (r - 1) ** 2):
                moon.append(f'M{mx+i*4} {my+j*4}h4v4h-4z')
    if phase == 'night':
        o.append(f'<path d="{"".join(moon)}" fill="#fde68a" filter="url(#glow)"/>')
    else:  # pixel sun: high at day, low at dawn/dusk
        sy = 70 if phase == 'day' else 190
        sun = ''.join(f'M{mx+i*4} {sy+j*4}h4v4h-4z' for i in range(-7, 8) for j in range(-7, 8) if i * i + j * j <= 49)
        o.append(f'<g filter="url(#glow)"><circle cx="{mx}" cy="{sy}" r="52" fill="{"#fde68a" if phase == "day" else "#fb923c"}" opacity=".18"/><path d="{sun}" fill="{"#fef08a" if phase == "day" else "#fdba74"}"/></g>')
    # spaceship (nod to Space-Fighter-Game)
    ship = ['00110000', '01111000', '11111110', '11111111', '11111110', '01111000', '00110000']
    sp = ''.join(f'M{c*3} {r*3}h3v3h-3z' for r, row in enumerate(ship) for c, v in enumerate(row) if v == '1')
    o.append(f'<g class="ship"><g transform="translate(0,120)"><path d="{sp}" fill="#e2e8f0"/><rect x="9" y="9" width="6" height="3" fill="#22d3ee"/>'
             f'<rect x="-9" y="8" width="8" height="5" fill="#fb923c"><animate attributeName="width" values="8;3;8" dur=".25s" repeatCount="indefinite"/></rect>'
             f'<rect class="laser" x="26" y="9" width="14" height="3" fill="#f472b6" filter="url(#glow)"/></g></g>')
    # skyline
    x = 0
    o.append('<g>')
    while x < W:
        bw = random.randint(40, 90)
        bh = random.randint(50, 130)
        if 700 < x < 960:
            bh = random.randint(40, 70)
        o.append(f'<rect x="{x}" y="{H-bh}" width="{bw}" height="{bh}" fill="{bcol}"/>')
        for wy in range(H - bh + 10, H - 10, 14):
            for wx in range(x + 8, x + bw - 8, 12):
                if random.random() < (.12 if phase == 'day' else .28):
                    col = random.choice(['#fbbf24', '#fcd34d', '#67e8f9', '#f472b6'])
                    cls = ' class="win"' if random.random() < .35 else ''
                    st = f' style="animation-delay:{random.uniform(0,7):.1f}s"' if cls else ''
                    o.append(f'<rect{cls}{st} x="{wx}" y="{wy}" width="5" height="6" fill="{col}" opacity=".75"/>')
        x += bw + random.randint(2, 8)
    o.append('</g>')

    # ---- weather layer (behind the desk, over the city)
    wr = random.Random(11)
    if weather in ('clouds', 'rain', 'storm', 'snow', 'fog'):
        ccol = {'day': '#cbd5e1', 'dawn': '#c4b5fd', 'dusk': '#f9a8d4'}.get(phase, '#334155')
        for k in range(6):
            cx0, cy0, sc = wr.randint(-200, 900), wr.randint(20, 150), wr.choice([4, 5, 6])
            blob = ['..xxxx....', '.xxxxxxx..', 'xxxxxxxxxx', '.xxxxxxxx.']
            d = ''.join(f'M{c*sc} {r*sc}h{sc}v{sc}h{-sc}z' for r, row in enumerate(blob) for c, v in enumerate(row) if v == 'x')
            dur = wr.uniform(40, 80)
            o.append(f'<g style="animation:cloud {dur:.0f}s linear infinite;animation-delay:-{wr.uniform(0, dur):.0f}s"><path transform="translate({cx0},{cy0})" d="{d}" fill="{ccol}" opacity="{.55 if weather == "clouds" else .7}"/></g>')
    if weather in ('rain', 'storm'):
        drops = ''.join(f'<rect x="{wr.randint(0, 1040)}" y="0" width="2" height="{wr.randint(10, 18)}" fill="#93c5fd" opacity=".55" style="animation:rain {wr.uniform(.5, .9):.2f}s linear infinite;animation-delay:-{wr.uniform(0, 1):.2f}s"/>' for _ in range(110))
        o.append(f'<g transform="skewX(-12)">{drops}</g>')
    if weather == 'snow':
        o.append(''.join(f'<rect x="{wr.randint(0, 1040)}" y="0" width="{wr.choice([3, 3, 4])}" height="{wr.choice([3, 3, 4])}" fill="#f8fafc" opacity=".85" style="animation:snow {wr.uniform(4, 8):.1f}s linear infinite;animation-delay:-{wr.uniform(0, 8):.1f}s"/>' for _ in range(120)))
    if weather == 'fog':
        for k in range(4):
            o.append(f'<rect x="-100" y="{150 + k * 55}" width="1300" height="40" rx="20" fill="#cbd5e1" opacity=".12" filter="url(#soft)" style="animation:fog {12 + k * 4}s ease-in-out infinite"/>')
    if weather == 'storm':
        o.append(f'<rect width="{W}" height="{H}" fill="#e0e7ff" style="animation:bolt 7s linear infinite"/>')
        o.append('<path d="M300 0l-20 60h18l-26 70 46-86h-20l18-44z" fill="#fef08a" style="animation:bolt 7s linear infinite" filter="url(#glow)"/>')

    # ---- desk scene (right)
    o.append('<g class="float">')
    o.append('<ellipse cx="820" cy="330" rx="170" ry="14" fill="#000" opacity=".45"/>')
    o.append('<rect class="lamp" x="660" y="150" width="320" height="170" rx="40" fill="#22d3ee" filter="url(#soft)" opacity=".4"/>')
    # desk
    o.append('<rect x="680" y="296" width="290" height="12" fill="#5b3a29"/><rect x="680" y="308" width="290" height="4" fill="#3b2418"/>'
             '<rect x="696" y="312" width="10" height="40" fill="#3b2418"/><rect x="944" y="312" width="10" height="40" fill="#3b2418"/>')
    # monitor
    o.append('<rect x="732" y="158" width="176" height="112" rx="4" fill="#1e293b" stroke="#334155" stroke-width="2"/>'
             '<rect x="742" y="168" width="156" height="92" fill="#030712"/>'
             '<rect x="810" y="270" width="20" height="18" fill="#334155"/><rect x="790" y="288" width="60" height="8" fill="#475569"/>')
    code_cols = ['#f472b6', '#22d3ee', '#a3e635', '#fbbf24', '#a78bfa', '#e2e8f0']
    lines = []
    for k in range(2):
        rnd = random.Random(3)
        for i in range(15):
            y = 176 + k * 180 + i * 12
            ind = rnd.choice([0, 0, 8, 8, 16])
            xx = 750 + ind
            for _ in range(rnd.randint(1, 4)):
                w = rnd.randint(8, 34)
                if xx + w > 890: break
                lines.append(f'<rect x="{xx}" y="{y}" width="{w}" height="5" rx="1" fill="{rnd.choice(code_cols)}" opacity=".85"/>')
                xx += w + 5
    o.append(f'<g clip-path="url(#screen)"><g class="code">{"".join(lines)}</g>'
             f'<rect class="blink" x="752" y="246" width="7" height="8" fill="#22d3ee"/></g>')
    o.append('<rect x="742" y="168" width="156" height="92" fill="url(#scan)"/>')
    # pixel cat loafing on the monitor
    cat = ["1000010000000",
           "1100110000000",
           "1111110000000",
           "1111110000000",
           "1111111111110",
           "0111111111111",
           "0111111111111"]
    S, cx0, cy0 = 3, 846, 158 - 7 * 3
    body = ''.join(f'M{cx0+c*S} {cy0+r*S}h{S}v{S}h{-S}z' for r, row in enumerate(cat) for c, v in enumerate(row) if v == '1')
    o.append(f'<g><path d="{body}" fill="#fb923c"/>'
             f'<path d="M{cx0+21} {cy0+12}h3v9h-3zM{cx0+27} {cy0+12}h3v9h-3z" fill="#c2410c"/>'
             f'<path d="M{cx0+3} {cy0+3}h3v3h-3zM{cx0+12} {cy0+3}h3v3h-3z" fill="#fdba74"/>'
             f'<g style="transform-box:fill-box;transform-origin:center;animation:catblink 4s steps(1) infinite">'
             f'<rect x="{cx0+3}" y="{cy0+8}" width="3" height="3" fill="#a3e635"/><rect x="{cx0+11}" y="{cy0+8}" width="3" height="3" fill="#a3e635"/></g>'
             f'<rect x="{cx0+7}" y="{cy0+11}" width="3" height="2" fill="#f472b6"/>'
             f'<g style="transform-origin:{cx0+37}px {cy0+18}px;animation:tail 1.8s ease-in-out infinite">'
             f'<path d="M{cx0+36} {cy0+18}h3v12h-3zM{cx0+39} {cy0+27}h3v6h-3z" fill="#fb923c"/></g></g>')
    # keyboard
    o.append('<rect x="760" y="288" width="0" height="0"/>')
    o.append('<rect x="728" y="290" width="54" height="6" rx="1" fill="#64748b"/>')
    # lamp
    o.append('<rect x="930" y="230" width="6" height="66" fill="#94a3b8"/><path d="M912 214h40l-8 18h-24z" fill="#fbbf24"/>'
             '<path class="lamp" d="M916 232h32l22 64h-76z" fill="#fde68a" opacity=".35"/>')
    # mug + steam
    o.append('<rect x="700" y="276" width="18" height="20" fill="#f472b6"/><rect x="718" y="281" width="6" height="10" fill="none" stroke="#f472b6" stroke-width="3"/>')
    for i, dx in enumerate([703, 710]):
        o.append(f'<rect class="steam" style="animation-delay:{i*1.1}s" x="{dx}" y="264" width="3" height="8" fill="#e2e8f0"/>')
    # plant
    o.append('<rect x="862" y="280" width="20" height="16" fill="#b45309"/>'
             '<path d="M866 280h4v-14h-4zM872 280h4v-20h-4zM860 268h8v4h-8zM874 262h10v4h-10zM862 262h6v4h-6z" fill="#4ade80"/>')
    o.append('</g>')

    # ---- name + roles (left)
    nx, ny, sc = 44, 104, 6
    o.append(f'<text x="{nx}" y="84" style="font:600 14px {MONO};fill:#7dd3fc;letter-spacing:3px" class="rise">HELLO, WORLD — I\'M</text>')
    for (ttxt, ty) in (("FAAIZ ALI", ny), ("AHMAD", ny + 7 * sc + 14)):
        for ox, oy in ((-3, 0), (3, 0), (0, -3), (0, 3), (3, 3)):
            o.append(f'<path d="{pixel_path(ttxt, nx + ox, ty + oy, sc)}" fill="#070a14" opacity="{.9 if phase != 'night' else .5}"/>')
    o.append(f'<g class="rise" style="animation-delay:.15s"><g class="glitch">'
             f'<path d="{pixel_path("FAAIZ ALI", nx+3, ny+3, sc)}" fill="#f472b6" opacity=".55"/>'
             f'<path d="{pixel_path("FAAIZ ALI", nx, ny, sc)}" fill="url(#name)" filter="url(#glow)"/></g></g>')
    ny2 = ny + 7 * sc + 14
    o.append(f'<g class="rise" style="animation-delay:.3s"><g class="glitch" style="animation-delay:1s">'
             f'<path d="{pixel_path("AHMAD", nx+3, ny2+3, sc)}" fill="#22d3ee" opacity=".45"/>'
             f'<path d="{pixel_path("AHMAD", nx, ny2, sc)}" fill="url(#name)" filter="url(#glow)"/></g></g>')
    # typing roles
    ry, rs = ny2 + 7 * sc + 34, 3
    roles = ['WEB DEVELOPER', 'GAME DESIGNER', 'CLOUD ENGINEER', 'CYBERSECURITY']
    slot, dur = 3.5, 3.5 * len(roles)
    o.append(f'<path d="{pixel_path(">", nx, ry, rs)}" fill="#a3e635"/>')
    rx0 = nx + 6 * rs * 2
    step = 6 * rs
    for i, role in enumerate(roles):
        n = len(role)
        # discrete keyframes for clip width
        pts = [(0, 0)]
        t0 = i * slot
        type_t = 1.1
        for c in range(1, n + 1):
            pts.append((t0 + type_t * c / n, c * step))
        hold_end = t0 + slot - .5
        for c in range(n - 1, -1, -1):
            pts.append((hold_end + .4 * (n - c) / n, c * step))
        if pts[-1][0] < dur:
            pts.append((dur, 0))
        # ensure strictly increasing & start at 0
        kt = ';'.join(f'{t/dur:.4f}' for t, _ in pts)
        vals = ';'.join(str(v) for _, v in pts)
        o.append(f'<clipPath id="r{i}"><rect x="{rx0}" y="{ry-2}" height="{7*rs+4}" width="0">'
                 f'<animate attributeName="width" calcMode="discrete" dur="{dur}s" repeatCount="indefinite" keyTimes="{kt}" values="{vals}"/></rect></clipPath>')
        col = ['#67e8f9', '#f472b6', '#a78bfa', '#a3e635'][i]
        o.append(f'<path clip-path="url(#r{i})" d="{pixel_path(role, rx0, ry, rs)}" fill="{col}" filter="url(#glow)"/>')
        cx_vals = ';'.join(str(rx0 + v) for _, v in pts)
        o.append(f'<rect x="{rx0}" y="{ry}" width="{rs*3}" height="{7*rs}" fill="{col}" opacity="0">'
                 f'<animate attributeName="x" calcMode="discrete" dur="{dur}s" repeatCount="indefinite" keyTimes="{kt}" values="{cx_vals}"/>'
                 f'<animate attributeName="opacity" calcMode="discrete" dur="{dur}s" repeatCount="indefinite" keyTimes="0;{t0/dur:.4f};{(t0+slot)/dur:.4f}" values="0;1;0"/></rect>')
    # chips
    chips = [('WEB APPS', '#22d3ee'), ('GAMES', '#f472b6'), ('CLOUD', '#a78bfa'), ('SECURITY', '#a3e635')]
    cx, cy = nx, ry + 7 * rs + 26
    for i, (t, c) in enumerate(chips):
        w = len(t) * 8.4 + 26
        o.append(f'<g class="chip" style="animation-delay:{.6+i*.12:.2f}s"><rect x="{cx}" y="{cy}" width="{w}" height="26" rx="13" fill="{c}" fill-opacity=".12" stroke="{c}" stroke-opacity=".6"/>'
                 f'<circle cx="{cx+13}" cy="{cy+13}" r="3" fill="{c}"/><text x="{cx+22}" y="{cy+17.5}" style="font:600 12px {MONO};fill:{c};letter-spacing:1px">{t}</text></g>')
        cx += w + 10
    o.append(f'<rect width="{W}" height="{H}" fill="url(#scan)" opacity=".5"/>')
    o.append('</g>')
    o.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="15" fill="none" stroke="#1f2a44" stroke-width="2"/>')
    o.append('</svg>')
    if env.get('time'):
        label = f"{env.get('city', 'TORONTO')} · {env.get('temp', '')}°C · {weather.upper()} · {env['time']}"
        cw = len(label) * 7.6 + 34
        o.insert(-2, f'<g transform="translate({W - cw - 18},16)"><rect width="{cw}" height="26" rx="13" fill="#070a14" fill-opacity=".72" stroke="#334155"/>'
                     f'<circle cx="14" cy="13" r="4" fill="#a3e635"><animate attributeName="opacity" values="1;.3;1" dur="1.6s" repeatCount="indefinite"/></circle>'
                     f'<text x="26" y="17.5" style="font:600 11.5px {MONO};fill:#e2e8f0;letter-spacing:.5px">{label}</text></g>')
    svg = '\n'.join(o)
    if out: open(out, 'w').write(svg)
    else: save('hero.svg', svg)
    return svg

# ============================================================ ABOUT TERMINAL
def about():
    W = 1000
    lines = [
        ('cmd', 'whoami'),
        ('out', [('Faaiz Ali Ahmad', '#e6edf3'), (' — I build web apps, design games, and work with cloud & security.', '#9aa7bd')]),
        ('cmd', 'cat stack.json'),
        ('out', [('{ ', '#9aa7bd'), ('"web"', '#67e8f9'), (': [HTML, CSS, JavaScript, TypeScript],', '#e6edf3')]),
        ('out', [('  ', '#9aa7bd'), ('"code"', '#f472b6'), (': [Java, Python],', '#e6edf3')]),
        ('out', [('  ', '#9aa7bd'), ('"ship"', '#a78bfa'), (': [Vercel, GitHub Actions, Git], ', '#e6edf3'), ('"focus"', '#a3e635'), (': "cybersecurity" }', '#e6edf3')]),
        ('cmd', 'ls ./shipped'),
        ('out', [('zh-climate-solutions/  ', '#fbbf24'), ('zatam-to-zim/  ', '#fbbf24'), ('portfolio/  ', '#fbbf24'), ('space-fighter/', '#fbbf24')]),
        ('cmd', 'echo $STATUS'),
        ('out', [('● ', '#a3e635'), ('open to collaborate — let\'s build something.', '#e6edf3')]),
    ]
    lh, top = 24, 70
    H = top + len(lines) * lh + 40
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="About Faaiz terminal">']
    o.append(f'''<style>
t,text{{font:500 15px {MONO}}}
.ln{{animation:ln .01s linear both}}
@keyframes ln{{from{{opacity:0}}}}
.blink{{animation:blink 1s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
</style>
<defs><pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#fff" opacity=".02"/></pattern></defs>''')
    o.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="#0b0f1a" stroke="#1f2a44" stroke-width="2"/>')
    o.append(f'<path d="M1 15a14 14 0 0 1 14-14h{W-30}a14 14 0 0 1 14 14v25H1z" fill="#111827"/>')
    for i, c in enumerate(['#ff5f57', '#febc2e', '#28c840']):
        o.append(f'<circle cx="{24+i*20}" cy="21" r="6" fill="{c}"/>')
    o.append(f'<text x="{W/2}" y="26" text-anchor="middle" style="font:500 13px {MONO};fill:#7d8aa5">faaiz@github: ~ — zsh</text>')
    t = .4
    for i, (kind, content) in enumerate(lines):
        y = top + i * lh
        if kind == 'cmd':
            # prompt appears, then command types out
            o.append(f'<g class="ln" style="animation-delay:{t:.2f}s"><text x="28" y="{y}"><tspan fill="#a3e635">➜</tspan><tspan fill="#67e8f9"> ~ </tspan></text></g>')
            n = len(content)
            cw = 9.03
            o.append(f'<clipPath id="c{i}"><rect x="76" y="{y-18}" height="24" width="0">'
                     f'<animate attributeName="width" from="0" to="{n*cw+4:.0f}" begin="{t+.25:.2f}s" dur="{n*.06:.2f}s" fill="freeze" calcMode="linear"/></rect></clipPath>')
            o.append(f'<text x="76" y="{y}" fill="#e6edf3" clip-path="url(#c{i})">{html.escape(content)}</text>')
            t += .25 + n * .06 + .25
        else:
            spans = ''.join(f'<tspan fill="{c}">{html.escape(s)}</tspan>' for s, c in content)
            o.append(f'<g class="ln" style="animation-delay:{t:.2f}s"><text x="28" y="{y}" xml:space="preserve">{spans}</text></g>')
            t += .12
    y = top + len(lines) * lh
    o.append(f'<g class="ln" style="animation-delay:{t:.2f}s"><text x="28" y="{y}"><tspan fill="#a3e635">➜</tspan><tspan fill="#67e8f9"> ~ </tspan></text>'
             f'<rect class="blink" x="78" y="{y-15}" width="9" height="18" fill="#67e8f9"/></g>')
    o.append(f'<rect x="2" y="2" width="{W-4}" height="{H-4}" rx="13" fill="url(#scan)"/>')
    o.append('</svg>')
    save('about.svg', '\n'.join(o))

# ============================================================ PROJECT CARDS
PROJECTS = [
    ('zh-climate', 'ZH CLIMATE', 'ZH Climate Solutions Inc.', 'Live business site for an Ontario HVAC, plumbing & electrical company — services and a 3-step online booking flow.', ['HTML', 'CSS', 'JS', 'Vercel'], '#22d3ee', 'LIVE'),
    ('zatam', 'ZATAM TO ZIM', 'Zatam to Zim', 'Browser game arcade for learning Sanskrit: 15-puzzle, memory match, snakes & ladders, tic-tac-toe and more.', ['HTML', 'JS', 'Games'], '#f472b6', 'LIVE'),
    ('portfolio', 'PORTFOLIO', 'faaiz-ali-ahmad-portfolio', 'My personal portfolio — who I am, what I build, and how to reach me.', ['HTML', 'CSS', 'Vercel'], '#a78bfa', 'LIVE'),
    ('space-fighter', 'SPACE FIGHTER', 'Space-Fighter-Game', 'Neon arcade shooter: clear alien waves, grab power-ups, chase the high score. Play in your browser.', ['JavaScript', 'Canvas', 'Web Audio'], '#a3e635', 'PLAY'),
]

def wrap(s, n):
    out, cur = [], ''
    for w in s.split():
        if len(cur) + len(w) + 1 > n:
            out.append(cur); cur = w
        else:
            cur = (cur + ' ' + w).strip()
    return out + [cur]

def card(slug, title, sub, desc, tags, col, badge):
    W, H = 490, 190
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{html.escape(sub)}: {html.escape(desc)}">']
    o.append(f'''<defs><linearGradient id="bd" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{col}"/><stop offset=".5" stop-color="#1f2a44"/><stop offset="1" stop-color="{col}" stop-opacity=".5"/>
<animate attributeName="x1" values="0;1;0" dur="6s" repeatCount="indefinite"/><animate attributeName="x2" values="1;0;1" dur="6s" repeatCount="indefinite"/></linearGradient>
<filter id="glow" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<pattern id="dots" width="12" height="12" patternUnits="userSpaceOnUse"><rect width="2" height="2" fill="{col}" opacity=".12"/></pattern></defs>
<style>.p{{animation:p 2s ease-in-out infinite}}@keyframes p{{50%{{opacity:.3}}}}
.in{{animation:in .6s ease-out both}}@keyframes in{{from{{opacity:0;transform:translateY(6px)}}}}</style>''')
    o.append(f'<rect x="1.5" y="1.5" width="{W-3}" height="{H-3}" rx="14" fill="#0b0f1a" stroke="url(#bd)" stroke-width="2"/>')
    o.append(f'<rect x="300" y="2" width="188" height="{H-4}" rx="12" fill="url(#dots)"/>')
    o.append(f'<path d="{pixel_path(title, 24, 26, 3)}" fill="{col}" filter="url(#glow)"/>')
    bw = len(badge) * 8 + 26
    o.append(f'<g><rect x="{W-24-bw}" y="22" width="{bw}" height="22" rx="11" fill="{col}" fill-opacity=".12" stroke="{col}" stroke-opacity=".5"/>'
             f'<circle class="p" cx="{W-24-bw+11}" cy="33" r="3.5" fill="{col}"/>'
             f'<text x="{W-24-bw+19}" y="37.5" style="font:700 11px {MONO};fill:{col};letter-spacing:1px">{badge}</text></g>')
    o.append(f'<text class="in" x="24" y="72" style="font:600 13px {MONO};fill:#7d8aa5">{html.escape(sub)}</text>')
    for i, ln in enumerate(wrap(desc, 58)):
        o.append(f'<text class="in" style="animation-delay:{.1+i*.08:.2f}s;font:400 14px -apple-system,Segoe UI,Helvetica,Arial,sans-serif;fill:#cbd5e1" x="24" y="{98+i*20}">{html.escape(ln)}</text>')
    tx = 24
    for t in tags:
        w = len(t) * 7.4 + 18
        o.append(f'<rect x="{tx}" y="{H-40}" width="{w:.0f}" height="22" rx="6" fill="#111827" stroke="#1f2a44"/>'
                 f'<text x="{tx+9}" y="{H-25}" style="font:500 12px {MONO};fill:#9aa7bd">{t}</text>')
        tx += w + 8
    o.append(f'<text x="{W-24}" y="{H-24}" text-anchor="end" style="font:600 13px {MONO};fill:{col}">open ↗</text>')
    o.append('</svg>')
    save(f'project-{slug}.svg', '\n'.join(o))

# ============================================================ SECTION TITLES + FOOTER
def title(slug, text, col):
    W, H = 1000, 56
    tw = text_width(text, 3)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{text}">',
         f'<style>.ln{{animation:ln 1.4s cubic-bezier(.2,.8,.2,1) both;transform-origin:left;transform-box:fill-box}}@keyframes ln{{from{{transform:scaleX(0)}}}}'
         f'.b{{animation:b 1s steps(1) infinite}}@keyframes b{{50%{{opacity:0}}}}</style>',
         f'<defs><filter id="g" x="-10%" y="-50%" width="120%" height="200%"><feGaussianBlur stdDeviation="2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
         f'<linearGradient id="lg" x1="0" x2="1"><stop offset="0" stop-color="{col}"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient></defs>',
         f'<rect x="0" y="6" width="{tw + 74}" height="44" rx="10" fill="#0b0f1a" stroke="#1f2a44"/>',
         f'<path d="{pixel_path("//", 14, 18, 3)}" fill="#334155"/>',
         f'<path d="{pixel_path(text, 50, 18, 3)}" fill="{col}" filter="url(#g)"/>',
         f'<rect class="b" x="{50+tw+8}" y="18" width="9" height="21" fill="{col}"/>',
         f'<rect class="ln" x="{50+tw+40}" y="28" width="{W-(50+tw+44)}" height="2" fill="url(#lg)"/>',
         '</svg>']
    save(f'title-{slug}.svg', '\n'.join(o))

def footer():
    W, H = 1000, 120
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Thanks for visiting">',
         '<defs><linearGradient id="f" x1="0" x2="1"><stop offset="0" stop-color="#22d3ee"/><stop offset=".5" stop-color="#a78bfa"/><stop offset="1" stop-color="#f472b6"/></linearGradient>'
         '<filter id="g" x="-10%" y="-50%" width="120%" height="200%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>',
         f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="#0b0f1a" stroke="#1f2a44"/><clipPath id="fc"><rect x="2" y="2" width="{W-4}" height="{H-4}" rx="13"/></clipPath>',
         '<style>.w{animation:w 4s ease-in-out infinite}@keyframes w{50%{transform:translateX(-60px)}}.b{animation:b 1s steps(1) infinite}@keyframes b{50%{opacity:0}}</style>']
    # pixel wave
    d = []
    import math
    for k in range(0, W + 120, 8):
        h = int(10 + 8 * math.sin(k / 40))
        d.append(f'M{k} {H-h}h8v{h}h-8z')
    o.append(f'<g clip-path="url(#fc)"><g class="w"><path d="{"".join(d)}" fill="url(#f)" opacity=".35"/></g></g>')
    t = 'THANKS FOR VISITING'
    tw = text_width(t, 3)
    o.append(f'<path d="{pixel_path(t, (W-tw)//2, 24, 3)}" fill="url(#f)" filter="url(#g)"/>')
    o.append(f'<rect class="b" x="{(W+tw)//2+8}" y="24" width="9" height="21" fill="#f472b6"/>')
    o.append(f'<text x="{W/2}" y="70" text-anchor="middle" style="font:500 13px {MONO};fill:#7d8aa5">press ★ on a repo to continue_</text>')
    o.append('</svg>')
    save('footer.svg', '\n'.join(o))

def featured():
    W, H = 1000, 230
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="NEON PAWS: cyber-cat survivors arcade game. Play now.">']
    o.append(f'''<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#140b2b"/><stop offset="1" stop-color="#05121a"/></linearGradient>
<linearGradient id="bd" x1="0" x2="1"><stop offset="0" stop-color="#fb923c"/><stop offset=".5" stop-color="#a78bfa"/><stop offset="1" stop-color="#22d3ee"/>
<animate attributeName="x1" values="0;1;0" dur="5s" repeatCount="indefinite"/><animate attributeName="x2" values="1;2;1" dur="5s" repeatCount="indefinite"/></linearGradient>
<filter id="g" x="-10%" y="-40%" width="120%" height="180%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<pattern id="grid" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="#6366f1" stroke-opacity=".12"/></pattern></defs>
<style>.btn{{animation:btn 1.6s ease-in-out infinite}}@keyframes btn{{50%{{opacity:.75}}}}.bob{{animation:bob 2.4s ease-in-out infinite}}@keyframes bob{{50%{{transform:translateY(-5px)}}}}
.bug{{animation:bug 6s linear infinite}}@keyframes bug{{from{{transform:translateX(0)}}to{{transform:translateX(-260px)}}}}</style>''')
    o.append(f'<rect x="2" y="2" width="{W-4}" height="{H-4}" rx="16" fill="url(#bg)" stroke="url(#bd)" stroke-width="3"/>')
    o.append(f'<rect x="4" y="4" width="{W-8}" height="{H-8}" rx="14" fill="url(#grid)"/>')
    o.append(f'<text x="34" y="44" style="font:700 12px {MONO};fill:#fbbf24;letter-spacing:3px">★ FEATURED GAME · NEW</text>')
    o.append(f'<path d="{pixel_path("NEON", 34, 62, 6)}" fill="#67e8f9" filter="url(#g)"/>')
    o.append(f'<path d="{pixel_path("PAWS", 34 + text_width("NEON ", 6), 62, 6)}" fill="#fb923c" filter="url(#g)"/>')
    o.append(f'<text x="34" y="136" style="font:400 15px -apple-system,Segoe UI,Helvetica,Arial,sans-serif;fill:#cbd5e1">Cyber-cat survivors: auto-blast endless glitch bugs, stack upgrades, beat 3 bosses.</text>')
    tags = ['7 weapons', '3 bosses', 'upgrade shop', 'mobile + gamepad', 'no libraries']
    tx = 34
    for t in tags:
        w = len(t) * 7.6 + 20
        o.append(f'<rect x="{tx}" y="152" width="{w:.0f}" height="24" rx="7" fill="#0b1020" stroke="#2a3658"/><text x="{tx+10}" y="168" style="font:500 12px {MONO};fill:#9aa7bd">{t}</text>')
        tx += w + 8
    o.append(f'<g class="btn"><rect x="34" y="186" width="190" height="34" rx="10" fill="#fb923c"/><text x="129" y="208" text-anchor="middle" style="font:800 14px {MONO};fill:#140b2b;letter-spacing:2px">▶ PLAY NOW</text></g>')
    # cat + bugs vignette
    cat = ['...........o..o.', '...........oooo.', '...........occo.', 'o..........ooyop', 'o..oooooooooooo.', '.o.oOooOooOooo..', '..ooooooooooooo.', '...oooooooooo...', '...o.o....o.o...', '...o.o....o.o...']
    pal = {'o': '#fb923c', 'O': '#c2410c', 'y': '#fdba74', 'c': '#22d3ee', 'p': '#f472b6'}
    d = ''.join(f'<rect x="{x*5}" y="{y*5}" width="5" height="5" fill="{pal[ch]}"/>' for y, row in enumerate(cat) for x, ch in enumerate(row) if ch in pal)
    o.append(f'<g class="bob" filter="url(#g)"><g transform="translate(690,96)">{d}</g></g>')
    o.append('<circle cx="730" cy="120" r="70" fill="none" stroke="#fb923c" stroke-opacity=".25" stroke-width="2" stroke-dasharray="6 8"/>')
    bug = ['.g...g.', '..ggg..', '.gwgwg.', 'ggggggg', '.g.g.g.', 'g.....g']
    bp = {'g': '#a3e635', 'w': '#fff'}
    bd = ''.join(f'<rect x="{x*4}" y="{y*4}" width="4" height="4" fill="{bp[ch]}"/>' for y, row in enumerate(bug) for x, ch in enumerate(row) if ch in bp)
    o.append(f'<clipPath id="cc"><rect x="4" y="4" width="{W-8}" height="{H-8}" rx="14"/></clipPath><g clip-path="url(#cc)">')
    for i, (bx, by) in enumerate([(900, 60), (960, 140), (860, 170), (1010, 95)]):
        o.append(f'<g class="bug" style="animation-delay:-{i*1.4:.1f}s"><g transform="translate({bx},{by})">{bd}</g></g>')
    o.append('</g>')
    o.append('<rect x="800" y="70" width="12" height="3" fill="#67e8f9" filter="url(#g)"><animate attributeName="x" values="780;960" dur=".9s" repeatCount="indefinite"/></rect>')
    o.append('</svg>')
    save('featured-neon-paws.svg', '\n'.join(o))

BADGES = [('room', 'WALK MY PIXEL ROOM', '#f472b6', 'room'), ('paws', 'PLAY NEON PAWS', '#fb923c', 'play'),
          ('portfolio', 'PORTFOLIO', '#22d3ee', 'globe'), ('collab', "LET'S COLLABORATE", '#a3e635', 'mail')]
BADGE_ICONS = {
    'room': ['..x..', '.xxx.', 'xxxxx', 'x.x.x', 'x.x.x'], 'play': ['x....', 'xxx..', 'xxxxx', 'xxx..', 'x....'],
    'globe': ['.xxx.', 'x.x.x', 'xxxxx', 'x.x.x', '.xxx.'], 'mail': ['xxxxx', 'xx.xx', 'x.x.x', 'x...x', 'xxxxx'],
}
def badges():
    for slug, label, col, ic in BADGES:
        w = int(len(label) * 8.2 + 52)
        icon = ''.join(f'M{14 + c*2.4:.1f} {11 + r*2.4:.1f}h2.4v2.4h-2.4z' for r, row in enumerate(BADGE_ICONS[ic]) for c, v in enumerate(row) if v == 'x')
        o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="36" viewBox="0 0 {w} 36" role="img" aria-label="{label.title()}">',
             f'<style>.d{{animation:d 2s ease-in-out infinite}}@keyframes d{{50%{{opacity:.55}}}}</style>',
             f'<rect x="1" y="1" width="{w-2}" height="34" rx="10" fill="#0b0f1a" stroke="{col}" stroke-opacity=".55" stroke-width="1.5"/>',
             f'<path class="d" d="{icon}" fill="{col}"/>',
             f'<text x="36" y="22.5" style="font:700 12px {MONO};fill:#e6edf3;letter-spacing:1px">{html.escape(label)}</text></svg>']
        save(f'badge-{slug}.svg', '\n'.join(o))

def c4_buttons():
    for c in range(1, 8):
        o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="120" height="44" viewBox="0 0 120 44" role="img" aria-label="Drop a piece in column {c}">',
             '<style>.a{animation:a 1.2s ease-in-out infinite}@keyframes a{50%{transform:translateY(3px)}}</style>',
             '<rect x="1" y="1" width="118" height="42" rx="10" fill="#111a33" stroke="#334155" stroke-width="2"/>',
             f'<g class="a"><path d="M22 14h8v8h6l-10 10-10-10h6z" fill="#f472b6"/></g>',
             f'<path d="{pixel_path(str(c), 64, 12, 3)}" fill="#22d3ee"/>',
             f'<text x="96" y="27" text-anchor="middle" style="font:700 9px {MONO};fill:#7d8aa5">DROP</text></svg>']
        save(f'c4-col{c}.svg', '\n'.join(o))

if __name__ == '__main__':
    featured(); c4_buttons(); badges()
    hero(); about()
    for p in PROJECTS: card(*p)
    title('about', 'ABOUT', '#67e8f9'); title('projects', 'PROJECTS', '#f472b6')
    title('stats', 'STATS', '#a3e635'); title('stack', 'TECH STACK', '#a78bfa'); title('activity', 'ACTIVITY', '#fbbf24'); title('arcade', 'ARCADE', '#f472b6')
    footer()
    from theme import to_light
    for f in sorted(os.listdir(OUT)):
        if f.endswith('-light.svg') or not f.endswith('.svg'): continue
        if f.startswith(('about', 'title-', 'project-', 'c4-col', 'footer', 'badge-')):
            open(os.path.join(OUT, f[:-4] + '-light.svg'), 'w').write(to_light(open(os.path.join(OUT, f)).read()))
    print(sorted(os.listdir(OUT)))
