extends RefCounted
## 039 Kusanagi no Tsurugi: Chidorigatana v2 (Raiton rehberi kart 039, palet J): metal kenarında sürekli Chidori akımı.
## Oynanış eskisiyle birebir (raiton_g6.chidorigatana): menzil 10, öne atılış (hedef varsa 16, yoksa 4 m/sn), meşguliyet 0.7,
## oyundaki Kusanagi 0.7 sn ele; 0.25 sn sonra kesik hareketi, 7.5 m dar hat (yarım açı 12°, yükseklik 2.5) hasar 1.6 (geri itme 8,
## ağır, sersemletme 0.8), 6 m önde ıslak zemin şoku 1.0, sarsıntı 0.5.
## Görsel: plan/blender/raiton/v2/kusanagi_no_tsurugi_chidorigatana.py → data/fx_kusanagi_no_tsurugi_chidorigatana.bin.
## Akım kabzadan balçağa geçer, ağız boyunca düz çizgi kalır, sırtta küçük dallar gezinir (çelik boyu uzatılmaz); hamlede uçtan
## öne dar akım fışkırır; yalnız gerçek temas yerinde ince elektrik çentiği.

const ID := "kusanagi_no_tsurugi_chidorigatana"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const A := preload("res://scripts/combat/fx/raiton_v2/r3140_arac.gd")
const I := preload("res://scripts/combat/fx/lib/inton_lib.gd")
const MAVI := [Color("2A63D8"), Color("6AD4FF"), Color("F2FCFF")]


## Kırık elektrik şeridi: yol(u) noktalarını izler; ortasında ince beyaz çekirdek çizgisi
static func _akim(pj, sure: float, en: float, cek: float, yol: Callable, sa: Callable, inc := 0.8) -> void:
	var x: MeshInstance3D = I.serit(pj, sure, en, MAVI, yol, {"incel": inc, "sa": sa})
	x.material_override = LazyFx.g("MurekkepV2")._elek_m()
	if cek > 0.0:
		I.serit(pj, sure, cek, MAVI, yol, {"incel": inc, "sa": sa})


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	var tt = pj.tg(c, t, 10.0)
	var d: Vector3 = pj._jump_at(c, tt, 0.0, 16.0 if tt else 4.0)
	pj.busy(c, 0.7)
	var m = c.get("model")
	var k = m.hold_temp("kusanagi", 0.7, "Right") if m != null and m.has_method("hold_temp") else null
	if k and not v.is_empty():   # oyundaki Kusanagi elde: namlu +Z (kabza 0 → balçak 0.21 → uç 1.08)
		var kk := [k]
		var uc := func(z: float) -> Vector3: return (kk[0] as Node3D).global_transform * Vector3(0, 0, z)
		_akim(pj, 0.7, 0.34, 0.05, func(u: float) -> Array:                     # kabzadan balçağa, oradan ağız boyunca uca
			if VFX.canli(kk) == null:
				return []
			var z := clampf(u * 0.7 / 0.16, 0.0, 1.0)
			var P := []
			for i in 12:
				P.append(uc.call(lerpf(0.04, 0.04 + 1.06 * z, i / 11.0)))
			return P, func(u: float, _s: float) -> float: return 1.0 - smoothstep(0.88, 1.0, u), 0.35)
		var gec: Array = []
		pj.after(0.22, func():
			var yay := func(u: float) -> Array:                                    # savrulan ucun ardında kalan tek temiz yay (eğriyle düzleştirilir)
				if VFX.canli(kk) != null and u < 0.5:
					var p: Vector3 = uc.call(1.02)
					if gec.is_empty() or (gec[gec.size() - 1] as Vector3).distance_to(p) > 0.12:
						gec.append(p)
						if gec.size() > 9:
							gec.pop_front()
				var n := gec.size()
				if n < 3:
					return []
				var P := []
				for i in n - 1:
					for w in 5:
						P.append((gec[i] as Vector3).cubic_interpolate(gec[i + 1], gec[maxi(0, i - 1)], gec[mini(n - 1, i + 2)], w / 5.0))
				P.append(gec[n - 1])
				return P
			var sol := func(u: float, s: float) -> float: return (1.0 - smoothstep(0.4, 0.9, u)) * smoothstep(0.0, 0.45, s)
			I.serit(pj, 0.42, 0.26, MAVI, yay, {"incel": 0.9, "sa": sol}))
	var tut := {"c": c}
	pj.after(0.25, func():
		_hamle(pj, v, tut, d))


static func _hamle(pj, v: Dictionary, tut: Dictionary, d: Vector3) -> void:
	var c := A.gecerli(tut, "c")
	if c == null or not pj.live(c):
		return
	pj.anim(c, "slash_a", 1.8)
	var from: Vector3 = c.global_position + Vector3.UP * 1.2
	var sg := d.cross(Vector3.UP).normalized()
	for k in 2:                                                                 # uçtan öne dar akım: gerçek 7.5 m hat boyunca, uç önce varır
		_akim(pj, 0.30 + 0.06 * k, 0.95 - 0.35 * k, 0.12 if k == 0 else 0.0, func(u: float) -> Array:
			var on := clampf(u / 0.20, 0.0, 1.0)
			var ar := smoothstep(0.35, 1.0, u)
			var P := []
			for i in 18:
				var s := i / 17.0
				P.append(from + d * lerpf(0.9 + 5.0 * ar, 0.9 + 6.6 * on, s) + (sg * sin(i * 1.9 + k * 2.0) + Vector3.UP * cos(i * 2.3 + k)) * 0.06 * (1.0 + k))
			return P, func(u: float, _s: float) -> float: return 1.0 - smoothstep(0.45, 1.0, u), 1.0)
	A.isik(from + d * 4.0, 5.0, 9.0, 0.2)
	for e in Combat.hit_zone(c, c.global_position, d, 7.5, 12.0, 2.5, pj.inf(c, ID, 1.6, {"knock": 8.0, "kind": "heavy", "element": "raiton", "stun": 0.8})):
		if is_instance_valid(e) and e is Node3D:
			_centik(pj, e, d)
	RaitonLib.wet_shock(from + d * 6.0, 1.0)
	pj.shake(0.5)
	Sfx.play("chidori", from, 1.4)


## Gerçek temas: hedefin gövdesine yapışan ince çentik (gövdeyle gider)
static func _centik(pj, e: Node3D, d: Vector3) -> void:
	var boy: float = float(e.get("height")) if e.get("height") != null else 1.8
	var hr: float = float(e.get("radius")) if e.get("radius") != null else 0.4
	var ke := [e]
	var sg := d.cross(Vector3.UP).normalized()
	var o0 := Vector3.UP * boy * 0.62 - Vector3(d.x, 0, d.z).normalized() * hr
	for k in 6:                                                                 # çentikten ayrı yönlere açılan çatallar
		var a := k * TAU / 6.0 + 0.35 * sin(k * 2.7)
		var yn := (sg * cos(a) + Vector3.UP * sin(a) * 0.85 + d * 0.35 * sin(k * 1.3)).normalized()
		var uz := 0.75 + 0.45 * fposmod(k * 0.618, 1.0)
		_akim(pj, 0.26 + 0.03 * k, 0.34, 0.05 if k % 2 == 0 else 0.0, func(u: float) -> Array:
			var x = VFX.canli(ke)
			if x == null:
				return []
			var p: Vector3 = (x as Node3D).global_position + o0
			var P := []
			for i in 8:
				var s := i / 7.0
				P.append(p + yn * uz * s * minf(1.0, u * 6.0 + 0.15) + (sg * sin(i * 2.6 + k) + Vector3.UP * cos(i * 2.1 + k)) * 0.09 * s)
			return P, func(u: float, _s: float) -> float: return 1.0 - u * u, 0.9)
	A.kivilcim(e.global_position + o0, 14, -d, 60.0, 3.0, 8.0, ["EDFAFF", "6AD4FF"])
