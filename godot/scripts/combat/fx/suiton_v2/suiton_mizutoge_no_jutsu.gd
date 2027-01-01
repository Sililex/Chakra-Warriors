extends RefCounted
## Suiton: Mizutoge no Jutsu v2 (Suiton rehberi kart 035, palet J): merkezde bir kalın mızrak ve çevresinde altı diken.
## Oynanış eskisiyle birebir (suiton_g18.mizutoge): meşguliyet 0.9, hedef 22 m, mühür pozu; 0.4 sn'de hedefin (yoksa 9 m öndeki
## noktanın) altından 4.2 m diken: 1.3 m vuruş (çarpan 1.7, kaldırma 9, kanama 3, zırh kırma 0.3), sarsıntı 0.4; 0.1 + k × 0.05 sn'de
## 2.1 m çevrede içe eğik (0.35) altı 3 m diken: 1.15 m vuruş (çarpan 0.6, kaldırma 5, kanama 1.5).
## Görsel: plan/blender/suiton/v2/suiton_mizutoge_no_jutsu.py → data/fx_suiton_mizutoge_no_jutsu.bin. Önce tabanın altında dar
## yıldız yarığı açılır; merkez diken ağır ve dik yükselir, altı uç ikinci halka olarak sırayla izler; uçlar yukarıda su liflerine
## ayrılır, gövde köke geri akar.

const ID := "suiton_mizutoge_no_jutsu"
const O := preload("res://scripts/combat/fx/suiton_v2/ortak.gd")
const S := preload("res://scripts/combat/fx/suiton_v2/s3140.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	pj.busy(c, 0.9)
	var tt = pj.tg(c, t, 22.0)
	var d = pj._face(c, tt)
	pj._yama_seal(c)
	var cen: Vector3 = pj.gp(tt.global_position) if tt else pj.gp(c.global_position + d * 9.0)
	var cw = weakref(c)
	var tw = weakref(tt) if tt else null
	if not v.is_empty():
		_yildiz(v, cen, d)
	Sfx.play("water", cen, 1.2)
	pj.after(0.4, func():
		var cc = cw.get_ref()
		if cc == null or not pj.live(cc):
			return
		var x = tw.get_ref() if tw else null
		var p0: Vector3 = pj.gp(x.global_position) if x != null and pj.live(x) else cen
		_diken(v, p0, 4.2, Vector3.ZERO, d, true)
		pj.hit(cc, p0 + Vector3.UP * 1.0, 1.3, pj.inf(cc, ID, 1.7, {"knock": 0.0, "launch": 9.0, "kind": "heavy", "element": "suiton", "bleed": 3.0, "hitstop": 0.1, "armor_break": 0.3}))
		Sfx.play("blade", p0, 0.7)
		Sfx.play("water", p0, 0.5, 0.8)   # tek bas
		pj.shake(0.4)
		for k in 6:   # çevresinde sırayla, içe eğik dikenler
			var a = k * TAU / 6.0 + 0.4
			var q: Vector3 = pj.gp(p0 + Vector3(cos(a), 0, sin(a)) * 2.1)
			pj.after(0.1 + k * 0.05, func():
				var c2 = cw.get_ref()
				if c2 == null or not pj.live(c2):
					return
				_diken(v, q, 3.0, Vector3(-cos(a), 0, -sin(a)) * 0.35, d, false)
				Sfx.play("water", q, 1.6 + k * 0.05, 0.35)   # ince kırılma
				pj.hit(c2, q + Vector3.UP * 0.9, 1.15, pj.inf(c2, ID, 0.6, {"knock": 2.0, "launch": 5.0, "kind": "heavy", "element": "suiton", "bleed": 1.5, "hitstop": 0.03}))))


## Yıldız yarığı: 0.35 sn'de açılır (merkez suyu yukarı toplanır), dikenler çıkınca 1.2 sn sonra kurur
static func _yildiz(v: Dictionary, cen: Vector3, d: Vector3) -> void:
	var p := S.parca(cen + Vector3.UP * 0.02, d)
	var m := S.mi(v, "yildiz", "J", {"akis": -1.2, "dalga": 0.02, "kopuk": 1.0})
	p.add_child(m)
	p.rotate_y(randf() * TAU)
	p.tik = func(n: S.Parca, _dt: float) -> void:
		var a := S.ease_out(n.t / 0.35)
		m.scale = Vector3(0.3 + 0.7 * a, 1.0 + 0.8 * sin(n.t * 20.0) * (1.0 - a), 0.3 + 0.7 * a)
		m.set_instance_shader_parameter("sonum", clampf((n.t - 1.3) / 0.5, 0.0, 1.0))
	p.omur = 1.8
	p.sonme = 0.01
	S.islak(v, "islak", cen, Vector2.ONE * 5.5, 6.0)


## Bir diken: kökten keskin yükselir (merkez 0.18 sn, çevre 0.1), tutar, uçta lifler açılır, gövde köke geri akar
static func _diken(v: Dictionary, p: Vector3, boy: float, egim: Vector3, d: Vector3, ana: bool) -> void:
	if v.is_empty():
		return
	var n := S.parca(p, d)
	n.rotate_y(randf() * TAU)
	if egim.length() > 0.01:
		n.global_basis = Basis(Vector3.UP.cross(egim.normalized()).normalized(), egim.length()) * n.global_basis   # uç içe eğilir
	var g := Node3D.new()
	n.add_child(g)
	var m := S.mi(v, "diken", "J", {"akis": -4.0, "dalga": 0.03, "salinim": 0.0, "kopuk": 1.0})
	g.add_child(m)
	var lf := S.mi(v, "sert_lif", "J", {"akis": 3.0, "dalga": 0.0, "kopuk": 1.0})
	n.add_child(lf)
	lf.visible = false
	var hy := boy / 4.2
	var cik := 0.18 if ana else 0.1
	var gen := 1.25 if ana else 0.85
	n.tik = func(x: S.Parca, _dt: float) -> void:
		var tt := x.t
		var e := S.ease_out(tt / cik)
		var ak := clampf((tt - 0.55) / 0.45, 0.0, 1.0)   # köke geri akar
		var yuk := maxf(0.02, hy * e * (1.0 - 0.85 * ak))
		g.scale = Vector3(gen * (1.0 + 0.25 * ak), yuk, gen * (1.0 + 0.25 * ak))
		m.set_instance_shader_parameter("sonum", ak * ak)
		var l := clampf((tt - cik - 0.06) / 0.3, 0.0, 1.0)
		lf.visible = l > 0.0 and ak < 0.6
		lf.position = Vector3(0, yuk * 4.2, 0)
		lf.scale = Vector3.ONE * gen * (0.2 + 0.9 * S.ease_out(l))
		lf.set_instance_shader_parameter("sonum", clampf((tt - 0.55) / 0.25, 0.0, 1.0))
	n.omur = 1.0
	n.sonme = 0.01
	S.damla(p + Vector3.UP * 0.2, 16 if ana else 8, 0.4, Vector3.UP, 30.0, 3.0, 7.0, "J")
	S.damla(p + Vector3.UP * boy * 0.9, 10 if ana else 5, 0.2, Vector3.UP, 70.0, 2.0, 5.0, "J")
