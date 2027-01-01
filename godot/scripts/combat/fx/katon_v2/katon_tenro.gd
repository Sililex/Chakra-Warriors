extends RefCounted
## Katon: Tenrō v2 (Katon rehberi kart 42, palet S): göğüste kapalı bir ateş mührü, kaçışta içten yanan çizgiler.
## Oynanış eskisiyle birebir (TenroFX.katon_tenro / brand / ignite): kendi damgalı hedefe yeniden kullanınca (ya da yakında damgalanacak
## kimse yokken) damgaları tutuşturur; yoksa hedef 14 m, meşguliyet 0.75, 1.6 m'den uzaksa dibine atılma, 0.28 sn'de 7 m içindeyse avuç
## göğse: 1.4 m'lik 0.6 × (çarpan × Katon bonusu) hafif vuruş + damga. Damga 22 sn (Sennin modunda × 0.35): her 0.1 sn mühür (sealed 0.3),
## en çok chakranın %3.5'i / sn emilir; kullanıcı düşerse damga söner; 38 m'den uzaklaşan (Sennin değilse) içeriden yanar:
## en çok canın %35'i (tek atma sınırı %45), 9 sn yanık. Meta kaydı ("tenro": node / by / t / sage) eskisiyle aynı (Gōka Tenrō, yakalama).
## Görsel: plan/blender/katon/v2/katon_tenro.py → data/fx_katon_tenro.bin, hedefin göğüs kemiği uzayında. Avuç değince kuru damga
## (kapalı mühür parlar); damgadan köşeli formül çizgileri gövdeye açılır; emilim, çizgiler boyunca İÇERİ yürüyen ince altın noktalar;
## aralıklı nabız sesi. İhlalde çizgiler içten dışa yanar, gövdeden alev dilleri fışkırır. Kalkışta mühür uçlarından silinir.
## Sennin direnci ve kaçış eşiği yalnız oynanışta (efekt hesaplamaz).

const ID := "katon_tenro"
const BOYA := {
	"alev": [Vector3(0.16, 0.004, 0.022), Vector3(1.15, 0.05, 0.018), Vector3(2.2, 0.42, 0.04), Vector3(4.4, 2.7, 0.6), {"sik": Vector2(1, 5), "kontrast": 1.7, "yirt": 0.6, "delik": 0.08, "kontur": 0.13}],
}
const O := preload("res://scripts/combat/fx/katon_v2/ortak.gd")
const PANIM := {"base": "sense", "bl": "k_katon_tenro", "pre": 0.4, "post": 0.6}
const REACH := 7.0       # avuç ulaşımı (öncesinde kısa atılma)
const DUR := 22.0        # damga süresi
const RADIUS := 38.0     # kullanıcıdan bu kadar uzaklaşan yanar
const DRAIN := 0.035     # chakra emişi (en çok chakranın oranı / sn)

const MUHUR_SH := """
shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
uniform vec3 koyu : source_color;
uniform vec3 kizil : source_color;
uniform vec3 altin : source_color;
uniform vec3 kor : source_color;
uniform vec3 beyaz : source_color;
instance uniform float yay = 1.0;     // damgadan dışa açılma (yol uzaklığı 0..1)
instance uniform float yan = 0.0;     // içten dışa yanma
instance uniform float sil = 0.0;     // uçlardan silinme
instance uniform float parla = 0.0;   // damga anı / nabız
varying float r;
void vertex() { r = COLOR.r; }
float ke_ad(float ke_a, float ke_b) {
	float ke_d = ke_b - ke_a;
	return clamp(ke_d / max(fwidth(ke_d), 0.00001) + 0.5, 0.0, 1.0);
}

float hd_ken(float hd_d) { float hd_w = fwidth(hd_d); return hd_w < 0.000001 ? step(0.0, hd_d) : clamp(hd_d / hd_w + 0.5, 0.0, 1.0); }
void fragment() {
	float hd_k = 1.0;   // kenar örtmesi: kesilen kenar pikselin kapladığı kadar çizilir (HD kenar)
	{ hd_k *= (hd_ken((yay + 0.001) - (r))); hd_k *= (hd_ken((1.0 - sil + 0.0001) - (r))); }
	float e = abs(UV.y - 0.5) * 2.0;           // şerit ortası 0, kenarı 1
	vec3 col = e < 0.5 ? kizil : koyu;
	// emilim: çizgi boyunca merkeze (damgaya) yürüyen ince altın noktalar
	float f = fract(r * 11.0 + TIME * 0.75);
	if (r > 0.03 && f < 0.07 && e < 0.8) { col = altin; }
	// açılan uç: kısa parlak kafa
	if (yay < 0.999 && r > yay - 0.035) { col = altin; }
	if (parla > 0.0 && e < 0.5) { col = mix(col, altin, ke_ad(0.5, parla)); }
	// içten yanma: yanan kısım akkor (orta beyaz-sarı, kenar turuncu), sınırında titrek kor
	if (r < yan) {
		col = e < 0.55 ? beyaz : kor;
		if (r > yan - 0.05 && fract(TIME * 9.0 + r * 30.0) > 0.5) { col = altin; }
	}
	ALBEDO = col;
	if (hd_k < 0.5) { discard; }
}
"""

static var _m := {}


static func _boya(ad: String) -> ShaderMaterial:
	return preload("res://scripts/combat/fx/stil5_boya.gd").al(ID, BOYA, ad)


static func _mat() -> ShaderMaterial:
	if not _m.has("muhur"):
		var sh := Shader.new()
		sh.code = Game.sh(MUHUR_SH)
		var m := ShaderMaterial.new()
		m.shader = sh
		m.set_shader_parameter("koyu", Color("52141D"))
		m.set_shader_parameter("kizil", Color("D83220"))
		m.set_shader_parameter("altin", Color("FFCA63"))
		m.set_shader_parameter("kor", Color("FF7214"))
		m.set_shader_parameter("beyaz", Color("FFF3BF"))
		_m["muhur"] = m
	return _m["muhur"]


static func _sage(t: Node) -> bool:
	if t is Player:
		return Buffs.has("sage")
	var b = t.get("buffs")
	return b is Dictionary and (b as Dictionary).has("sage")


static func cast(pj, c: Node3D, t: Node3D) -> void:
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	O.yukle(ID)
	# kanon: damgayı vuran istediği an tutuşturur. Damgaladığın hedefe yeniden ya da yakında damgalanacak kimse yokken -> ateşle
	var mine: Array = []
	for f in c.get_tree().get_nodes_in_group("fighters"):
		var rc = (f.get_meta("tenro") if f.has_meta("tenro") else null)
		if rc is Dictionary and rc.get("by") == c and pj.live(f):
			mine.append(f)
	var tt = pj.tg(c, t, 14.0)
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	if not mine.is_empty() and (tt == null or tt in mine):
		var fire: Array = [tt] if tt != null else mine
		for f in fire:
			ignite(pj, c, f)
		if c.has_method("face_to"):
			c.face_to((fire[0] as Node3D).global_position)
		pj.anim(c, "cast_out", 1.6)
		return
	if tt == null or not pj.live(tt):
		if c is Player:
			Hud.msg(LazyFx.g("Lang").t("Tenrō: avucunu bastıracak kimse yok (yakın menzil)."), Color(1.0, 0.7, 0.4))
		return
	pj.busy(c, 0.75)
	# 1) atılma: hedefin dibine (yakın menzil teknik)
	var to: Vector3 = tt.global_position - c.global_position
	to.y = 0.0
	if to.length() > 1.6:
		var stop: Vector3 = tt.global_position - to.normalized() * 1.1
		var tw := c.create_tween()
		tw.tween_property(c, "global_position", Vector3(stop.x, c.global_position.y, stop.z), clampf(to.length() / 30.0, 0.08, 0.3)).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	if c.has_method("face_to"):
		c.face_to(tt.global_position)
	pj.anim(c, "punch", 1.6)
	Sfx.play("whoosh", c.global_position, 1.1, 0.6)
	# 2) temas: avuç göğse; kuru damga
	pj.after(0.28, func():
		var c_l0: Node3D = __cw.get_ref()
		var tt_l0 = __ttw.get_ref()
		if not pj.live(tt_l0) or not pj.live(c_l0):
			return
		if c_l0.global_position.distance_to(tt_l0.global_position) > REACH:
			return   # kaçtı: avuç boşa
		var chest: Vector3 = tt_l0.global_position + Vector3.UP * 1.25
		Sfx.play("seal", chest, 0.8, 0.8)   # kuru damga
		Sfx.play("punch", chest, 0.7, 0.5)
		pj.shake(0.25)
		var m: float = Jutsu._mult(c_l0) * Jutsu._elem_bonus(c_l0, "katon")
		pj.hit(c_l0, chest, 1.4, pj.inf(c_l0, "katon_tenro", 0.6 * m, {"knock": 0.0, "launch": 0.0, "kind": "light"}))
		brand(pj, c_l0, tt_l0)
		_temas(chest + (c_l0.global_position - tt_l0.global_position).normalized() * 0.3, (tt_l0.global_position - c_l0.global_position).normalized()))


## Damga: göğüs kemiğine iliştirilir; formül 0.7 sn'de damgadan gövdeye açılır; süre boyunca mühür + emme + menzil kuralı
static func brand(pj, c: Node3D, tt: Node3D) -> void:
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var __cw = O.zb(c)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	var old = (tt.get_meta("tenro") if tt.has_meta("tenro") else null)
	if old is Dictionary and is_instance_valid(old.get("node")):
		(old["node"] as Node).queue_free()
	var sage := _sage(tt)
	var dur := DUR * (0.35 if sage else 1.0)
	var holder: Node3D = pj.bone_attach(tt, "Chest")
	var __holderw = O.zb(holder)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	if holder == null:
		holder = Node3D.new()
		__holderw = O.zb(holder)
		tt.add_child(holder)
		holder.position = Vector3.UP * 1.25
	var sc: float = float(tt.get_meta("fit_body", 1.0)) if tt.has_meta("fit_body") else 1.0
	var gor := _muhur(v, holder, sc)
	var __gorw = O.zb(gor)   # gecikmeli adım silinen mühür düğümünü doğrudan yakalamasın
	var rec := {"node": holder, "by": c, "t": dur, "sage": sage}
	tt.set_meta("tenro", rec)
	if tt is Player:
		Hud.banner(LazyFx.g("Lang").t("TENRŌ"), LazyFx.g("Lang").t("Göğsüne damga vuruldu: chakran mühürlü. Kullanıcıdan uzaklaşırsan içeriden yanarsın!"), Color(0.95, 0.4, 0.25))
	var tk := [0.0]
	var stop := [false]
	var end_brand := func():
		var holder_l0: Node3D = __holderw.get_ref()
		var tt_l0: Node3D = __ttw.get_ref()
		stop[0] = true
		_sil(holder_l0)   # mühür uçlarından silinir, sonra tutucu kalkar
		if is_instance_valid(tt_l0) and (tt_l0.get_meta("tenro") if tt_l0.has_meta("tenro") else null) == rec:
			tt_l0.remove_meta("tenro")
	pj.every(dur, 0.1, func(_i, _k):
		var c_l1: Node3D = __cw.get_ref()
		var tt_l1: Node3D = __ttw.get_ref()
		if stop[0]:
			return
		tk[0] += 0.1
		if not pj.live(tt_l1) or (tt_l1.get_meta("tenro") if tt_l1.has_meta("tenro") else null) != rec:
			end_brand.call()
			return
		var gor_l1 = __gorw.get_ref()
		if is_instance_valid(gor_l1):
			_yay(gor_l1, clampf(tk[0] / 0.7, 0.0, 1.0), tk[0])
		# mühür: chakra yoğrulamaz (taijutsu serbest) + yavaş emme
		tt_l1.apply_status("sealed", 0.3)
		var mc: float = float(tt_l1.get("max_chakra")) if tt_l1.get("max_chakra") != null else 0.0
		if mc > 0.0:
			tt_l1.chakra = maxf(0.0, float(tt_l1.chakra) - mc * DRAIN * 0.1)
		# kullanıcı düştüyse damga söner (kanon: başkası çözebilir; burada sahibi olmadan formül dağılır)
		if not pj.live(c_l1):
			end_brand.call()
			return
		var far: bool = c_l1.global_position.distance_to(tt_l1.global_position) > RADIUS
		if far and not sage:
			stop[0] = true
			ignite(pj, c_l1, tt_l1), func():
			if not stop[0]:
				end_brand.call())


## Tutuşma: çizgiler içten dışa yanar, gövdeden alev dilleri fışkırır; ağır hasar + yanık (tek atma güç sınırına tabi)
static func ignite(pj, c: Node3D, tt: Node3D) -> void:
	if not pj.live(tt):
		return
	var rec = (tt.get_meta("tenro") if tt.has_meta("tenro") else null)
	_yan(pj, tt, rec.get("node") if rec is Dictionary else null)
	Sfx.play("fire", tt.global_position, 0.7, 1.0)
	var mx: float = float(tt.get("max_hp")) if tt.get("max_hp") != null else 300.0
	var info: Dictionary = pj.inf(c, "katon_tenro", 1.0, {"attacker": c, "burn": 9.0})   # 6 -> 9 sn (2026-12-01 oyuncu: damgayı vurmak riskli, ödül daha büyük olsun)
	info["dmg"] = mx * 0.35
	info["hp_cap"] = 0.45
	if pj.live(c):
		info["attacker"] = c
	var dd: Vector3 = tt.global_position - (c.global_position if is_instance_valid(c) else tt.global_position + Vector3.FORWARD)
	dd.y = 0.0
	info["dir"] = dd.normalized() if dd.length() > 0.01 else Vector3.FORWARD
	tt.take_hit(info)
	if tt is Player:
		Hud.banner(LazyFx.g("Lang").t("TENRŌ"), LazyFx.g("Lang").t("Damga içeriden alev aldı!"), Color(1.0, 0.35, 0.2))
	if is_instance_valid(tt):
		tt.remove_meta("tenro")
	if rec is Dictionary and is_instance_valid(rec.get("node")):
		var hn = rec["node"]
		var hnw = weakref(hn)   # zamanlayıcı silinmiş düğümü doğrudan yakalamasın
		c.get_tree().create_timer(0.8).timeout.connect(func():
			var hn2 = hnw.get_ref()
			if is_instance_valid(hn2):
				hn2.queue_free())


# ---------------------------------------------------------------- görsel

## Göğüste mühür: damga (hep görünür) + formül (açılır); tutucu altında "TenroV2" düğümü
static func _muhur(v: Dictionary, holder: Node3D, sc: float) -> Node3D:
	var k := Node3D.new()
	k.name = "TenroV2"
	holder.add_child(k)
	k.scale = Vector3.ONE * sc
	if v.is_empty():
		return k
	var M := _mat()
	var dm := O.mi(v, "damga", M, {"yay": 1.0, "parla": 1.0})
	dm.name = "damga"
	k.add_child(dm)
	var fm := O.mi(v, "formul", M, {"yay": 0.0})
	fm.name = "formul"
	k.add_child(fm)
	return k


## Açılma (u 0..1) + aralıklı nabız: damga her 2 sn kısa parlar, hedefte boğuk nabız sesi
static func _yay(k: Node3D, u: float, t: float) -> void:
	if not is_instance_valid(k):
		return
	var fm: MeshInstance3D = k.get_node_or_null("formul")
	var dm: MeshInstance3D = k.get_node_or_null("damga")
	if fm:
		fm.set_instance_shader_parameter("yay", u * u * (3.0 - 2.0 * u))
	if dm:
		var nab := fmod(t, 2.0) < 0.15 or t < 0.35
		dm.set_instance_shader_parameter("parla", 1.0 if nab else 0.0)
		if fmod(t, 2.0) < 0.1 and t > 1.0:
			Sfx.play("heartbeat", k.global_position, 0.9, 0.25)


## Kalkış: formül uçlarından damgaya doğru silinir (0.35 sn), sonra tutucu kalkar
static func _sil(holder: Node3D) -> void:
	var __holderw = O.zb(holder)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	if not is_instance_valid(holder):
		return
	var k: Node3D = holder.get_node_or_null("TenroV2")
	if k == null or not k.is_inside_tree():
		holder.queue_free()
		return
	var parcalar: Array = []
	for n in k.get_children():
		if n is MeshInstance3D:
			parcalar.append(n)
	var tw := k.create_tween()
	tw.tween_method(func(x: float):
		for n in parcalar:
			if is_instance_valid(n):
				(n as MeshInstance3D).set_instance_shader_parameter("sil", x), 0.0, 1.0, 0.35)
	tw.tween_callback(func():
		var holder_l1: Node3D = __holderw.get_ref()
		if is_instance_valid(holder_l1):
			holder_l1.queue_free())


## Avuç teması: damga anında mühür ön yüzde kısa altın parlama + avuç çevresinde küçük kıvılcımlar (yalnız temas)
static func _temas(yer: Vector3, yon: Vector3) -> void:
	if O.kamera_uzak(yer) > 40.0:
		return
	var k := O.kor(10, 0.08, -yon + Vector3.UP * 0.4, 70.0, 1.5, 4.0, true, true)
	var pm := k.process_material as ParticleProcessMaterial
	var gr := Gradient.new()
	gr.colors = PackedColorArray([Color("FFCA63"), Color("D83220")])
	var gt := GradientTexture1D.new()
	gt.gradient = gr
	pm.color_ramp = gt
	O.sahne().add_child(k)
	k.global_position = yer
	k.get_tree().create_timer(0.8).timeout.connect(k.queue_free)


## İçten yanma: formül 0.25 sn'de damgadan uçlara akkor olur; gövdeden kıvrık alev dilleri fışkırır (hedefi izler) 1.5 sn
static func _yan(pj, tt: Node3D, holder) -> void:
	var __ttw = O.zb(tt)   # gecikmeli geri çağrı silinen düğümü doğrudan yakalamasın
	var v := O.yukle(ID)
	if is_instance_valid(holder) and holder is Node3D:
		var k: Node3D = (holder as Node3D).get_node_or_null("TenroV2")
		if k:
			var parcalar: Array = []
			for n in k.get_children():
				if n is MeshInstance3D:
					parcalar.append(n)
					(n as MeshInstance3D).set_instance_shader_parameter("yay", 1.0)
			var tw := k.create_tween()
			tw.tween_method(func(x: float):
				for n in parcalar:
					if is_instance_valid(n):
						(n as MeshInstance3D).set_instance_shader_parameter("yan", x), 0.0, 1.05, 0.25)
	if v.is_empty() or not is_instance_valid(tt):
		return
	var at: Node3D = holder if is_instance_valid(holder) and holder is Node3D else tt
	var kok := Node3D.new()
	O.sahne().add_child(kok)
	var al := O.mi(v, "alev", _boya("alev"), {"dalga": 0.04, "salinim": 0.12, "akis": 3.0, "ton_kay": 0.25})
	kok.add_child(al)
	var l := O.isik(kok, 5.0, 9.0)
	var sc: float = float(tt.get_meta("fit_body", 1.0)) if tt.has_meta("fit_body") else 1.0
	var kr: GPUParticles3D = null
	if O.kamera_uzak(tt.global_position) < 35.0:
		kr = O.kor(20, 0.3, Vector3.UP, 30.0, 2.0, 6.0)
		kok.add_child(kr)
	var at_kutu := [at]   # kişi ölüp silinirse motor her karede hata basmasın (VFX.canli)
	O.surec(kok, 1.5, func(x: float):
		var at_can = VFX.canli(at_kutu)
		var tt_l1: Node3D = __ttw.get_ref()
		if is_instance_valid(at_can) and at_can.is_inside_tree():
			kok.global_position = at_can.global_position
			kok.global_basis = Basis(Vector3.UP, (at_can.global_basis.get_euler()).y)
		elif is_instance_valid(tt_l1) and tt_l1.is_inside_tree():
			kok.global_position = tt_l1.global_position + Vector3.UP * 1.25
		var g := 1.0 - pow(1.0 - clampf((x - 0.1) / 0.18, 0.0, 1.0), 3.0)
		var son := clampf((x - 0.9) / 0.6, 0.0, 1.0)
		al.scale = Vector3(1.0, maxf(0.02, g), 1.0) * sc
		al.set_instance_shader_parameter("ton_kay", 0.25 * (1.0 - son))
		al.set_instance_shader_parameter("isi", 1.0 - 0.5 * son)
		al.set_instance_shader_parameter("sonum", son)
		if kr and son > 0.0:
			kr.emitting = false
		if l:
			l.light_energy = 5.0 * g * (1.0 - son))
