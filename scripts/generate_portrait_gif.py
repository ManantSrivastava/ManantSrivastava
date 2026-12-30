"""Generate an animated macOS terminal portrait GIF matching the reel's
particle-cloud-to-portrait materialization effect in #14100E / #FF8A3D / #FFE4CC palette.

Output: assets/portrait-animation.gif (seamless loop, crisp warm-orange duotone portrait)
"""

from collections import deque
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
AVATAR_PATH = ROOT / "assets" / "avatar.png"
OUT_GIF = ROOT / "assets" / "portrait-animation.gif"

# Card dimensions (matches whoami-terminal.svg height 420px!)
CARD_W, CARD_H = 430, 420
BAR_H = 34
FOOT_H = 34
PAD_X, PAD_Y = 26, 18
FRAME_X0, FRAME_Y0 = PAD_X, BAR_H + PAD_Y
FRAME_X1, FRAME_Y1 = CARD_W - PAD_X, CARD_H - FOOT_H - PAD_Y
FRAME_W = FRAME_X1 - FRAME_X0
FRAME_H = FRAME_Y1 - FRAME_Y0

# Warm obsidian + orange/ember palette
BG_HEX = (20, 16, 14)        # #14100E
BAR_HEX = (28, 21, 18)       # #1C1512
BORDER_HEX = (61, 48, 42)    # #3D302A
LAV_HEX = (255, 228, 204)    # #FFE4CC (primary warm cream highlight)
MAUVE_HEX = (184, 75, 26)    # #B84B1A (deep burnt orange)
ROSE_HEX = (255, 138, 61)    # #FF8A3D (vibrant ember orange)
LILAC_HEX = (224, 191, 168)  # #E0BFA8 (soft apricot)
CYAN_HEX = (247, 201, 126)   # #F7C97E (warm golden amber)
MUTED_HEX = (173, 154, 142)  # #AD9A8E (warm taupe)
DIM_HEX = (133, 115, 104)    # #857368 (warm muted)


def load_font(size: int):
    for candidate in (
        r"C:\Windows\Fonts\consola.ttf",
        r"C:\Windows\Fonts\cour.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
    ):
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def remove_outer_bg(rgb: np.ndarray, tol: float = 28.0) -> np.ndarray:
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


def make_duotone_portrait() -> tuple[np.ndarray, np.ndarray]:
    """Return (portrait_rgb [FRAME_H, FRAME_W, 3], fg_mask [FRAME_H, FRAME_W]) in crisp #E9DFFF duotone."""
    im = Image.open(AVATAR_PATH).convert("RGB")
    arr = np.array(im)
    fg = remove_outer_bg(arr, tol=28.0)

    ys, xs = np.where(fg > 0)
    top = max(0, int(ys.min()) - 22)
    # Trim cleanly above the shirt print so the duotone portrait stays timeless
    bottom = min(arr.shape[0], top + 585)
    cx = int(np.median(xs[ys < top + 430]))
    half_w = int(round((bottom - top) * (FRAME_W / FRAME_H) * 0.5))
    left = max(0, cx - half_w)
    right = min(arr.shape[1], cx + half_w)

    crop_rgb = arr[top:bottom, left:right]
    crop_fg = fg[top:bottom, left:right]

    rgb_r = cv2.resize(crop_rgb, (FRAME_W, FRAME_H), interpolation=cv2.INTER_AREA)
    fg_r = cv2.resize(crop_fg, (FRAME_W, FRAME_H), interpolation=cv2.INTER_LINEAR)
    # Soft anti-aliased edge for outer silhouette
    fg_alpha = np.clip((fg_r.astype(np.float32) / 255.0 - 0.15) / 0.7, 0.0, 1.0)

    # Grayscale + subtle bilateral denoise + high-contrast editorial curve (matches reel!)
    smooth = cv2.bilateralFilter(cv2.cvtColor(rgb_r, cv2.COLOR_RGB2BGR), d=5, sigmaColor=28, sigmaSpace=28)
    gray = cv2.cvtColor(smooth, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    # Slight blue channel boost so glasses reflection reads crisp
    b_ch = smooth[:, :, 0].astype(np.float32) / 255.0
    lum = np.clip(0.84 * gray + 0.16 * b_ch, 0.0, 1.0)

    fg_bool = fg_alpha > 0.35
    lo, hi = np.percentile(lum[fg_bool], [6, 97])
    t = np.clip((lum - lo) / max(hi - lo, 1e-4), 0.0, 1.0)
    # Strong contrast S-curve + slight lift so face shines in #E9DFFF while hair/shirt stay rich dark
    t = np.clip(np.power(t, 0.92), 0.0, 1.0)
    # Add crisp subtle edge rim boost on glasses/eyes/beard/hairline
    edges = cv2.Canny(cv2.GaussianBlur(cv2.cvtColor(rgb_r, cv2.COLOR_RGB2GRAY), (3, 3), 0.6), 55, 145)
    edges_blur = cv2.GaussianBlur(edges.astype(np.float32) / 255.0, (3, 3), 0.6)
    sil_edge = cv2.Canny(fg_r, 80, 180).astype(np.float32) / 255.0
    sil_edge = cv2.GaussianBlur(sil_edge, (3, 3), 0.8)

    # Smooth 4-stop warm duotone ramp: #14100E -> #5C2812 -> #D47232 -> #FFE4CC
    stops_t = np.array([0.00, 0.28, 0.66, 1.00], dtype=np.float32)
    stops_c = np.array([
        [20, 16, 14],     # #14100E
        [92, 40, 18],     # deep burnt sienna shadow
        [212, 114, 50],   # luminous warm amber-orange midtone
        [255, 228, 204],  # #FFE4CC crisp cream highlight
    ], dtype=np.float32)

    out = np.zeros((FRAME_H, FRAME_W, 3), dtype=np.float32)
    for ch in range(3):
        out[:, :, ch] = np.interp(t, stops_t, stops_c[:, ch])

    # Delicate luminous rim highlight along silhouette & subtle hair sheen
    rim = np.clip(sil_edge * 0.72 + edges_blur * 0.14, 0.0, 0.75) * fg_alpha
    # Darken background outside silhouette cleanly to #121019 (keeping subtle rim halo!)
    bg_arr = np.full_like(out, BG_HEX, dtype=np.float32)
    portrait = bg_arr * (1.0 - fg_alpha[:, :, None]) + out * fg_alpha[:, :, None]
    # Add crisp lavender silhouette glow line
    lav = np.array(LAV_HEX, dtype=np.float32)
    portrait = portrait * (1.0 - rim[:, :, None] * 0.65) + lav * (rim[:, :, None] * 0.65)

    # Gentle dark vignette near very bottom of frame so shoulders sit cleanly inside border
    yy = np.linspace(0.0, 1.0, FRAME_H)[:, None]
    bot_fade = np.clip((1.0 - yy) / 0.09, 0.0, 1.0)
    portrait = bg_arr * (1.0 - bot_fade[:, :, None]) + portrait * bot_fade[:, :, None]

    # Subtle scanline texture (very faint, 3% opacity) for authentic terminal monitor look
    scan = np.ones((FRAME_H, 1, 1), dtype=np.float32)
    scan[::2, 0, 0] = 0.96
    portrait = np.clip(portrait * scan, 0, 255).astype(np.uint8)

    # Subtle mask for particle sampling (includes face, hair, glasses, silhouette)
    sample_mask = np.clip(fg_alpha * (0.25 + 0.75 * t) + sil_edge * 0.9 + edges_blur * 0.45, 0.0, 1.0)
    return portrait, sample_mask


def build_base_chrome() -> np.ndarray:
    """Render static macOS terminal window chrome (title bar, footer, rounded outer border)."""
    img = Image.new("RGB", (CARD_W, CARD_H), BG_HEX)
    draw = ImageDraw.Draw(img)

    # Outer rounded fill & border
    draw.rounded_rectangle([0, 0, CARD_W - 1, CARD_H - 1], radius=14, fill=BG_HEX, outline=BORDER_HEX, width=2)
    # Title bar background (rounded top corners)
    draw.rounded_rectangle([1, 1, CARD_W - 2, BAR_H], radius=13, fill=BAR_HEX)
    draw.rectangle([1, BAR_H - 12, CARD_W - 2, BAR_H], fill=BAR_HEX)
    draw.line([(1, BAR_H), (CARD_W - 2, BAR_H)], fill=BORDER_HEX, width=1)

    # macOS traffic lights (palette-matched)
    draw.ellipse([15, 12, 25, 22], fill=ROSE_HEX)
    draw.ellipse([32, 12, 42, 22], fill=MAUVE_HEX)
    draw.ellipse([49, 12, 59, 22], fill=CYAN_HEX)

    f_title = load_font(12)
    f_foot = load_font(11)
    title = "manant@github: ~/portrait.sh"
    tw = draw.textlength(title, font=f_title)
    draw.text(((CARD_W - tw) / 2, 10), title, fill=MUTED_HEX, font=f_title)

    # Inner portrait viewport border (glowing rounded rectangle like the reel!)
    draw.rounded_rectangle(
        [FRAME_X0 - 3, FRAME_Y0 - 3, FRAME_X1 + 2, FRAME_Y1 + 2],
        radius=8,
        fill=BG_HEX,
        outline=(152, 82, 42),
        width=2,
    )

    # Footer bar
    draw.line([(1, CARD_H - FOOT_H), (CARD_W - 2, CARD_H - FOOT_H)], fill=BORDER_HEX, width=1)
    x = 18
    for text, color in [
        ("manant@jklu", CYAN_HEX),
        (" ~ $ ", DIM_HEX),
        ("build · break · learn", LAV_HEX),
    ]:
        draw.text((x, CARD_H - 23), text, fill=color, font=f_foot)
        x += draw.textlength(text, font=f_foot)

    return np.array(img)


def sample_particles(portrait: np.ndarray, sample_mask: np.ndarray, n_particles: int = 7500, seed: int = 42):
    rng = np.random.default_rng(seed)
    weights = sample_mask.ravel().astype(np.float64)
    # Give bright features & edges slightly higher density for crisp cloud-to-face morph
    weights = np.power(weights, 1.35)
    weights /= weights.sum()

    idx = rng.choice(FRAME_H * FRAME_W, size=n_particles, replace=True, p=weights)
    ty = (idx // FRAME_W).astype(np.float32)
    tx = (idx % FRAME_W).astype(np.float32)
    # Add sub-pixel jitter to avoid grid banding
    tx += rng.uniform(-0.4, 0.4, size=n_particles).astype(np.float32)
    ty += rng.uniform(-0.4, 0.4, size=n_particles).astype(np.float32)

    colors = portrait[np.clip(ty.astype(int), 0, FRAME_H - 1), np.clip(tx.astype(int), 0, FRAME_W - 1)].astype(np.float32)
    # Ensure floating particles are luminous #E9DFFF / lavender even when coming from midtones
    lum = (colors.mean(axis=1, keepdims=True) / 255.0)
    lav = np.array(LAV_HEX, dtype=np.float32)[None, :]
    cloud_colors = np.clip(0.35 * colors + 0.65 * lav * (0.55 + 0.45 * lum), 0, 255)

    # Start positions: organic elliptical glowing cloud filling center of frame (matches reel 3.84s!)
    angles = rng.uniform(0.0, 2.0 * np.pi, size=n_particles).astype(np.float32)
    radii = np.power(rng.uniform(0.0, 1.0, size=n_particles), 0.62).astype(np.float32)
    cx, cy = FRAME_W * 0.5, FRAME_H * 0.49
    sx = cx + np.cos(angles) * radii * (FRAME_W * 0.40) + rng.normal(0, 8.0, size=n_particles).astype(np.float32)
    sy = cy + np.sin(angles) * radii * (FRAME_H * 0.43) + rng.normal(0, 9.0, size=n_particles).astype(np.float32)

    # Subtle per-particle swirl & timing offset (core settles first, stray specks trail behind!)
    dist_center = np.hypot((tx - cx) / (FRAME_W * 0.5), (ty - cy) / (FRAME_H * 0.5))
    delays = np.clip(0.18 * dist_center + rng.uniform(0.0, 0.22, size=n_particles), 0.0, 0.36).astype(np.float32)
    swirl = rng.uniform(-0.85, 0.85, size=n_particles).astype(np.float32)
    drift_phase = rng.uniform(0.0, 2.0 * np.pi, size=n_particles).astype(np.float32)
    sizes = rng.choice([0, 1], size=n_particles, p=[0.62, 0.38])  # 0 = 1px dot, 1 = 2x2 dot

    return {
        "tx": tx, "ty": ty,
        "sx": sx, "sy": sy,
        "colors": colors,
        "cloud_colors": cloud_colors,
        "delays": delays,
        "swirl": swirl,
        "drift_phase": drift_phase,
        "sizes": sizes,
        "cx": cx, "cy": cy,
    }


def ease_out_cubic(u: np.ndarray) -> np.ndarray:
    return 1.0 - np.power(1.0 - u, 3.0)


def ease_in_out_cubic(u: np.ndarray) -> np.ndarray:
    return np.where(u < 0.5, 4.0 * u * u * u, 1.0 - np.power(-2.0 * u + 2.0, 3.0) / 2.0)


def render_particles_frame(p: dict, converge: float, crossfade: float, clock: float, portrait: np.ndarray) -> np.ndarray:
    """Render inner viewport for a given convergence [0..1] and portrait crossfade [0..1]."""
    bg = np.full((FRAME_H, FRAME_W, 3), BG_HEX, dtype=np.float32)

    # Soft central radial ambient glow while particles swirl
    yy, xx = np.mgrid[0:FRAME_H, 0:FRAME_W].astype(np.float32)
    d2 = ((xx - p["cx"]) / (FRAME_W * 0.44)) ** 2 + ((yy - p["cy"]) / (FRAME_H * 0.47)) ** 2
    glow_strength = (1.0 - 0.55 * crossfade) * np.exp(-d2 * 1.45) * 0.16
    bg += glow_strength[:, :, None] * np.array([230, 118, 45], dtype=np.float32)

    if crossfade < 0.999:
        # Per-particle progress with delay
        u = np.clip((converge - p["delays"]) / (1.0 - p["delays"]), 0.0, 1.0)
        e = ease_out_cubic(u)

        # Gentle orbital swirl during flight (peaks at mid-flight, vanishes at 0 and 1)
        swirl_amt = np.sin(e * np.pi) * 18.0
        # Gentle organic shimmer/drift when in cloud state
        drift_amt = (1.0 - e) * 6.5
        dx_drift = np.cos(clock * 2.3 + p["drift_phase"]) * drift_amt
        dy_drift = np.sin(clock * 1.9 + p["drift_phase"]) * drift_amt

        px = p["sx"] + (p["tx"] - p["sx"]) * e + np.sin(p["swirl"]) * swirl_amt + dx_drift
        py = p["sy"] + (p["ty"] - p["sy"]) * e + np.cos(p["swirl"]) * swirl_amt * 0.55 + dy_drift

        # Color transitions from bright lavender dust -> true portrait duotone color
        c_mix = p["cloud_colors"] * (1.0 - e[:, None]) + p["colors"] * e[:, None]

        # Plot particles onto canvas cleanly
        ix = np.clip(px.astype(np.int32), 0, FRAME_W - 2)
        iy = np.clip(py.astype(np.int32), 0, FRAME_H - 2)
        # Draw 1x1 particles (fast, sharp vector-like sparkles)
        bg[iy, ix] = np.maximum(bg[iy, ix], c_mix)
        # Slightly larger 2x2 dots for brighter cloud volume (matches reel!)
        big = p["sizes"] == 1
        bix, biy, bc = ix[big], iy[big], c_mix[big] * (0.86 - 0.12 * e[big, None])
        bg[biy, bix + 1] = np.maximum(bg[biy, bix + 1], bc)
        bg[biy + 1, bix] = np.maximum(bg[biy + 1, bix], bc)
        bg[biy + 1, bix + 1] = np.maximum(bg[biy + 1, bix + 1], bc * 0.72)

    if crossfade > 0.001:
        port_f = portrait.astype(np.float32)
        bg = bg * (1.0 - crossfade) + port_f * crossfade

    return np.clip(bg, 0, 255).astype(np.uint8)


def build_gif() -> None:
    portrait, sample_mask = make_duotone_portrait()
    chrome = build_base_chrome()
    particles = sample_particles(portrait, sample_mask, n_particles=7800, seed=42)

    # Frame timeline (total ~5.6s seamless loop, 16-20 fps feel with compact GIF size!)
    # Each entry: (converge, crossfade, border_glow_intensity, cursor_on, duration_ms, clock_s)
    schedule = []
    t_clock = 0.0

    # 1. Swirling cloud intro (7 frames @ 75ms = 0.52s)
    for i in range(7):
        schedule.append((0.0, 0.0, 0.45, True, 75, t_clock))
        t_clock += 0.075

    # 2. Particles converge inward into silhouette & face (24 frames @ 65ms = 1.56s)
    for i in range(24):
        u = (i + 1) / 24.0
        glow = 0.45 + 0.55 * np.sin(u * np.pi)
        cf = 0.0 if u < 0.76 else (u - 0.76) / 0.24 * 0.55
        schedule.append((u, cf, glow, (i // 5) % 2 == 0, 65, t_clock))
        t_clock += 0.065

    # 3. Sharp duotone portrait resolves cleanly (6 frames @ 65ms = 0.39s)
    for i in range(6):
        u = (i + 1) / 6.0
        cf = 0.55 + 0.45 * u
        schedule.append((1.0, cf, 0.85 - 0.25 * u, True, 65, t_clock))
        t_clock += 0.065

    # 4. Crisp hold showing Manant's sharp portrait (1800ms split into 4 cursor blinks so GIF stays tiny!)
    for i in range(4):
        schedule.append((1.0, 1.0, 0.55 if i % 2 == 0 else 0.75, i % 2 == 0, 480, t_clock))
        t_clock += 0.48

    # 5. Smooth dissolve/scatter back out to particle cloud (16 frames @ 65ms = 1.04s)
    for i in range(16):
        u = (i + 1) / 16.0
        cf = max(0.0, 1.0 - u * 2.2)
        conv = float(ease_in_out_cubic(np.array(1.0 - u)))
        glow = 0.55 + 0.35 * np.sin(u * np.pi)
        schedule.append((conv, cf, glow, True, 65, t_clock))
        t_clock += 0.065

    # Render frames
    rgb_frames = []
    durations = []
    for conv, cf, glow, cursor_on, dur_ms, clk in schedule:
        canvas = chrome.copy()
        viewport = render_particles_frame(particles, conv, cf, clk, portrait)
        canvas[FRAME_Y0:FRAME_Y1, FRAME_X0:FRAME_X1] = viewport

        # Subtle pulsing warm orange-amber inner frame border
        br = int(round(125 + 125 * glow))
        bg_c = int(round(68 + 90 * glow))
        bb = int(round(36 + 60 * glow))
        img = Image.fromarray(canvas)
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle(
            [FRAME_X0 - 3, FRAME_Y0 - 3, FRAME_X1 + 2, FRAME_Y1 + 2],
            radius=8,
            outline=(min(br, 255), min(bg_c, 184), min(bb, 112)),
            width=2,
        )
        # Blinking block cursor in footer
        if cursor_on:
            draw.rounded_rectangle(
                [CARD_W - 28, CARD_H - 23, CARD_W - 21, CARD_H - 11],
                radius=1,
                fill=LAV_HEX,
            )
        rgb_frames.append(img)
        durations.append(dur_ms)

    # Shared global 64-color palette gives silky smooth gradients + compact file size
    sample_strip = Image.new("RGB", (CARD_W * 3, CARD_H))
    sample_strip.paste(rgb_frames[0], (0, 0))
    sample_strip.paste(rgb_frames[len(rgb_frames) // 3], (CARD_W, 0))
    sample_strip.paste(rgb_frames[len(rgb_frames) // 2 + 4], (CARD_W * 2, 0))
    palette_img = sample_strip.quantize(colors=64, method=Image.Quantize.MEDIANCUT)

    p_frames = [
        f.quantize(palette=palette_img, dither=Image.Dither.NONE)
        for f in rgb_frames
    ]

    p_frames[0].save(
        OUT_GIF,
        save_all=True,
        append_images=p_frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
        disposal=2,
    )
    print(f"Wrote {OUT_GIF} ({OUT_GIF.stat().st_size / 1024:.1f} KB, {len(p_frames)} frames, {sum(durations)/1000:.2f}s loop)")

    # Save a 4x2 contact sheet of our generated GIF to scratch for visual inspection!
    preview_dir = Path(r"C:\Users\Manant Srivastava\.gemini\antigravity\brain\0c7a2ed8-0d07-461b-9518-7dcd7dd795e9\scratch\gif_check")
    preview_dir.mkdir(parents=True, exist_ok=True)
    pick_idxs = [0, 8, 15, 22, 28, 36, 40, 48]
    sheet = Image.new("RGB", (CARD_W * 4, CARD_H * 2), BG_HEX)
    for slot, fi in enumerate(pick_idxs):
        if fi < len(rgb_frames):
            tile = rgb_frames[fi].copy()
            d = ImageDraw.Draw(tile)
            d.text((10, 38), f"f{fi} ({sum(durations[:fi])/1000:.2f}s)", fill=CYAN_HEX, font=load_font(14))
            r, c = divmod(slot, 4)
            sheet.paste(tile, (c * CARD_W, r * CARD_H))
    sheet_path = preview_dir / "gif_contact_sheet.png"
    sheet.save(sheet_path)
    print(f"Saved preview sheet: {sheet_path}")


if __name__ == "__main__":
    build_gif()
