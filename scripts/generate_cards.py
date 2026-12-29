"""Generate matching #121019 / #E9DFFF / mauve / muted-cyan SVG cards:
  1. assets/header-banner.svg   - Sleek greeting & terminal subtitle banner
  2. assets/whoami-terminal.svg - Terminal profile card pairing with portrait-terminal.svg
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"


def write_header_banner() -> None:
    svg = """<svg xmlns="http://www.w3.org/2000/svg" width="900" height="148" viewBox="0 0 900 148" role="img" aria-label="Hii, I'm Manant Srivastava">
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
      <rect x="0.75" y="0.75" width="898.5" height="146.5" rx="14" ry="14"/>
    </clipPath>
  </defs>

  <g clip-path="url(#clip)">
    <rect width="900" height="148" fill="url(#bg)"/>
    <rect width="900" height="148" fill="url(#aura1)"/>
    <rect width="900" height="148" fill="url(#aura2)"/>

    <!-- Subtle decorative grid dots -->
    <g fill="#E9DFFF" fill-opacity="0.06">
      <circle cx="800" cy="30" r="2"/><circle cx="820" cy="30" r="2"/><circle cx="840" cy="30" r="2"/><circle cx="860" cy="30" r="2"/>
      <circle cx="800" cy="50" r="2"/><circle cx="820" cy="50" r="2"/><circle cx="840" cy="50" r="2"/><circle cx="860" cy="50" r="2"/>
      <circle cx="800" cy="70" r="2"/><circle cx="820" cy="70" r="2"/><circle cx="840" cy="70" r="2"/><circle cx="860" cy="70" r="2"/>
      <circle cx="820" cy="90" r="2"/><circle cx="840" cy="90" r="2"/><circle cx="860" cy="90" r="2"/>
    </g>

    <!-- Terminal breadcrumb -->
    <text x="42" y="42" font-family="'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace" font-size="12" letter-spacing="0.8">
      <tspan fill="#A8D0DC">manant@github</tspan><tspan fill="#7A7883"> ~ $ </tspan><tspan fill="#CAB9C7">cat ./intro.txt</tspan>
    </text>

    <!-- Main heading -->
    <text x="42" y="86" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="36" font-weight="700" fill="#E9DFFF" letter-spacing="-0.4">
      Hii, I&#39;m Manant Srivastava
    </text>

    <!-- Role subtitle -->
    <text x="42" y="117" font-family="'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace" font-size="14" fill="#CAB9C7" letter-spacing="0.2">
      <tspan fill="#C796AE">B.Tech CSE (Cyber Security)</tspan>
      <tspan fill="#5E5160">  |  </tspan>
      <tspan fill="#DBD6E0">Web Development</tspan>
      <tspan fill="#5E5160">  |  </tspan>
      <tspan fill="#A8D0DC">Python &amp; C</tspan>
      <tspan fill="#5E5160">  |  </tspan>
      <tspan fill="#A098A4">JKLU Jaipur</tspan>
    </text>

    <!-- Bottom accent gradient bar -->
    <rect x="0" y="141" width="900" height="7" fill="url(#accentBar)" fill-opacity="0.95"/>
  </g>

  <rect x="0.75" y="0.75" width="898.5" height="146.5" rx="14" ry="14" fill="none" stroke="#3A3843" stroke-width="1.4"/>
</svg>
"""
    out = ASSETS / "header-banner.svg"
    out.write_text(svg, encoding="utf-8")
    print(f"Wrote {out}")


def write_whoami_terminal() -> None:
    """Side-by-side terminal info card pairing flush with assets/portrait-terminal.svg (420px tall)."""
    w, h = 450, 420
    bar_h = 34
    foot_h = 34
    rows = [
        ("name",     "Manant Srivastava",                       "#E9DFFF"),
        ("handle",   "github.com/ManantSrivastava",             "#A8D0DC"),
        ("edu",      "B.Tech CSE (Cyber Security) @ JKLU",      "#DBD6E0"),
        ("batch",    "2025 – 2029  ·  CGPA 8.821 / 10",         "#C796AE"),
        ("location", "Jaipur, Rajasthan, India",                "#CAB9C7"),
    ]
    focus = [
        ("building", "SANKALP'27 Conference Website"),
        ("built",    "AARAMBH'26 Portal & QR Entry System"),
        ("learning", "DSA, Full-Stack Web & Cyber Security"),
        ("events",   "Adobe Univ. Hackathon · LNMHacks 8.0"),
        ("roles",    "Web Dev (SANKALP'27) · Tech (AARAMBH'26)"),
    ]
    stack_chips = ["Python", "C", "HTML5", "CSS3", "JS", "MySQL", "Firebase", "Git"]

    y = 78
    row_svg = []
    for idx, (k, v, color) in enumerate(rows):
        b = 0.15 + idx * 0.11
        row_svg.append(
            f'<g opacity="0">'
            f'<text x="26" y="{y}" font-size="11.4" font-family="\'SFMono-Regular\', Consolas, \'Liberation Mono\', Menlo, monospace" fill="#A8D0DC">{k}</text>'
            f'<text x="96" y="{y}" font-size="11.4" font-family="\'SFMono-Regular\', Consolas, \'Liberation Mono\', Menlo, monospace" fill="#5E5160">:</text>'
            f'<text x="110" y="{y}" font-size="11.4" font-family="\'SFMono-Regular\', Consolas, \'Liberation Mono\', Menlo, monospace" fill="{color}">{v}</text>'
            f'<animate attributeName="opacity" from="0" to="1" begin="{b:.2f}s" dur="0.32s" fill="freeze"/>'
            f'</g>'
        )
        y += 22

    divider_y = y - 6
    fy = divider_y + 42
    focus_svg = []
    for idx, (k, v) in enumerate(focus):
        val_esc = v.replace("&", "&amp;")
        b = 0.78 + idx * 0.11
        focus_svg.append(
            f'<g opacity="0">'
            f'<text x="26" y="{fy}" font-size="11.2" font-family="\'SFMono-Regular\', Consolas, \'Liberation Mono\', Menlo, monospace" fill="#C796AE">{k}</text>'
            f'<text x="96" y="{fy}" font-size="11.2" font-family="\'SFMono-Regular\', Consolas, \'Liberation Mono\', Menlo, monospace" fill="#5E5160">:</text>'
            f'<text x="110" y="{fy}" font-size="11.2" font-family="\'SFMono-Regular\', Consolas, \'Liberation Mono\', Menlo, monospace" fill="#DBD6E0">{val_esc}</text>'
            f'<animate attributeName="opacity" from="0" to="1" begin="{b:.2f}s" dur="0.32s" fill="freeze"/>'
            f'</g>'
        )
        fy += 21.5

    # Stack pill chips on ONE clean row inside body
    chip_y = 342
    chip_x = 24
    chips_svg = []
    for idx, chip in enumerate(stack_chips):
        cw = max(30, len(chip) * 6.9 + 15)
        b = 1.38 + idx * 0.05
        chips_svg.append(
            f'<g opacity="0">'
            f'<rect x="{chip_x:.1f}" y="{chip_y}" width="{cw:.1f}" height="22" rx="6" fill="#211A2B" stroke="#50374A" stroke-width="1"/>'
            f'<text x="{chip_x + cw/2:.1f}" y="{chip_y + 15}" text-anchor="middle" font-family="\'SFMono-Regular\', Consolas, \'Liberation Mono\', Menlo, monospace" font-size="10.1" fill="#E9DFFF">{chip}</text>'
            f'<animate attributeName="opacity" from="0" to="1" begin="{b:.2f}s" dur="0.28s" fill="freeze"/>'
            f'</g>'
        )
        chip_x += cw + 5.5

    # Color swatch bar (signature touch matching 4th screenshot!)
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

    <!-- Section 1: identity -->
    <text x="26" y="55" font-family="'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace" font-size="11" font-weight="600" fill="#915073" letter-spacing="1.2">PROFILE</text>
    {"".join(row_svg)}

    <line x1="26" y1="{divider_y}" x2="{w - 26}" y2="{divider_y}" stroke="#3A3843" stroke-opacity="0.7" stroke-width="1" stroke-dasharray="3 4"/>

    <!-- Section 2: focus & highlights -->
    <text x="26" y="{divider_y + 20}" font-family="'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace" font-size="11" font-weight="600" fill="#915073" letter-spacing="1.2">CURRENTLY</text>
    {"".join(focus_svg)}

    <!-- Core toolkit chips -->
    <line x1="26" y1="328" x2="{w - 26}" y2="328" stroke="#3A3843" stroke-opacity="0.7" stroke-width="1" stroke-dasharray="3 4"/>
    {"".join(chips_svg)}

    <!-- Footer prompt + palette strip -->
    <rect x="0" y="{h - foot_h}" width="{w}" height="{foot_h}" fill="#121019"/>
    <line x1="0" y1="{h - foot_h}" x2="{w}" y2="{h - foot_h}" stroke="#3A3843" stroke-opacity="0.9" stroke-width="1"/>
    <text x="20" y="{h - 13}" font-family="'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace" font-size="11" letter-spacing="0.2">
      <tspan fill="#A8D0DC">manant@jklu</tspan><tspan fill="#7A7883"> ~ $ </tspan><tspan fill="#E9DFFF">whoami</tspan><tspan fill="#C796AE"> --verbose</tspan>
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
