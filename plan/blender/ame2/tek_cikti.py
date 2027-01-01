"""Yalniz bir binayi cikarir (blender -b --python tek_cikti.py -- kule_e): cikti.py'nin ayni yolu; olcu dosyasina o binanin satirini ekler."""
import sys, os, json
ad = sys.argv[sys.argv.index("--") + 1]; U = os.path.dirname(os.path.abspath(__file__)); p = os.path.join(U, "cikti.py"); s = open(p, encoding="utf8").read(); i = s.index("for ad, f in list(B.items()):"); j = s.index("\nt = re.sub(", i)
sys.argv = [p]; G = {"__file__": p, "__name__": "__main__"}; exec(compile(s[:i] + "B = {%r: B[%r]}\n" % (ad, ad) + s[i:j], p, "exec"), G)
q = G["KOK"] + "data/world/sehir/ame_olcu.json"; o = json.load(open(q)); o["FP"].update(G["FP"]); o["YUK"].update(G["YUK"]); o["DAM"].update({"am_" + k: v for k, v in G["DAM"].items() if k == ad}); json.dump(o, open(q, "w")); print("TEK_OK", G["FP"], G["YUK"])
