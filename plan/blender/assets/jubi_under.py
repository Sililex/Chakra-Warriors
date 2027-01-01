"""Jubi alt yuz (gogus / karin) kontrol goruntuleri: dusuk acidan on, yan, 3/4.
blender -b --python plan/blender/assets/jubi_under.py -- <blend> <onek>     (render)
python plan/blender/assets/jubi_under.py compose                            (sayfa: jubi_v4_govde_alt.png)
"""
import os, sys, math
ROOT = r"D:\Naruto 3D Game"
OUT = os.path.join(ROOT, "_tmp", "jubi", "under")
VERS = os.environ.get("JU_VER", "v5")
SHOTS = os.path.join(ROOT, "Ekran görüntüleri", "2026-12-17", "jubi")
try:
    import bpy
    from mathutils import Vector as V
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import gedo_mazo as G
    import son_goku as SG
    import jubi as J
    HAVE = True
except ImportError:
    HAVE = False


def render(blend, tag):
    bpy.ops.wm.open_mainfile(filepath=blend)
    arm = bpy.data.objects["Jubi_rig"]
    J.set_action(arm, "idle", 0)
    J.toonify()
    sc, co = G.render_setup()
    SG.matte_ground()
    g = bpy.data.objects.get("_ground")
    if g:
        g.scale = (30, 30, 1)
    sc.render.resolution_x, sc.render.resolution_y = 960, 720
    sc.eevee.taa_render_samples = 8
    sc.camera.data.clip_end = 5000
    os.makedirs(OUT, exist_ok=True)
    body = bpy.data.objects["Jubi_body"]
    zs = [v.co.z for v in body.data.vertices]
    H = max(zs)
    tz = H * 0.35
    d = H * 2.2
    for nm, loc in (("on_alt", (0, d, 2.0)), ("yan_alt", (d, 4, 2.0)), ("uc4_alt", (-0.7 * d, 0.7 * d, 2.0)), ("on", (0, d, tz * 1.2))):
        G.shoot(sc, co, os.path.join(OUT, "%s_%s.png" % (tag, nm)), loc, (0, 0, tz), 35)
    print("UNDER_OK", tag)


def compose():
    from PIL import Image, ImageDraw
    REF = os.path.join(ROOT, "refs", "bijuu", "jubi")
    refs = [("wiki", "Ten-Tails__Juubi_NXB.png"), ("wiki", "Ten-Tails__Ten-Tails_emerges.png"), ("wiki", "Ten-Tails__Juubi_revived.png"),
            ("forms", "Ten-Tails__Juubi_NXB_3rd_form.png")]
    W, Hh = 480, 360
    rows = [("REF", None)] + [(t, t) for t in ("main", "form3") if os.path.exists(os.path.join(OUT, "%s_on.png" % t))]
    sh = Image.new("RGB", (W * 4, (Hh + 22) * len(rows)), (16, 16, 16)); d = ImageDraw.Draw(sh)

    def fit(p):
        im = Image.open(p).convert("RGB"); im.thumbnail((W, Hh))
        bg = Image.new("RGB", (W, Hh), (30, 30, 30)); bg.paste(im, ((W - im.width) // 2, (Hh - im.height) // 2)); return bg
    for c, (sub, f) in enumerate(refs):
        p = os.path.join(REF, sub, f)
        if os.path.exists(p):
            sh.paste(fit(p), (c * W, 22))
        d.text((c * W + 4, 4), "KAYNAK: " + f, fill=(255, 255, 0))
    for r, (lab, tag) in enumerate(rows[1:], start=1):
        for c, v in enumerate(("on", "on_alt", "yan_alt", "uc4_alt")):
            y = r * (Hh + 22)
            sh.paste(fit(os.path.join(OUT, "%s_%s.png" % (tag, v))), (c * W, y + 22))
            d.text((c * W + 4, y + 4), "MODEL %s %s: %s (agiz alti tek surekli govde, yuvarlak lob / bant yok)" % (tag, VERS, v), fill=(255, 255, 255))
    os.makedirs(SHOTS, exist_ok=True)
    sh.save(os.path.join(SHOTS, "jubi_%s_govde_alt.png" % VERS)); print("SHEET", VERS)


if __name__ == "__main__":
    if not HAVE:
        compose()
    else:
        a = sys.argv[sys.argv.index("--") + 1:]
        render(a[0], a[1])
