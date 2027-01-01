extends RefCounted
## Katon: Hōsenka Tsumabeni v2 (Katon rehberi kart 21): alev kabuğu içinde YILDIZ AĞZI bir an görünen şurikenler.
## Etkin gönderici: PathJutsu (p_katon_hosenka_tsumabeni → katon_g3.tsumabeni). Oynanış birebir: meşguliyet 0.9, menzil 34,
## 6 atış 0.07 sn arayla, nişan yönü (k-2.5)*0.17 yelpaze + 0-0.12 yukarı; her atışta ağız + yön*0.6'dan iki mermi:
## alev topu 20 m/sn, isabet 0.18 (itme 3, yanma 2), yer çekimi 4, yarıçap 0.6, ömür 1.6, çarpınca küçük patlama izi;
## şuriken 20 m/sn, isabet 0.3 (itme 4, yanma 4), yarıçap 0.35, ömür 2.0; 0.28 sn sonra hedefe güdüm (dönüş 7) ve 38 m/sn.
## Görsel: plan/blender/katon/v2/katon_hosenka_tsumabeni.py. Kabuk ile şuriken aynı eksende (dikey) aynı hızda döner; kabuk 0.2 sn'de
## açılıp yıldızı bir an gösterir, şuriken sıyrılırken çelik kenarı bir kez parlar ve ince alev kuyruğu giyer; çarpmada kabuk
## kesme yönüne soyulur, şurikenin metal teması tam merkezde kıvılcım.

const ID := "katon_hosenka_tsumabeni"
const BOYA := {
	"kabuk": [Vector3(0.2, 0.01, 0.035), Vector3(1.5, 0.17, 0.02), Vector3(2.7, 1, 0.04), Vector3(5.5, 4.4, 1.3), {"sik": Vector2(0.8, 5), "kontrast": 1.7, "yirt": 0.55, "delik": 0.08, "kontur": 0.12}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const Y := preload("res://scripts/combat/fx/katon_v2/yardim_16_22.gd")
const KA := preload("res://scripts/combat/fx/katon_alev.gd")
## eski etkin zamanlama: breath Katonu → 0.7 sn hazırlık (zorlanan), 0.8 sn toparlanma; kendi 60 kare/sn klibi (çapraz savuruş)
const PANIM := {"base": "breath", "bl": "k_katon_hosenka_tsumabeni", "pre": 0.7, "post": 0.8, "kendi": true}
const CELIK := ["F4F7FA", "D5DCE2", "AAB3BC", "7D8790", "535B63", "30353A"]
const DON := 35.0   # dönüş hızı (rad/sn; eski şuriken dönüşüyle aynı) — kabuk da aynı eksende aynı hızda


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


## Mühürden sonra: ağız önünde dönen küçük kıvılcımlar, bilek kırılırken kuru metal sesi (son 0.25 sn)
static func form(pj, c: Node3D, rt: float) -> void:
	O.yukle(ID)
	var cw = O.zb(c)
	pj.after(maxf(0.0, rt - 0.25), func():
		var c1 = cw.get_ref()
		if not pj.live(c1):
			return
		Sfx.play("clink", c1.global_position, 1.7, 0.25)
		var k := O.kor(8, 0.12, Vector3(0, 0, -1), 80.0, 0.6, 1.6, false, false)
		O.sahne().add_child(k)
		k.global_position = KA.agiz(pj, c1)
		var kw = O.zb(k)
		pj.every(0.25, 0.03, func(_i, _k):
			var c2 = cw.get_ref()
			var k2 = kw.get_ref()
			if is_instance_valid(k2) and pj.live(c2):
				k2.global_position = KA.agiz(pj, c2), func():
			var k2 = kw.get_ref()
			if is_instance_valid(k2):
				k2.emitting = false
				k2.get_tree().create_timer(0.7).timeout.connect(k2.queue_free)))


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var v := O.yukle(ID)
	if v.is_empty():
		return
	var tt = pj.tg(c, t, 34.0)
	pj.busy(c, 0.9)
	pj.anim(c, "cast_out", 1.3)
	Sfx.play("fire", c.global_position, 1.1)
	var aim = pj._aim_tt(c, t, tt, Jutsu._mouth(c))
	var cw = O.zb(c)   # gecikmeli geri çağrılar silinen düğümü (atan, hedef, mermi) doğrudan yakalamasın
	var ttw = O.zb(tt)
	for k in 6:
		pj.after(k * 0.07, func():
			var c1 = cw.get_ref()
			if not is_instance_valid(c1):
				return
			var d = (aim.rotated(Vector3.UP, (k - 2.5) * 0.17) + Vector3.UP * randf_range(0.0, 0.12)).normalized()
			var mo = Jutsu._mouth(c1) + d * 0.6
			var uzak := O.kamera_uzak(mo)
			Sfx.play("throw_shuriken", mo, 1.0 + 0.05 * k, 0.5)   # kuru fırlatma
			# alev topu (kabuk)
			var kn := _kabuk(v, k, uzak)
			var fpr = pj.shot(c1, mo, d, 20.0, kn, pj.inf(c1, ID, 0.18, {"knock": 3.0, "element": "katon", "burn": 2.0, "kendi_iz": true}), null, false, 1.6, func(p, _h):
				_soyul(pj, v, p, kn, uzak))
			fpr.gravity = 4.0
			fpr.radius = 0.6
			# içindeki şuriken: alevle birlikte gider, sonra sıyrılıp alev kuyruğuyla hedefe kıvrılır
			var sh := Node3D.new()
			var yl := O.mi(v, "suriken", O.alev(CELIK, 1.0), {"dalga": 0.0, "salinim": 0.0, "akis": 0.0})
			yl.scale = Vector3.ONE * 1.5
			sh.add_child(yl)
			var spr = pj.shot(c1, mo, d, 20.0, sh, pj.inf(c1, ID, 0.3, {"knock": 4.0, "element": "katon", "burn": 4.0, "kendi_iz": true}), null, false, 2.0, func(p, _h):
				_metal(p, uzak))
			spr.radius = 0.35
			var yl_kutu := [yl]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
			spr.on_tick = func(_p, dt: float) -> void:
				var yl_can = VFX.canli(yl_kutu)
				if is_instance_valid(yl_can):
					yl_can.rotate_object_local(Vector3.UP, dt * DON)
			var sprw = O.zb(spr)   # mermi 0.28 sn dolmadan çarpıp silinebilir: doğrudan yakalanmaz
			var shw = O.zb(sh)
			var ylw = O.zb(yl)
			pj.after(0.28, func():
				var spr2 = sprw.get_ref()
				var sh2 = shw.get_ref()
				var yl2 = ylw.get_ref()
				var tt2 = ttw.get_ref()
				if is_instance_valid(spr2) and not spr2.dead:
					spr2.homing = tt2
					spr2.homing_turn = 7.0
					spr2.vel = spr2.vel.normalized() * 38.0
					if is_instance_valid(sh2):
						_giydir(v, sh2, yl2)))


## Kabuk: yassı alev halkası + fırıldak diller; dikey eksende şurikenle aynı hızda döner; 0.2 sn'de açılıp yıldızı gösterir
static func _kabuk(v: Dictionary, k: int, uzak: float) -> Node3D:
	var kn := Node3D.new()
	var don := Node3D.new()
	kn.add_child(don)
	var kb := O.mi(v, "kabuk", _boya("kabuk"), {"dalga": 0.02, "salinim": 0.04, "akis": 3.0})
	kb.scale = Vector3.ONE * 1.5
	don.add_child(kb)
	if k % 2 == 0 and uzak < 30.0:
		var l := O.isik(kn, 1.6, 5.0)
		if l:
			l.position = Vector3.ZERO
	O.surec(don, 3.0, func(x: float):   # mermi ömrü uzak çarpanıyla ~2.9 sn
		var dt := 1.0 / maxf(1.0, Engine.get_frames_per_second())
		don.rotate_object_local(Vector3.UP, dt * DON)
		# 0.14-0.26 sn: kabuk genişleyip incelir → yıldız ağzı bir an görünür
		var ac := clampf(1.0 - absf(x - 0.2) / 0.06, 0.0, 1.0)
		kb.scale = Vector3(1.5 + 0.5 * ac, 1.5 - 0.6 * ac, 1.5 + 0.5 * ac)
		kb.set_instance_shader_parameter("ton_kay", 0.25 * ac))
	return kn


## Şuriken sıyrılır: çelik kenar bir kez parlar, arkasında ince alev kuyruğu (dönmeyen düğümde)
static func _giydir(v: Dictionary, sh: Node3D, yl: MeshInstance3D) -> void:
	var gy := O.mi(v, "giysi", _boya("kabuk"), {"dalga": 0.02, "salinim": 0.08, "akis": 5.0, "ton_kay": 0.1})
	gy.scale = Vector3.ONE * 1.4
	sh.add_child(gy)
	Sfx.play("clink", sh.global_position, 2.0, 0.3)   # tiz metal
	var yl_kutu := [yl]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	O.surec(gy, 0.14, func(x: float):
		var yl_can = VFX.canli(yl_kutu)
		if is_instance_valid(yl_can):
			yl_can.set_instance_shader_parameter("ton_kay", 0.6 * sin(x / 0.14 * PI)))


## Alev topu çarpması: kabuk soyulup kesme yönüne savrulur, küçük patlak; eski patlama izi (0.5)
static func _soyul(pj, v: Dictionary, p: Vector3, kn: Node3D, uzak: float) -> void:
	var ileri: Vector3 = -kn.global_basis.z if is_instance_valid(kn) else Vector3.FORWARD
	var g := Y.zemin(p)
	# --- oynanış (eski _blast_marks(p, 0.5))
	Dangle.blast(p, 20.0, 3.0)
	if p.y - g < 1.5:
		GroundFX.add(Vector3(p.x, g, p.z) + Vector3.UP * 0.12, "burning", 1.4, 4.0)
	pj.shake(0.35)
	Sfx.play("boom", p, 1.4, 0.45)
	Sfx.play("fire", p, 1.5, 0.4)   # puf
	if uzak > 60.0:
		return
	var F := _boya("kabuk")
	var yan := ileri.cross(Vector3.UP).normalized() if absf(ileri.y) < 0.95 else Vector3.RIGHT
	for i in 3:
		var s := O.mi(v, "soyulma", F, {"dalga": 0.02, "salinim": 0.05, "akis": 3.0})
		O.sahne().add_child(s)
		s.global_position = p
		s.rotation = Vector3(randf_range(-0.5, 0.5), randf() * TAU, randf_range(-0.5, 0.5))
		var yon := (ileri * 1.2 + yan * (float(i) - 1.0) * 0.8 + Vector3.UP * 0.3).normalized()
		var hz := randf_range(4.0, 7.0)
		var dv := Vector3(randf_range(-9, 9), randf_range(-9, 9), randf_range(-9, 9))
		O.surec(s, 0.4, func(x: float):
			s.global_position = p + yon * hz * x + Vector3.DOWN * 3.0 * x * x
			s.rotation += dv / 60.0
			s.scale = Vector3.ONE * 1.5 * (1.0 + x)
			s.set_instance_shader_parameter("isi", 1.0 - x * 2.0)
			s.set_instance_shader_parameter("sonum", clampf((x - 0.1) / 0.3, 0.0, 1.0)))
	var pk := O.mi(v, "patlak", F, {"dalga": 0.03, "salinim": 0.08, "akis": 3.0, "ton_kay": 0.3})
	O.sahne().add_child(pk)
	pk.global_position = p
	O.surec(pk, 0.35, func(x: float):
		pk.scale = Vector3.ONE * (0.3 + 1.1 * (1.0 - pow(1.0 - minf(1.0, x / 0.12), 2.0)))
		pk.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.23, 0.0, 1.0)))
	if uzak < 30.0:
		Y.zerre_at(p, 10, 0.2, Vector3.UP, 120.0, 3.0, 8.0, ["FFE458", "FF7214", "B91E0B"], -5.0)
	if p.y - g < 1.6:
		Y.iz((v["t"] as Dictionary).get("yanik"), p, 2.2, 2.2, 3.0)


## Şurikenin metal teması: tam merkezde çelik-beyaz kıvılcım + tiz ses
static func _metal(p: Vector3, uzak: float) -> void:
	Sfx.play("clink", p, 1.4, 0.5)
	if uzak < 40.0:
		Y.zerre_at(p, 12, 0.05, Vector3.UP, 180.0, 4.0, 10.0, ["FFFFFF", "D5DCE2", "7D8790"], -9.0)
