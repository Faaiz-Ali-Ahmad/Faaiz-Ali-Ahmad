#!/usr/bin/env python3
"""Runs Lighthouse (via npx) on my live sites and renders assets/lighthouse.svg.

  python scripts/lighthouse_card.py --out dist            # run audits (needs Chrome + Node)
  python scripts/lighthouse_card.py --out dist --render   # just re-render from dist/state/lighthouse.json
"""
import argparse, datetime as dt, json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(__file__))
from build_stats import pixel_path, MONO

SITES = [
    ('ZH Climate Solutions', 'https://zh-climate-solutions-inc.vercel.app/'),
    ('Zatam to Zim', 'https://zatam-to-zim.vercel.app/'),
    ('Portfolio', 'https://faaiz-ali-ahmad-portfolio.vercel.app/'),
    ('NEON PAWS', 'https://faaiz-ali-ahmad.github.io/neon-paws/'),
]
CATS = [('performance', 'PERF'), ('accessibility', 'A11Y'), ('best-practices', 'BEST'), ('seo', 'SEO')]

def audit(url):
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, 'r.json')
        cmd = ['npx', '-y', 'lighthouse@12', url, '--quiet', '--output=json', f'--output-path={out}',
               '--only-categories=' + ','.join(c for c, _ in CATS), '--chrome-flags=--headless=new --no-sandbox --disable-gpu']
        subprocess.run(cmd, check=True, timeout=240)
        r = json.load(open(out))
    return {c: round((r['categories'][c]['score'] or 0) * 100) for c, _ in CATS}

def color(v): return '#4ade80' if v >= 90 else '#fbbf24' if v >= 50 else '#fb7185'

def render(results, when):
    W, rowh = 1000, 92
    H = 84 + rowh * len(results) + 20
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Lighthouse scores for my live sites">']
    o.append(f'''<defs><filter id="g" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<linearGradient id="t" x1="0" x2="1"><stop offset="0" stop-color="#4ade80"/><stop offset="1" stop-color="#22d3ee"/></linearGradient></defs>
<style>.arc{{animation:a 1.6s cubic-bezier(.2,.8,.2,1) both}}@keyframes a{{from{{stroke-dashoffset:163}}}}
.s{{font:500 12px {MONO};fill:#7d8aa5}}.n{{font:700 15px {MONO};fill:#e6edf3}}.v{{font:700 16px {MONO}}}.c{{font:700 9px {MONO};fill:#7d8aa5;letter-spacing:1px}}</style>''')
    o.append(f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="#0b0f1a" stroke="#1f2a44" stroke-width="2"/>')
    o.append(f'<path d="{pixel_path("LIGHTHOUSE SCORES", 28, 24, 3)}" fill="url(#t)" filter="url(#g)"/>')
    o.append(f'<text x="{W-28}" y="40" text-anchor="end" class="s">audited {when} · refreshes weekly</text>')
    circ = 163.4  # 2*pi*26
    for i, r in enumerate(results):
        y = 70 + i * rowh
        o.append(f'<rect x="20" y="{y}" width="{W-40}" height="{rowh-12}" rx="12" fill="#0f1524" stroke="#1f2a44"/>')
        o.append(f'<text x="44" y="{y+34}" class="n">{r["name"]}</text><text x="44" y="{y+56}" class="s">{r["url"].replace("https://", "").rstrip("/")}</text>')
        for j, (c, lab) in enumerate(CATS):
            v = r['scores'].get(c)
            cx, cy = 560 + j * 106, y + 34
            o.append(f'<circle cx="{cx}" cy="{cy}" r="26" fill="none" stroke="#1e293b" stroke-width="6"/>')
            if v is not None:
                col = color(v)
                o.append(f'<circle class="arc" style="animation-delay:{.2 + i*.15 + j*.08:.2f}s" cx="{cx}" cy="{cy}" r="26" fill="none" stroke="{col}" stroke-width="6" stroke-linecap="round" '
                         f'stroke-dasharray="{circ:.1f}" stroke-dashoffset="{circ * (1 - v / 100):.1f}" transform="rotate(-90 {cx} {cy})" filter="url(#g)"/>')
                o.append(f'<text x="{cx}" y="{cy+6}" text-anchor="middle" class="v" fill="{col}">{v}</text>')
            else:
                o.append(f'<text x="{cx}" y="{cy+5}" text-anchor="middle" class="v" fill="#475569">–</text>')
            o.append(f'<text x="{cx}" y="{cy+42}" text-anchor="middle" class="c">{lab}</text>')
    o.append('</svg>')
    return '\n'.join(o)

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--out', default='dist'); ap.add_argument('--render', action='store_true')
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, 'state'), exist_ok=True)
    sp = os.path.join(a.out, 'state', 'lighthouse.json')
    try: prev = json.load(open(sp))
    except Exception: prev = {'when': '—', 'results': [{'name': n, 'url': u, 'scores': {}} for n, u in SITES]}
    if not a.render:
        old = {r['url']: r for r in prev['results']}
        results = []
        for n, u in SITES:
            try: results.append({'name': n, 'url': u, 'scores': audit(u)}); print('audited', n, results[-1]['scores'])
            except Exception as e: print('audit failed', n, e); results.append(old.get(u, {'name': n, 'url': u, 'scores': {}}))
        prev = {'when': dt.date.today().isoformat(), 'results': results}
        json.dump(prev, open(sp, 'w'), indent=1)
    open(os.path.join(a.out, 'lighthouse.svg'), 'w').write(render(prev['results'], prev['when']))
    print('wrote lighthouse.svg')
