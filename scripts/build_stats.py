#!/usr/bin/env python3
"""Builds assets/stats.svg (live player-stats card) for the GitHub profile.

Runs daily in GitHub Actions. Uses only the Python standard library.
  python scripts/build_stats.py --user Faaiz-Ali-Ahmad            # fetch live data
  python scripts/build_stats.py --data data.json                   # render from a JSON snapshot
"""
import argparse, datetime as dt, html, json, os, re, urllib.request

# ---------------------------------------------------------------- pixel font
FONT = {
 'A':["01110","10001","10001","11111","10001","10001","10001"],
 'B':["11110","10001","10001","11110","10001","10001","11110"],
 'C':["01111","10000","10000","10000","10000","10000","01111"],
 'D':["11110","10001","10001","10001","10001","10001","11110"],
 'E':["11111","10000","10000","11110","10000","10000","11111"],
 'F':["11111","10000","10000","11110","10000","10000","10000"],
 'G':["01111","10000","10000","10011","10001","10001","01111"],
 'H':["10001","10001","10001","11111","10001","10001","10001"],
 'I':["11111","00100","00100","00100","00100","00100","11111"],
 'J':["00111","00010","00010","00010","00010","10010","01100"],
 'K':["10001","10010","10100","11000","10100","10010","10001"],
 'L':["10000","10000","10000","10000","10000","10000","11111"],
 'M':["10001","11011","10101","10101","10001","10001","10001"],
 'N':["10001","11001","10101","10011","10001","10001","10001"],
 'O':["01110","10001","10001","10001","10001","10001","01110"],
 'P':["11110","10001","10001","11110","10000","10000","10000"],
 'Q':["01110","10001","10001","10001","10101","10010","01101"],
 'R':["11110","10001","10001","11110","10100","10010","10001"],
 'S':["01111","10000","10000","01110","00001","00001","11110"],
 'T':["11111","00100","00100","00100","00100","00100","00100"],
 'U':["10001","10001","10001","10001","10001","10001","01110"],
 'V':["10001","10001","10001","10001","10001","01010","00100"],
 'W':["10001","10001","10001","10101","10101","10101","01010"],
 'X':["10001","10001","01010","00100","01010","10001","10001"],
 'Y':["10001","10001","01010","00100","00100","00100","00100"],
 'Z':["11111","00001","00010","00100","01000","10000","11111"],
 '0':["01110","10011","10101","10101","10101","11001","01110"],
 '1':["00100","01100","00100","00100","00100","00100","01110"],
 '2':["01110","10001","00001","00010","00100","01000","11111"],
 '3':["11110","00001","00001","01110","00001","00001","11110"],
 '4':["00010","00110","01010","10010","11111","00010","00010"],
 '5':["11111","10000","11110","00001","00001","10001","01110"],
 '6':["00110","01000","10000","11110","10001","10001","01110"],
 '7':["11111","00001","00010","00100","01000","01000","01000"],
 '8':["01110","10001","10001","01110","10001","10001","01110"],
 '9':["01110","10001","10001","01111","00001","00010","01100"],
 ' ':["00000"]*7,
 '-':["00000","00000","00000","11111","00000","00000","00000"],
 '.':["00000","00000","00000","00000","00000","01100","01100"],
 ':':["00000","01100","01100","00000","01100","01100","00000"],
 '>':["10000","01000","00100","00010","00100","01000","10000"],
 '/':["00001","00001","00010","00100","01000","10000","10000"],
 '!':["00100","00100","00100","00100","00100","00000","00100"],
 '+':["00000","00100","00100","11111","00100","00100","00000"],
 '_':["00000","00000","00000","00000","00000","00000","11111"],
 '&':["01100","10010","10100","01000","10101","10010","01101"],
}

def text_width(s, scale, gap=1):
    return len(s) * (5 + gap) * scale - gap * scale if s else 0

def pixel_path(s, x, y, scale, gap=1):
    """Return SVG path data for text drawn with the pixel font (runs merged)."""
    d = []
    cx = x
    for ch in s.upper():
        g = FONT.get(ch, FONT[' '])
        for r, row in enumerate(g):
            c = 0
            while c < 5:
                if row[c] == '1':
                    start = c
                    while c < 5 and row[c] == '1':
                        c += 1
                    w = (c - start) * scale
                    d.append(f"M{cx + start * scale} {y + r * scale}h{w}v{scale}h{-w}z")
                else:
                    c += 1
        cx += (5 + gap) * scale
    return ''.join(d)

MONO = "ui-monospace,SFMono-Regular,'JetBrains Mono',Menlo,Consolas,monospace"
PAL = dict(bg='#0b0f1a', panel='#0f1524', line='#1f2a44', text='#e6edf3', dim='#7d8aa5',
           cyan='#22d3ee', pink='#f472b6', lime='#a3e635', amber='#fbbf24', violet='#a78bfa')
LANG_COLORS = {'Java':'#f89820','Python':'#3776ab','HTML':'#e34c26','CSS':'#a78bfa','JavaScript':'#f7df1e',
               'TypeScript':'#3178c6','Other':'#64748b'}

# ---------------------------------------------------------------- data
def _get(url, token=None, data=None):
    req = urllib.request.Request(url, data=data, headers={'User-Agent': 'profile-stats',
                                                          'Accept': 'application/vnd.github+json'})
    if token:
        req.add_header('Authorization', f'bearer {token}')
    if data:
        req.add_header('Content-Type', 'application/json')
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode()

def fetch(user, token):
    u = json.loads(_get(f'https://api.github.com/users/{user}', token))
    repos = json.loads(_get(f'https://api.github.com/users/{user}/repos?per_page=100', token))
    days = None
    if token:
        q = {'query': 'query($l:String!){user(login:$l){contributionsCollection{contributionCalendar{'
                      'weeks{contributionDays{date contributionCount}}}}}}', 'variables': {'l': user}}
        try:
            g = json.loads(_get('https://api.github.com/graphql', token, json.dumps(q).encode()))
            weeks = g['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
            days = [[d['date'], d['contributionCount']] for w in weeks for d in w['contributionDays']]
        except Exception as e:  # fall back to the public calendar page
            print('graphql failed:', e)
    if days is None:
        page = _get(f'https://github.com/users/{user}/contributions')
        tips = dict(re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>\s*([^<]+)', page))
        days = []
        for m in re.finditer(r'<td[^>]*data-date="([\d-]+)"[^>]*id="([^"]+)"', page):
            t = tips.get(m.group(2), '')
            n = re.match(r'(\d+)', t)
            days.append([m.group(1), int(n.group(1)) if n else 0])
        days.sort()
    events = []
    try:
        events = json.loads(_get(f'https://api.github.com/users/{user}/events/public?per_page=60', token))
    except Exception as e:
        print('events failed:', e)
    return {
        'events': [{'type': e['type'], 'repo': e['repo']['name'], 'created_at': e['created_at'],
                    'ref_type': (e.get('payload') or {}).get('ref_type'),
                    'action': (e.get('payload') or {}).get('action'),
                    'size': (e.get('payload') or {}).get('size')} for e in events if isinstance(e, dict)],
        'login': u['login'], 'name': u.get('name') or u['login'], 'created_at': u['created_at'],
        'followers': u.get('followers', 0),
        'repos': [{'name': r['name'], 'lang': r['language'], 'stars': r['stargazers_count'],
                   'homepage': r.get('homepage'), 'fork': r['fork'], 'pushed_at': r.get('pushed_at'),
                   'created_at': r.get('created_at')} for r in repos],
        'days': days,
    }

def streaks(days):
    counts = [c for _, c in days]
    longest = run = 0
    for c in counts:
        run = run + 1 if c > 0 else 0
        longest = max(longest, run)
    cur = 0
    i = len(counts) - 1
    if i >= 0 and counts[i] == 0:  # today not counted yet
        i -= 1
    while i >= 0 and counts[i] > 0:
        cur += 1; i -= 1
    return cur, longest

# ---------------------------------------------------------------- render
def render(data, today=None):
    today = today or dt.date.today().isoformat()
    days = data['days'][-371:]
    total = sum(c for _, c in days[-365:])
    cur, longest = streaks(days)
    own = [r for r in data['repos'] if not r['fork']]
    stars = sum(r['stars'] for r in data['repos'])
    live = sum(1 for r in own if r.get('homepage'))
    years = (dt.date.fromisoformat(today) - dt.date.fromisoformat(data['created_at'][:10])).days / 365.25
    level = int(years) + 1
    xp_frac = years - int(years)

    W, H = 1000, 360
    o = []
    o.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" '
             f'role="img" aria-label="{html.escape(data["name"])} GitHub stats: {total} contributions in the last year, '
             f'{len(own)} repositories, {live} live sites">')
    o.append(f'''<defs>
<linearGradient id="g1" x1="0" x2="1"><stop offset="0" stop-color="{PAL['cyan']}"/><stop offset="1" stop-color="{PAL['pink']}"/></linearGradient>
<filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#fff" opacity=".025"/></pattern>
</defs>
<style>
.l{{font:600 11px {MONO};fill:{PAL['dim']};letter-spacing:1.5px}}
.s{{font:500 11px {MONO};fill:{PAL['dim']}}}
.in{{animation:in .5s ease-out both}}
@keyframes in{{from{{opacity:0;transform:translateY(8px)}}}}
.cell{{animation:pop .35s ease-out both}}
@keyframes pop{{from{{opacity:0}}}}
.bar{{animation:grow 1.2s cubic-bezier(.2,.8,.2,1) both;transform-box:fill-box;transform-origin:left}}
@keyframes grow{{from{{transform:scaleX(0)}}}}
.sweep{{animation:sweep 6s linear infinite}}
@keyframes sweep{{0%{{transform:translateX(0);opacity:0}}5%{{opacity:.9}}90%{{opacity:.9}}100%{{transform:translateX(583px);opacity:0}}}}
.blink{{animation:blink 1s steps(1) infinite}}
@keyframes blink{{50%{{opacity:0}}}}
</style>''')
    o.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="{PAL["panel"]}" stroke="{PAL["line"]}" stroke-width="2"/>')
    # header
    o.append(f'<path d="{pixel_path("PLAYER STATS", 28, 26, 3)}" fill="url(#g1)" filter="url(#glow)"/>')
    o.append(f'<text x="{W-28}" y="40" text-anchor="end" class="s">synced {today} · auto-updates daily</text>')
    # level / xp bar
    o.append(f'<path d="{pixel_path(f"LVL {level}", 28, 62, 2)}" fill="{PAL["amber"]}"/>')
    o.append(f'<rect x="100" y="64" width="240" height="10" rx="2" fill="#1b2337"/>')
    o.append(f'<rect class="bar" x="100" y="64" width="{max(6, 240*xp_frac):.0f}" height="10" rx="2" fill="{PAL["amber"]}" style="animation-delay:.3s"/>')
    o.append(f'<text x="350" y="73" class="s">{years:.1f} yrs on GitHub</text>')

    # stat tiles
    tiles = [('CONTRIBUTIONS', total, 'last 365 days', PAL['cyan']),
             ('CURRENT STREAK', cur, 'days', PAL['lime']),
             ('LONGEST STREAK', longest, 'days', PAL['pink']),
             ('REPOSITORIES', len(own), 'original', PAL['violet']),
             ('LIVE SITES', live, 'deployed', PAL['amber']),
             ('STARS', stars, 'earned', PAL['cyan'])]
    tw, th = 170, 74
    for i, (lab, val, sub, col) in enumerate(tiles):
        x = 28 + (i % 2) * (tw + 12)
        y = 96 + (i // 2) * (th + 10)
        o.append(f'<g class="in" style="animation-delay:{.15+i*.12:.2f}s">')
        o.append(f'<rect x="{x}" y="{y}" width="{tw}" height="{th}" rx="8" fill="#0b1120" stroke="{PAL["line"]}"/>')
        o.append(f'<rect x="{x}" y="{y+12}" width="3" height="{th-24}" fill="{col}"/>')
        o.append(f'<text x="{x+16}" y="{y+22}" class="l">{lab}</text>')
        o.append(f'<path d="{pixel_path(str(val), x+16, y+32, 4)}" fill="{col}" filter="url(#glow)"/>')
        o.append(f'<text x="{x+16+text_width(str(val),4)+10}" y="{y+59}" class="s">{sub}</text>')
        o.append('</g>')

    # heatmap
    hx, hy, cs, gp = 392, 96, 9, 2
    o.append(f'<text x="{hx}" y="{hy-8}" class="l">ACTIVITY · LAST 53 WEEKS</text>')
    first = dt.date.fromisoformat(days[0][0])
    pad = (first.weekday() + 1) % 7  # sunday-first columns
    ramp = ['#161d2e', '#0e4f5c', '#0f7c8c', '#14b8c9', '#67e8f9']
    mx = max([c for _, c in days] + [1])
    o.append('<g>')
    for i, (d, c) in enumerate(days):
        k = i + pad
        col, row = k // 7, k % 7
        if col > 52:
            continue
        lvl = 0 if c == 0 else min(4, 1 + int(3 * c / mx + .5)) if mx > 1 else 4
        x, y = hx + col * (cs + gp), hy + row * (cs + gp)
        extra = f' filter="url(#glow)"' if lvl >= 3 else ''
        o.append(f'<rect class="cell" style="animation-delay:{.3+col*.025:.3f}s" x="{x}" y="{y}" width="{cs}" height="{cs}" rx="2" fill="{ramp[lvl]}"{extra}><title>{d}: {c}</title></rect>')
    o.append('</g>')
    o.append(f'<rect class="sweep" x="{hx-4}" y="{hy-3}" width="3" height="{7*(cs+gp)+4}" fill="{PAL["cyan"]}" opacity=".0" filter="url(#glow)"/>')
    # legend
    ly = hy + 7 * (cs + gp) + 14
    o.append(f'<text x="{hx}" y="{ly+8}" class="s">less</text>')
    for i, c in enumerate(ramp):
        o.append(f'<rect x="{hx+36+i*13}" y="{ly}" width="9" height="9" rx="2" fill="{c}"/>')
    o.append(f'<text x="{hx+36+5*13+4}" y="{ly+8}" class="s">more</text>')

    # languages by repo
    langs = {}
    for r in own:
        langs[r['lang'] or 'Other'] = langs.get(r['lang'] or 'Other', 0) + 1
    langs = sorted(langs.items(), key=lambda kv: (-kv[1], kv[0]))
    ny = ly + 40
    o.append(f'<text x="{hx}" y="{ny}" class="l">LANGUAGES · BY REPO</text>')
    bw = 583
    tot = sum(v for _, v in langs) or 1
    x = hx
    o.append(f'<g class="bar" style="animation-delay:.9s">')
    for name, v in langs:
        w = bw * v / tot
        o.append(f'<rect x="{x:.1f}" y="{ny+10}" width="{max(w-2,1):.1f}" height="10" rx="2" fill="{LANG_COLORS.get(name, "#94a3b8")}"/>')
        x += w
    o.append('</g>')
    x = hx
    for i, (name, v) in enumerate(langs):
        o.append(f'<g class="in" style="animation-delay:{1.2+i*.08:.2f}s"><rect x="{x}" y="{ny+32}" width="8" height="8" rx="2" fill="{LANG_COLORS.get(name, "#94a3b8")}"/>'
                 f'<text x="{x+13}" y="{ny+40}" class="s">{name} {round(100*v/tot)}%</text></g>')
        x += 13 + len(f'{name} {round(100*v/tot)}%') * 6.8 + 16
    o.append(f'<rect x="2" y="2" width="{W-4}" height="{H-4}" rx="13" fill="url(#scan)" pointer-events="none"/>')
    o.append('</svg>')
    return '\n'.join(o)

def _defs_glow(i='glow', sd=2.2):
    return (f'<filter id="{i}" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="{sd}" result="b"/>'
            f'<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>')

# ---------------------------------------------------------------- 3D CITY
def render_city(data, today=None):
    """Isometric skyline: one building per day of the last 53 weeks."""
    days = data['days'][-371:]
    first = dt.date.fromisoformat(days[0][0])
    pad = (first.weekday() + 1) % 7
    W, H = 1000, 470
    a, b = 11.5, 5.75          # iso half-tile
    ox, oy = 150, 150           # grid origin (col 0,row 0 top corner)
    mx = max([c for _, c in days] + [1])
    total = sum(c for _, c in days[-365:])
    best = max(days, key=lambda d: d[1])
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" '
         f'aria-label="3D contribution city: {total} contributions in the last year">']
    o.append(f'''<defs>{_defs_glow()}{_defs_glow('big', 6)}
<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#070a14"/><stop offset="1" stop-color="#160f2e"/></linearGradient>
<radialGradient id="pool" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="#22d3ee" stop-opacity=".25"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></radialGradient>
<linearGradient id="t" x1="0" x2="1"><stop offset="0" stop-color="#67e8f9"/><stop offset="1" stop-color="#f472b6"/></linearGradient>
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#000" opacity=".18"/></pattern>
</defs>
<style>
.bd{{animation:up 1s cubic-bezier(.2,.9,.25,1.2) both;transform-box:fill-box;transform-origin:50% 100%}}
@keyframes up{{from{{transform:scaleY(0)}}}}
.tl{{animation:fade .4s ease-out both}}
@keyframes fade{{from{{opacity:0}}}}
.beacon{{animation:bc 1.6s ease-in-out infinite}}
@keyframes bc{{50%{{opacity:.2}}}}
.car{{animation:car 9s linear infinite}}
@keyframes car{{from{{offset-distance:0%}}to{{offset-distance:100%}}}}
.l{{font:600 11px {MONO};fill:{PAL['dim']};letter-spacing:1.5px}}
.s{{font:500 12px {MONO};fill:{PAL['dim']}}}
.tw{{animation:tw 3s ease-in-out infinite}}@keyframes tw{{50%{{opacity:.15}}}}
</style>''')
    o.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="url(#bg)" stroke="{PAL["line"]}" stroke-width="2"/>')
    rnd = __import__('random').Random(5)
    for _ in range(50):
        o.append(f'<rect class="tw" style="animation-delay:{rnd.uniform(0,3):.1f}s" x="{rnd.randint(10,W-10)}" y="{rnd.randint(10,200)}" width="2" height="2" fill="#cbd5e1" opacity=".6"/>')
    U = (14.2, -4.5)   # one week to the right, slightly up
    V = (8.6, 5.0)     # one weekday down-right
    ox, oy = 62, 372
    def iso(col, row):
        return ox + col * U[0] + row * V[0], oy + col * U[1] + row * V[1]
    cells = []
    for i, (d, c) in enumerate(days):
        k = i + pad
        col, row = k // 7, k % 7
        if col > 52: continue
        cells.append((col, row, d, c))
    gx, gy = iso(26.5, 3.5)
    o.append(f'<ellipse cx="{gx:.0f}" cy="{gy+18:.0f}" rx="470" ry="80" fill="url(#pool)" transform="rotate(-17.6 {gx:.0f} {gy+18:.0f})"/>')
    # ground slab under the grid
    c0, c1, c2, c3 = iso(-.6, -.6), iso(53.4, -.6), iso(53.4, 7.4), iso(-.6, 7.4)
    pts = lambda *ps: ' '.join(f'{x:.1f},{y:.1f}' for x, y in ps)
    o.append(f'<polygon points="{pts(c3, c2, (c2[0], c2[1]+10), (c3[0], c3[1]+10))}" fill="#0f1830"/>')
    o.append(f'<polygon points="{pts(c0, c3, (c3[0], c3[1]+10), (c0[0], c0[1]+10))}" fill="#0b1226"/>')
    o.append(f'<polygon points="{pts(c0, c1, c2, c3)}" fill="#0c1324" stroke="#1e3a5f" stroke-width="1"/>')
    cells.sort(key=lambda t: (t[0] * U[1] + t[1] * V[1], t[1]))
    ramp = [('#1a2440', '#141c33', '#0f1528'), ('#0e7490', '#0b5f75', '#08485a'), ('#06b6d4', '#0898b0', '#077488'),
            ('#67e8f9', '#25bcd3', '#1890a6'), ('#f9a8d4', '#ec4899', '#a3134f')]
    hmax = 105
    sk = .84
    for col, row, d, c in cells:
        x, y = iso(col, row)
        lvl = 0 if c == 0 else (4 if c == mx and mx > 1 else min(3, 1 + int(2 * c / mx + .5)))
        h = 2.5 if c == 0 else 12 + hmax * (c / mx) ** .8
        top, frontc, leftc = ramp[lvl]
        p0 = (x, y); p1 = (x + U[0]*sk, y + U[1]*sk); p2 = (p1[0] + V[0]*sk, p1[1] + V[1]*sk); p3 = (x + V[0]*sk, y + V[1]*sk)
        def pt(p, dy=0): return f'{p[0]:.1f},{p[1]-dy:.1f}'
        delay = .2 + col * .028 + row * .02
        topf = f'<polygon points="{pt(p0,h)} {pt(p1,h)} {pt(p2,h)} {pt(p3,h)}" fill="{top}"/>'
        front = f'<polygon points="{pt(p3,h)} {pt(p2,h)} {pt(p2)} {pt(p3)}" fill="{frontc}"/>'
        left = f'<polygon points="{pt(p0,h)} {pt(p3,h)} {pt(p3)} {pt(p0)}" fill="{leftc}"/>'
        if c == 0:
            o.append(f'<g class="tl" style="animation-delay:{delay:.2f}s"><title>{d}: no contributions</title>{left}{front}{topf}</g>')
            continue
        wins = []
        ux, uy = (p2[0]-p3[0]), (p2[1]-p3[1])
        for wy in range(int(h) - 7, 3, -7):
            for t0 in (.18, .58):
                if rnd.random() < .78:
                    q0 = (p3[0] + ux*t0, p3[1] + uy*t0 - wy); q1 = (q0[0] + ux*.24, q0[1] + uy*.24)
                    wins.append(f'<polygon points="{pts(q0, q1, (q1[0], q1[1]+3), (q0[0], q0[1]+3))}" fill="#fef3c7" opacity="{.35+.55*rnd.random():.2f}"/>')
        glow = ' filter="url(#glow)"' if lvl >= 3 else ''
        o.append(f'<g class="bd" style="animation-delay:{delay:.2f}s"><title>{d}: {c} contribution{"s" if c!=1 else ""}</title>'
                 f'{left}{front}<g{glow}>{topf}</g>{"".join(wins)}</g>')
        if lvl == 4:
            bx, by = (p0[0]+p2[0])/2, (p0[1]+p2[1])/2 - h
            o.append(f'<rect class="beacon" x="{bx-1.5:.1f}" y="{by-12:.1f}" width="3" height="9" fill="#f472b6" filter="url(#big)"/>')
            o.append(f'<polyline points="{bx:.1f},{by-16:.1f} {bx+24:.1f},{by-44:.1f} {bx+60:.1f},{by-44:.1f}" fill="none" stroke="#f472b6" stroke-width="1" opacity=".7"/>')
            o.append(f'<text x="{bx+64:.1f}" y="{by-40:.1f}" class="s" style="fill:#f9a8d4">best day · {c} on {dt.date.fromisoformat(d).strftime("%b %d")}</text>')
    # flying cars along a path above the city
    fx0, fy0 = iso(-6, 3); fx1, fy1 = iso(60, 3)
    path = f'M{fx0:.0f} {fy0-135:.0f} L{fx1:.0f} {fy1-135:.0f}'
    for i, col in enumerate(['#22d3ee', '#a3e635']):
        o.append(f'<g class="car" style="offset-path:path(\'{path}\');animation-delay:-{i*4.5}s;animation-duration:{9+i*3}s">'
                 f'<rect x="-6" y="-2" width="12" height="4" rx="2" fill="{col}" filter="url(#glow)"/><rect x="-26" y="-1" width="18" height="2" fill="{col}" opacity=".35"/></g>')
    # header
    o.append(f'<path d="{pixel_path("CONTRIBUTION CITY", 30, 28, 3)}" fill="url(#t)" filter="url(#glow)"/>')
    o.append(f'<text x="30" y="72" class="s">every building is a day · height = commits · last 53 weeks</text>')
    o.append(f'<g transform="translate({W-250},{H-70})"><rect width="220" height="46" rx="10" fill="#0b1120" stroke="{PAL["line"]}" opacity=".9"/>'
             f'<path d="{pixel_path(str(total), 16, 12, 3)}" fill="#67e8f9" filter="url(#glow)"/>'
             f'<text x="{16+text_width(str(total),3)+10}" y="30" class="s">contributions / year</text></g>')
    o.append(f'<rect x="2" y="2" width="{W-4}" height="{H-4}" rx="13" fill="url(#scan)"/>')
    o.append('</svg>')
    return '\n'.join(o)

# ---------------------------------------------------------------- ACHIEVEMENTS
ICONS = {  # 7x7 pixel icons
 'flag':   ["1111100","1111110","1111100","1000000","1000000","1000000","1000000"],
 'globe':  ["0011100","0101010","1111111","1010101","1111111","0101010","0011100"],
 'rocket': ["0001000","0011100","0011100","0111110","0111110","1101011","1000001"],
 'pad':    ["0000000","0111110","1101011","1000001","1101011","0111110","0000000"],
 'gear':   ["0010100","0111110","1100011","0100010","1100011","0111110","0010100"],
 'fire':   ["0001000","0011000","0011100","0111110","1110111","1101011","0111110"],
 'bolt':   ["0001110","0011100","0111000","1111110","0001110","0011100","0111000"],
 'star':   ["0001000","0001000","1111111","0111110","0011100","0110110","1100011"],
 'castle': ["1010101","1111111","0111110","0110110","0111110","0111110","1111111"],
 'crown':  ["1001001","1101011","1111111","1111111","0111110","0111110","0000000"],
}
def icon_path(name, x, y, s):
    return ''.join(f'M{x+c*s} {y+r*s}h{s}v{s}h{-s}z' for r, row in enumerate(ICONS[name]) for c, v in enumerate(row) if v == '1')

def achievements(data, today):
    days = data['days'][-371:]
    total = sum(c for _, c in days[-365:])
    _, longest = streaks(days)
    own = [r for r in data['repos'] if not r['fork']]
    langs = {r['lang'] for r in own if r['lang']}
    live = sum(1 for r in own if r.get('homepage'))
    stars = sum(r['stars'] for r in data['repos'])
    years = (dt.date.fromisoformat(today) - dt.date.fromisoformat(data['created_at'][:10])).days / 365.25
    game = any(re.search(r'game|fighter|blackjack|puzzle', r['name'], re.I) for r in own)
    auto = any(re.search(r'action|ci|workflow', r['name'], re.I) for r in own) or True
    A = [('HELLO WORLD', 'Create your first repo', 'flag', len(own), 1),
         ('POLYGLOT', 'Ship code in 5 languages', 'globe', len(langs), 5),
         ('SHIPPER', 'Deploy 3 live sites', 'rocket', live, 3),
         ('GAME DEV', 'Build a playable game', 'pad', int(game), 1),
         ('AUTOMATOR', 'Run CI with Actions', 'gear', int(auto), 1),
         ('ON FIRE', '7-day commit streak', 'fire', longest, 7),
         ('CENTURION', '100 contributions / yr', 'bolt', total, 100),
         ('STARGAZER', 'Earn 10 stars', 'star', stars, 10),
         ('ARCHITECT', 'Own 20 repositories', 'castle', len(own), 20),
         ('VETERAN', '5 years on GitHub', 'crown', round(years, 1), 5)]
    return A

def render_achievements(data, today=None):
    today = today or dt.date.today().isoformat()
    A = achievements(data, today)
    done = sum(1 for *_, v, g in A if v >= g)
    W, H = 1000, 300
    cols = ['#22d3ee', '#a78bfa', '#fbbf24', '#f472b6', '#a3e635']
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Achievements: {done} of {len(A)} unlocked">']
    o.append(f'''<defs>{_defs_glow()}
<linearGradient id="t" x1="0" x2="1"><stop offset="0" stop-color="#fbbf24"/><stop offset="1" stop-color="#f472b6"/></linearGradient>
<linearGradient id="sh" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".18"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="1" fill="#fff" opacity=".02"/></pattern></defs>
<style>
.in{{animation:in .5s cubic-bezier(.2,.9,.3,1.3) both}}@keyframes in{{from{{opacity:0;transform:scale(.85)}}}}
.in{{transform-box:fill-box;transform-origin:center}}
.bar{{animation:g 1.4s cubic-bezier(.2,.8,.2,1) both;transform-box:fill-box;transform-origin:left}}@keyframes g{{from{{transform:scaleX(0)}}}}
.shine{{animation:sh 4s ease-in-out infinite}}@keyframes sh{{0%{{transform:translateX(-200px)}}60%,100%{{transform:translateX(220px)}}}}
.l{{font:700 11px {MONO};letter-spacing:1px}}.s{{font:500 11px {MONO};fill:{PAL['dim']}}}
</style>''')
    o.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="{PAL["panel"]}" stroke="{PAL["line"]}" stroke-width="2"/>')
    o.append(f'<path d="{pixel_path("ACHIEVEMENTS", 28, 24, 3)}" fill="url(#t)" filter="url(#glow)"/>')
    o.append(f'<text x="{W-28}" y="40" text-anchor="end" class="s">{done}/{len(A)} unlocked · progress syncs daily</text>')
    tw, th, gx, gy = 178, 104, 13, 14
    for i, (name, desc, ic, val, goal) in enumerate(A):
        x = 28 + (i % 5) * (tw + gx)
        y = 66 + (i // 5) * (th + gy)
        ok = val >= goal
        col = cols[i % 5] if ok else '#475569'
        frac = min(1, val / goal) if goal else 1
        o.append(f'<g class="in" style="animation-delay:{.1+i*.07:.2f}s">')
        o.append(f'<svg x="{x}" y="{y}" width="{tw}" height="{th}" overflow="hidden">')
        o.append(f'<rect x=".5" y=".5" width="{tw-1}" height="{th-1}" rx="10" fill="{"#0b1120" if ok else "#0a0e18"}" stroke="{col}" stroke-opacity="{.7 if ok else .35}"/>')
        if ok:
            o.append(f'<rect class="shine" style="animation-delay:{i*.4:.1f}s" x="0" y="0" width="60" height="{th}" fill="url(#sh)" transform="skewX(-20)"/>')
        o.append(f'<rect x="12" y="12" width="38" height="38" rx="8" fill="{col}" fill-opacity="{.14 if ok else .06}"/>')
        o.append(f'<path d="{icon_path(ic, 17, 17, 4)}" fill="{col}"{" filter=" + chr(34) + "url(#glow)" + chr(34) if ok else ""} opacity="{1 if ok else .55}"/>')
        o.append(f'<text x="60" y="27" class="l" fill="{"#e6edf3" if ok else "#64748b"}">{name}</text>')
        o.append(f'<text x="60" y="44" class="s" style="font-size:10px">{"UNLOCKED ✓" if ok else "LOCKED"}</text>')
        o.append(f'<text x="12" y="70" class="s" style="fill:{"#cbd5e1" if ok else "#64748b"}">{desc}</text>')
        o.append(f'<rect x="12" y="82" width="{tw-24}" height="8" rx="4" fill="#1b2337"/>')
        o.append(f'<rect class="bar" style="animation-delay:{.4+i*.07:.2f}s" x="12" y="82" width="{max(4,(tw-24)*frac):.1f}" height="8" rx="4" fill="{cols[i%5]}" opacity="{1 if ok else .6}"/>')
        vtxt = f'{val:g}/{goal}' if not ok else 'MAX'
        o.append(f'<text x="{tw-12}" y="44" text-anchor="end" class="s" style="font-size:10px;fill:{cols[i%5] if ok else "#94a3b8"}">{vtxt}</text>')
        o.append('</svg></g>')
    o.append(f'<rect x="2" y="2" width="{W-4}" height="{H-4}" rx="13" fill="url(#scan)"/>')
    o.append('</svg>')
    return '\n'.join(o)

# ---------------------------------------------------------------- QUEST LOG (recent activity)
def ago(iso, today):
    t = dt.datetime.fromisoformat(iso.replace('Z', '+00:00'))
    now = dt.datetime.combine(dt.date.fromisoformat(today), dt.time(12), dt.timezone.utc) if today else dt.datetime.now(dt.timezone.utc)
    d = (now - t).total_seconds()
    if d < 3600: return f'{max(1,int(d//60))}m ago'
    if d < 86400: return f'{int(d//3600)}h ago'
    if d < 86400 * 60: return f'{int(d//86400)}d ago'
    return t.strftime('%b %Y')

def render_feed(data, today=None):
    today = today or dt.date.today().isoformat()
    me = data['login'].lower()
    items, seen = [], set()
    for e in data.get('events', []):
        repo = e['repo']
        if not repo.lower().startswith(me + '/'):  # only show activity on my own repos
            continue
        short = repo.split('/', 1)[1]
        if short.lower() == me:  # skip the profile repo itself
            continue
        t = e['type']
        if t == 'PushEvent':
            n = e.get('size')
            msg = ('PUSH', '#22d3ee', f'pushed {n} commit{"s" if n != 1 else ""} to' if n else 'pushed code to', short)
        elif t == 'CreateEvent':
            rt = e.get('ref_type') or 'repository'
            msg = ('NEW', '#a3e635', f'created a {rt} in' if rt != 'repository' else 'created repository', short)
        elif t == 'WatchEvent':
            msg = ('STAR', '#fbbf24', 'starred', short)
        elif t == 'ForkEvent':
            msg = ('FORK', '#a78bfa', 'forked', short)
        elif t == 'PullRequestEvent':
            msg = ('PR', '#f472b6', f'{e.get("action") or "opened"} a pull request in', short)
        elif t == 'IssuesEvent':
            msg = ('ISSUE', '#f472b6', f'{e.get("action") or "opened"} an issue in', short)
        elif t == 'ReleaseEvent':
            msg = ('SHIP', '#a3e635', 'published a release of', short)
        else:
            continue
        key = (msg[0], short, e['created_at'][:10])
        if key in seen: continue
        seen.add(key)
        items.append((msg, ago(e['created_at'], None if not today else today)))
        items[-1] = items[-1] + (e['created_at'],)
        if len(items) == 6: break
    # fallback / top-up from repository timestamps (the events API can lag by hours)
    have = {(it[0][3]) for it in items}
    extra = []
    for r in data.get('repos', []):
        if r.get('fork') or r['name'].lower() == me: continue
        if r.get('created_at'): extra.append((('NEW', '#a3e635', 'created repository', r['name']), r['created_at']))
        if r.get('pushed_at') and r.get('pushed_at') != r.get('created_at'): extra.append((('PUSH', '#22d3ee', 'shipped updates to', r['name']), r['pushed_at']))
    extra.sort(key=lambda x: x[1], reverse=True)
    for msg, ts in extra:
        if len(items) >= 6: break
        if msg[3] in have and msg[0] == 'PUSH': continue
        items.append((msg, ago(ts, today), ts)); have.add(msg[3])
    items.sort(key=lambda it: it[2] if len(it) > 2 else '', reverse=True)
    items = [(m, w) for (m, w, *_t) in items][:6]
    W = 1000
    H = 92 + max(1, len(items)) * 34 + 20
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Recent GitHub activity">']
    o.append(f'''<defs>{_defs_glow()}<linearGradient id="t" x1="0" x2="1"><stop offset="0" stop-color="#a3e635"/><stop offset="1" stop-color="#22d3ee"/></linearGradient></defs>
<style>.r{{animation:r .5s ease-out both}}@keyframes r{{from{{opacity:0;transform:translateX(-12px)}}}}
.p{{animation:p 1.6s ease-in-out infinite}}@keyframes p{{50%{{opacity:.25}}}}
.m{{font:500 14px {MONO};fill:#cbd5e1}}.d{{font:500 12px {MONO};fill:{PAL['dim']}}}.k{{font:700 11px {MONO};letter-spacing:1px}}</style>''')
    o.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="#0b0f1a" stroke="{PAL["line"]}" stroke-width="2"/>')
    o.append(f'<path d="{pixel_path("QUEST LOG", 28, 24, 3)}" fill="url(#t)" filter="url(#glow)"/>')
    o.append(f'<circle class="p" cx="{W-120}" cy="35" r="4" fill="#a3e635"/><text x="{W-28}" y="39" text-anchor="end" class="d">LIVE FEED</text>')
    o.append(f'<line x1="46" y1="80" x2="46" y2="{H-30}" stroke="{PAL["line"]}" stroke-width="2" stroke-dasharray="3 4"/>')
    if not items:
        o.append(f'<text x="70" y="104" class="m">No public activity yet — next quest loading…</text>')
    for i, ((tag, col, verb, repo), when) in enumerate(items):
        y = 92 + i * 34
        o.append(f'<g class="r" style="animation-delay:{.15+i*.12:.2f}s">')
        o.append(f'<rect x="40" y="{y-6}" width="12" height="12" rx="3" fill="{col}" filter="url(#glow)"/>')
        o.append(f'<rect x="68" y="{y-11}" width="{len(tag)*8+16}" height="22" rx="5" fill="{col}" fill-opacity=".12" stroke="{col}" stroke-opacity=".5"/>')
        o.append(f'<text x="{76}" y="{y+4}" class="k" fill="{col}">{tag}</text>')
        tx = 152
        o.append(f'<text x="{tx}" y="{y+5}" class="m">{html.escape(verb)} <tspan fill="{col}" font-weight="700">{html.escape(repo)}</tspan></text>')
        o.append(f'<text x="{W-28}" y="{y+5}" text-anchor="end" class="d">{when}</text>')
        o.append('</g>')
    o.append('</svg>')
    return '\n'.join(o)

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--user', default=os.environ.get('GITHUB_REPOSITORY_OWNER', 'Faaiz-Ali-Ahmad'))
    ap.add_argument('--data')
    ap.add_argument('--out-dir', default='assets')
    ap.add_argument('--out')  # legacy
    ap.add_argument('--today')
    a = ap.parse_args()
    data = json.load(open(a.data)) if a.data else fetch(a.user, os.environ.get('GITHUB_TOKEN'))
    out = a.out_dir if not a.out else os.path.dirname(a.out) or '.'
    os.makedirs(out, exist_ok=True)
    for name, fn in [('stats.svg', render), ('city.svg', render_city),
                     ('achievements.svg', render_achievements), ('feed.svg', render_feed)]:
        with open(os.path.join(out, name), 'w') as f:
            f.write(fn(data, a.today))
        print('wrote', name)
