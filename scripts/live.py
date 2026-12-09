#!/usr/bin/env python3
"""Builds every live asset into an output folder (published to the `output` branch).

  python scripts/live.py --out dist            # live data (GitHub API + Open-Meteo)
  python scripts/live.py --out dist --offline  # snapshot data, no network
"""
import sys, argparse, datetime as dt, json, os, sys, urllib.request
from zoneinfo import ZoneInfo
sys.path.insert(0, os.path.dirname(__file__))
import build_stats as bs
import gen_static as gs
import arcade

TZ = ZoneInfo('America/Toronto')
LAT, LON, CITY = 43.65, -79.38, 'TORONTO'

def weather_env(offline=False):
    now = dt.datetime.now(TZ)
    env = {'city': CITY, 'time': now.strftime('%-I:%M %p'), 'temp': '--', 'weather': 'clear', 'phase': 'night', 'ok': False}
    try:
        if offline: raise RuntimeError('offline')
        url = (f'https://api.open-meteo.com/v1/forecast?latitude={LAT}&longitude={LON}'
               '&current=temperature_2m,weather_code,is_day&daily=sunrise,sunset&timezone=America%2FToronto&forecast_days=1')
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'profile'}), timeout=20) as r:
            w = json.load(r)
        cur = w['current']
        env['temp'] = round(cur['temperature_2m'])
        code = cur['weather_code']
        env['weather'] = ('clear' if code in (0, 1) else 'clouds' if code in (2, 3) else 'fog' if code in (45, 48)
                          else 'snow' if code in (71, 73, 75, 77, 85, 86) else 'storm' if code >= 95 else 'rain')
        rise = dt.datetime.fromisoformat(w['daily']['sunrise'][0]).replace(tzinfo=TZ)
        sset = dt.datetime.fromisoformat(w['daily']['sunset'][0]).replace(tzinfo=TZ)
        env['ok'] = True
    except Exception as e:
        print('weather fallback:', e)
        rise = now.replace(hour=7, minute=0); sset = now.replace(hour=17, minute=0)
    h = dt.timedelta(hours=1)
    env['phase'] = ('dawn' if rise - h / 2 <= now < rise + h else 'dusk' if sset - h <= now < sset + h / 2
                    else 'day' if rise + h <= now < sset - h else 'night')
    # A word instead of a clock: the image is redrawn every ~30 min, so minutes would look wrong
    env['time'] = {'dawn': 'SUNRISE', 'dusk': 'SUNSET', 'night': 'NIGHT'}.get(
        env['phase'], 'MORNING' if now.hour < 12 else 'AFTERNOON')
    return env

if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='dist')
    ap.add_argument('--user', default=os.environ.get('GITHUB_REPOSITORY_OWNER', 'Faaiz-Ali-Ahmad'))
    ap.add_argument('--offline', action='store_true')
    ap.add_argument('--data', help='snapshot json for offline stats')
    ap.add_argument('--hero-only', action='store_true', help='only refresh the banner (time + weather)')
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    env = weather_env(a.offline)
    print('banner env:', env)
    hero_path = os.path.join(a.out, 'hero.svg')
    if env['ok'] or a.offline or not os.path.exists(hero_path):
        gs.hero(env, out=hero_path)
    else:
        print('weather unavailable: keeping the previous banner instead of showing wrong data')
        if a.hero_only: sys.exit(3)
    if a.hero_only: sys.exit(0)
    data = json.load(open(a.data)) if a.data else bs.fetch(a.user, os.environ.get('GITHUB_TOKEN'))
    from theme import to_light
    for name, fn in [('stats.svg', bs.render), ('city.svg', bs.render_city)]:
        svg = fn(data, None)
        with open(os.path.join(a.out, name), 'w') as f: f.write(svg)
        if name == 'stats.svg':
            with open(os.path.join(a.out, 'stats-light.svg'), 'w') as f: f.write(to_light(svg))
    for old in ('achievements.svg', 'feed.svg', 'snake.svg', 'lighthouse.svg', 'guestbook.svg'):
        try: os.remove(os.path.join(a.out, old))
        except FileNotFoundError: pass
    # arcade boards re-render from saved state (state lives in <out>/state)
    arcade.render_all(a.out)
    print('wrote', sorted(os.listdir(a.out)))
