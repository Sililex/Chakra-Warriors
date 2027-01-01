"""Köy kit glb'lerini (_tmp/assets/glb/<köy>_*.glb) oyuna kopyalar: godot/assets/world_bl/<köy>/. Yeni / değişen dosyalar.
Kopyadan sonra Godot --import gerekir; .import dosyalarında generate_lods=false yapılır (yaprak / ayrıntı silinmesin)."""
import glob, os, shutil, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V = ["akatsuki", "suna", "kiri", "kumo", "iwa", "ame", "kusa", "taki", "oto", "yu", "shimo", "tani", "nami", "uzushio", "tetsu", "akatsuki", "int", "f"]
n = 0
for v in V:
    for src in glob.glob(os.path.join(ROOT, "_tmp", "assets", "glb", v + "_*.glb")):
        dst_dir = os.path.join(ROOT, "godot", "assets", "world_bl", "interiors" if v in ("int", "f") else "villages", v)
        os.makedirs(dst_dir, exist_ok=True)
        dst = os.path.join(dst_dir, os.path.basename(src))
        if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src):
            continue
        shutil.copy2(src, dst)
        n += 1
fix = 0
for imp in glob.glob(os.path.join(ROOT, "godot", "assets", "world_bl", "**", "*.glb.import"), recursive=True):
    b = open(imp, "rb").read()
    if b"generate_lods=true" in b:
        open(imp, "wb").write(b.replace(b"generate_lods=true", b"generate_lods=false"))
        fix += 1
print("kopyalandı", n, "lod kapatıldı", fix)
