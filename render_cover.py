#!/usr/bin/env python3
"""
Cross-Platform (macOS / Linux Cloud / Windows) 16:9 Hong Kong Financial Newspaper
Front-Page YouTube Thumbnail Compositor.
Composites REAL photographs (buildings, companies, people) with crisp Traditional Chinese
typography. Automatically detects OS fonts and downloads open-source Noto Sans TC on
headless Linux containers if no CJK bold font is pre-installed.

Modes:
  - mode="split"  (default): 2-segment Dual-Headline / 3-segment Iron Triangle front-page layout
  - mode="single":           S-tier Single-Topic Deep Dive special edition layout (Wally-inspired)
"""
import argparse
import glob
import json
import os
import random
import subprocess
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
LOCAL_FONT_DIR = os.path.join(SCRIPT_DIR, "fonts")

NAVY = (13, 27, 42)
CREAM = (243, 237, 224)
INK = (18, 20, 24)
RED = (200, 29, 37)
GOLD = (212, 165, 55)
AMBER = (246, 187, 42)
WHITE = (250, 248, 242)

_FONT_CACHE = {}

def _find_first(patterns):
    for pat in patterns:
        matches = sorted(glob.glob(pat))
        if matches:
            return matches[0]
    return None

def _ensure_linux_noto_tc():
    """Download open-source Noto Sans TC Bold/Black TTF locally if running on headless Linux without CJK fonts."""
    os.makedirs(LOCAL_FONT_DIR, exist_ok=True)
    black_path = os.path.join(LOCAL_FONT_DIR, "NotoSansTC-Black.ttf")
    bold_path = os.path.join(LOCAL_FONT_DIR, "NotoSansTC-Bold.ttf")
    urls = [
        (black_path, "https://github.com/google/fonts/raw/main/ofl/notosanstc/NotoSansTC%5Bwght%5D.ttf"),
        (bold_path, "https://github.com/notofonts/noto-cjk/raw/main/Sans/OTF/TraditionalChinese/NotoSansCJKtc-Black.otf"),
        (bold_path, "https://github.com/notofonts/noto-cjk/raw/main/Sans/OTF/TraditionalChinese/NotoSansCJKtc-Bold.otf"),
    ]
    if os.path.exists(bold_path) and os.path.getsize(bold_path) > 100000:
        return bold_path
    if os.path.exists(black_path) and os.path.getsize(black_path) > 100000:
        return black_path
    for dst, url in urls:
        try:
            res = subprocess.run(["curl", "-sS", "-L", "--max-time", "25", url, "-o", dst], capture_output=True, timeout=30)
            if res.returncode == 0 and os.path.exists(dst) and os.path.getsize(dst) > 100000:
                return dst
        except Exception:
            pass
    return None

def _resolve_fonts():
    if _FONT_CACHE:
        return _FONT_CACHE

    # 1. macOS native Traditional Chinese fonts (preferred on Mac)
    mac_heavy = _find_first([
        "/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/Lantinghei.ttc",
        "/Library/Fonts/Lantinghei.ttc",
    ])
    mac_pf = _find_first([
        "/System/Library/AssetsV2/com_apple_MobileAsset_Font*/*/AssetData/PingFang.ttc",
        "/System/Library/Fonts/PingFang.ttc",
    ])
    mac_song = _find_first([
        "/System/Library/Fonts/Supplemental/Songti.ttc",
    ])
    mac_stheiti = _find_first(["/System/Library/Fonts/STHeiti Medium.ttc"])

    if mac_heavy and mac_pf:
        _FONT_CACHE["heavy"] = (mac_heavy, 5)       # Lantinghei TC Heavy
        _FONT_CACHE["demi"] = (mac_heavy, 3)        # Lantinghei TC Demibold
        _FONT_CACHE["hk_semi"] = (mac_pf, 8)        # PingFang HK Semibold
        _FONT_CACHE["song_bold"] = (mac_song, 2) if mac_song else (mac_heavy, 5)
        return _FONT_CACHE

    # 2. Local bundled fonts/ folder or Linux system CJK fonts
    local_black = _find_first([
        os.path.join(LOCAL_FONT_DIR, "*Black*.otf"),
        os.path.join(LOCAL_FONT_DIR, "*Black*.ttf"),
        os.path.join(LOCAL_FONT_DIR, "*Bold*.otf"),
        os.path.join(LOCAL_FONT_DIR, "*Bold*.ttf"),
    ])
    linux_bold = _find_first([
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc",
        "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/noto-cjk/NotoSansCJK-Bold.ttc",
        "/usr/share/fonts/truetype/noto/NotoSansTC-Bold.ttf",
        "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
        "/usr/share/fonts/truetype/arphic/uming.ttc",
    ])
    linux_serif = _find_first([
        "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
        "/usr/share/fonts/noto-cjk/NotoSerifCJK-Bold.ttc",
    ])
    # 3. Windows Traditional Chinese fonts
    win_bold = _find_first([
        "C:/Windows/Fonts/msjhbd.ttc",
        "C:/Windows/Fonts/simhei.ttf",
    ])

    chosen = local_black or linux_bold or win_bold or mac_stheiti
    if not chosen:
        chosen = _ensure_linux_noto_tc()

    if not chosen:
        raise RuntimeError("No Traditional Chinese font found. Place NotoSansCJKtc-Black.otf in ./fonts/ directory.")

    _FONT_CACHE["heavy"] = (chosen, 0)
    _FONT_CACHE["demi"] = (chosen, 0)
    _FONT_CACHE["hk_semi"] = (chosen, 0)
    _FONT_CACHE["song_bold"] = (linux_serif, 0) if linux_serif else (chosen, 0)
    return _FONT_CACHE

def load_font(kind, size):
    fonts = _resolve_fonts()
    path, idx = fonts.get(kind, fonts["heavy"])
    try:
        return ImageFont.truetype(path, size, index=idx)
    except Exception:
        return ImageFont.truetype(path, size, index=0)

def fit_crop(img_path, target_w, target_h, crop_box_rel=None, contrast=1.08, sat=0.92, brightness=0.97):
    im = Image.open(img_path).convert("RGB")
    if crop_box_rel:
        w0, h0 = im.size
        l, t, r, b = crop_box_rel
        im = im.crop((int(w0 * l), int(h0 * t), int(w0 * r), int(h0 * b)))
    w, h = im.size
    target_ratio = target_w / target_h
    cur_ratio = w / h
    if cur_ratio > target_ratio:
        new_w = int(h * target_ratio)
        left = (w - new_w) // 2
        im = im.crop((left, 0, left + new_w, h))
    else:
        new_h = int(w / target_ratio)
        top = int((h - new_h) * 0.25)
        im = im.crop((0, top, w, top + new_h))
    im = im.resize((target_w, target_h), Image.Resampling.LANCZOS)
    im = ImageEnhance.Contrast(im).enhance(contrast)
    im = ImageEnhance.Color(im).enhance(sat)
    im = ImageEnhance.Brightness(im).enhance(brightness)
    return im

def make_paper_texture(w, h, base_rgb=CREAM):
    im = Image.new("RGB", (w, h), base_rgb)
    rng = random.Random(42)
    tile_w, tile_h = 160, 160
    tile = Image.new("RGB", (tile_w, tile_h), base_rgb)
    tpx = tile.load()
    for y in range(tile_h):
        for x in range(tile_w):
            d = rng.randint(-6, 6)
            tpx[x, y] = (
                max(0, min(255, base_rgb[0] + d)),
                max(0, min(255, base_rgb[1] + d - (1 if d < 0 else 0))),
                max(0, min(255, base_rgb[2] + d - (2 if d < 0 else 0))),
            )
    for y in range(0, h, tile_h):
        for x in range(0, w, tile_w):
            im.paste(tile, (x, y))
    return im

def draw_fitted_text(draw, text, x, y, max_w, kind, start_size, fill, align="left", stroke_width=0, stroke_fill=None):
    size = start_size
    font = load_font(kind, size)
    while size > 16:
        bbox = draw.textbbox((0, 0), text, font=font, stroke_width=stroke_width)
        tw = bbox[2] - bbox[0]
        if tw <= max_w:
            break
        size -= 2
        font = load_font(kind, size)
    bbox = draw.textbbox((0, 0), text, font=font, stroke_width=stroke_width)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    tx = x
    if align == "center":
        tx = x + (max_w - tw) // 2
    elif align == "right":
        tx = x + max_w - tw
    draw.text((tx - bbox[0], y - bbox[1]), text, font=font, fill=fill, stroke_width=stroke_width, stroke_fill=stroke_fill)
    return tw, th, size

def draw_rotated_stamp(base_img, text, center_xy, angle=8, bg_color=None, border_color=RED, text_color=RED, font_size=34, filled=False):
    font = load_font("heavy", font_size)
    tmp = Image.new("RGBA", (460, 150), (0, 0, 0, 0))
    d = ImageDraw.Draw(tmp)
    bbox = d.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x, pad_y = 18, 12
    rw, rh = tw + pad_x * 2, th + pad_y * 2
    x0, y0 = (460 - rw) // 2, (150 - rh) // 2
    if filled:
        d.rounded_rectangle([x0, y0, x0 + rw, y0 + rh], radius=6, fill=border_color + (242,))
        d.rounded_rectangle([x0 + 4, y0 + 4, x0 + rw - 4, y0 + rh - 4], radius=4, outline=WHITE + (200,), width=2)
        d.text((x0 + pad_x - bbox[0], y0 + pad_y - bbox[1]), text, font=font, fill=WHITE + (255,))
    else:
        fill_rgba = (CREAM + (228,)) if bg_color is None else (bg_color + (228,))
        d.rounded_rectangle([x0, y0, x0 + rw, y0 + rh], radius=8, fill=fill_rgba, outline=border_color + (255,), width=5)
        d.rounded_rectangle([x0 + 6, y0 + 6, x0 + rw - 6, y0 + rh - 6], radius=4, outline=border_color + (210,), width=2)
        d.text((x0 + pad_x - bbox[0], y0 + pad_y - bbox[1]), text, font=font, fill=text_color + (255,))
    rot = tmp.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    px = center_xy[0] - rot.width // 2
    py = center_xy[1] - rot.height // 2
    base_img.paste(rot, (px, py), rot)

def draw_photo_caption_tag(draw, x, y, text):
    font = load_font("hk_semi", 18)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x, pad_y = 10, 5
    draw.rectangle([x, y, x + tw + pad_x * 2, y + th + pad_y * 2], fill=NAVY)
    draw.text((x + pad_x - bbox[0], y + pad_y - bbox[1]), text, font=font, fill=WHITE)

def draw_crash_arrow(base_img, x, y, w, h):
    overlay = Image.new("RGBA", base_img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    pts = [
        (x + int(w * 0.04), y + int(h * 0.22)),
        (x + int(w * 0.26), y + int(h * 0.56)),
        (x + int(w * 0.42), y + int(h * 0.40)),
        (x + int(w * 0.72), y + int(h * 0.80)),
        (x + int(w * 0.90), y + int(h * 0.88)),
    ]
    s_pts = [(px + 2, py + 3) for px, py in pts]
    d.line(s_pts, fill=(0, 0, 0, 150), width=11, joint="curve")
    d.line(pts, fill=(220, 28, 36, 235), width=8, joint="curve")
    ex, ey = pts[-1]
    d.polygon([(ex + 10, ey + 4), (ex - 20, ey - 14), (ex - 12, ey + 14)], fill=(220, 28, 36, 245))
    base_img.paste(overlay, (0, 0), overlay)

def draw_masthead(draw, W, text):
    mh_h = 56
    draw.rectangle([0, 0, W, mh_h], fill=NAVY)
    draw.line([(24, 23), (430, 23)], fill=GOLD, width=2)
    draw.line([(24, 33), (430, 33)], fill=GOLD, width=2)
    draw.line([(850, 23), (W - 24, 23)], fill=GOLD, width=2)
    draw.line([(850, 33), (W - 24, 33)], fill=GOLD, width=2)
    draw_fitted_text(draw, text, 435, 12, 410, "song_bold", 28, (242, 228, 190), align="center")
    return mh_h

def render_split(cfg):
    W, H = 1280, 720
    canvas = make_paper_texture(W, H, CREAM)
    draw = ImageDraw.Draw(canvas)

    mh_h = draw_masthead(draw, W, cfg["masthead"])
    draw.rectangle([16, mh_h + 12, W - 16, H - 16], outline=(190, 180, 160), width=2)

    split_x = 768
    draw.line([(split_x, mh_h + 16), (split_x, H - 20)], fill=GOLD, width=4)

    lx = 32
    lw = split_x - lx - 18
    draw_rotated_stamp(canvas, cfg["left_stamp"], (lx + 115, mh_h + 62), angle=7, font_size=34, filled=False)
    if cfg.get("left_kicker"):
        draw_fitted_text(draw, cfg["left_kicker"], lx + 238, mh_h + 44, lw - 240, "hk_semi", 28, (90, 82, 72), align="left")
    draw_fitted_text(draw, cfg["left_title"], lx, mh_h + 108, lw, "heavy", 76, INK, align="left")
    draw_fitted_text(draw, cfg["left_big_num"], lx, mh_h + 196, lw, "heavy", 112, RED, align="left")

    bar_y = mh_h + 318
    bar_h = 56
    draw.rectangle([lx, bar_y, lx + lw, bar_y + bar_h], fill=NAVY)
    draw.rectangle([lx, bar_y, lx + 10, bar_y + bar_h], fill=RED)
    draw_fitted_text(draw, cfg["left_subbar"], lx + 20, bar_y + 10, lw - 32, "demi", 36, WHITE, align="left")

    photo_y = bar_y + bar_h + 16
    photo_h = (H - 28) - photo_y
    left_photos = cfg["left_photos"]
    if len(left_photos) == 2:
        gap = 12
        pw1 = int((lw - gap) * 0.56)
        pw2 = lw - gap - pw1
        canvas.paste(fit_crop(left_photos[0]["path"], pw1, photo_h, left_photos[0].get("crop")), (lx, photo_y))
        canvas.paste(fit_crop(left_photos[1]["path"], pw2, photo_h, left_photos[1].get("crop")), (lx + pw1 + gap, photo_y))
        draw.rectangle([lx, photo_y, lx + pw1, photo_y + photo_h], outline=NAVY, width=3)
        draw.rectangle([lx + pw1 + gap, photo_y, lx + lw, photo_y + photo_h], outline=NAVY, width=3)
        if cfg.get("show_crash_arrow", True):
            draw_crash_arrow(canvas, lx, photo_y + 20, pw1, photo_h - 30)
        draw = ImageDraw.Draw(canvas)
        if left_photos[0].get("caption"):
            draw_photo_caption_tag(draw, lx + 6, photo_y + photo_h - 34, left_photos[0]["caption"])
        if left_photos[1].get("caption"):
            draw_photo_caption_tag(draw, lx + pw1 + gap + 6, photo_y + photo_h - 34, left_photos[1]["caption"])
    else:
        canvas.paste(fit_crop(left_photos[0]["path"], lw, photo_h, left_photos[0].get("crop")), (lx, photo_y))
        draw.rectangle([lx, photo_y, lx + lw, photo_y + photo_h], outline=NAVY, width=3)
        if cfg.get("show_crash_arrow", True):
            draw_crash_arrow(canvas, lx, photo_y + 20, lw // 2, photo_h - 30)
        draw = ImageDraw.Draw(canvas)
        if left_photos[0].get("caption"):
            draw_photo_caption_tag(draw, lx + 8, photo_y + photo_h - 36, left_photos[0]["caption"])

    rx = split_x + 14
    rw = (W - 24) - rx
    ry = mh_h + 18
    rh = (H - 24) - ry
    draw.rectangle([rx, ry, rx + rw, ry + rh], fill=NAVY)
    draw.rectangle([rx + 6, ry + 6, rx + rw - 6, ry + rh - 6], outline=GOLD, width=2)

    pad = 18
    inner_x = rx + pad
    inner_w = rw - pad * 2

    rp1_h = 200
    canvas.paste(fit_crop(cfg["right_top_photo"]["path"], inner_w, rp1_h, cfg["right_top_photo"].get("crop"), sat=0.78, contrast=1.12), (inner_x, ry + pad))
    draw.rectangle([inner_x, ry + pad, inner_x + inner_w, ry + pad + rp1_h], outline=WHITE, width=2)
    if cfg["right_top_photo"].get("caption"):
        draw_photo_caption_tag(draw, inner_x + 6, ry + pad + 6, cfg["right_top_photo"]["caption"])
    draw_rotated_stamp(canvas, cfg["right_badge"], (inner_x + inner_w - 92, ry + pad + rp1_h - 24), angle=-5, border_color=RED, font_size=28, filled=True)
    draw = ImageDraw.Draw(canvas)

    ty = ry + pad + rp1_h + 18
    draw_fitted_text(draw, cfg["right_line1"], inner_x, ty, inner_w, "heavy", 52, WHITE, align="center")
    ty2 = ty + 62
    _, th2, _ = draw_fitted_text(draw, cfg["right_line2"], inner_x, ty2, inner_w, "heavy", 86, AMBER, align="center")
    ul_y = ty2 + th2 + 10
    draw.rectangle([inner_x + 28, ul_y, inner_x + inner_w - 28, ul_y + 8], fill=RED)

    if cfg.get("right_bottom_photo"):
        bp_y = ul_y + 18
        strip_h = 54
        bp_h = (ry + rh - pad - strip_h - 6) - bp_y
        if bp_h >= 75:
            canvas.paste(fit_crop(cfg["right_bottom_photo"]["path"], inner_w, bp_h, cfg["right_bottom_photo"].get("crop"), contrast=1.10), (inner_x, bp_y))
            draw.rectangle([inner_x, bp_y, inner_x + inner_w, bp_y + bp_h], outline=WHITE, width=2)
            strip_y = bp_y + bp_h + 6
        else:
            strip_y = ry + rh - pad - strip_h
        draw.rectangle([inner_x, strip_y, inner_x + inner_w, strip_y + strip_h], fill=CREAM, outline=GOLD, width=2)
        draw_fitted_text(draw, cfg["right_footer"], inner_x + 10, strip_y + 10, inner_w - 20, "heavy", 32, INK, align="center")
    elif cfg.get("right_footer"):
        strip_h = 64
        strip_y = ry + rh - pad - strip_h
        draw.rectangle([inner_x, strip_y, inner_x + inner_w, strip_y + strip_h], fill=CREAM, outline=GOLD, width=2)
        draw_fitted_text(draw, cfg["right_footer"], inner_x + 12, strip_y + 14, inner_w - 24, "heavy", 34, INK, align="center")

    return canvas

def render_single(cfg):
    W, H = 1280, 720
    canvas = make_paper_texture(W, H, CREAM)
    draw = ImageDraw.Draw(canvas)

    mh_h = draw_masthead(draw, W, cfg["masthead"])

    px0, py0 = 24, mh_h + 14
    pw_total = W - 48
    ph = 236
    photos = cfg["photos"][:3]
    n = len(photos)
    gap = 12
    each_w = (pw_total - gap * (n - 1)) // n
    for i, ph_item in enumerate(photos):
        x = px0 + i * (each_w + gap)
        im = fit_crop(ph_item["path"], each_w, ph, ph_item.get("crop"), contrast=1.09, sat=0.95)
        canvas.paste(im, (x, py0))
        draw.rectangle([x, py0, x + each_w, py0 + ph], outline=NAVY, width=3)
        if ph_item.get("caption"):
            draw_photo_caption_tag(draw, x + 6, py0 + ph - 34, ph_item["caption"])
    if cfg.get("show_crash_arrow", False):
        draw_crash_arrow(canvas, px0, py0 + 18, each_w, ph - 28)
    if cfg.get("stamp"):
        draw_rotated_stamp(canvas, cfg["stamp"], (px0 + 114, py0 + 46), angle=7, border_color=RED, font_size=32, filled=True)
    draw = ImageDraw.Draw(canvas)

    hy = py0 + ph + 14
    draw_fitted_text(draw, cfg["headline"], 28, hy, W - 56, "heavy", 88, INK, align="center")

    sub_y = hy + 98
    sub_h = 54
    draw.rectangle([24, sub_y, W - 24, sub_y + sub_h], fill=RED)
    draw_fitted_text(draw, cfg["sub_banner"], 36, sub_y + 8, W - 72, "heavy", 38, WHITE, align="center")

    by = sub_y + sub_h + 12
    draw.rectangle([24, by, W - 24, H - 14], fill=NAVY)
    draw.rectangle([30, by + 6, W - 30, H - 20], outline=GOLD, width=2)

    pills = cfg.get("pills", [])[:3]
    if pills:
        card_gap = 18
        inner_x = 46
        inner_w = W - 92
        cw = (inner_w - card_gap * (len(pills) - 1)) // len(pills)
        cy = by + 18
        ch = 104
        for i, pill in enumerate(pills):
            cx = inner_x + i * (cw + card_gap)
            draw.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=8, fill=CREAM, outline=GOLD, width=3)
            draw_fitted_text(draw, pill["label"], cx + 10, cy + 12, cw - 20, "hk_semi", 26, (75, 70, 62), align="center")
            draw_fitted_text(draw, pill["value"], cx + 10, cy + 44, cw - 20, "heavy", 46, RED if pill.get("highlight", True) else NAVY, align="center")
        q_y = cy + ch + 14
    else:
        q_y = by + 34

    draw_fitted_text(draw, cfg["bottom_hook"], 42, q_y, W - 84, "heavy", 76, AMBER, align="center")
    return canvas

def render(cfg):
    mode = cfg.get("mode", "split")
    canvas = render_single(cfg) if mode == "single" else render_split(cfg)
    out_path = cfg["output"]
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    canvas.save(out_path, quality=94, optimize=True)
    print(f"Saved cover ({mode}): {out_path}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", required=True, help="Path to JSON config file")
    args = ap.parse_args()
    with open(args.config, encoding="utf-8") as f:
        cfg = json.load(f)
    render(cfg)
