# TAİJUTSU TARZLARI ÜRETİCİSİ (2026-12-09): her dövüş tarzı = animedeki karakterin silahsız dövüşü (denk gelen yoksa kendi tasarımım),
# jutsu yok. Hareketler ACCAD Male2 Martial Arts kayıtlarından ölçülür (tokeys.py -> BodyMech anahtarı), tarzın gövde kuralı uygulanır,
# godot/data/anim/tai_<tarz>_<n>.json + godot/data/anim/tai_styles.json (oyun: combat/tai_styles.gd) yazılır.
# python mkstyles.py [tarz1,tarz2,...]   (boş: hepsi)   — sonra oyunda: tbm.gd MEAS + hitfix.py (gerçek iskeletle vuruş anı)
import json, math, os, subprocess, sys
VP = "D:/Naruto 3D Game/_tmp/vp"
AN = "D:/Naruto 3D Game/godot/data/anim"

# kayıt kütüphanesi: ad -> (kaynak, vuran uzuv, vuruş sn, toplam sn, yön, ek argümanlar, TR adı, EN adı, tür)
CL = {
	"jab": ("jab", "wriL", 0.10, 0.28, "feet", "--f0 70 --f1 136", "öndeki elle direkt", "a lead straight", "p"),
	"cross": ("cross", "wriR", 0.12, 0.34, "feet", "", "arka elle direkt", "a rear straight", "p"),
	"hook": ("hook", "wriL", 0.14, 0.38, "feet", "--f0 88 --f1 190", "kroşe", "a hook", "p"),
	"upper": ("upper", "wriR", 0.15, 0.40, "feet", "--f0 59 --f1 215", "aparkat", "an uppercut", "p"),
	"bhook": ("bhook", "wriR", 0.13, 0.36, "feet", "--f0 110 --f1 290", "gövdeye kroşe", "a body hook", "p"),
	"backfist": ("bfr", "wriL", 0.10, 0.28, "feet", "", "ters yumruk", "a backfist", "p"),
	"bodyjab": ("bjl", "wriR", 0.11, 0.32, "hit", "", "karına saplama", "a thrust to the gut", "p"),
	"bodyhook": ("bhr", "wriL", 0.13, 0.36, "feet", "", "alçak kroşe", "a low hook", "p"),
	"front": ("front", "ankL", 0.18, 0.42, "feet", "--f0 40 --f1 150 --hitf 90", "ön tekme", "a front kick", "k"),
	"push": ("push", "ankL", 0.25, 0.55, "feet", "--f0 0 --f1 193", "itme tekmesi", "a push kick", "k"),
	"rh": ("rh8", "ankR", 0.24, 0.55, "feet", "--f0 0 --f1 200", "döner tekme", "a roundhouse kick", "k"),
	"rhhigh": ("rll", "ankR", 0.24, 0.55, "hit", "--hitf 97", "yüksek döner tekme", "a high roundhouse", "k"),
	"rhbody": ("rbr", "ankL", 0.22, 0.50, "hit", "", "böğre tekme", "a kick to the ribs", "k"),
	"rhbodyR": ("rbl", "ankR", 0.22, 0.52, "hit", "--hitf 82", "arka bacakla böğre tekme", "a rear-leg body kick", "k"),
	"side": ("side2", "ankR", 0.24, 0.52, "hit", "", "yan tekme", "a side kick", "k"),
	"sideL": ("skr", "ankL", 0.22, 0.50, "hit", "", "öndeki bacakla yan tekme", "a lead side kick", "k"),
	"back": ("bk5", "ankL", 0.26, 0.58, "feet", "", "geri tekme", "a back kick", "k"),
	"spinback": ("sbk", "ankR", 0.30, 0.62, "feet", "--f0 22 --f1 240", "dönerek geri tekme", "a spinning back kick", "k"),
	"axe": ("axe", "ankL", 0.30, 0.62, "feet", "--f0 137 --f1 327 --hitf 229", "topuk inişi", "a heel drop", "k"),
	"crescent": ("cres13", "ankL", 0.22, 0.50, "hit", "--hitf 113", "yay çizen tekme", "a crescent kick", "k"),
	"spincres": ("rsc19", "ankR", 0.28, 0.62, "hit", "--hitf 122", "dönerek kamçı tekme", "a spinning whip kick", "k"),
	"spincresL": ("rsc20", "ankL", 0.26, 0.55, "hit", "--f0 41 --f1 170 --hitf 113", "geri dönerek yarım ay tekme", "a spinning half-moon kick", "k"),
	"capo": ("capo", "ankR", 0.26, 0.62, "hit", "--hitf 91", "akrobatik tekme", "an acrobatic kick", "k"),
	"double": ("dbl", "ankL", 0.30, 0.62, "feet", "--f0 50 --f1 290 --hitf 156", "aynı bacakla çift tekme", "a double kick", "k"),
	"rhl": ("rhl10", "ankR", 0.26, 0.60, "hit", "--f0 30 --f1 175 --hitf 104", "güçlü yüksek tekme", "a powerful high kick", "k"),
	"sweep": ("capo", "ankR", 0.22, 0.50, "feet", "--f0 26 --f1 188 --hitf 91", "alçak süpürme", "a low sweep", "s"),
}

# gövde kuralları (anahtar sonrası): her biri anahtar listesini değiştirir; zarf uçlarda 0 (zincir temiz)
def _env(t, L):
	return math.sin(math.pi * min(1.0, max(0.0, t / L)))
def r_snake(d, k, t, L):
	e = _env(t, L); ph = 2 * math.pi * 1.25 * t / L
	k["hip"][1] -= 0.07; k["cy"] = k.get("cy", 0) + 12 * e * math.sin(ph); k["rl"] = k.get("rl", 0) + 9 * e * math.sin(ph - 0.9)
	k["ln"] = k.get("ln", 0) + 6 * e * math.sin(ph - 1.8) + 5 * e; k["hdy"] = k.get("hdy", 0) - 8 * e * math.sin(ph)
def r_low(d, k, t, L):
	e = _env(t, L); k["hip"][1] -= 0.06 + 0.04 * e; k["ln"] = k.get("ln", 0) + 8 * e; k["hdp"] = k.get("hdp", 0) - 6 * e
def r_heavy(d, k, t, L):
	e = _env(t, L); k["hip"][1] -= 0.04 * e; k["ln"] = k.get("ln", 0) + 5 * e
	for f in ("lf", "rf"):
		if f in k: k[f][0] *= 1.12
def r_wide(d, k, t, L):
	k["lf"][0] += 0.05; k["rf"][0] -= 0.05; k["hip"][1] -= 0.04
def r_upright(d, k, t, L):
	e = _env(t, L); k["ln"] = k.get("ln", 0) - 4 * e; k["hdp"] = k.get("hdp", 0) + 3 * e
def r_bounce(d, k, t, L):
	k["hip"][1] += 0.015 * math.sin(2 * math.pi * 3 * t / L) * _env(t, L)
def r_feral(d, k, t, L):
	r_low(d, k, t, L); e = _env(t, L); k["cy"] = k.get("cy", 0) + 6 * e * math.sin(2 * math.pi * t / L)
def r_sweep(d, k, t, L):
	# alçak süpürme (Konoha Reppū kuralı, lowkick.py): kalça çöker, tekme bileği yere iner, gövde dik
	th = d["hit"]
	ss = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (x - a) / max(1e-6, b - a))))
	w = ss(0, th * 0.8, t) * (1 - ss(th + 0.08, L - 0.06, t))
	k["hip"][1] -= 0.36 * w; k["rf"][1] = k["rf"][1] * (1 - 0.88 * w)
	k["ln"] = k.get("ln", 0) * (1 - 0.8 * w) + 12 * w; k["pr"] = k.get("pr", 0) * (1 - 0.75 * w); k["rl"] = k.get("rl", 0) * (1 - 0.5 * w)
RULES = {"snake": r_snake, "low": r_low, "heavy": r_heavy, "wide": r_wide, "upright": r_upright, "bounce": r_bounce, "feral": r_feral}

# savaş duruşları (TaiStyles.stance): ölçülmüş sekmenin üstüne gövde / el yerleşimi; hands = duruştaki el şekli
P = {
	"boxer": {},
	"heavy": {"hip": -0.07, "ln": 6, "wide": 0.06, "lh": {"c": [0.09, 0.24, 0.28]}, "rh": {"c": [-0.11, 0.22, 0.2]}},
	"kabuki": {"hip": -0.1, "ln": 4, "wide": 0.08, "hy": 8, "cy": 20, "hdy": -22, "lh": {"r": [0.05, 0.05, 1.0], "e": 0.86, "em": [0.6, -0.75, 0.1]}, "rh": {"c": [-0.26, 0.42, -0.06]},
		"hands": {"open": {"Left": [0, 0.85, 0.5]}, "fist": {"Right": 0.6}}},
	"palm": {"hip": -0.06, "ln": 4, "hy": 6, "cy": 10, "hdy": -10, "lh": {"r": [0.06, 0.12, 1.0], "e": 0.9, "em": [0.6, -0.75, 0.1]}, "rh": {"c": [-0.06, 0.16, 0.22]},
		"hands": {"open": {"Left": [0, 0.9, 0.44], "Right": [0, 0.6, 0.8]}}},
	"feral": {"hip": -0.13, "ln": 18, "hdp": -14, "lh": {"r": [0.22, -0.3, 1.0], "e": 0.8}, "rh": {"r": [-0.22, -0.36, 1.0], "e": 0.72},
		"sway": [5, 3, 0.01], "hands": {"open": {"Left": [0, -0.2, 1], "Right": [0, -0.2, 1]}, "fist": {"Left": 0.3, "Right": 0.3}}},
	"upright": {"hip": 0.02, "ln": -3, "lh": {"c": [0.1, 0.06, 0.24]}, "rh": {"c": [-0.12, 0.0, 0.15]}, "hands": {"fist": {"Left": 0.6, "Right": 0.6}}},
	"minimal": {"hip": 0.02, "ln": -2, "hy": 10, "cy": 18, "hdy": -18, "lh": {"c": [0.17, -0.22, 0.02]}, "rh": {"c": [-0.17, -0.22, 0.02]}, "hands": {"fist": {"Left": 0.4, "Right": 0.4}}},
	"onehand": {"hip": -0.04, "lh": {"r": [0.1, 0.02, 1.0], "e": 0.8, "em": [0.6, -0.75, 0.1]}, "rh": {"c": [-0.08, 0.21, 0.17]},
		"hands": {"open": {"Left": [0, 0.5, 0.86]}, "fist": {"Right": 1}}},
	"bounce": {"hip": -0.03, "sway": [3, 2, 0.02], "lh": {"c": [0.07, 0.24, 0.3]}, "rh": {"c": [-0.09, 0.2, 0.2]}},
	"lean": {"hip": -0.06, "ln": 12, "wide": 0.04, "lh": {"c": [0.12, 0.12, 0.3]}, "rh": {"c": [-0.14, 0.1, 0.22]}},
	"graceful": {"hip": -0.02, "ln": -2, "hy": 6, "cy": 14, "hdy": -14, "lh": {"r": [0.22, -0.42, 1.0], "e": 0.9}, "rh": {"r": [-0.3, 0.5, 0.45], "e": 0.75},
		"sway": [4, 2, 0.0], "hands": {"open": {"Left": [0, 0.3, 0.95], "Right": [0, 0.6, 0.8]}}},
	"claw": {"hip": -0.07, "ln": 10, "lh": {"r": [0.16, 0.05, 1.0], "e": 0.82}, "rh": {"c": [-0.1, 0.18, 0.24]},
		"sway": [4, 3, 0.01], "hands": {"open": {"Left": [0, 0.2, 1], "Right": [0, 0.2, 1]}, "fist": {"Left": 0.35, "Right": 0.35}}},
}
# BİTİRİŞ (son vuruş). fd: düz vuruş olsa da yere düşürür (Fighter / Player darbe kuralı)
FIN = {
	"ucur": {"knock": 12.0, "launch": 8.0, "heavy": True, "fd": True},     # havaya kaldırıp uzağa atar
	"ser": {"knock": 3.0, "launch": 3.0, "heavy": True, "down": True},     # olduğu yere çakar
	"savur": {"knock": 17.0, "launch": 3.0, "heavy": True, "fd": True},    # yerden yatay savurur
	"biç": {"knock": 2.0, "launch": 4.0, "heavy": True, "fd": True},       # ayağını yerden keser, yanına düşer
	"sersem": {"knock": 1.0, "stun": 1.1, "heavy": True},                  # ayakta bırakır, sersemletir
}
# TEMELLER (kullanıcı 2026-12-24: "hepsinin farklı olması lazım"): tempo çarpanı, hasar yoğunluğu, ara vuruşların itişi / sersemletmesi
B = {
	"seri": {"tempo": 0.8, "yogun": 1.0, "mid": {"knock": 0.6}},
	"agir": {"tempo": 1.35, "yogun": 1.12, "mid": {"knock": 5.0, "stun": 0.35}},
	"tekme": {"tempo": 1.0, "yogun": 1.0, "mid": {"knock": 2.5}},
	"gures": {"tempo": 1.12, "yogun": 1.05, "mid": {"knock": 0.8, "stun": 0.25}},
	"karsi": {"tempo": 0.92, "yogun": 1.0, "mid": {"knock": 1.5}},
}
# TARZLAR — kendi tasarımımız, belli bir kişinin dövüşü değil. tarz: temel, duruş, gövde kuralları, tempo, el, ses, bitiriş, hareketler (3-9)
S = {
	# seri el
	"juken": ("seri", "palm", ["upright"], 0.95, -1.0, "punch", "sersem", "jab bodyjab jab cross bodyhook bodyjab jab cross bodyjab"),
	"sarutobi": ("seri", "boxer", [], 1.0, 1.0, "punch", "savur", "jab jab cross hook bodyhook upper cross"),
	"jinsoku": ("seri", "bounce", ["bounce"], 0.85, 1.0, "punch", "ucur", "jab cross jab cross bodyjab backfist hook bodyhook upper"),
	"inuzuka": ("seri", "feral", ["feral"], 0.95, -0.6, "punch", "biç", "bodyhook hook bodyhook backfist bhook hook sweep"),
	"kamizuru": ("seri", "claw", ["low"], 1.0, -0.6, "punch", "sersem", "bodyjab bodyjab hook bodyjab backfist bodyjab"),
	"uzumaki": ("seri", "bounce", ["bounce"], 1.05, 1.0, "punch", "ucur", "cross jab hook cross bhook jab upper"),
	"iburi": ("seri", "upright", ["upright"], 1.0, 0.6, "punch", "savur", "backfist bodyjab backfist cross front push"),
	"jin_matatabi": ("seri", "claw", ["feral"], 0.92, -0.6, "punch", "ucur", "backfist bodyhook backfist hook bodyhook crescent spincresL capo"),
	"jin_kurama": ("seri", "lean", ["low"], 1.05, -0.6, "hit_heavy", "savur", "hook bhook hook upper hook cross bhook push"),
	"kil": ("seri", "bounce", [], 1.05, 1.0, "punch", "biç", "jab cross jab front jab sweep"),
	"yilan_": None,
	# ağır
	"akimichi": ("agir", "heavy", ["heavy", "wide"], 1.05, 1.0, "hit_heavy", "savur", "bodyhook cross push"),
	"tip": ("agir", "boxer", ["heavy"], 1.0, 1.0, "hit_heavy", "ser", "cross upper axe"),
	"jugo": ("agir", "lean", ["heavy", "low"], 1.05, 1.0, "hit_heavy", "ucur", "hook bhook hook upper"),
	"kakuzu": ("agir", "upright", ["heavy"], 1.0, 1.0, "hit_heavy", "savur", "cross cross side back"),
	"koton": ("agir", "heavy", ["heavy", "wide"], 1.12, 1.0, "hit_heavy", "ser", "push bhook axe"),
	"senju": ("agir", "kabuki", ["wide"], 0.95, -1.0, "hit_heavy", "savur", "cross bodyhook front cross push"),
	"yoton": ("agir", "lean", ["heavy"], 1.0, 1.0, "hit_heavy", "ser", "hook cross upper axe"),
	"jin_shukaku": ("agir", "lean", ["heavy", "low"], 1.08, -0.6, "hit_heavy", "ser", "bhook push hook axe"),
	"jin_son_goku": ("agir", "heavy", ["heavy"], 1.0, 1.0, "hit_heavy", "ucur", "upper cross bhook rh upper"),
	"jin_gyuki": ("agir", "heavy", ["heavy", "wide"], 0.95, 1.0, "hit_heavy", "savur", "hook rh cross spinback"),
	"sakin": ("agir", "upright", ["upright", "heavy"], 1.05, -1.0, "hit_heavy", "savur", "bhook side push"),
	"satetsu": ("agir", "upright", ["upright"], 0.92, 1.0, "hit_heavy", "biç", "cross rhbodyR hook side sweep"),
	"bakuton": ("agir", "boxer", ["heavy"], 0.9, 1.0, "hit_heavy", "savur", "cross hook cross upper cross"),
	"yotsuki": ("agir", "boxer", ["heavy"], 0.85, 1.0, "hit_heavy", "ser", "cross hook push upper hook axe"),
	# tekme
	"kaguya": ("tekme", "graceful", ["upright"], 0.95, -1.0, "punch", "ucur", "crescent spincresL crescent spincres spinback"),
	"yuki": ("tekme", "graceful", ["upright"], 0.85, -1.0, "punch", "sersem", "sideL rhbody sideL front rhbody sideL rhhigh"),
	"hachibi": ("tekme", "bounce", ["bounce"], 1.0, 1.0, "hit_heavy", "ucur", "capo sweep rh capo spincres double"),
	"silah": ("tekme", "upright", ["upright"], 0.9, 1.0, "punch", "biç", "front sideL crescent rhbody spincresL sweep"),
	"chidori": ("tekme", "onehand", ["upright"], 0.9, 1.0, "punch", "ucur", "rhbody backfist rhhigh sideL double"),
	"uchiha_": None,
	"taiton": ("tekme", "bounce", ["bounce"], 0.88, -1.0, "punch", "savur", "spincresL crescent spincres spincresL rhl"),
	"jin_chomei": ("tekme", "bounce", ["bounce"], 0.85, 1.0, "punch", "ucur", "double front crescent double capo"),
	"jin_kokuo": ("tekme", "lean", ["heavy"], 1.12, 1.0, "hit_heavy", "savur", "side rh back side spinback"),
	"kagit": ("tekme", "graceful", ["upright"], 1.0, -1.0, "punch", "savur", "crescent front spincresL rhl"),
	"shakuton": ("tekme", "palm", ["upright"], 0.92, -1.0, "punch", "ser", "rhbody rhbodyR sideL rhhigh axe"),
	"shoton": ("tekme", "graceful", ["upright"], 1.0, -1.0, "punch", "biç", "sideL crescent back sweep"),
	"hozuki": ("tekme", "bounce", ["bounce"], 1.0, 1.0, "punch", "savur", "front rh hook rhbody double push"),
	"sumi": ("tekme", "upright", ["upright"], 0.92, 1.0, "punch", "ucur", "sweep rhbodyR backfist spincres rhl"),
	# güreş: içeri girer, dengeyi bozar, yere serer
	"gama": ("gures", "kabuki", ["heavy", "wide"], 1.0, -1.0, "hit_heavy", "ser", "bodyhook sweep bhook axe"),
	"jashin": None,
	"deiton": ("gures", "lean", ["heavy", "low"], 1.1, -1.0, "hit_heavy", "biç", "bodyjab bodyhook push sweep"),
	"mokuton": ("gures", "heavy", ["wide"], 0.95, -1.0, "punch", "ser", "bodyjab front sweep upper axe"),
	"kurosuki": ("gures", "lean", ["low"], 0.92, 1.0, "hit_heavy", "biç", "bhook sweep hook bhook sweep"),
	"jin_isobu": ("gures", "heavy", ["heavy"], 1.1, -1.0, "hit_heavy", "ser", "push bodyhook sweep axe"),
	"jin_saiken": ("gures", "palm", ["snake"], 0.95, -1.0, "punch", "biç", "bodyjab bodyhook crescent bodyjab sweep"),
	"sabaku": ("gures", "minimal", ["upright"], 1.1, -1.0, "hit_heavy", "ser", "bodyjab push axe"),
	# karşılayıcı: az ve isabetli, açık bekler
	"nara": ("karsi", "minimal", [], 1.1, 0.6, "punch", "biç", "bodyjab front sweep"),
	"aburame": ("karsi", "minimal", ["upright"], 1.0, 0.6, "punch", "sersem", "bodyjab backfist side bodyjab"),
	"hatake": ("karsi", "onehand", [], 0.9, 1.0, "punch", "savur", "backfist sweep back backfist spinback"),
	"hiraishin": ("karsi", "onehand", ["upright"], 0.85, 1.0, "punch", "ser", "backfist rhbody upper axe"),
	"rinnegan": ("karsi", "minimal", ["upright"], 1.05, -1.0, "punch", "savur", "cross back push"),
	"akasuna": ("karsi", "minimal", ["upright"], 0.95, 0.6, "punch", "biç", "bodyjab crescent bodyjab side sweep"),
	"ranton": ("karsi", "onehand", [], 1.0, 1.0, "hit_heavy", "sersem", "side cross back upper"),
	"meiton": ("karsi", "palm", ["upright"], 1.0, -1.0, "punch", "ucur", "bodyjab bodyjab spincres upper"),
	"jinton": ("karsi", "upright", ["upright"], 1.05, -1.0, "punch", "savur", "push backfist front push"),
	"jubi": ("karsi", "upright", ["upright"], 0.92, 1.0, "hit_heavy", "ucur", "side backfist spinback cross back rhl"),
	# 2026-12-25 beş yeni klan (kullanıcının klan görselleri: "Combat Style")
	"kosetsu": ("karsi", "palm", ["upright"], 1.05, -1.0, "punch", "savur", "backfist sideL sweep bodyjab push"),   # yıpratır, uzak tutar
	"hibiki": ("seri", "boxer", ["heavy"], 1.08, 1.0, "hit_heavy", "sersem", "jab bhook bodyjab hook bhook cross"),   # içeri girer, titreşimle sersemletir
	"amadoku": ("karsi", "claw", ["low"], 0.88, -0.6, "punch", "sersem", "bodyjab bodyhook sweep backfist bodyjab"),   # suikastçı: alçak, sinir noktaları
	"yuzen": ("gures", "graceful", ["wide"], 1.0, -1.0, "punch", "savur", "bodyjab push bodyhook sweep push"),   # akan su: iter, dengesini alır
	"kazetsuna": ("tekme", "bounce", ["bounce"], 0.95, 1.0, "punch", "ucur", "capo front spincresL sweep spinback"),   # tel üstünde gezen cambaz
}
S = {k: v for k, v in S.items() if v}
BLINK = {"hiraishin": [1, 3]}


def gen(st):
	temel, pst, rules, tempo, hand, snd, fin, mvs = S[st]
	b = B[temel]; tempo = tempo * b["tempo"]; moves = mvs.split(); blink = BLINK.get(st, [])
	names = []; ds = []
	for n, mv in enumerate(moves):
		src, eff, th, tl, fw, extra, _, _, kind = CL[mv]
		nm = "tai_%s_%d" % (st, n)
		args = ["python", "tokeys.py", src, "--out", nm, "--eff", eff, "--thit", "%.3f" % (th * tempo), "--tlen", "%.3f" % (tl * tempo), "--fw", fw, "--bin", "0.04", "--bout", "0.12"] + extra.split()
		r = subprocess.run(args, cwd=VP, capture_output=True, text=True, encoding="utf-8", errors="ignore")
		if r.returncode != 0:
			raise RuntimeError("HATA %s %s %s" % (st, mv, r.stderr[-400:]))
		p = "%s/%s.json" % (AN, nm)
		d = json.load(open(p)); L = d["len"]
		for k in d["keys"]:
			for rn in rules:
				RULES[rn](d, k, k["t"], L)
			if kind == "s":
				r_sweep(d, k, k["t"], L)
		if kind == "s":
			d["eff_y"] = round(d.get("eff_y", 0.3) * 0.25, 3); d["low"] = True
		d["tai"] = "%s/%s" % (st, mv)
		json.dump(d, open(p, "w")); names.append(nm); ds.append(d)
	son = len(moves) - 1; mods = []
	for n, d in enumerate(ds):
		m = dict(FIN[fin]) if n == son else dict(b["mid"])
		if n != son and CL[moves[n]][8] == "s":
			m = {"knock": 0.5, "stun": 0.5}   # kombo içi süpürme: dengesini bozar
		# hasar vuruşun süresiyle orantılı: 9 kısa vuruş da 3 ağır vuruş da saniyede yakın hasar verir
		m["w"] = round(4.3 * float(d.get("chain", d["len"])) * b["yogun"] * (1.35 if n == son else 1.0), 2)
		mods.append(m)
	fist = [[hand, hand] if CL[mv][8] == "p" else [max(hand, 0.4)] * 2 for mv in moves]
	pz = dict(P[pst]); hands = pz.pop("hands", {}) or {"fist": {"Left": 1.0, "Right": 1.0}}
	return {"names": names, "mods": mods, "fist": fist, "stance": pz, "hands": hands, "sound": [snd, 1.0], "blink": blink, "moves": moves, "temel": temel}


BD = {"seri": ("Seri el: dibine girer, kısa ve hızlı vuruşlarla kilitler", "Rapid hands: gets in close and locks the opponent down with short, fast blows"),
	"agir": ("Ağır: az ama ezici vuruş, hafif darbede durmaz", "Heavy: few but crushing blows, light hits don't stop it"),
	"tekme": ("Tekmeci: uzun menzilli, dönen tekmeler, havada en çok sürdüren", "Kicker: long-range spinning kicks, the longest air combos"),
	"gures": ("Denge bozan: gövdeye girer, ayağını keser, yere serer", "Takedown: works the body, cuts the legs and puts the opponent on the ground"),
	"karsi": ("Karşılayıcı: az ve isabetli vurur, arada açık vermez", "Counter: few, precise blows that leave no opening")}
FD = {"ucur": ("havaya uçurur", "launches the opponent"), "ser": ("yere çakar", "slams the opponent down"), "savur": ("uzağa savurur", "sends the opponent flying back"),
	"biç": ("ayağını yerden keser", "takes the opponent's feet out"), "sersem": ("sersemletir", "stuns the opponent")}


def desc(st, e):
	n = len(e["moves"]); f = S[st][6]; l = e["moves"][-1]; b = BD[e["temel"]]
	tr = "%s. %d vuruş; bitiriş %s, rakibi %s." % (b[0], n, CL[l][6], FD[f][0])
	if f == "biç": tr = "%s. %d vuruş; bitiriş %s, rakibin %s." % (b[0], n, CL[l][6], FD[f][0])
	en = "%s. %d hits; the finisher, %s, %s." % (b[1], n, CL[l][7], FD[f][1])
	if e["blink"]:
		tr += " Vuruşlar arasında rakibin arkasına ya da yanına geçer."; en += " Flickers behind or beside the opponent between blows."
	return tr, en


if __name__ == "__main__":
	from concurrent.futures import ThreadPoolExecutor
	only = sys.argv[1].split(",") if len(sys.argv) > 1 and sys.argv[1] else list(S.keys())
	assert len({v[7] for v in S.values()}) == len(S), "aynı dizili iki tarz var"
	pf = AN + "/tai_styles.json"
	data = json.load(open(pf, encoding="utf-8")) if os.path.exists(pf) else {}
	with ThreadPoolExecutor(3) as ex:
		sonuc = dict(zip(only, ex.map(gen, only)))
	for st, e in sonuc.items():
		e["desc"], e["desc_en"] = desc(st, e)
		data["style_" + st] = e
	json.dump(data, open(pf, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
	print("tamam", len(sonuc), "| eskide kalan:", [k for k, v in data.items() if "temel" not in v])
