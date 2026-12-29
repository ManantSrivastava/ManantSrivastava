"""Generate assets/activity-card.svg in the exact #121019 / #E9DFFF / mauve / muted-cyan
aesthetic of the 4th reference screenshot (Public Contribution Activity + Month by Month).

- When GITHUB_TOKEN is set (e.g. inside GitHub Actions), fetches real past-12-month
  public contribution data from GitHub's GraphQL API.
- When run locally without a token, writes a clean awaiting-sync template with zero
  fabricated counts.
"""

from datetime import datetime, timezone
import json
import os
from pathlib import Path
from urllib import request

ROOT = Path(__file__).resolve().parent.parent
OUT_SVG = ROOT / "assets" / "activity-card.svg"

USERNAME = os.environ.get("GITHUB_USERNAME") or os.environ.get("GITHUB_REPOSITORY_OWNER") or "ManantSrivastava"
TOKEN = os.environ.get("GITHUB_TOKEN")

# Exact color ramp sampled from the 4th reference screenshot + #E9DFFF highlight
LEVEL_COLORS = [
    "#1B1726",  # 0 contributions
    "#422B38",  # quartile 1
    "#6B3B58",  # quartile 2
    "#9E5B82",  # quartile 3
    "#E4B5D0",  # quartile 4 (bright mauve-lavender peak)
]


def fetch_contributions(username: str, token: str):
    query = """
    query($login: String!) {
      user(login: $login) {
        contributionsCollection {
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
              }
            }
          }
        }
      }
    }
    """
    payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
    req = request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "ManantSrivastava-profile-activity",
        },
        method="POST",
    )
    with request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GitHub GraphQL error: {data['errors']}")
    return data["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def level_for(count: int, max_nonzero: int) -> int:
    if count <= 0:
        return 0
    ratio = count / max(max_nonzero, 1)
    if ratio <= 0.25:
        return 1
    if ratio <= 0.50:
        return 2
    if ratio <= 0.78:
        return 3
    return 4


def render_svg(calendar: dict | None) -> str:
    w, h = 900, 444
    updated = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    if calendar is None:
        total_label = "Sync pending"
        sub_label = "Run the Update Profile Activity workflow in GitHub Actions to populate live data."
        weeks = [[{"date": "", "contributionCount": 0} for _ in range(7)] for _ in range(52)]
        month_labels = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        month_positions = [(i * 4.33, m) for i, m in enumerate(month_labels)]
        months_bar = [(m, None) for m in month_labels[-6:]]
        footer_right = "SOURCE: GITHUB GRAPHQL / READY TO SYNC"
        max_day = 1
    else:
        total = int(calendar["totalContributions"])
        total_label = f"{total:,} public contributions"
        sub_label = "Public activity across the past 12 months."
        weeks_raw = calendar["weeks"][-52:]
        weeks = [wk["contributionDays"] for wk in weeks_raw]
        all_counts = [d["contributionCount"] for wk in weeks for d in wk if d["contributionCount"] > 0]
        max_day = max(all_counts) if all_counts else 1

        month_positions = []
        month_totals: dict[str, int] = {}
        seen_months = set()
        for wi, wk in enumerate(weeks):
            for d in wk:
                dt = datetime.strptime(d["date"], "%Y-%m-%d")
                key = dt.strftime("%Y-%m")
                label = dt.strftime("%b")
                month_totals[key] = month_totals.get(key, 0) + int(d["contributionCount"])
                if key not in seen_months and dt.day <= 7:
                    seen_months.add(key)
                    month_positions.append((wi, label))
        if not month_positions:
            month_positions = [(0, "")]

        last6_keys = sorted(month_totals.keys())[-6:]
        months_bar = [
            (datetime.strptime(k + "-01", "%Y-%m-%d").strftime("%b"), month_totals[k])
            for k in last6_keys
        ]
        footer_right = f"SOURCE: GITHUB / UPDATED {updated}"

    # --- Top panel: Public Contribution Activity heatmap ---
    grid_x, grid_y = 32, 134
    cell = 12.2
    gap = 3.7
    step = cell + gap

    m_labels_svg = []
    for wi, lbl in month_positions:
        lx = grid_x + wi * step
        if lx < w - 50:
            m_labels_svg.append(
                f'<text x="{lx:.1f}" y="{grid_y - 10}" font-family="\'SFMono-Regular\', Consolas, \'Liberation Mono\', Menlo, monospace" font-size="11" fill="#A098A4">{lbl}</text>'
            )

    cells_svg = []
    for wi, wk in enumerate(weeks):
        for di, d in enumerate(wk):
            cnt = int(d["contributionCount"])
            lvl = level_for(cnt, max_day) if calendar is not None else 0
            fill = LEVEL_COLORS[lvl]
            cx = grid_x + wi * step
            cy = grid_y + di * step
            stroke = ' stroke="#E9DFFF" stroke-opacity="0.16" stroke-width="0.6"' if lvl >= 4 else ""
            cells_svg.append(
                f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="2.6" fill="{fill}"{stroke}/>'
            )

    # Legend LESS ... MORE (flush with right edge of heatmap grid)
    grid_right = grid_x + len(weeks) * step - gap
    legend_start_x = grid_right - (len(LEVEL_COLORS) * 14 - 3.5)
    legend_svg = [
        f'<text x="{legend_start_x - 8:.1f}" y="271" text-anchor="end" font-family="\'SFMono-Regular\', Consolas, \'Liberation Mono\', Menlo, monospace" font-size="10.2" fill="#A098A4" letter-spacing="0.8">LESS</text>'
    ]
    for i, lc in enumerate(LEVEL_COLORS):
        legend_svg.append(
            f'<rect x="{legend_start_x + i * 14:.1f}" y="261" width="10.5" height="10.5" rx="2.2" fill="{lc}"/>'
        )

    # --- Bottom panel: Month-by-Month bars ---
    panel2_y = 304
    bar_area_x = 46
    bar_area_w = w - 92
    n_bars = max(len(months_bar), 1)
    slot_w = bar_area_w / n_bars
    bar_w = min(98.0, slot_w - 22.0)
    bar_base_y = 414.0
    max_bar_h = 52.0
    max_m = max((v for _, v in months_bar if v is not None), default=0) or 1

    bars_svg = []
    for i, (m_lbl, m_val) in enumerate(months_bar):
        bx = bar_area_x + i * slot_w + (slot_w - bar_w) / 2.0
        if m_val is None:
            bh = 8.0
            val_txt = "—"
            fill = "#2C2236"
        elif m_val == 0:
            bh = 4.0
            val_txt = "0"
            fill = "#3A3843"
        else:
            bh = max(8.0, (m_val / max_m) * max_bar_h)
            val_txt = str(m_val)
            fill = "url(#barPink)"
        by = bar_base_y - bh
        bars_svg.append(
            f'<text x="{bx + bar_w / 2:.1f}" y="{by - 6:.1f}" text-anchor="middle" font-family="\'SFMono-Regular\', Consolas, \'Liberation Mono\', Menlo, monospace" font-size="12" font-weight="600" fill="#A8D0DC">{val_txt}</text>'
            f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w:.1f}" height="{bh:.1f}" rx="5" fill="{fill}"/>'
            f'<text x="{bx + bar_w / 2:.1f}" y="{bar_base_y + 15:.1f}" text-anchor="middle" font-family="\'SFMono-Regular\', Consolas, \'Liberation Mono\', Menlo, monospace" font-size="10.5" fill="#A098A4">{m_lbl.upper()}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="Public contribution activity and monthly chart">
  <defs>
    <linearGradient id="barPink" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#E9DFFF"/>
      <stop offset="30%" stop-color="#C796AE"/>
      <stop offset="100%" stop-color="#813E64"/>
    </linearGradient>
    <radialGradient id="topGlow" cx="22%" cy="18%" r="48%">
      <stop offset="0%" stop-color="#915073" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#121019" stop-opacity="0"/>
    </radialGradient>
  </defs>

  <!-- Outer card: Public Contribution Activity -->
  <rect x="0.75" y="0.75" width="{w - 1.5}" height="288" rx="14" ry="14" fill="#121019" stroke="#3A3843" stroke-width="1.3"/>

  <text x="32" y="36" font-family="'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace" font-size="11.5" font-weight="600" fill="#CAB9C7" letter-spacing="1.4">PUBLIC CONTRIBUTION ACTIVITY</text>
  <text x="32" y="75" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="32" font-weight="700" fill="#E9DFFF" letter-spacing="-0.4">{total_label}</text>
  <text x="32" y="99" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="13.5" fill="#A098A4">{sub_label}</text>

  <!-- Heatmap -->
  {"".join(m_labels_svg)}
  {"".join(cells_svg)}

  <!-- Heatmap footer metadata -->
  <text x="32" y="271" font-family="'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace" font-size="10.2" fill="#A8D0DC" letter-spacing="0.8">PAST 12 MONTHS</text>
  <text x="150" y="271" font-family="'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace" font-size="10.2" fill="#7A7883" letter-spacing="0.6">{footer_right}</text>
  {"".join(legend_svg)}

  <!-- Lower card: Month by Month -->
  <rect x="0.75" y="{panel2_y}" width="{w - 1.5}" height="139" rx="14" ry="14" fill="#121019" stroke="#3A3843" stroke-width="1.3"/>
  <text x="32" y="{panel2_y + 28}" font-family="'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace" font-size="11.5" font-weight="600" fill="#C796AE" letter-spacing="1.4">MONTH BY MONTH</text>
  <text x="174" y="{panel2_y + 28}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="12" fill="#A098A4">Public contributions recorded by GitHub</text>
  {"".join(bars_svg)}
</svg>
"""


def main() -> None:
    calendar = None
    if TOKEN:
        calendar = fetch_contributions(USERNAME, TOKEN)
        print(f"Fetched live contributions for {USERNAME}: {calendar['totalContributions']}")
    else:
        print("GITHUB_TOKEN not set; generating clean awaiting-sync template.")
    OUT_SVG.write_text(render_svg(calendar), encoding="utf-8")
    print(f"Wrote {OUT_SVG} ({OUT_SVG.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
