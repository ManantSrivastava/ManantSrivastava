"""Generate crisp, distinct-color for-the-badge SVG social badges.

Avoids Simple Icons' removed LinkedIn logo and renders cleanly on dark & light GitHub.
"""

from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"

LINKEDIN_PATH = (
    "M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 "
    "1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 "
    "3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433a2.062 2.062 0 0 1-2.063-2.065 "
    "2.064 2.064 0 1 1 2.063 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771"
    "C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 "
    "24 22.271V1.729C24 .774 23.2 0 22.222 0h.003z"
)

GMAIL_PATH = (
    "M24 5.457v13.909c0 .904-.732 1.636-1.636 1.636h-3.819V11.73L12 16.64l-6.545-4.91"
    "v9.273H1.636A1.636 1.636 0 0 1 0 19.366V5.457c0-2.023 2.309-3.178 3.927-1.964L5.455 "
    "4.64 12 9.548l6.545-4.91 1.528-1.145C21.69 2.28 24 3.434 24 5.457z"
)

GITHUB_PATH = (
    "M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 "
    "0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 "
    "3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 "
    "1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 "
    "0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 "
    "1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 "
    "2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 "
    "2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297"
    "c0-6.627-5.373-12-12-12"
)


def make_badge(filename: str, label: str, left_bg: str, right_bg: str, icon_path: str, width: int) -> None:
    h = 30
    left_w = 34
    text_cx = left_w + (width - left_w) / 2.0
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{h}" viewBox="0 0 {width} {h}" role="img" aria-label="{label}">
  <clipPath id="r"><rect width="{width}" height="{h}" rx="5" ry="5"/></clipPath>
  <g clip-path="url(#r)">
    <rect width="{left_w}" height="{h}" fill="{left_bg}"/>
    <rect x="{left_w}" width="{width - left_w}" height="{h}" fill="{right_bg}"/>
    <g transform="translate(9.5, 7.5) scale(0.625)">
      <path d="{icon_path}" fill="#FFFFFF"/>
    </g>
    <text x="{text_cx:.1f}" y="19.5" text-anchor="middle" font-family="Verdana, Geneva, DejaVu Sans, sans-serif" font-size="11" font-weight="700" fill="#FFFFFF" letter-spacing="1.6">{label}</text>
  </g>
</svg>
"""
    out = ASSETS / filename
    out.write_text(svg, encoding="utf-8")
    print(f"Wrote {out}")


def main() -> None:
    # Distinct, vibrant brand colors (blue, red, emerald green matching the snake!)
    make_badge("badge-linkedin.svg", "LINKEDIN", "#0A66C2", "#084D93", LINKEDIN_PATH, 126)
    make_badge("badge-email.svg", "EMAIL", "#EA4335", "#B3261E", GMAIL_PATH, 102)
    make_badge("badge-github.svg", "GITHUB", "#2EA043", "#1F6F31", GITHUB_PATH, 112)


if __name__ == "__main__":
    main()
