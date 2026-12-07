#!/usr/bin/env python3
"""README arcade: a community Connect Four game and a guestbook, driven by GitHub issues.

  python scripts/arcade.py handle --out dist     # process the issue in $ISSUE_TITLE/$ISSUE_BODY/$ISSUE_USER
  python scripts/arcade.py render --out dist     # re-render SVGs from saved state
"""
import argparse, datetime as dt, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from build_stats import pixel_path, text_width, MONO

ROWS, COLS = 6, 7
TEAM = {'P': ('PINK', '#f472b6', '#be185d'), 'C': ('CYAN', '#22d3ee', '#0e7490')}
BAD = {'fuck', 'shit', 'bitch', 'cunt', 'nigger', 'nigga', 'faggot', 'retard', 'whore', 'slut', 'dick', 'pussy', 'rape'}

def _p(out, name): os.makedirs(os.path.join(out, 'state'), exist_ok=True); return os.path.join(out, 'state', name)
def load(out, name, default):
    try: return json.load(open(_p(out, name)))
    except Exception: return default
def save(out, name, obj): json.dump(obj, open(_p(out, name), 'w'), indent=1)
def now(): return dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ')

# ================================================================== Connect Four
def new_board(): return [[''] * COLS for _ in range(ROWS)]
def c4_default():
    return {'board': new_board(), 'turn': 'P', 'moves': [], 'last': None, 'winner': None, 'win': [],
            'games': {'P': 0, 'C': 0, 'D': 0}, 'players': {}, 'game_no': 1, 'history': []}

def winner_cells(b, r, c):
    t = b[r][c]
    for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
        cells = [(r, c)]
        for s in (1, -1):
            rr, cc = r + dr * s, c + dc * s
            while 0 <= rr < ROWS and 0 <= cc < COLS and b[rr][cc] == t:
                cells.append((rr, cc)); rr += dr * s; cc += dc * s
        if len(cells) >= 4: return cells
    return None

def c4_move(st, col, user):
    """col is 1-based. Returns reply text."""
    notes = []
    if st['winner']:
        prev = st['winner']
        st['history'] = (st.get('history', []) + [{'game': st['game_no'], 'result': prev, 'moves': len(st['moves'])}])[-20:]
        st.update(board=new_board(), moves=[], last=None, winner=None, win=[], game_no=st['game_no'] + 1,
                  turn='C' if prev == 'P' else 'P')
        notes.append(f"🆕 Game #{st['game_no']} started!")
    if not 1 <= col <= COLS: return False, f'⚠️ Column must be 1–{COLS}.'
    c = col - 1; b = st['board']
    r = next((r for r in range(ROWS - 1, -1, -1) if not b[r][c]), None)
    if r is None: return False, f'⚠️ Column {col} is full. Try another one!'
    team = st['turn']; b[r][c] = team; st['last'] = [r, c]
    st['moves'].append({'user': user, 'col': col, 'team': team, 't': now()})
    st['players'][user] = st['players'].get(user, 0) + 1
    name = TEAM[team][0]
    cells = winner_cells(b, r, c)
    if cells:
        st['winner'] = team; st['win'] = cells; st['games'][team] += 1
        notes.append(f'🏆 **Team {name} wins game #{st["game_no"]}!** Your move sealed it, @{user}. The next move starts a new game.')
    elif all(b[0][k] for k in range(COLS)):
        st['winner'] = 'D'; st['games']['D'] += 1
        notes.append(f'🤝 Game #{st["game_no"]} is a **draw**! The next move starts a new game.')
    else:
        st['turn'] = 'C' if team == 'P' else 'P'
        notes.append(f'Next up: **Team {TEAM[st["turn"]][0]}**.')
    return True, f'✅ @{user} dropped a **{name}** piece in column **{col}**.\n\n' + '\n'.join(notes)

def render_c4(st):
    W, H = 1000, 500
    cs, gap = 54, 8
    bx, by = 40, 70
    bw, bh = COLS * (cs + gap) + gap, ROWS * (cs + gap) + gap
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Community Connect Four, game {st["game_no"]}">']
    o.append(f'''<defs><filter id="g" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<linearGradient id="t" x1="0" x2="1"><stop offset="0" stop-color="#f472b6"/><stop offset="1" stop-color="#22d3ee"/></linearGradient>
<radialGradient id="hp" cx=".35" cy=".35"><stop offset="0" stop-color="#fbcfe8"/><stop offset=".5" stop-color="#f472b6"/><stop offset="1" stop-color="#9d174d"/></radialGradient>
<radialGradient id="hc" cx=".35" cy=".35"><stop offset="0" stop-color="#cffafe"/><stop offset=".5" stop-color="#22d3ee"/><stop offset="1" stop-color="#155e75"/></radialGradient></defs>
<style>.drop{{animation:drop .7s cubic-bezier(.3,0,.6,1.4) both}}@keyframes drop{{from{{transform:translateY(-{by + bh}px)}}}}
.win{{animation:w 1s ease-in-out infinite}}@keyframes w{{50%{{opacity:.45}}}}
.s{{font:500 12px {MONO};fill:#9aa7bd}}.l{{font:700 11px {MONO};fill:#7d8aa5;letter-spacing:1.5px}}.b{{font:700 13px {MONO}}}
.pulse{{animation:p 1.4s ease-in-out infinite}}@keyframes p{{50%{{opacity:.35}}}}</style>''')
    o.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="#0b0f1a" stroke="#1f2a44" stroke-width="2"/>')
    o.append(f'<path d="{pixel_path("COMMUNITY CONNECT 4", 40, 24, 3)}" fill="url(#t)" filter="url(#g)"/>')
    # board
    o.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="12" fill="#111a33" stroke="#334155" stroke-width="2"/>')
    win = {tuple(x) for x in st.get('win', [])}
    last = tuple(st['last']) if st.get('last') else None
    for r in range(ROWS):
        for c in range(COLS):
            cx = bx + gap + c * (cs + gap) + cs / 2; cy = by + gap + r * (cs + gap) + cs / 2
            o.append(f'<circle cx="{cx}" cy="{cy}" r="{cs/2-2}" fill="#060914" stroke="#1e293b"/>')
            t = st['board'][r][c]
            if t:
                cls = ' class="drop"' if (r, c) == last else ''
                inner = f'<circle cx="{cx}" cy="{cy}" r="{cs/2-6}" fill="url(#h{t.lower()})"{" filter=" + chr(34) + "url(#g)" + chr(34) if (r, c) in win else ""}/>'
                inner += f'<circle cx="{cx}" cy="{cy}" r="{cs/2-14}" fill="none" stroke="#fff" stroke-opacity=".25" stroke-width="2"/>'
                if (r, c) in win: inner = f'<g class="win">{inner}</g>'
                o.append(f'<g{cls}>{inner}</g>')
    for c in range(COLS):
        cx = bx + gap + c * (cs + gap) + cs / 2
        o.append(f'<text x="{cx}" y="{by + bh + 22}" text-anchor="middle" class="b" fill="#7d8aa5">{c+1}</text>')
    # side panel
    px = bx + bw + 40
    if st.get('winner'):
        if st['winner'] == 'D': head, col = 'DRAW!', '#fbbf24'
        else: head, col = f'{TEAM[st["winner"]][0]} WINS!', TEAM[st['winner']][1]
        o.append(f'<path d="{pixel_path(head, px, 78, 4)}" fill="{col}" filter="url(#g)" class="pulse"/>')
        o.append(f'<text x="{px}" y="128" class="s">next move starts game #{st["game_no"] + 1}</text>')
    else:
        name, col, _ = TEAM[st['turn']]
        o.append(f'<text x="{px}" y="86" class="l">NOW PLAYING</text>')
        o.append(f'<circle cx="{px + 12}" cy="112" r="11" fill="url(#h{st["turn"].lower()})" class="pulse"/>')
        o.append(f'<path d="{pixel_path("TEAM " + name, px + 32, 101, 3)}" fill="{col}" filter="url(#g)"/>')
    g = st['games']
    o.append(f'<text x="{px}" y="168" class="l">SCOREBOARD · GAME #{st["game_no"]}</text>')
    for i, (lab, val, col) in enumerate([('PINK', g['P'], '#f472b6'), ('CYAN', g['C'], '#22d3ee'), ('DRAWS', g['D'], '#fbbf24')]):
        x = px + i * 112
        o.append(f'<rect x="{x}" y="180" width="102" height="54" rx="10" fill="#0f1524" stroke="#1f2a44"/>')
        o.append(f'<text x="{x + 12}" y="200" class="l" style="fill:{col}">{lab}</text>')
        o.append(f'<path d="{pixel_path(str(val), x + 12, 208, 3)}" fill="#e6edf3"/>')
    o.append(f'<text x="{px}" y="266" class="l">LAST MOVES</text>')
    mv = st['moves'][-5:][::-1]
    if not mv: o.append(f'<text x="{px}" y="290" class="s">no moves yet: be the first!</text>')
    for i, m in enumerate(mv):
        y = 290 + i * 22
        o.append(f'<circle cx="{px + 6}" cy="{y - 4}" r="5" fill="{TEAM[m["team"]][1]}"/>')
        o.append(f'<text x="{px + 18}" y="{y}" class="s"><tspan fill="#e6edf3">@{html.escape(m["user"][:22])}</tspan> → column {m["col"]}</text>')
    top = sorted(st['players'].items(), key=lambda kv: -kv[1])[:3]
    o.append(f'<text x="{px}" y="414" class="l">TOP PLAYERS</text>')
    o.append(f'<text x="{px}" y="438" class="s">' + ('   '.join(f'{"🥇🥈🥉"[i]} @{html.escape(u[:16])} ({n})' for i, (u, n) in enumerate(top)) or 'nobody yet') + '</text>')
    o.append('</svg>')
    return '\n'.join(o)

# ================================================================== Guestbook
def clean_msg(body):
    line = next((l.strip() for l in (body or '').splitlines() if l.strip() and not l.strip().startswith('<!--')), '')
    line = re.sub(r'https?://\S+|www\.\S+', '', line)
    line = re.sub(r'[\x00-\x1f\x7f<>]', '', line)
    line = re.sub(r'\s+', ' ', line).strip()
    if line.lower().startswith('write your message'): line = ''
    words = [('*' * len(w)) if re.sub(r'\W', '', w.lower()) in BAD else w for w in line.split(' ')]
    line = ' '.join(words)[:80]
    return line or 'stopped by to say hi! 👋'

def render_guestbook(gb):
    W, H = 1000, 150
    n = len(gb)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Guestbook with {n} signatures">']
    o.append(f'''<defs><filter id="g" x="-10%" y="-50%" width="120%" height="200%"><feGaussianBlur stdDeviation="2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<linearGradient id="t" x1="0" x2="1"><stop offset="0" stop-color="#a3e635"/><stop offset="1" stop-color="#fbbf24"/></linearGradient>
<linearGradient id="fade" x1="0" x2="1"><stop offset="0" stop-color="#0b0f1a"/><stop offset=".06" stop-color="#0b0f1a" stop-opacity="0"/><stop offset=".94" stop-color="#0b0f1a" stop-opacity="0"/><stop offset="1" stop-color="#0b0f1a"/></linearGradient>
<clipPath id="c"><rect x="2" y="60" width="{W-4}" height="70"/></clipPath></defs>''')
    o.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="#0b0f1a" stroke="#1f2a44" stroke-width="2"/>')
    o.append(f'<path d="{pixel_path("GUESTBOOK", 28, 22, 3)}" fill="url(#t)" filter="url(#g)"/>')
    o.append(f'<text x="{W-28}" y="38" text-anchor="end" style="font:500 12px {MONO};fill:#7d8aa5">{n} signature{"s" if n != 1 else ""} · newest first</text>')
    entries = gb[-14:][::-1] or [{'user': 'Faaiz-Ali-Ahmad', 'msg': 'Be the first to sign my guestbook!'}]
    pills, x = [], 0
    cols = ['#22d3ee', '#f472b6', '#a3e635', '#fbbf24', '#a78bfa']
    for i, e in enumerate(entries):
        u, m = '@' + e['user'][:24], e['msg']
        w = (len(u) + len(m) + 3) * 7.4 + 36
        c = cols[i % len(cols)]
        pills.append(f'<g transform="translate({x:.0f},0)"><rect width="{w:.0f}" height="34" rx="17" fill="#111827" stroke="{c}" stroke-opacity=".5"/>'
                     f'<circle cx="17" cy="17" r="4" fill="{c}"/><text x="28" y="22" style="font:500 13px {MONO};fill:#cbd5e1"><tspan fill="{c}" font-weight="700">{html.escape(u)}</tspan>  {html.escape(m)}</text></g>')
        x += w + 14
    total = max(x, W)
    dur = max(18, total / 45)
    strip = ''.join(pills)
    o.append(f'<g clip-path="url(#c)"><g transform="translate(0,78)"><g><animateTransform attributeName="transform" type="translate" from="0 0" to="{-total:.0f} 0" dur="{dur:.0f}s" repeatCount="indefinite"/>'
             f'<g>{strip}</g><g transform="translate({total:.0f},0)">{strip}</g></g></g></g>')
    o.append(f'<rect x="2" y="60" width="{W-4}" height="70" fill="url(#fade)"/>')
    o.append('</svg>')
    return '\n'.join(o)

# ================================================================== entry points
def render_all(out):
    os.makedirs(out, exist_ok=True)
    from theme import to_light
    svg = render_c4(load(out, 'c4.json', c4_default()))
    open(os.path.join(out, 'c4.svg'), 'w').write(svg)
    open(os.path.join(out, 'c4-light.svg'), 'w').write(to_light(svg))

def handle(out, title, body, user):
    t = (title or '').strip().lower()
    m = re.match(r'^(?:c4|connect4)\s*\|\s*(?:drop\s*\|\s*)?(\d+)', t)
    if m:
        st = load(out, 'c4.json', c4_default())
        ok, reply = c4_move(st, int(m.group(1)), user)
        if ok: save(out, 'c4.json', st)
        render_all(out)
        return ok, reply + '\n\n[↩ Back to the board](https://github.com/Faaiz-Ali-Ahmad#-arcade)'
    if t.startswith('guestbook'):
        gb = load(out, 'guestbook.json', [])
        msg = clean_msg(body)
        gb.append({'user': user, 'msg': msg, 't': now()})
        save(out, 'guestbook.json', gb[-200:])
        render_all(out)
        return True, f'📖 Thanks for signing, @{user}! Your message is now scrolling across my profile:\n\n> {msg}\n\n[↩ Back to the profile](https://github.com/Faaiz-Ali-Ahmad#-arcade)'
    return None, None

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('cmd', choices=['handle', 'render'])
    ap.add_argument('--out', default='dist')
    a = ap.parse_args()
    if a.cmd == 'render': render_all(a.out)
    else:
        ok, reply = handle(a.out, os.environ.get('ISSUE_TITLE'), os.environ.get('ISSUE_BODY'), os.environ.get('ISSUE_USER', 'someone'))
        if ok is None: print('not an arcade issue'); sys.exit(0)
        open('reply.md', 'w').write(reply)
        print(reply)
