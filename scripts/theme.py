"""Light-theme conversion for the profile SVGs (served via <picture> prefers-color-scheme)."""
import re

LIGHT = {
    # surfaces
    '#0b0f1a': '#ffffff', '#0f1524': '#f6f8fa', '#111827': '#f1f5f9', '#0b1120': '#f6f8fa', '#0a0e18': '#f1f5f9',
    '#070a14': '#f6f8fa', '#111a33': '#dbeafe', '#060914': '#ffffff', '#161d2e': '#ebedf0', '#1b2337': '#e5e7eb',
    '#1e293b': '#d0d7de', '#121a2e': '#f1f5f9', '#0d0b1f': '#e2e8f0',
    # borders
    '#1f2a44': '#d0d7de', '#24304d': '#d0d7de', '#334155': '#94a3b8', '#2a3658': '#d0d7de',
    # text
    '#e6edf3': '#1f2328', '#cbd5e1': '#424a53', '#9aa7bd': '#57606a', '#7d8aa5': '#6e7781', '#64748b': '#8c959f', '#475569': '#8c959f',
    # neon accents -> deeper tones that read on white
    '#22d3ee': '#0891b2', '#67e8f9': '#0e7490', '#f472b6': '#db2777', '#a3e635': '#4d7c0f', '#fbbf24': '#b45309',
    '#a78bfa': '#7c3aed', '#fde047': '#a16207', '#7dd3fc': '#0369a1', '#fb7185': '#e11d48', '#fde68a': '#92400e',
    # heatmap ramp (cyan)
    '#0e4f5c': '#a5f3fc', '#0f7c8c': '#22d3ee', '#14b8c9': '#0891b2',
}
_rx = re.compile('|'.join(re.escape(k) for k in sorted(LIGHT, key=len, reverse=True)), re.I)

def to_light(svg: str) -> str:
    out = _rx.sub(lambda m: LIGHT[m.group(0).lower()], svg)
    # soften glows on white and drop dark scanline overlays
    out = out.replace('stdDeviation="2.2"', 'stdDeviation="0.6"').replace('stdDeviation="2"', 'stdDeviation="0.5"').replace('stdDeviation="3"', 'stdDeviation="0.8"')
    out = out.replace('fill="#fff" opacity=".02"', 'fill="#000" opacity="0"').replace('fill="#fff" opacity=".025"', 'fill="#000" opacity="0"')
    return out
