"""Generate 3 minimal #14100E / #FF8A3D / #FFE4CC SVG project cards for Featured Projects."""

from pathlib import Path
from xml.sax.saxutils import escape

ASSETS = Path(__file__).resolve().parent.parent / "assets"

CARDS = [
    {
        "filename": "project-sankalp.svg",
        "tag": "01 // CONFERENCE SITE",
        "tag_color": "#F7C97E",
        "accent_l": "#FFE4CC",
        "accent_r": "#D46224",
        "title": "SANKALP'27",
        "subtitle": "International Conference Website",
    },
    {
        "filename": "project-aarambh.svg",
        "tag": "02 // ORIENTATION SITE",
        "tag_color": "#FF8A3D",
        "accent_l": "#FF8A3D",
        "accent_r": "#F7C97E",
        "title": "AARAMBH'26",
        "subtitle": "Fresher Orientation Site",
    },
    {
        "filename": "project-play2win.svg",
        "tag": "03 // HACKATHON BUILD",
        "tag_color": "#39D353",
        "accent_l": "#39D353",
        "accent_r": "#F7C97E",
        "title": "Play 2 Win",
        "subtitle": "LNMHacks 8.0 · 72-Hr Hackathon",
    },
]


def render_card(cfg: dict) -> str:
    w, h = 290, 108
    gid = cfg["filename"].replace(".svg", "").replace("-", "_")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(cfg['title'])} - {escape(cfg['subtitle'])}">
  <defs>
    <linearGradient id="top_{gid}" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="{cfg['accent_l']}"/>
      <stop offset="100%" stop-color="{cfg['accent_r']}"/>
    </linearGradient>
    <clipPath id="clip_{gid}">
      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="14" ry="14"/>
    </clipPath>
  </defs>

  <g clip-path="url(#clip_{gid})">
    <rect width="{w}" height="{h}" fill="#14100E"/>
    <rect x="0" y="0" width="{w}" height="4" fill="url(#top_{gid})"/>

    <text x="20" y="33" font-family="'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace" font-size="9.8" font-weight="600" fill="{cfg['tag_color']}" letter-spacing="1.0">{escape(cfg['tag'])}</text>
    <text x="20" y="63" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="22" font-weight="700" fill="#FFE4CC" letter-spacing="-0.2">{escape(cfg['title'])}</text>
    <text x="20" y="86" font-family="'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace" font-size="10.8" fill="#E0BFA8">{escape(cfg['subtitle'])}</text>
  </g>

  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="14" ry="14" fill="none" stroke="#3D302A" stroke-width="1.3"/>
</svg>
"""


def main() -> None:
    for cfg in CARDS:
        out = ASSETS / cfg["filename"]
        out.write_text(render_card(cfg), encoding="utf-8")
        print(f"Wrote {out}")


if __name__ == "__main__":
    main()
