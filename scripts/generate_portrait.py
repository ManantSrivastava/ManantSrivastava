"""Generate a sharp high-contrast terminal portrait SVG from Manant's avatar.

Uses OpenCV bilateral smoothing, contour tracing, and fine tonal halftone shading
in the #121019 / #E9DFFF / mauve / muted-cyan palette, inspired by AVIVASHISHTA29's
terminal portrait card.
"""

from collections import deque
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
AVATAR_PATH = ROOT / "assets" / "avatar.png"
OUT_SVG = ROOT / "assets" / "portrait-terminal.svg"


def remove_outer_bg(rgb: np.ndarray, tol: float = 28.0) -> np.ndarray:
    """BFS flood-fill from image borders to remove only the outer flat background."""
    h, w, _ = rgb.shape
    bg_color = np.median(
        np.vstack([rgb[0, :40], rgb[0, -40:], rgb[-1, :40], rgb[-1, -40:]]),
        axis=0,
    )
    diff = np.linalg.norm(rgb.astype(np.float32) - bg_color, axis=2)
    is_similar = diff < tol

    bg_mask = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        if is_similar[0, x]:
            bg_mask[0, x] = True
            q.append((0, x))
        if is_similar[h - 1, x]:
            bg_mask[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if is_similar[y, 0] and not bg_mask[y, 0]:
            bg_mask[y, 0] = True
            q.append((y, 0))
        if is_similar[y, w - 1] and not bg_mask[y, w - 1]:
            bg_mask[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not bg_mask[ny, nx] and is_similar[ny, nx]:
                bg_mask[ny, nx] = True
                q.append((ny, nx))

    return (~bg_mask).astype(np.uint8) * 255


def contours_to_path(contours, ox: float, oy: float, scale: float, eps: float = 0.85, min_len: int = 8) -> str:
    """Convert OpenCV contours into compact SVG polyline path data."""
    parts = []
    for cnt in contours:
        if len(cnt) < min_len:
            continue
        approx = cv2.approxPolyDP(cnt, eps, closed=False).reshape(-1, 2)
        if len(approx) < 2:
            continue
        x0, y0 = ox + approx[0, 0] * scale, oy + approx[0, 1] * scale
        seg = [f"M{x0:.1f},{y0:.1f}"]
        for px, py in approx[1:]:
            seg.append(f"L{ox + px * scale:.1f},{oy + py * scale:.1f}")
        parts.append("".join(seg))
    return "".join(parts)


def closed_contours_to_path(contours, ox: float, oy: float, scale: float, eps: float = 1.0, min_area: float = 20.0) -> str:
    """Convert closed binary mask contours into SVG filled path data (evenodd)."""
    parts = []
    for cnt in contours:
        if abs(cv2.contourArea(cnt)) < min_area:
            continue
        approx = cv2.approxPolyDP(cnt, eps, closed=True).reshape(-1, 2)
        if len(approx) < 3:
            continue
        x0, y0 = ox + approx[0, 0] * scale, oy + approx[0, 1] * scale
        seg = [f"M{x0:.1f},{y0:.1f}"]
        for px, py in approx[1:]:
            seg.append(f"L{ox + px * scale:.1f},{oy + py * scale:.1f}")
        seg.append("Z")
        parts.append("".join(seg))
    return "".join(parts)


def build_svg() -> None:
    im = Image.open(AVATAR_PATH).convert("RGB")
    arr = np.array(im)
    fg = remove_outer_bg(arr, tol=28.0)

    # Crop tightly around head, glasses, beard, neck, and shoulders (before shirt print)
    ys, xs = np.where(fg > 0)
    top = max(0, int(ys.min()) - 14)
    bottom = min(arr.shape[0], top + 595)
    cx = int(np.median(xs[ys < top + 430]))
    half_w = 305
    left = max(0, cx - half_w)
    right = min(arr.shape[1], cx + half_w)

    crop_rgb = arr[top:bottom, left:right]
    crop_fg = fg[top:bottom, left:right]

    # Work at crisp 400px-wide resolution for super-accurate facial tracing
    ww = 400
    wh = int(round(crop_rgb.shape[0] * (ww / crop_rgb.shape[1])))
    rgb_w = cv2.resize(crop_rgb, (ww, wh), interpolation=cv2.INTER_AREA)
    fg_w = cv2.resize(crop_fg, (ww, wh), interpolation=cv2.INTER_LINEAR)
    fg_bool = fg_w > 127

    # Smooth while preserving crisp edges (glasses, eyes, lips, hair strands)
    smooth_bgr = cv2.bilateralFilter(cv2.cvtColor(rgb_w, cv2.COLOR_RGB2BGR), d=7, sigmaColor=42, sigmaSpace=42)
    gray = cv2.cvtColor(smooth_bgr, cv2.COLOR_BGR2GRAY)

    # Fade bottom softly in an elliptical vignette so shoulders dissolve smoothly
    yy, xx = np.mgrid[0:wh, 0:ww].astype(np.float32)
    bottom_fade = np.clip((wh - 6 - yy) / 80.0, 0.0, 1.0)
    # Keep full opacity above 75% height; taper near very bottom edges
    side_fade = np.clip(1.0 - np.maximum(0.0, (np.abs(xx - ww * 0.5) / (ww * 0.52) - 0.85) / 0.2), 0.0, 1.0)
    alpha_fade = np.minimum(1.0, bottom_fade * 1.15) * side_fade

    # Card geometry (sits flush with whoami-terminal.svg side-by-side!)
    card_w, card_h = 430, 420
    bar_h = 34
    foot_h = 34
    pad_top = 10
    art_h = card_h - bar_h - foot_h - pad_top
    art_w = card_w - 16
    scale = min(art_w / ww, art_h / wh)
    draw_w, draw_h = ww * scale, wh * scale
    ox = (card_w - draw_w) / 2.0
    oy = card_h - foot_h - draw_h + 18

    # --- Layer 1: Clean ASCII-style halftone stipple shading ---
    # Very crisp tonal separation: hair & beard stay moody dark (with soft mauve sheen),
    # skin lights pop in #CBBBD8 / #E9DFFF without obscuring dark features!
    fg_gray = gray.astype(np.float32) / 255.0
    fg_vals = fg_gray[fg_bool]
    # Use blue-boosted luminance so the blue glass lens glint also shines delicately
    b_chan = smooth_bgr[:, :, 0].astype(np.float32) / 255.0
    lum = np.clip(0.78 * fg_gray + 0.22 * b_chan, 0.0, 1.0)
    lo, hi = np.percentile(lum[fg_bool], [5, 98])
    norm = np.clip((lum - lo) / max(hi - lo, 1e-4), 0.0, 1.0)

    # Render crisp multi-size SVG circles on a staggered hex-like dot grid
    step = 4.35  # fine editorial stipple so eyes, glasses, and smile stay sharp!
    dot_layers = [
        ("#3E2B44", []),  # dim shadow dots (hair highlights / t-shirt contour)
        ("#7C5372", []),  # mauve mid-dark
        ("#AE82A8", []),  # dusty rose-lilac
        ("#CBBBD8", []),  # soft lavender
        ("#E9DFFF", []),  # bright #E9DFFF skin highlights
    ]
    rows = int(wh / step)
    cols = int(ww / step)
    for ri in range(rows):
        gy = ri * step + step * 0.5
        yi = min(wh - 1, int(round(gy)))
        shift = (step * 0.5) if (ri % 2 == 1) else 0.0
        for ci in range(cols):
            gx = ci * step + shift + step * 0.5
            if gx >= ww:
                continue
            xi = min(ww - 1, int(round(gx)))
            if not fg_bool[yi, xi]:
                continue
            af = float(alpha_fade[yi, xi])
            if af < 0.14:
                continue
            v = float(norm[yi, xi])
            # Map brightness to dot radius + color layer (keeps crisp breathing room around eyes/glasses)
            if v < 0.11:
                continue
            elif v < 0.28:
                li, r_dot = 0, 0.72 * scale
            elif v < 0.46:
                li, r_dot = 1, 0.88 * scale
            elif v < 0.64:
                li, r_dot = 2, 1.04 * scale
            elif v < 0.82:
                li, r_dot = 3, 1.18 * scale
            else:
                li, r_dot = 4, 1.30 * scale
            r_dot *= (0.45 + 0.55 * af)
            if r_dot < 0.55:
                continue
            px = ox + gx * scale
            py = oy + gy * scale
            dot_layers[li][1].append(
                f"M{px - r_dot:.1f},{py:.1f}a{r_dot:.2f},{r_dot:.2f} 0 1,0 {2*r_dot:.2f},0a{r_dot:.2f},{r_dot:.2f} 0 1,0 -{2*r_dot:.2f},0"
            )

    # --- Layer 2: Soft translucent face/hair shadow cutout (enhances contrast!) ---
    # Fill very dark regions (pupils, eyebrows, mustache, hair) softly back toward #121019
    # so dot-halftone never washes them out
    dark_mask = ((norm < 0.22) & fg_bool & (alpha_fade > 0.2)).astype(np.uint8) * 255
    dark_mask = cv2.morphologyEx(dark_mask, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    dark_cnts, _ = cv2.findContours(dark_mask, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    dark_path = closed_contours_to_path(dark_cnts, ox, oy, scale, eps=0.9, min_area=18.0)

    # --- Layer 3: Razor-sharp continuous contour lines (glasses, face, hair, smile!) ---
    # Use raw grayscale (less blurred) for super-sharp Canny edges inside the person
    raw_gray = cv2.cvtColor(rgb_w, cv2.COLOR_RGB2GRAY)
    raw_smooth = cv2.GaussianBlur(raw_gray, (3, 3), 0.7)
    edges_fine = cv2.Canny(raw_smooth, 55, 145)
    # Also capture color-boundary edges (glasses rims against skin / shirt graphic!)
    edges_b = cv2.Canny(rgb_w[:, :, 2], 55, 145)
    edges = cv2.bitwise_or(edges_fine, edges_b)
    # Mask to foreground (erode slightly so outer edge comes from clean silhouette contour)
    fg_inner = cv2.erode(fg_bool.astype(np.uint8) * 255, np.ones((3, 3), np.uint8))
    edges = cv2.bitwise_and(edges, fg_inner)
    # Zero out bottom fade zone
    edges[alpha_fade < 0.22] = 0

    edge_cnts, _ = cv2.findContours(edges, cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE)
    edge_path = contours_to_path(edge_cnts, ox, oy, scale, eps=0.75, min_len=9)

    # --- Layer 4: Clean continuous outer silhouette rim (open along bottom so shoulders sit flush!) ---
    sil_mask = (fg_bool & (alpha_fade > 0.12)).astype(np.uint8) * 255
    sil_cnts, _ = cv2.findContours(sil_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    # Break any contour segment near the bottom border so no flat cutoff line appears
    sil_parts = []
    for cnt in sil_cnts:
        pts = cnt.reshape(-1, 2)
        run = []
        for px, py in pts:
            if py < wh - 10:
                run.append((px, py))
            else:
                if len(run) >= 12:
                    sil_parts.append(
                        "M" + "L".join(f"{ox + x*scale:.1f},{oy + y*scale:.1f}" for x, y in run[::2])
                    )
                run = []
        if len(run) >= 12:
            sil_parts.append(
                "M" + "L".join(f"{ox + x*scale:.1f},{oy + y*scale:.1f}" for x, y in run[::2])
            )
    sil_path = "".join(sil_parts)

    dot_svg = "\n      ".join(
        f'<path d="{"".join(cmds)}" fill="{color}" fill-opacity="0.95"/>'
        for color, cmds in dot_layers
        if cmds
    )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{card_w}" height="{card_h}" viewBox="0 0 {card_w} {card_h}" role="img" aria-label="Manant Srivastava terminal portrait">
  <defs>
    <radialGradient id="glow" cx="50%" cy="40%" r="58%">
      <stop offset="0%" stop-color="#E9DFFF" stop-opacity="0.11"/>
      <stop offset="52%" stop-color="#915073" stop-opacity="0.06"/>
      <stop offset="100%" stop-color="#121019" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="barGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#1A1624"/>
      <stop offset="100%" stop-color="#16131F"/>
    </linearGradient>
    <linearGradient id="bottomFade" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#121019" stop-opacity="0"/>
      <stop offset="100%" stop-color="#121019" stop-opacity="1"/>
    </linearGradient>
    <clipPath id="cardClip">
      <rect x="0.75" y="0.75" width="{card_w - 1.5}" height="{card_h - 1.5}" rx="14" ry="14"/>
    </clipPath>
  </defs>

  <g clip-path="url(#cardClip)">
    <rect width="{card_w}" height="{card_h}" fill="#121019"/>
    <rect width="{card_w}" height="{card_h}" fill="url(#glow)"/>

    <!-- macOS terminal title bar -->
    <rect width="{card_w}" height="{bar_h}" fill="url(#barGrad)"/>
    <line x1="0" y1="{bar_h}" x2="{card_w}" y2="{bar_h}" stroke="#3A3843" stroke-width="1"/>
    <circle cx="20" cy="17" r="5" fill="#C796AE" fill-opacity="0.92"/>
    <circle cx="37" cy="17" r="5" fill="#915073" fill-opacity="0.92"/>
    <circle cx="54" cy="17" r="5" fill="#A8D0DC" fill-opacity="0.90"/>
    <text x="{card_w / 2}" y="21" text-anchor="middle" font-family="'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace" font-size="11.5" fill="#A098A4" letter-spacing="0.4">manant@github: ~/portrait.sh</text>

    <!-- Portrait stipple + deep contrast cutouts + vector line-art -->
    <g>
      {dot_svg}
      <path d="{dark_path}" fill="#121019" fill-rule="evenodd" fill-opacity="0.72"/>
      <path d="{edge_path}" fill="none" stroke="#E9DFFF" stroke-width="1.0" stroke-opacity="0.90" stroke-linecap="round" stroke-linejoin="round"/>
      <path d="{sil_path}" fill="none" stroke="#E9DFFF" stroke-width="1.4" stroke-opacity="0.92" stroke-linecap="round" stroke-linejoin="round"/>
    </g>

    <!-- Footer prompt -->
    <rect x="0" y="{card_h - foot_h}" width="{card_w}" height="{foot_h}" fill="#121019"/>
    <line x1="0" y1="{card_h - foot_h}" x2="{card_w}" y2="{card_h - foot_h}" stroke="#3A3843" stroke-opacity="0.9" stroke-width="1"/>
    <text x="20" y="{card_h - 13}" font-family="'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace" font-size="11" letter-spacing="0.2">
      <tspan fill="#A8D0DC">manant@jklu</tspan><tspan fill="#7A7883"> ~ $ </tspan><tspan fill="#E9DFFF">./portrait.sh</tspan><tspan fill="#C796AE"> --cyber --dev</tspan>
    </text>
    <rect x="{card_w - 28}" y="{card_h - 22}" width="7" height="12" rx="1" fill="#E9DFFF" fill-opacity="0.9">
      <animate attributeName="opacity" values="0.9;0.15;0.9" dur="1.4s" repeatCount="indefinite"/>
    </rect>
  </g>

  <rect x="0.75" y="0.75" width="{card_w - 1.5}" height="{card_h - 1.5}" rx="14" ry="14" fill="none" stroke="#3A3843" stroke-width="1.4"/>
</svg>
"""
    OUT_SVG.write_text(svg, encoding="utf-8")
    print(f"Wrote {OUT_SVG} ({OUT_SVG.stat().st_size / 1024:.1f} KB)")


if __name__ == "__main__":
    build_svg()
