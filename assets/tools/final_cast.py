"""Final hand-drawn cast: cut the artist's exports into runtime sprites.

The pixel cast is a placeholder set. This module replaces whichever characters
have final art in ``assets/final/<id>.png`` and derives the frames the engine
asks for (stand, idle, four walk frames, shadow, swim) plus a dialogue bust.

Sources are normalised once by ``normalise_sources`` and then live in
``assets/final`` at 192x288 with the feet on the canvas bottom, so the build is
reproducible without the artist's original 2048px exports.
"""
import os

from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FINAL = os.path.join(ROOT, "assets/final")

# Which export belongs to which cast id, from the character sheet in
# SCRIPT RES.pdf (line: "River - Brown haired ... blue top", "Kenny - Kelp
# crab", "Seahorse guards - have helmets and spears", "Angel fish- white
# aristocrat suite", "Stone fish- Parang tambay", "Jack/Jill - bill fish",
# "Queen - spikyy", "Sea angler #1-4").
SOURCE_OF = {
    "river": "Untitled304_20261123191213.png",
    "nadia": "Untitled304_20261123191540.png",
    "kenny": "Untitled304_20261126205346.png",
    "queen_crab": "Untitled304_20261124210046.png",
    "guard_a": "Untitled304_20261126212541.png",
    "guard_b": "Untitled304_20261126212541.png",
    "angelfish": "Untitled304_20261118200135.png",
    "stonefish": "Untitled304_20261118224637.png",
    "jack": "Untitled304_20261118220953.png",
    "jill": "Untitled304_20261118212716.png",
    "angler_a": "Untitled304_20261114184940.png",
    "angler_b": "Untitled304_20261115230312.png",
    "angler_c": "Untitled304_20261117221359.png",
}

MIRRORED = {"guard_b"}

# Characters that are not person-sized keep their true proportions inside the
# same 288 px canvas, so the engine still scales everyone by one factor.
HEIGHT_FACTOR = {"kenny": 0.62, "nadia": 0.76}

# Sprite canvas: 2:3, four times the 48x72 the engine draws, so a linear
# downscale keeps the painting smooth.
W, H = 192, 288
PORTRAIT = 192


def _shrink(im, w, h):
    """Big LANCZOS downscale through Pillow's premultiplied mode, so the
    transparent edge does not grow a dark fringe."""
    return _fit(im.convert("RGBa"), w, h).convert("RGBA")


def _fit(im, w, h):
    """Contain-fit keeping aspect, feet on the bottom, centred horizontally."""
    scale = min(w / im.width, h / im.height)
    nw, nh = max(1, round(im.width * scale)), max(1, round(im.height * scale))
    return im.resize((nw, nh), Image.LANCZOS)


def normalise_sources(incoming, out_dir=FINAL):
    """One-off: trim each export and give every figure the same height.

    Height is the shared measure, not the bounding box: a character with wide
    arms or a long bill would otherwise be shrunk by its width and stand a head
    shorter than the rest. Wide poses get a wider canvas instead, and the
    engine scales by canvas height, so everyone lands the same size.
    """
    os.makedirs(out_dir, exist_ok=True)
    for cid, src in sorted(SOURCE_OF.items()):
        im = Image.open(os.path.join(incoming, src)).convert("RGBA")
        im = im.crop(im.split()[3].getbbox())
        # feet on the canvas bottom, figure scaled by its own height factor
        target_h = (H - 4) * HEIGHT_FACTOR.get(cid, 1.0)
        scale = target_h / im.height
        nw = max(1, round(im.width * scale))
        im = _shrink(im, nw, int(target_h))
        cw = max(W, im.width + 6)
        canvas = Image.new("RGBA", (cw, H), (0, 0, 0, 0))
        canvas.paste(im, ((cw - im.width) // 2, H - im.height), im)
        canvas.save(os.path.join(out_dir, f"{cid}.png"))


def _frame(base, dy=0, lean=0.0, squash=1.0):
    """One animation frame: planted feet, optional lean and vertical squash."""
    h = round(base.height * squash)
    im = base.resize((base.width, h), Image.LANCZOS)
    if lean:
        im = im.rotate(lean, resample=Image.BICUBIC, expand=False)
    out = Image.new("RGBA", base.size, (0, 0, 0, 0))
    w = im.width
    out.paste(im, ((base.width - w) // 2, base.height - h + dy), im)
    return out


def _shadow(size):
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    sw, sh = int(size[0] * 0.95), max(8, int(size[1] * 0.09))
    oval = Image.new("L", (sw, sh), 0)
    from PIL import ImageDraw
    ImageDraw.Draw(oval).ellipse((0, 0, sw - 1, sh - 1), fill=190)
    oval = oval.filter(ImageFilter.GaussianBlur(max(2, sh // 3)))
    shadow = Image.new("RGBA", (sw, sh), (16, 8, 20, 0))
    shadow.putalpha(oval)
    im.paste(shadow, ((size[0] - sw) // 2, size[1] - sh), shadow)
    return im


def _bust(base, size=PORTRAIT):
    """Head-and-shoulders crop for the dialogue box."""
    w, h = base.size
    top = base.crop((0, 0, w, int(h * 0.46))).split()[3].getbbox()
    if not top:
        return base.resize((size, size), Image.LANCZOS)
    x0, y0, x1, y1 = top
    side = max(x1 - x0, y1 - y0)
    cx = (x0 + x1) // 2
    box = (cx - side // 2, max(0, y0 - side // 12), cx + side // 2, y0 + side)
    box = (box[0], box[1], box[2], min(h, box[3]))
    crop = base.crop(box)
    square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    square.paste(crop, ((side - crop.width) // 2, 0), crop)
    return square.resize((size, size), Image.LANCZOS)


def _tint(im, factor, bias):
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            px[x, y] = (
                max(0, min(255, int(r * factor[0] + bias[0]))),
                max(0, min(255, int(g * factor[1] + bias[1]))),
                max(0, min(255, int(b * factor[2] + bias[2]))),
                a,
            )
    return im


# Expression variants share the base portrait with a colour shift, so the
# dialogue box keeps one look even before every pose is drawn.
VARIANTS = {
    "nadia_sick": ((0.86, 0.90, 0.96), (10, 8, 12)),
    "nadia_cured": ((1.10, 1.06, 1.02), (6, 4, 0)),
    "kenny_happy": ((1.10, 1.06, 0.98), (8, 4, 0)),
    "kenny_worried": ((0.90, 0.94, 1.02), (0, 2, 8)),
    "queen_crab_fuming": ((1.14, 0.88, 0.90), (14, 0, 0)),
    "river_shocked": ((0.92, 0.98, 1.08), (4, 6, 12)),
    "jill_shocked": ((0.92, 0.98, 1.08), (4, 6, 12)),
}
VARIANT_BASE = {
    "nadia_sick": "nadia",
    "nadia_cured": "nadia",
    "kenny_happy": "kenny",
    "kenny_worried": "kenny",
    "queen_crab_fuming": "queen_crab",
    "river_shocked": "river",
    "jill_shocked": "jill",
}


def generate(out_char, out_portrait):
    """Write sprite frames and portraits for every cast id with final art."""
    made = []
    for cid in sorted(SOURCE_OF):
        src = os.path.join(FINAL, f"{cid}.png")
        if not os.path.exists(src):
            continue
        base = Image.open(src).convert("RGBA")
        if cid in MIRRORED:
            base = base.transpose(Image.FLIP_LEFT_RIGHT)
        frames = {
            cid: base,
            f"{cid}_idle": _frame(base, dy=0, squash=0.995),
            f"{cid}_w1": _frame(base, dy=0, lean=1.2, squash=0.985),
            f"{cid}_w2": _frame(base, dy=-3, lean=0.0, squash=1.0),
            f"{cid}_w3": _frame(base, dy=-1, lean=-1.2, squash=0.985),
            f"{cid}_w4": _frame(base, dy=-2, lean=0.0, squash=0.99),
            f"{cid}_shadow": _shadow(base.size),
        }
        if cid == "river":
            for i, (dy, rot) in enumerate(((-2, 6), (-6, 10), (-3, 8), (0, 4)), start=1):
                frames[f"river_swim{i}"] = _frame(base, dy=dy, lean=rot)
        for name, im in frames.items():
            im.save(os.path.join(out_char, f"{name}.png"))
        made.append(cid)

    for key, base_id in sorted(VARIANT_BASE.items()):
        src = os.path.join(FINAL, f"{base_id}.png")
        if not os.path.exists(src):
            continue
        base = Image.open(src).convert("RGBA")
        if base_id in MIRRORED:
            base = base.transpose(Image.FLIP_LEFT_RIGHT)
        factor, bias = VARIANTS[key]
        _tint(_bust(base), factor, bias).save(os.path.join(out_portrait, f"{key}.png"))

    for cid in made:
        base = Image.open(os.path.join(FINAL, f"{cid}.png")).convert("RGBA")
        if cid in MIRRORED:
            base = base.transpose(Image.FLIP_LEFT_RIGHT)
        _bust(base).save(os.path.join(out_portrait, f"{cid}_normal.png"))

    _finish_placeholders(out_char, out_portrait)
    return made


def _finish_placeholders(out_char, out_portrait):
    """Give the characters still on placeholder art the same shadow shape and
    portrait canvas as the painted ones, so the two sets mix without a size
    jump. Their sprites keep their own pixels; only the extras are rebuilt."""
    for path in sorted(os.listdir(out_char)):
        if not path.endswith(".png") or "_" in path:
            continue
        cid = path[:-4]
        if cid in SOURCE_OF:
            continue
        size = Image.open(os.path.join(out_char, path)).size
        _shadow(size).save(os.path.join(out_char, f"{cid}_shadow.png"))

    for path in sorted(os.listdir(out_portrait)):
        if not path.endswith(".png"):
            continue
        p = os.path.join(out_portrait, path)
        im = Image.open(p).convert("RGBA")
        if im.width != PORTRAIT:
            im.resize((PORTRAIT, PORTRAIT), Image.NEAREST).save(p)


if __name__ == "__main__":
    import sys
    incoming = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "art-incoming")
    normalise_sources(incoming)
    print("normalised", len(SOURCE_OF), "sources into", FINAL)
