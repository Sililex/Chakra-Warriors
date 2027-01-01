extends RefCounted
## Raijin Kenbu v2 (Raiton rehberi kart 010): çift avuç bıçağıyla üç çapraz kesik (palet J).
## Oynanış eskisiyle birebir (raiton_g7.raijin_kenbu): menzil 10, meşguliyet 1.2; hedefe atılış (_jump_at: ileri 12, yakınsa 1); kesikler
## 0.25 / 0.53 / 0.81 sn, slash_a/b/c 2.2, her kesikte rakibe doğru hız (mesafe-1.6)/0.15 en çok 16; isabet bölgesi ayak zemininden boy 2.8,
## açı 60, yükseklik 2.4; ilk iki: hasar 0.5, knock 2, stun 0.15, hitstop 0.03 ("zap"); son: hasar 1.1, knock 12, launch 3, stun 0.4,
## hitstop 0.07 ("rai_eda_vurus").
## Görsel: plan/blender/raiton/v2/raijin_kenbu.py → data/fx_raijin_kenbu.bin. İki avuçta metal silüetli ışık bıçağı (1.2 sn; ince kesici
## kenar, kırık sırt akımı); her kesikte çapraz hilal yay boyunca açılır (ikinci ters yönden), ilk ikisi incelip erken söner ki son darbeyi
## örtmesin; üçüncüde iki yay merkezde buluşur; yıldırım yıldızı yalnız final GERÇEK temasında genişler.

const ID := "raijin_kenbu"
const O := preload("res://scripts/combat/fx/raiton_v2/ortak.gd")
const R := preload("res://scripts/combat/fx/raiton_v2/r01_yardim.gd")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var tt = pj.tg(c, t, 10.0)
	pj.busy(c, 1.2)
	pj._jump_at(c, tt, 0.0, 12.0 if tt and tt.global_position.distance_to(c.global_position) > 2.4 else 1.0)
	var v := O.yukle(ID)
	var cw: WeakRef = weakref(c)
	var tw = weakref(tt) if tt else null
	if not v.is_empty():
		for hand in ["RightHand", "LeftHand"]:   # avuçlardan uzayan ışık bıçakları
			var ba = pj.bone_attach(c, hand)
			if ba:
				_kilic(v, ba)
				pj.free_after(1.2, ba)
	for k in 3:
		pj.after(0.25 + k * 0.28, func():
			var cc = cw.get_ref()
			if cc == null or not pj.live(cc):
				return
			var x = tw.get_ref() if tw else null
			if x != null and not is_instance_valid(x):
				x = null
			var f: Vector3 = pj._face(cc, x) if x != null and pj.live(x) else cc.face_dir()
			pj.anim(cc, ["slash_a", "slash_b", "slash_c"][k], 2.2)
			if x != null and pj.live(x) and cc is CharacterBody3D:   # her kesikte rakibe doğru atılır
				cc.velocity = f * clampf((cc.global_position.distance_to(x.global_position) - 1.6) / 0.15, 0.0, 16.0)
			var base: Vector3 = cc.global_position + Vector3.UP * 1.1 + f * 1.2
			var last = k == 2
			if not v.is_empty():
				_kesik(v, base, f, k % 2 == 1, last)
			Sfx.play("rai_eda_vurus" if last else "zap", cc.global_position, 1.0 + k * 0.1)
			var hits = Combat.hit_zone(cc, pj.gp(cc.global_position), f, 2.8, 60.0, 2.4, pj.inf(cc, ID, 1.1 if last else 0.5, {"knock": 12.0 if last else 2.0, "launch": 3.0 if last else 0.0, "kind": "heavy", "element": "raiton", "stun": 0.4 if last else 0.15, "hitstop": 0.07 if last else 0.03}))
			if v.is_empty():
				return
			for e in hits:
				if is_instance_valid(e) and e is Node3D:
					R.kivilcim(e.global_position + Vector3.UP * 1.1, 6 if not last else 10, f, 60.0)   # yalnız gerçek temasta
			if last:   # çarpı: ters yönde ikinci yay; yıldız yalnız gerçek temasta
				_kesik(v, base, f, true, true)
				if not hits.is_empty():
					_yildiz(v, base, f)
				R.isik(base, 3.0, 7.0, 0.15))


## Avuç bıçağı: el kemiğine bağlı (kemik +Y parmak yönü), 0.08 sn'de uzar, 1.2 sn sonunda kenar önce söner
static func _kilic(v: Dictionary, ba: Node3D) -> void:
	var k := R.kanal(v, "sert_kilic", "J", {"titre": 0.006, "sik": 24.0, "yuru": 0.0}, 0.62)
	ba.add_child(k)
	k.position = Vector3(0, 0.1, 0)
	O.surec(k, 1.2, func(x: float):
		k.set_instance_shader_parameter("yuru", clampf(x / 0.08, 0.0, 2.0))
		k.set_instance_shader_parameter("sonum", clampf((x - 1.05) / 0.15, 0.0, 1.0)))


## Çapraz hilal: yay boyunca açılır (0.07 sn); ilk ikisi ince ve kısa ömürlü, son ikili kalın
static func _kesik(v: Dictionary, base: Vector3, f: Vector3, ters: bool, last: bool) -> void:
	if O.kamera_uzak(base) > 60.0:
		return
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	kok.global_transform = Transform3D(Basis.looking_at(R.yassi(f), Vector3.UP), base)
	var m := R.kanal(v, "sert_kesik", "J", {"titre": 0.03, "sik": 20.0, "yuru": 0.0}, 0.55 if last else 0.7)
	kok.add_child(m)
	m.scale = Vector3(-1.0 if ters else 1.0, 1.0, 1.0) * (1.0 if last else 0.85)
	var omur := 0.4 if last else 0.22
	O.surec(kok, omur, func(x: float):
		m.set_instance_shader_parameter("yuru", clampf(x / 0.07, 0.0, 2.0))
		m.set_instance_shader_parameter("guc", 1.0 if last else 0.6)
		m.set_instance_shader_parameter("sonum", clampf((x - omur * 0.45) / (omur * 0.55), 0.0, 1.0)))


## Final temasında genişleyen yıldırım yıldızı
static func _yildiz(v: Dictionary, base: Vector3, f: Vector3) -> void:
	var m := R.kanal(v, "sert_yildiz", "J", {"titre": 0.04, "sik": 22.0, "yuru": 0.0})
	O.sahne().add_child(m)
	m.global_transform = Transform3D(Basis.looking_at(R.yassi(f), Vector3.UP), base)
	O.surec(m, 0.35, func(x: float):
		m.scale = Vector3.ONE * (0.4 + 0.8 * clampf(x / 0.08, 0.0, 1.0))
		m.set_instance_shader_parameter("yuru", clampf(x / 0.06, 0.0, 2.0))
		m.set_instance_shader_parameter("sonum", clampf((x - 0.12) / 0.23, 0.0, 1.0)))
	R.kivilcim(base, 14, R.yassi(f), 80.0)
