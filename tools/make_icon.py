# SPDX-License-Identifier: GPL-3.0-or-later
"""NoShopDot's icon: a red X over a glowing blue mark (the notification dot, or a dollar sign), in the addons' gold frame.

The framed icon is the AddOns list and compartment icon (`media/icon-list.tga`, 64x64) and the CurseForge project
icon (`docs/images/icon.png`, 512). The minimap button gets the same art without the frame (`media/icon.tga`, 64x64):
LibDBIcon's round ring is its frame.

    uv run --with pillow --with numpy python tools/make_icon.py samples <out dir>
        every variant at 512 px and a contact sheet at in-game sizes (nothing in media/ changes)
    uv run --with pillow --with numpy python tools/make_icon.py build <variant>
        the picked variant: docs/images/icon.png (512), media/icon-list.tga and media/icon.tga (64x64)

Deterministic: any texture comes from a fixed-seed generator, everything else from maths. No client art or fonts. The
dollar sign is Marcellus's (Astigmatic, SIL Open Font License 1.1, free on Google Fonts, as in Dynamic Damage's
icon): pass --font <file>, or it is looked up in the system and per-user font folders. Rendering a font into an image
is allowed by the OFL; the font itself is not shipped. The frame is Dynamic Damage's "slim" frame (its
tools/make_icon.py), the same on every addon.
"""

from __future__ import annotations

import argparse
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
BIG = 512  # master size; every output is downscaled from it
TGA = 64

# variant -> background, mark, mark size (dot radius or glyph height), X half-span and stroke (fractions of the art)
DOT = {"mark": "dot", "size": 0.32, "span": 0.235, "stroke": 0.1}
DOLLAR = {"mark": "dollar", "size": 0.8, "span": 0.25, "stroke": 0.075}
SLASH = {**DOLLAR, "strike": "slash", "span": 0.3, "stroke": 0.085}
VARIANTS = {
    "slate-dot": {"bg": "slate", **DOT},
    "night-dot": {"bg": "night", **DOT},
    "umber-dot": {"bg": "umber", **DOT},
    "charcoal-dot": {"bg": "charcoal", **DOT},
    "parchment-dot": {"bg": "parchment", **DOT},
    "night-dollar": {"bg": "night", **DOLLAR},
    "charcoal-dollar": {"bg": "charcoal", **DOLLAR},
    "night-dollar-slash": {"bg": "night", **SLASH},
    "charcoal-dollar-slash": {"bg": "charcoal", **SLASH},
}

# background -> (colour at the lit top left, colour at the bottom right, centre lift, texture amplitude)
BACKGROUNDS = {
    "slate": ((74, 82, 94), (34, 38, 46), 0.0, 6),  # cool blue-grey stone, very faint mottle
    "night": ((34, 48, 84), (8, 11, 24), 0.35, 0),  # deep navy, lighter behind the mark: the glow belongs there
    "umber": ((62, 46, 32), (20, 14, 9), 0.3, 3),  # warm near-black brown, like Blizzard's icon grounds
    "charcoal": ((52, 52, 54), (22, 22, 24), 0.15, 0),  # plain neutral dark, no texture
    "parchment": ((226, 208, 168), (170, 146, 104), 0.1, 7),  # light: the most contrast for the blue
}

GLOW = (70.0, 150.0, 255.0)
BLUE_IN = np.array([110.0, 190.0, 255.0])
BLUE_OUT = np.array([35.0, 125.0, 250.0])
NAVY = np.array([8.0, 30.0, 90.0])

# -- art -----------------------------------------------------------------------------------------------------------


def value_noise(n: int, cell: int, rng: np.random.Generator) -> np.ndarray:
    """Smooth noise in [0, 1]: a random grid upscaled bicubically."""
    g = max(2, n // cell + 2)
    grid = Image.fromarray((rng.random((g, g)) * 255).astype(np.uint8), "L")
    return np.asarray(grid.resize((n, n), Image.Resampling.BICUBIC), float) / 255


def background(kind: str, n: int, seed: int = 7) -> np.ndarray:
    """A diagonal gradient lit from the top left (like the frame's gold), a lift behind the mark, optional mottle."""
    lit, shade, lift, amp = BACKGROUNDS[kind]
    ys, xs = np.mgrid[0:n, 0:n] + 0.5
    t = np.clip((0.35 * xs + 0.65 * ys) / n, 0, 1)[..., None]
    rgb = np.array(lit, float) * (1 - t) + np.array(shade, float) * t
    d = np.hypot(xs - n / 2, ys - n / 2) / (n / 2)
    rgb = rgb * (1 + lift * np.clip(1 - d, 0, 1) ** 2)[..., None]
    if amp:
        rng = np.random.default_rng(seed)
        mottle = 0.6 * value_noise(n, 80, rng) + 0.4 * value_noise(n, 24, rng)
        rgb = rgb + ((mottle - 0.5) * 2 * amp)[..., None] + rng.normal(0, amp * 0.25, (n, n))[..., None]
    return np.clip(rgb, 0, 255)


def over(base: np.ndarray, colour: np.ndarray, alpha: np.ndarray) -> np.ndarray:
    a = np.clip(alpha, 0, 1)[..., None]
    return base * (1 - a) + colour * a


def blur(a: np.ndarray, radius: float) -> np.ndarray:
    im = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(radius))
    return np.asarray(im, float) / 255


def grow(a: np.ndarray, px: int) -> np.ndarray:
    """Dilate a coverage mask by about px pixels (an odd max filter)."""
    im = Image.fromarray(np.clip(a * 255, 0, 255).astype(np.uint8), "L").filter(ImageFilter.MaxFilter(2 * px + 1))
    return np.asarray(im, float) / 255


def x_mask(n: int, span: float, stroke: float, arms: tuple[int, ...] = (1, -1)) -> np.ndarray:
    """Coverage of an X with round caps: two capsules through the centre (one with arms=(-1,): a slash)."""
    ys, xs = np.mgrid[0:n, 0:n] + 0.5
    c, h, w = n / 2, span * n, stroke * n / 2
    cov = np.zeros((n, n))
    for sx in arms:
        ax, ay, bx, by = c - h, c - sx * h, c + h, c + sx * h
        px, py = xs - ax, ys - ay
        dx, dy = bx - ax, by - ay
        t = np.clip((px * dx + py * dy) / (dx * dx + dy * dy), 0, 1)
        d = np.hypot(px - t * dx, py - t * dy)
        cov = np.maximum(cov, np.clip(w - d + 0.5, 0, 1))
    return cov


def find_font(given: str | None) -> Path:
    if given:
        return Path(given)
    dirs = [Path(os.environ["WINDIR"]) / "Fonts"] if os.environ.get("WINDIR") else []
    if os.environ.get("LOCALAPPDATA"):
        dirs.append(Path(os.environ["LOCALAPPDATA"]) / "Microsoft" / "Windows" / "Fonts")
    dirs += [Path.home() / ".fonts", Path("/usr/share/fonts")]
    for d in dirs:
        for p in d.rglob("Marcellus*.ttf") if d.exists() else []:
            return p
    raise SystemExit("Marcellus not found: install it (SIL OFL, Google Fonts) or pass --font <file>")


FONT: Path | None = None  # set by main()


def dollar_mask(n: int, height: float) -> np.ndarray:
    """Marcellus's dollar sign, centred, its ink box `height` of the art tall, thickened for small sizes."""
    big = n * 2
    font = ImageFont.truetype(str(FONT), int(big * height * 1.15))
    im = Image.new("L", (big, big), 0)
    d = ImageDraw.Draw(im)
    x0, y0, x1, y1 = d.textbbox((0, 0), "$", font=font)
    scale = big * height / (y1 - y0)
    font = ImageFont.truetype(str(FONT), int(big * height * 1.15 * scale))
    x0, y0, x1, y1 = d.textbbox((0, 0), "$", font=font)
    d.text(((big - (x1 - x0)) / 2 - x0, (big - (y1 - y0)) / 2 - y0), "$", font=font, fill=255)
    im = im.filter(ImageFilter.MaxFilter(2 * round(big * 0.024) + 1))  # heavier strokes than the regular weight
    return np.asarray(im.resize((n, n), Image.Resampling.LANCZOS), float) / 255


def dot(rgb: np.ndarray, n: int, size: float) -> np.ndarray:
    """The notification dot: a blue gem, a tight glow round it, a dark rim, a highlight up and to the left."""
    ys, xs = np.mgrid[0:n, 0:n] + 0.5
    c, r = n / 2, size * n
    d = np.hypot(xs - c, ys - c)
    halo = np.clip(1 - (d - r) / (0.13 * n), 0, 1) ** 2.2 * (d > r * 0.8)
    rgb = over(rgb, np.array(GLOW), halo * 0.5)
    disc = np.clip(r - d + 0.5, 0, 1)
    k = np.clip(d / r, 0, 1)[..., None] ** 2.2
    rgb = over(rgb, BLUE_IN * (1 - k) + BLUE_OUT * k, disc)
    rim = np.clip(1 - np.abs(d - r + 0.02 * n) / (0.02 * n), 0, 1) * disc
    rgb = over(rgb, NAVY, rim * 0.8)
    hx, hy = c - 0.38 * r, c - 0.42 * r
    shine = np.clip(1 - np.hypot((xs - hx) / (0.42 * r), (ys - hy) / (0.28 * r)), 0, 1) ** 1.5 * disc
    return over(rgb, np.array([255.0, 255.0, 255.0]), shine * 0.75)


def dollar(rgb: np.ndarray, n: int, size: float) -> np.ndarray:
    """A blue dollar sign with the dot's colours: a glow, a navy outline, lighter at the top."""
    m = dollar_mask(n, size)
    rgb = over(rgb, np.array(GLOW), blur(grow(m, round(0.02 * n)), 0.05 * n) * 0.7)
    rgb = over(rgb, NAVY, grow(m, round(0.018 * n)))
    ys = (np.mgrid[0:n, 0:n][0] + 0.5) / n
    t = np.clip((ys - (0.5 - size / 2)) / size, 0, 1)[..., None]
    return over(rgb, BLUE_IN * (1 - t) + BLUE_OUT * t, m)


def cross(rgb: np.ndarray, n: int, span: float, stroke: float, arms: tuple[int, ...] = (1, -1)) -> np.ndarray:
    """The X (or slash): a drop shadow, a dark outline, then red, lighter at the top."""
    xm = x_mask(n, span, stroke, arms)
    shadow = np.roll(np.roll(blur(xm, 0.02 * n), int(0.018 * n), 0), int(0.012 * n), 1)
    rgb = over(rgb, np.array([0.0, 0.0, 0.0]), shadow * 0.55)
    rgb = over(rgb, np.array([45.0, 6.0, 6.0]), x_mask(n, span, stroke + 0.05, arms))
    ys = np.mgrid[0:n, 0:n][0] + 0.5
    t = np.clip((ys - (n / 2 - span * n)) / (2 * span * n), 0, 1)[..., None]
    return over(rgb, np.array([235.0, 52.0, 40.0]) * (1 - t) + np.array([160.0, 16.0, 14.0]) * t, xm)


def art(variant: str, n: int = BIG) -> Image.Image:
    spec = VARIANTS[variant]
    rgb = background(spec["bg"], n)
    rgb = (dot if spec["mark"] == "dot" else dollar)(rgb, n, spec["size"])
    arms = (-1,) if spec.get("strike") == "slash" else (1, -1)
    rgb = cross(rgb, n, spec["span"], spec["stroke"], arms)
    return Image.fromarray(np.clip(rgb, 0, 255).round().astype(np.uint8), "RGB")


# -- the addons' frame (Dynamic Damage's "slim"; keep in step with DynamicDamage/tools/make_icon.py) ------------------


def rounded_sdf(n: int, inset: float, radius: float) -> np.ndarray:
    """Signed distance (px, negative inside) to a rounded square inset from an n x n canvas."""
    ys, xs = np.mgrid[0:n, 0:n] + 0.5
    half = n / 2
    q = half - inset - radius
    qx, qy = np.abs(xs - half) - q, np.abs(ys - half) - q
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - radius


SLIM = ((8, 64), (20, 52), (44, 28), (56, 16))  # (inset, radius) at 512 px: outer dark line, gold band, inner line, art
GOLD_STOPS = [(0, (246, 226, 160)), (0.2, (226, 190, 104)), (0.5, (196, 146, 46)), (1, (150, 100, 22))]
LINE_DARK = (40, 26, 10)


def bordered(im: Image.Image, size: int = BIG) -> Image.Image:
    """The art inside the gold rounded-square frame with dark lines either side."""
    k = 2
    n = size * k
    (o_in, o_r), (g_in, g_r), (d_in, d_r), (a_in, a_r) = [(i * k * size / 512, r * k * size / 512) for i, r in SLIM]
    ys, xs = np.mgrid[0:n, 0:n] + 0.5
    t = np.clip((0.35 * xs + 0.65 * ys) / n, 0, 1)
    gold = np.stack([np.interp(t, [p for p, _ in GOLD_STOPS], [c[i] for _, c in GOLD_STOPS]) for i in range(3)], -1)
    dark = np.array(LINE_DARK, float)
    canvas = np.zeros((n, n, 3))
    canvas[:] = dark

    def cov(sdf: np.ndarray) -> np.ndarray:
        return np.clip(0.5 - sdf, 0, 1)[..., None]

    canvas = canvas * (1 - cov(rounded_sdf(n, g_in, g_r))) + gold * cov(rounded_sdf(n, g_in, g_r))
    canvas = canvas * (1 - cov(rounded_sdf(n, d_in, d_r))) + dark * cov(rounded_sdf(n, d_in, d_r))
    inner = round(n - 2 * a_in)
    a = np.asarray(im.convert("RGB").resize((inner, inner), Image.Resampling.LANCZOS), float)
    art_full = np.zeros((n, n, 3))
    off = (n - inner) // 2
    art_full[off : off + inner, off : off + inner] = a
    canvas = canvas * (1 - cov(rounded_sdf(n, a_in, a_r))) + art_full * cov(rounded_sdf(n, a_in, a_r))
    alpha = cov(rounded_sdf(n, o_in, o_r))[..., 0] * 255
    out = Image.fromarray(np.dstack([canvas, alpha]).round().clip(0, 255).astype(np.uint8), "RGBA")
    return out.resize((size, size), Image.Resampling.LANCZOS)


def icon(variant: str) -> Image.Image:
    # the art is drawn at the size it ends up inside the frame, so the concrete's grain keeps its scale
    inner = round(BIG - 2 * SLIM[3][0])
    return bordered(art(variant, inner))


# -- previews --------------------------------------------------------------------------------------------------------


def at_size(master: Image.Image, px: int) -> Image.Image:
    """What the client shows: the 64x64 texture, mip-filtered down to px."""
    tex = master.resize((TGA, TGA), Image.Resampling.LANCZOS)
    return tex.resize((px, px), Image.Resampling.BOX) if px < TGA else tex.resize((px, px), Image.Resampling.NEAREST)


def ui_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """A plain system font for the sheet's labels only (never the game client's fonts)."""
    for p in (
        Path(os.environ.get("WINDIR", "/nonexistent")) / "Fonts" / "segoeui.ttf",
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ):
        if p.exists():
            return ImageFont.truetype(str(p), size)
    return ImageFont.load_default()


def list_row_mock(im: Image.Image, font: ImageFont.FreeTypeFont | ImageFont.ImageFont, scale: int) -> Image.Image:
    """An AddOns-list row: the icon at 20 px beside the addon's name in gold, on the list's dark panel."""
    w, h = 160, 26
    row = Image.new("RGBA", (w, h), (16, 14, 12, 255))
    row.alpha_composite(at_size(im, 20), (4, 3))
    ImageDraw.Draw(row).text((30, 5), "NoShopDot", font=font, fill=(255, 209, 0, 255))
    return row.resize((w * scale, h * scale), Image.Resampling.NEAREST)


def contact_sheet(sets: dict[str, Image.Image]) -> Image.Image:
    """Two columns of variants: each master at 160 px, 32/20/16 px at 1:1 and 4x, and an AddOns-list row at 2x."""
    title, small = ui_font(18), ui_font(13)
    row_h, col_w, pad = 230, 900, 16
    rows = (len(sets) + 1) // 2
    sheet = Image.new("RGBA", (2 * col_w, 40 + row_h * rows), (38, 36, 40, 255))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 8), "NoShopDot icon samples. Small sizes at 1:1 above, 4x nearest below; AddOns-list row at 2x.",
           font=small, fill=(220, 220, 220, 255))
    for i, (name, im) in enumerate(sets.items()):
        x0, y0 = (i % 2) * col_w + pad, 36 + (i // 2) * row_h
        d.text((x0, y0), name, font=title, fill=(255, 209, 0, 255))
        sheet.alpha_composite(im.resize((160, 160), Image.Resampling.LANCZOS), (x0, y0 + 28))
        x = x0 + 176
        for px in (32, 20, 16):
            small_im = at_size(im, px)
            sheet.alpha_composite(small_im, (x, y0 + 30))
            sheet.alpha_composite(small_im.resize((px * 4, px * 4), Image.Resampling.NEAREST), (x, y0 + 66))
            x += px * 4 + 12
        sheet.alpha_composite(list_row_mock(im, small, 2), (x + 4, y0 + 66))
    return sheet


def save_tga(im: Image.Image, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    im.resize((TGA, TGA), Image.Resampling.LANCZOS).save(path, format="TGA", compression=None)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--font", help="Marcellus .ttf (default: looked up in the font folders)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("samples")
    s.add_argument("out", type=Path)
    b = sub.add_parser("build")
    b.add_argument("variant", choices=sorted(VARIANTS))
    args = ap.parse_args()
    global FONT
    FONT = find_font(args.font)
    if args.cmd == "samples":
        args.out.mkdir(parents=True, exist_ok=True)
        sets = {v: icon(v) for v in VARIANTS}
        for v, im in sets.items():
            im.save(args.out / f"{v}.png")
        contact_sheet(sets).save(args.out / "contact-sheet.png")
        print(f"wrote {len(sets)} variants and contact-sheet.png to {args.out}")
    else:
        im = icon(args.variant)
        (ROOT / "docs" / "images").mkdir(parents=True, exist_ok=True)
        im.save(ROOT / "docs" / "images" / "icon.png")
        save_tga(im, ROOT / "media" / "icon-list.tga")
        save_tga(art(args.variant), ROOT / "media" / "icon.tga")
        print("wrote docs/images/icon.png, media/icon-list.tga and media/icon.tga")


if __name__ == "__main__":
    main()
