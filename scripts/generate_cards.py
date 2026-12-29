"""Generate minimal, zero-duplication #121019 / #E9DFFF SVG cards:
  1. assets/header-banner.svg   - Clean greeting-only hero banner
  2. assets/whoami-terminal.svg - Spacious 5-line terminal card pairing with portrait-animation.gif
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"


def write_header_banner() -> None:
    svg = """<svg xmlns="http://www.w3.org/2000/svg" width="900" height="122" viewBox="0 0 900 122" role="img" aria-label="Hi, I'm Manant Srivastava">
  <defs>
    <linearGradient id="bg" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#171321"/>
      <stop offset="55%" stop-color="#121019"/>
      <stop offset="100%" stop-color="#1E1424"/>
    </linearGradient>
    <radialGradient id="aura1" cx="15%" cy="30%" r="48%">
      <stop offset="0%" stop-color="#915073" stop-opacity="0.26"/>
      <stop offset="100%" stop-color="#121019" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="aura2" cx="88%" cy="72%" r="45%">
      <stop offset="0%" stop-color="#E9DFFF" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#121019" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="accentBar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#E9DFFF"/>
      <stop offset="45%" stop-color="#C796AE"/>
      <stop offset="78%" stop-color="#915073"/>
      <stop offset="100%" stop-color="#A8D0DC"/>
    </linearGradient>
    <clipPath id="clip">
      <rect x="0.75" y="0.75" width="898.5" height="120.5" rx="14" ry="14"/>
    </clipPath>
  </defs>

  <g clip-path="url(#clip)">
    <rect width="900" height="122" fill="url(#bg)"/>
    <rect width="900" height="122" fill="url(#aura1)"/>
    <rect width="900" height="122" fill="url(#aura2)"/>

    <!-- Subtle decorative dot cluster -->
    <g fill="#E9DFFF" fill-opacity="0.06">
      <circle cx="800" cy="30" r="2"/><circle cx="820" cy="30" r="2"/><circle cx="840" cy="30" r="2"/><circle cx="860" cy="30" r="2"/>
      <circle cx="800" cy="50" r="2"/><circle cx="820" cy="50" r="2"/><circle cx="840" cy="50" r="2"/><circle cx="860" cy="50" r="2"/>
      <circle cx="820" cy="70" r="2"/><circle cx="840" cy="70" r="2"/><circle cx="860" cy="70" r="2"/>
    </g>

    <!-- Terminal breadcrumb -->
    <text x="42" y="40" font-family="'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace" font-size="12" letter-spacing="0.8">
      <tspan fill="#A8D0DC">manant@github</tspan><tspan fill="#7A7883"> ~ $ </tspan><tspan fill="#CAB9C7">cat ./intro.txt</tspan>
    </text>

    <!-- Main heading -->
    <text x="42" y="88" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="38" font-weight="700" fill="#E9DFFF" letter-spacing="-0.4">
      Hi, I&#39;m Manant Srivastava
    </text>

    <!-- Bottom accent gradient bar -->
    <rect x="0" y="115" width="900" height="7" fill="url(#accentBar)" fill-opacity="0.95"/>
  </g>

  <rect x="0.75" y="0.75" width="898.5" height="120.5" rx="14" ry="14" fill="none" stroke="#3A3843" stroke-width="1.4"/>
</svg>
"""
    out = ASSETS / "header-banner.svg"
    out.write_text(svg, encoding="utf-8")
    print(f"Wrote {out}")


def write_whoami_terminal() -> None:
    """Balanced ABOUT + CURRENTLY terminal card pairing flush with assets/portrait-animation.gif (420px tall)."""
    w, h = 450, 420
    bar_h = 34
    foot_h = 34

    about_rows = [
        ("role",     "Web Developer · Cyber Security",      "#A8D0DC"),
        ("edu",      "B.Tech CSE @ JKLU ('25–'29)",         "#E9DFFF"),
        ("location", "Jaipur, India",                       "#CAB9C7"),
    ]
    currently_rows = [
        ("building", "SANKALP'27 Conference Website",       "#DBD6E0"),
        ("built",    "AARAMBH'26 Portal & QR Entry System", "#DBD6E0"),
        ("learning", "DSA, Full-Stack Web & Cyber Security","#C796AE"),
        ("events",   "Adobe Univ. Hackathon · LNMHacks 8.0","#DBD6E0"),
    ]

    def build_rows(items, start_y, step, delay_start, key_color):
        out = []
        y = start_y
        for idx, (k, v, color) in enumerate(items):
            b = delay_start + idx * 0.11
            val_esc = v.replace("&", "&amp;")
            out.append(
                f'<g opacity="0">'
                f'<text x="30" y="{y}" font-size="11.8" font-family="\'SFMono-Regular\', Consolas, \'Liberation Mono\', Menlo, monospace" fill="{key_color}">{k}</text>'
                f'<text x="108" y="{y}" font-size="11.8" font-family="\'SFMono-Regular\', Consolas, \'Liberation Mono\', Menlo, monospace" fill="#5E5160">:</text>'
                f'<text x="122" y="{y}" font-size="11.8" font-family="\'SFMono-Regular\', Consolas, \'Liberation Mono\', Menlo, monospace" fill="{color}">{val_esc}</text>'
                f'<animate attributeName="opacity" from="0" to="1" begin="{b:.2f}s" dur="0.32s" fill="freeze"/>'
                f'</g>'
            )
            y += step
        return "".join(out)

    about_svg = build_rows(about_rows, start_y=102, step=31, delay_start=0.15, key_color="#7A7883")
    currently_svg = build_rows(currently_rows, start_y=252, step=31, delay_start=0.52, key_color="#C796AE")

    # Subtle color swatch bar (signature touch matching 4th screenshot)
    swatch_colors = ["#422B38", "#50374A", "#813E64", "#915073", "#C796AE", "#CAB9C7", "#E9DFFF", "#A8D0DC"]
    swatches = []
    sx = w - 26 - len(swatch_colors) * 14
    for i, sc in enumerate(swatch_colors):
        swatches.append(f'<rect x="{sx + i*14}" y="{h - 22}" width="10" height="10" rx="2.5" fill="{sc}"/>')

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Manant Srivastava whoami terminal card">
  <defs>
    <radialGradient id="wglow" cx="85%" cy="18%" r="60%">
      <stop offset="0%" stop-color="#915073" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#121019" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="wbar" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#1A1624"/>
      <stop offset="100%" stop-color="#16131F"/>
    </linearGradient>
    <clipPath id="wclip">
      <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="14" ry="14"/>
    </clipPath>
  </defs>

  <g clip-path="url(#wclip)">
    <rect width="{w}" height="{h}" fill="#121019"/>
    <rect width="{w}" height="{h}" fill="url(#wglow)"/>

    <!-- macOS terminal title bar -->
    <rect width="{w}" height="{bar_h}" fill="url(#wbar)"/>
    <line x1="0" y1="{bar_h}" x2="{w}" y2="{bar_h}" stroke="#3A3843" stroke-width="1"/>
    <circle cx="20" cy="17" r="5" fill="#C796AE" fill-opacity="0.92"/>
    <circle cx="37" cy="17" r="5" fill="#915073" fill-opacity="0.92"/>
    <circle cx="54" cy="17" r="5" fill="#A8D0DC" fill-opacity="0.90"/>
    <text x="{w / 2}" y="21" text-anchor="middle" font-family="'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace" font-size="11.5" fill="#A098A4" letter-spacing="0.4">manant@github: ~/whoami.sh</text>

    <!-- Section 1: ABOUT -->
    <text x="30" y="62" font-family="'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace" font-size="11" font-weight="600" fill="#915073" letter-spacing="1.5">ABOUT</text>
    <line x1="30" y1="73" x2="{w - 30}" y2="73" stroke="#3A3843" stroke-opacity="0.7" stroke-width="1" stroke-dasharray="3 4"/>
    {about_svg}

    <!-- Section 2: CURRENTLY -->
    <text x="30" y="212" font-family="'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace" font-size="11" font-weight="600" fill="#915073" letter-spacing="1.5">CURRENTLY</text>
    <line x1="30" y1="223" x2="{w - 30}" y2="223" stroke="#3A3843" stroke-opacity="0.7" stroke-width="1" stroke-dasharray="3 4"/>
    {currently_svg}

    <!-- Footer prompt + palette strip -->
    <rect x="0" y="{h - foot_h}" width="{w}" height="{foot_h}" fill="#121019"/>
    <line x1="0" y1="{h - foot_h}" x2="{w}" y2="{h - foot_h}" stroke="#3A3843" stroke-opacity="0.9" stroke-width="1"/>
    <text x="20" y="{h - 13}" font-family="'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace" font-size="11" letter-spacing="0.2">
      <tspan fill="#A8D0DC">manant@jklu</tspan><tspan fill="#7A7883"> ~ $ </tspan><tspan fill="#E9DFFF">open to collaborate</tspan>
    </text>
    {"".join(swatches)}
  </g>

  <rect x="0.75" y="0.75" width="{w - 1.5}" height="{h - 1.5}" rx="14" ry="14" fill="none" stroke="#3A3843" stroke-width="1.4"/>
</svg>
"""
    out = ASSETS / "whoami-terminal.svg"
    out.write_text(svg, encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    write_header_banner()
    write_whoami_terminal()
