extends Node3D
## Şehir kalabalığı (2026-12-23 kullanıcı: "köylüler doldursun şehri ama performans yemesin, düz npc olsun, öldürebilelim").
## Kişinin düğümü, iskeleti, çarpışması yok: tip başına iki MultiMesh (yakın / uzak model), hareket shaders/kalabalik.gdshader içinde.
## İşlemci yalnız kişi sokak köşesine varınca çalışır (1 satır yazar). Konuşulan gerçek köylüler VillageLife'ta, bunlar onların arasını doldurur.
## Vuruş: Combat.hit_sphere / hit_zone ve Projectile -> vur() / mermi(); vuran kim olursa olsun aynı kural (oyuncu, düşman, çağrı).

const YOL := "res://assets/world_bl/kalabalik/"
const TIPLER := {"k_kimono": 57, "k_onluk": 45, "k_genc": 51, "e_kimono": 54, "e_isci": 60, "e_tuccar": 27, "yasli": 27, "cocuk": 39}   # kişi sayıları (toplam EN)
const EN := 360
const PENCERE := 110.0      # oyuncunun çevresi: dışına çıkan başka sokağa taşınır
const YAKIN := 34.0         # ayrıntılı model
const YURUR := 1; const DURUR := 0; const KONUSUR := 2; const KACAR := 3; const DUSER := 4; const YATAR := 5; const YOK := 7
## iş başındakiler (plan/sokak.py -> sehir/<köy>.json "sokak"): satan 8, pişiren 9, onaran 10, süpüren 11, çekiçleyen 12, oturan 13; müşteri 0
const IS_HAR := {"sat": 8, "pisir": 9, "onar": 10, "supur": 11, "cekic": 12, "otur": 13, "musteri": 0,
	"yika": 14, "testere": 15, "kurek": 16, "kazma": 17, "cal": 18, "yelpaze": 19, "kata": 20, "agirlik": 21, "yaz": 22, "kukla": 23, "anahtar": 24, "savur": 25, "ip": 26, "davul": 27, "isin": 28}   # köye özel işler (plan/halk_is.py)
const YUKLU := 28           # yük taşıyan yürürken 28 + yük, dururken 31 + yük (1 önde iki kolda, 2 başının üstünde, 3 omuz sırığında)
const KOD := 40             # gölgelendiriciye giden sayı: hareket + KOD * tohum (tohum < 50)
const IS_TIP := {"sat": [1, 5, 4, 0], "pisir": [1, 4], "onar": [4, 1, 3], "supur": [1, 4], "cekic": [4], "otur": [6, 3, 0, 5],
	"yika": [1, 0, 4], "testere": [4, 3], "kurek": [4, 3], "kazma": [4, 3], "cal": [5, 3], "yelpaze": [1, 0], "kata": [3, 2], "agirlik": [4, 3], "yaz": [3, 2, 1], "kukla": [5, 3], "anahtar": [4], "savur": [1, 0], "ip": [4, 3],
	"davul": [4, 3], "isin": [0, 5, 3], "musteri": [0, 1, 2, 3, 4, 5, 6]}
const IS_EVRE := {"sabah": 0.85, "oglen": 1.0, "aksam": 0.75, "gece": 0.05}   # gece tezgâhlar kapalı: yalnız tek tük çorbacı
const CAN := 40.0           # sıradan bir insan: üç yumruk ya da tek jutsu
const TEN := ["ffeedd", "f3d3b8", "e4bc9a", "fbe2cb"]
const TEN_KOYU := ["f3d3b8", "a87858", "8a5c42", "d9b08e"]
const TEN_GUNES := ["f0cba8", "dba981", "c48c64", "e8bb93"]     # çöl / kaya ülkesi: güneşte yanmış
const SAC := ["2a211d", "3d2b20", "15161c", "5b3a24", "8a6238", "6f6c6a"]
const KUMAS2 := ["d8c9a8", "8f2f28", "2c3440", "c58a35", "e8e2d4", "51603f", "3b2f45", "8d7a5e"]
## köyün kumaş renkleri (12): halk ülkesine göre giyinir
const KUMAS := {
	"konoha": ["3f6b8a", "b5573f", "7a9458", "d39a45", "8a5f80", "4e5c74", "c9b48a", "6b4f3a", "a83f3a", "4f7f72", "e0d5bd", "384a3c"],
	"suna": ["d8c39a", "c7a26a", "e6dcc4", "a9744a", "8d5b3c", "b89468", "efe8d6", "7d6a55", "c98f5a", "9c8a6c", "6e4a3a", "d2b48c"],
	"kiri": ["5b7488", "7f97a3", "3e5566", "9db0b5", "4b6a68", "6a6f86", "c3cccb", "38495a", "7a8c7c", "56617a", "a7a08e", "2f3f4c"],
	"kumo": ["e8e3d6", "c9a24b", "7b6a55", "f1ece0", "8c4b38", "56636f", "d9c9a4", "3e4a58", "b7b3a6", "a0653f", "6f7f8a", "4a3b33"],
	"iwa": ["9c5a3c", "7a4a36", "c08a54", "5f4a3e", "b06a48", "84694f", "d1b48a", "6d3c32", "9a8468", "4f5648", "a89a82", "57372c"],
	"ame": ["4a5160", "5a5470", "3a4250", "6b7484", "54486a", "7d8794", "475c68", "8a8398", "3c3b4a", "566270", "9aa0a8", "504460"],
	"yu": ["3e5f94", "c4685c", "e7e0d0", "5c8a8a", "b4839c", "2f4672", "d9a86a", "7ba09a", "94506a", "cfd8dc", "6a6ea0", "c98d7c"],
	"nami": ["4a5f78", "35465a", "8a9a8e", "c9b48c", "5c7a88", "7a6450", "a9b4a8", "2f4a5c", "9c7a5a", "6e8a94", "d6cbb0", "574a44"],
	"taki": ["2f7f86", "3f9690", "26606c", "58a48c", "4a7a64", "7cb0a4", "35586a", "8fb58a", "2c7272", "6a9c9c", "a8c4a8", "3a6a58"],
	"kusa": ["6f8a45", "8f9a52", "4f6e3c", "a8a860", "5c7a50", "7a6e42", "b8b67c", "3f5a3a", "94824c", "6a8c62", "c9c496", "566838"],
	"oto": ["8d86a0", "6d6684", "a9a3b6", "544e6a", "7c7490", "bdb8c6", "474258", "969088", "645a78", "b0a8a0", "3a3648", "857a94"],
	"shimo": ["8a6a54", "6a7f94", "a88a6c", "54687e", "94503f", "7d8fa0", "6e5444", "b8a48c", "455a70", "9c7a5c", "7a4a48", "5e6e5e"],
	"tani": ["b85a34", "3f7078", "c98a3c", "8a3e34", "5a7a4c", "d8a860", "2f5a6a", "a06a44", "7a4a5a", "c4744c", "6a8a80", "94583a"],
	"tetsu": ["3a4458", "5c4a48", "6a6e78", "2c3240", "7a5a4c", "4a5a5e", "8a8880", "54404c", "3e4c44", "94806a", "646a80", "45383a"],
	"uzushio": ["a8433c", "7a3440", "c46a48", "3f5f78", "8c5048", "d0a068", "5a3a4c", "b4544a", "4a7078", "944038", "cbb48c", "6a4a44"],
}
## ikinci kumaş (8): başlık, atkı, pantolon
const KUMAS2_KOY := {
	"suna": ["f0e6cc", "e2cfa4", "b0603c", "d6b27c", "f4eedd", "8c4a34", "c99a5c", "a88c68"],
	"kiri": ["39454f", "5d6f7c", "c9d0d2", "46606a", "6e6a80", "8fa0a4", "2c363f", "506a66"],
	"kumo": ["4a4440", "6a5a48", "c49a3c", "3e4652", "8a3f34", "585f66", "2e3038", "9a7a4c"],
	"iwa": ["6a4a38", "8a3438", "4a3a32", "a87a4c", "5c4438", "7a2c34", "54483c", "96683f"],
	"ame": ["3a3f4c", "5c5470", "4a525e", "70788a", "2f323c", "645a78", "485864", "57505f"],
	"yu": ["d9b05c", "b8433a", "2f4672", "e7e0d0", "7a4a6a", "5c8a7a", "c97a4c", "44546a"],
	"nami": ["6b5a48", "4a5a68", "8a7a60", "35506a", "a84a42", "5a6a5c", "7a5a44", "3c4650"],
	"taki": ["7a3a4c", "d8d2b8", "5a4468", "3a4a50", "9a6a44", "46606a", "b8a878", "6a3e58"],
	"kusa": ["5a4a34", "7a6a48", "c4b888", "4a5a34", "8a6a3c", "3f4a34", "a08a54", "6a7a4c"],
	"oto": ["4a4460", "6a4690", "35313f", "8a7aa8", "5a5468", "c0b8c8", "443a58", "706878"],
	"shimo": ["5a4a3e", "a8483c", "d8ccb8", "465668", "7a6450", "c49a5c", "3c4650", "8a5a4c"],
	"tani": ["2f5a6a", "d8a050", "7a3a30", "e0cba0", "4a6a54", "a8583c", "3c4a5c", "c48a54"],
	"tetsu": ["2a2c36", "5a5a60", "8a3a38", "40464e", "6e6458", "303a44", "a09888", "4c3c40"],
	"uzushio": ["e0d4bc", "4a5a6a", "b88a4c", "5a3038", "c9b48c", "3c4a58", "8a5a48", "d0c4ac"],
}
## saç: Uzumaki kızılı, Kumo'nun ak / kızıl saçı, Shimo'nun açık saçı...
const SAC_KOY := {
	"kumo": ["d9d2c2", "8a3a30", "2a211d", "c9a860", "e8e4da", "4a2c22"], "uzushio": ["b8382c", "9c2c28", "cc4a34", "8a2a2a", "b8382c", "6a2a28"], "suna": ["5b3a24", "3d2b20", "8a4a30", "7a5c40", "2a211d", "6f6c6a"],
	"shimo": ["8a6a48", "b89a6c", "5b3a24", "3d2b20", "a88458", "8a8886"], "ame": ["3a2f4a", "2a3a3c", "15161c", "4a3a34", "5a3a5c", "6f6c6a"], "taki": ["2a211d", "3a6a5c", "3d2b20", "15161c", "4a3a4c", "6f6c6a"], "kiri": ["2c3450", "7a8ca0", "15161c", "3d2b20", "4a4668", "6f6c6a"],
	"oto": ["15161c", "6a6478", "2a211d", "4a3a34", "8a8694", "3a2f4a"],
}
const KUMAS_GENEL := ["4a6d86", "a3553f", "6f8a55", "c79247", "77577a", "57647a", "cbb891", "66503f", "8e3d38", "527d74", "ddd3be", "3f4d42"]

static var olc := {}        # test ölçümü

var vl: Node                # VillageLife (köy, evre, sokak bilgisi)
var saat := 0.0
var koy := ""
var kok := Vector3.ZERO     # MultiMesh'lerin yerel sıfırı (büyük koordinatta titreme olmasın)
var hedef := 0
var canli := 0
var _mm := []               # [tip][0 yakın, 1 uzak]
var _mi := []
var _sira_li := []          # [tip][0 yakın, 1 uzak] -> o modelde görünen kişiler (sıkışık dizi)
var _goz := [PackedInt32Array(), PackedInt32Array()]   # [model][kişi] -> dizideki yeri, -1 yok
var _mat := []
var _hazir := false
var _yollar := {}           # köy -> [{p, u (birikimli boy), hw, ana}]
var _dugum := {}            # köy -> hücre -> [[yol, u]]
var _ornek := {}            # köy -> hücre (48 m) -> [[yol, u, Vector2, ağırlık]]
var _yakin: Array = []      # penceredeki örnekler
var _yakin_t := 0.0
var _sira := 0
var _korku_t := 0.0
var _suc := {"t": -99.0, "n": 0, "vid": ""}

var tipi := PackedInt32Array()
var yeri := PackedInt32Array()
var har := PackedInt32Array()
var lod := PackedInt32Array()
var bas := PackedVector3Array()
var yon := PackedVector3Array()
var hiz := PackedFloat32Array()
var t0 := PackedFloat64Array()
var tson := PackedFloat64Array()
var yolu := PackedInt32Array()
var u := PackedFloat32Array()
var isaret := PackedFloat32Array()
var yan := PackedFloat32Array()
var tohum := PackedInt32Array()
var faz := PackedFloat32Array()
var boy := PackedFloat32Array()
var can := PackedFloat32Array()
var korku := PackedFloat64Array()
var korkulan := PackedVector3Array()
var vurus := PackedFloat64Array()
var takil := PackedInt32Array()
var yuva := PackedInt32Array()      # kişinin iş yeri (-1: gezen)
var yuk := PackedInt32Array()       # taşıdığı yük (0 yok; YUKLU'ya bak)
var cik := PackedInt32Array()       # işinden ayrılıyor: önce tezgâhın yanından çıkar
var _yer := {}              # köy -> [{p, a, is, yol, u, sans}]
var _yer_h := {}            # köy -> hücre (48 m) -> [yer no]
var _yer_dolu := PackedInt32Array()
var _yer_t := PackedFloat64Array()
var _yer_yakin := PackedInt32Array()
var isli := 0


func _enter_tree() -> void:
	add_to_group("kalabalik")
	Combat.kalabalik = self


func _exit_tree() -> void:
	if Combat.kalabalik == self:
		Combat.kalabalik = null


func _ready() -> void:
	top_level = true
	for d in [tipi, yeri, har, lod, bas, yon, hiz, t0, tson, yolu, u, isaret, yan, tohum, faz, boy, can, korku, korkulan, vurus, takil, yuva, cik, yuk]:
		d.resize(EN)
	yuva.fill(-1)
	for q in 2:
		_goz[q].resize(EN)
		_goz[q].fill(-1)
	var sh: Shader = load("res://shaders/kalabalik.gdshader")
	var dok: Texture2D = load(YOL + "yuz.png")
	var ek: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(YOL + "eklem.json"))
	var i := 0
	var t := 0
	for ad in TIPLER:
		var sahne: Node = (load(YOL + ad + ".glb") as PackedScene).instantiate()
		var m := ShaderMaterial.new()
		m.shader = sh
		m.set_shader_parameter("yuz", dok)
		var e := PackedVector3Array()
		for k in ["kalca", "boyun", "omuz_l", "dirsek_l", "omuz_r", "dirsek_r", "bacak_l", "diz_l", "bacak_r", "diz_r"]:
			var q: Array = ek[ad][k]
			e.append(Vector3(q[0], q[1], q[2]))
		m.set_shader_parameter("eklem", e)
		m.set_shader_parameter("adim", 0.95 if ad == "cocuk" else (0.95 if ad == "yasli" else 1.35))
		m.set_shader_parameter("uzak", PENCERE + 8.0)
		_mat.append(m)
		var ikili := []
		var goster := []
		for h in ["_a", "_b"]:
			var mes: Mesh = null
			for n in sahne.find_children("*", "MeshInstance3D", true, false):
				if String(n.name).ends_with(h):
					mes = n.mesh
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_custom_data = true
			mm.mesh = mes
			mm.instance_count = TIPLER[ad]
			mm.visible_instance_count = 0
			var mi := MultiMeshInstance3D.new()
			mi.multimesh = mm
			mi.material_override = m
			mi.custom_aabb = AABB(Vector3(-400, -200, -400), Vector3(800, 400, 800))
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if h == "_a" else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(mi)
			ikili.append(mm)
			goster.append(mi)
			for k in mm.instance_count:
				mm.set_instance_transform(k, Transform3D(Basis(), Vector3.ZERO))
				mm.set_instance_custom_data(k, Color(YOK, 0, 0, 0))
		_mm.append(ikili)
		_sira_li.append([[], []])
		_mi.append(goster)
		sahne.free()
		for k in TIPLER[ad]:
			tipi[i] = t
			yeri[i] = k
			har[i] = YOK
			tohum[i] = randi() % 50
			boy[i] = randf_range(0.95, 1.05)
			i += 1
		t += 1
	_renk("")
	visible = false
	_hazir = true


## Köyün kendi halkı: kalabalik/<köy>/<tip>.glb (plan/blender/kalabalik/halk.py). Konoha ve klasörü olmayan yer ortak takımı kullanır.
static func dosya(vid: String, ad: String) -> String:
	var f := YOL + vid + "/" + ad + ".glb"
	return f if vid != "" and ResourceLoader.exists(f) else YOL + ad + ".glb"


static func eklemler(vid: String) -> Dictionary:
	var f := YOL + vid + "/eklem.json"
	return JSON.parse_string(FileAccess.get_file_as_string(f if vid != "" and FileAccess.file_exists(f) else YOL + "eklem.json"))


static func renkleri(vid: String) -> Array:
	return [["kumas", KUMAS.get(vid, KUMAS_GENEL)], ["kumas2", KUMAS2_KOY.get(vid, KUMAS2)], ["saclar", SAC_KOY.get(vid, SAC)],
		["tenler", TEN_KOYU if vid == "kumo" else (TEN_GUNES if vid in ["suna", "iwa", "tani", "nami"] else TEN)]]


var _model_koy := ""
var _model_ist := ""
## Köy modelleri arka planda yüklenir; hazır olunca true (girişte takılma olmasın)
func _model_hazir(vid: String) -> bool:
	if vid == _model_koy:
		return true
	if _model_ist != vid:
		_model_ist = vid
		for ad in TIPLER:
			ResourceLoader.load_threaded_request(dosya(vid, ad))
	for ad in TIPLER:
		if ResourceLoader.load_threaded_get_status(dosya(vid, ad)) == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			return false
	var ek := eklemler(vid)
	var t := 0
	for ad in TIPLER:
		var f := dosya(vid, ad)
		var pk: PackedScene = ResourceLoader.load_threaded_get(f) if ResourceLoader.load_threaded_get_status(f) == ResourceLoader.THREAD_LOAD_LOADED else load(f)
		var sahne := pk.instantiate()
		for n in sahne.find_children("*", "MeshInstance3D", true, false):
			(_mm[t][0 if String(n.name).ends_with("_a") else 1] as MultiMesh).mesh = n.mesh
		sahne.free()
		var e := PackedVector3Array()
		for k in ["kalca", "boyun", "omuz_l", "dirsek_l", "omuz_r", "dirsek_r", "bacak_l", "diz_l", "bacak_r", "diz_r"]:
			var q: Array = ek[ad][k]
			e.append(Vector3(q[0], q[1], q[2]))
		_mat[t].set_shader_parameter("eklem", e)
		t += 1
	_model_koy = vid
	_model_ist = ""
	return true


func _renk(vid: String) -> void:
	var c := func(l: Array) -> PackedColorArray:
		var o := PackedColorArray()
		for h in l:
			o.append(Color(h))
		return o
	for m in _mat:
		for r in renkleri(vid):
			m.set_shader_parameter(r[0], c.call(r[1]))


# ------------------------------------------------------------------ sokaklar
## Köyün sokakları: her yolun noktaları (dünya x, z), birikimli boyu; 12 m'de bir örnek (doğuş yeri), kavşak ızgarası
func _yol_kur(v: Dictionary) -> void:
	var vid := String(v["id"])
	if _yollar.has(vid):
		return
	var c := Vector2(float(v["x"]), float(v["y"]))
	var r := float(v["r"])
	var idx := {}
	for e in Game.road_segments_near(c, r):
		idx[e.x] = true
	var L := []
	var D := {}
	var O := {}
	var ara := false
	for k in idx:
		ara = ara or Game.roads[k]["kind"] == "lane"
	var kb = Game.konoha_bl if vid == "konoha" and Game.konoha_bl != null and Game.konoha_bl.has_method("in_uchiha") else null
	for k in idx:
		var rd: Dictionary = Game.roads[k]
		var tur := String(rd["kind"])
		if not tur in ["street", "road", "lane"]:
			continue
		var P := PackedVector2Array()
		var U := PackedFloat32Array()
		var top := 0.0
		for q in rd["pts"]:
			var w := Vector2(q.x, -q.y)
			if (q as Vector2).distance_to(c) > r * 0.97 or (kb != null and kb.in_uchiha(Vector3(w.x, 0, w.y))):   # köy dışı / Uchiha semti: yol orada kesilir
				if P.size() > 1:
					_yol_ekle(L, D, O, P, U, rd, ara)
				P = PackedVector2Array()
				U = PackedFloat32Array()
				top = 0.0
				continue
			if P.size() > 0:
				top += P[P.size() - 1].distance_to(w)
			P.append(w)
			U.append(top)
		if P.size() > 1:
			_yol_ekle(L, D, O, P, U, rd, ara)
	# tepelere kurulu köyün haritada sokağı yok: kendi yaya ağı (plan/kumo_yaya.py; köprüler dahil)
	var yf := "res://data/world/sehir/%s_yaya.json" % vid
	if FileAccess.file_exists(yf):
		for y in JSON.parse_string(FileAccess.get_file_as_string(yf))["yol"]:
			var P2 := PackedVector2Array()
			var U2 := PackedFloat32Array()
			var t2 := 0.0
			for q in y["pts"]:
				var w2 := Vector2(c.x + float(q[0]), -c.y + float(q[1]))
				if P2.size() > 0:
					t2 += P2[P2.size() - 1].distance_to(w2)
				P2.append(w2)
				U2.append(t2)
			_yol_ekle(L, D, O, P2, U2, {"kind": "road" if y["ana"] else "lane", "hw": float(y["hw"])}, false)
	_yollar[vid] = L
	_dugum[vid] = D
	_ornek[vid] = O


func _yol_ekle(L: Array, D: Dictionary, O: Dictionary, P: PackedVector2Array, U: PackedFloat32Array, rd: Dictionary, ara: bool) -> void:
	var boyu := U[U.size() - 1]
	if boyu < 6.0:
		return
	var tur := String(rd["kind"])
	var ana := tur == "road" or (ara and tur == "street")
	var no := L.size()
	L.append({"p": P, "u": U, "hw": clampf(float(rd.get("hw", 2.8 if tur == "lane" else 4.8)) - 0.7, 0.35, 5.0), "ana": ana})
	for i in P.size():
		var h := Vector2i(floori(P[i].x / 8.0), floori(P[i].y / 8.0))
		if not D.has(h):
			D[h] = []
		D[h].append([no, U[i]])
	var s := randf() * 12.0
	while s < boyu:
		var q := _nokta(L[no], s, 0.0)
		var h2 := Vector2i(floori(q.x / 48.0), floori(q.y / 48.0))
		if not O.has(h2):
			O[h2] = []
		O[h2].append([no, s, q, 2.4 if ana else 1.0])
		s += 12.0


func _nokta(rd: Dictionary, s: float, kay: float) -> Vector2:
	var U: PackedFloat32Array = rd["u"]
	var P: PackedVector2Array = rd["p"]
	var i := clampi(U.bsearch(s) - 1, 0, P.size() - 2)
	var a := P[i]
	var b := P[i + 1]
	var d := b - a
	var n := d.length()
	if n < 0.01:
		return a
	return a + d * clampf((s - U[i]) / n, 0.0, 1.0) + d.orthogonal() / n * kay


# ------------------------------------------------------------------ kişi
func konum(i: int) -> Vector3:
	var h := har[i]
	if h == YURUR or h == KACAR:
		return bas[i] + yon[i] * (hiz[i] * float(minf(saat, tson[i]) - t0[i]))
	return bas[i]


func _yaz(i: int) -> void:
	var y := yon[i]
	var b := Basis(Vector3(y.z, 0, -y.x), Vector3.UP, y) * Basis.from_scale(Vector3.ONE * boy[i])
	var hr: int = har[i]
	if yuk[i] > 0 and (hr == YURUR or hr == DURUR):
		hr = YUKLU + yuk[i] + (3 if hr == DURUR else 0)
	var c := Color(float(hr + KOD * tohum[i]), fposmod(t0[i], 16.0), hiz[i] / boy[i], faz[i])
	if har[i] == YOK:
		_sakla(i, lod[i])
		return
	var l := lod[i]
	var mm: MultiMesh = _mm[tipi[i]][l]
	var g: Array = _sira_li[tipi[i]][l]
	var s: int = _goz[l][i]
	if s < 0:      # dizinin sonuna girer: yalnız görünen kişiler çizilir (gizliler de her karede ve her gölge katında işleniyordu)
		s = g.size()
		g.append(i)
		_goz[l][i] = s
		mm.visible_instance_count = g.size()
	mm.set_instance_transform(s, Transform3D(b, bas[i] - kok))
	mm.set_instance_custom_data(s, c)


## Kişiyi l modelinden çıkarır; boşalan yere sondaki kişi geçer
func _sakla(i: int, l: int) -> void:
	var s: int = _goz[l][i]
	if s < 0:
		return
	var g: Array = _sira_li[tipi[i]][l]
	var son: int = g.pop_back()
	_goz[l][i] = -1
	var mm: MultiMesh = _mm[tipi[i]][l]
	mm.visible_instance_count = g.size()
	if son != i:
		g[s] = son
		_goz[l][son] = s
		if lod[son] == l and har[son] != YOK:
			_yaz(son)
		else:
			mm.set_instance_custom_data(s, Color(YOK, 0, 0, 0))


func _kaldir(i: int) -> void:
	if har[i] != YOK:
		_yerden(i, 4.0)
		har[i] = YOK
		canli -= 1
		_sakla(i, lod[i])


func _ayakta(h: int) -> bool:
	return h < DUSER or h > YOK


## Kişi iş yerini bırakır; yer 'bek' saniye boş kalır
func _yerden(i: int, bek: float) -> void:
	cik[i] = 0
	if yuva[i] < 0:
		return
	_yer_dolu[yuva[i]] = -1
	_yer_t[yuva[i]] = saat + bek
	yuva[i] = -1
	isli -= 1


## Köyün iş yerleri: tezgâh başı, ocak, ağ, bank... (plan verisi, köy merkezine göre)
func _yer_kur(v: Dictionary) -> void:
	var vid := String(v["id"])
	if not _yer.has(vid):
		var KB = load("res://scripts/world/koy_plan_bl.gd")
		var kur = KB.sonlar.get(vid) if vid != "suna" else load("res://scripts/world/suna_bl.gd").son
		if kur == null and (KB.var_mi_koy(vid) or vid in ["konoha", "kumo"]):      # köy daha kuruluyor: iş yerleri bitince
			_yer_h[vid] = {}
			return
		var bos: PackedVector2Array = kur.sokak_yok if kur != null else PackedVector2Array()
		var L := []
		var H := {}
		var f := "res://data/world/sehir/%s.json" % vid
		var so: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(f)).get("sokak", {}) if FileAccess.file_exists(f) else {}
		var hep: Array = so.get("usta", []).duplicate()
		for m in so.get("musteri", []):
			hep.append([m[0], m[1], m[2], "musteri"])
		for w in hep:
			var yok := false
			for b in bos:
				yok = yok or absf(b.x - float(w[0])) < 2.7 and absf(b.y - float(w[1])) < 2.7
			if yok:
				continue
			var p := Vector2(float(v["x"]) + float(w[0]), -float(v["y"]) + float(w[1]))
			var en := 400.0
			var yk: Array = []
			var h := Vector2i(floori(p.x / 8.0), floori(p.y / 8.0))
			for dx in range(-2, 3):
				for dz in range(-2, 3):
					for e in _dugum[vid].get(h + Vector2i(dx, dz), []):
						var d := _nokta(_yollar[vid][e[0]], e[1], 0.0).distance_squared_to(p)
						if d < en:
							en = d
							yk = e
			if yk.is_empty():
				continue
			var k := Vector2i(floori(p.x / 48.0), floori(p.y / 48.0))
			if not H.has(k):
				H[k] = []
			H[k].append(L.size())
			L.append({"p": p, "a": float(w[2]), "is": String(w[3]), "yol": yk[0], "u": yk[1], "sans": randf()})
		_yer[vid] = L
		_yer_h[vid] = H
	_yer_dolu.resize(_yer[vid].size())
	_yer_dolu.fill(-1)
	_yer_t.resize(_yer[vid].size())
	_yer_t.fill(0.0)


## Boş iş yerlerine kişi: köye girişte hepsi, sonra yalnız göz önünde değilken
func _ise_koy(ilk: bool) -> void:
	var ben := _ben()
	var cam := get_viewport().get_camera_3d()
	var pay: float = IS_EVRE.get(String(vl.phase), 1.0) * (0.0 if _alarm else 1.0)
	var az := clampf(float(Game.npc_scale), 0.4, 1.0)
	var kac := 400 if ilk else 3
	for s in _yer_yakin:
		if _yer_dolu[s] >= 0 or _yer_t[s] > saat:
			continue
		var y: Dictionary = _yer[koy][s]
		# tezgâh gündüz sahipsiz kalmaz
		if y["sans"] > pay * (1.0 if y["is"] in ["sat", "pisir"] else az) and not (y["is"] == "pisir" and not _alarm and y["sans"] < pay * 4.0):
			continue
		var q: Vector2 = y["p"]
		if _sahne.z > 0.0 and q.distance_to(Vector2(_sahne.x, _sahne.y)) < _sahne.z + 1.5:
			continue
		var p := Vector3(q.x, Game.ground_height(q.x, q.y), q.y)
		var d := p.distance_to(ben)
		if not ilk and d < 78.0 and (d < 30.0 or cam == null or -cam.global_transform.basis.z.dot(p - cam.global_position) > -4.0):
			continue
		var b := _bos(1, IS_TIP[y["is"]])
		if b.is_empty():
			continue
		var i := b[0]
		var m: bool = y["is"] == "musteri"
		_koy_kisi(i, p, Vector3(sin(y["a"]), 0, cos(y["a"])), (KONUSUR if randf() < 0.45 else DURUR) if m else int(IS_HAR[y["is"]]), randf_range(18.0, 70.0) if m else 1.0e7, [y["yol"], y["u"]], randf_range(-0.6, 0.6))
		yuva[i] = s
		_yer_dolu[s] = i
		isli += 1
		kac -= 1
		if kac <= 0:
			return


## İşi biten / kaçan kişi tezgâhın arkasından yana çıkar (dümdüz yola yürüse tezgâhın içinden geçerdi)
func _yana_cik(i: int, sp: PhysicsDirectSpaceState3D, kacis: bool) -> bool:
	var p := bas[i]
	var sag := Vector3(yon[i].z, 0, -yon[i].x).normalized()
	for k in ([1.0, -1.0] if randf() < 0.5 else [-1.0, 1.0]):
		for n in [2.1, 1.2]:
			if sp.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.9, p + sag * k * (n + 0.3) + Vector3.UP * 0.9, 1)).is_empty():
				var q: Vector3 = p + sag * k * n
				yon[i] = Vector3(sag.x * k, (_zemin(sp, q.x, q.z) - p.y) / n, sag.z * k)
				har[i] = KACAR if kacis else YURUR
				hiz[i] = 3.6 if kacis else 1.0
				t0[i] = saat
				tson[i] = saat + n / hiz[i]
				_yaz(i)
				return true
	return false


## Sahne alanı (tören, ölüm): içindekiler başka sokağa taşınır; yolu alana düşen durur ve sahneye dönüp izler
var _sahne := Vector4.ZERO   # x, z, yarıçap, kapanış saati
var _sahne_t := 0.0
func sahne_ac(p: Vector3, r: float, sure := 90.0) -> void:
	_sahne = Vector4(p.x, p.z, r, saat + sure)
	for i in EN:
		if har[i] != YOK and har[i] != YATAR and har[i] != DUSER:
			var q := konum(i)
			if Vector2(q.x - p.x, q.z - p.z).length() < r:
				_kaldir(i)
				tson[i] = saat + randf_range(0.5, 3.0)


func sahne_kapa() -> void:
	if _sahne.z <= 0.0:
		return
	_sahne = Vector4.ZERO
	for i in EN:
		if har[i] == DURUR and tson[i] > saat + 30.0:
			tson[i] = saat + randf_range(0.5, 6.0)


func _sahne_izle() -> void:
	if saat > _sahne.w:
		sahne_kapa()
		return
	for i in EN:
		if har[i] == YURUR:
			var p := konum(i)
			var d := Vector2(_sahne.x - p.x, _sahne.y - p.z)
			if d.length() < _sahne.z + 1.2 and d.length() > 0.1:
				bas[i] = p
				yon[i] = Vector3(d.x, 0, d.y).normalized()
				har[i] = DURUR
				hiz[i] = 0.0
				t0[i] = saat
				tson[i] = _sahne.w + 1.0
				_yaz(i)


func _zemin(sp: PhysicsDirectSpaceState3D, x: float, z: float) -> float:
	var g := Game.ground_height(x, z)
	var r := sp.intersect_ray(PhysicsRayQueryParameters3D.create(Vector3(x, g + 2.3, z), Vector3(x, g - 2.0, z), 1))
	if not r.is_empty() and (r["normal"] as Vector3).y > 0.6:
		return (r["position"] as Vector3).y
	return g


## Kişi köşeye vardı: yolda bir sonraki noktaya döner (kavşakta bazen başka sokağa sapar)
func _adimla(i: int, sp: PhysicsDirectSpaceState3D) -> void:
	var p := konum(i)
	faz[i] = fposmod(faz[i] + float(minf(saat, tson[i]) - t0[i]) * hiz[i] / (boy[i] * (0.95 if TIPLER.keys()[tipi[i]] in ["cocuk", "yasli"] else 1.35) * (1.75 if har[i] == KACAR else 1.0)), 1.0) if har[i] == YURUR or har[i] == KACAR else randf()
	var L: Array = _yollar[koy]
	var kacis := korku[i] > saat
	if yuva[i] >= 0:
		_yerden(i, randf_range(25.0, 70.0))
		bas[i] = p
		if _yana_cik(i, sp, kacis):
			return
	if not kacis and har[i] == YURUR and randf() < 0.05:      # arada durur, çevresine bakar
		bas[i] = p
		har[i] = DURUR
		hiz[i] = 0.0
		t0[i] = saat
		tson[i] = saat + randf_range(2.5, 9.0)
		_yaz(i)
		return
	var rd: Dictionary = L[yolu[i]]
	var son: float = rd["u"][rd["u"].size() - 1]
	var uc := (isaret[i] > 0.0 and u[i] > son - 1.0) or (isaret[i] < 0.0 and u[i] < 1.0)
	if uc or randf() < (0.3 if kacis else 0.16):
		var sec := []
		var h := Vector2i(floori(p.x / 8.0), floori(p.z / 8.0))
		for dx in [-1, 0, 1]:
			for dz in [-1, 0, 1]:
				for e in _dugum[koy].get(h + Vector2i(dx, dz), []):
					if e[0] != yolu[i] and _nokta(L[e[0]], e[1], 0.0).distance_squared_to(Vector2(p.x, p.z)) < 64.0:
						sec.append(e)
		if not sec.is_empty():
			var e: Array = sec.pick_random()
			yolu[i] = e[0]
			u[i] = e[1]
			rd = L[yolu[i]]
			son = rd["u"][rd["u"].size() - 1]
			isaret[i] = 1.0 if u[i] < son * 0.5 else -1.0
			yan[i] = randf_range(-1.0, 1.0) * float(rd["hw"])
		elif uc:
			isaret[i] = -isaret[i]
			yan[i] = -yan[i]
	if kacis:      # tehlikeden uzaklaşan yön
		var ile := _nokta(rd, u[i] + isaret[i] * 6.0, 0.0)
		var ger := _nokta(rd, u[i] - isaret[i] * 6.0, 0.0)
		var k := Vector2(korkulan[i].x, korkulan[i].z)
		if ile.distance_squared_to(k) < ger.distance_squared_to(k) and not uc:
			isaret[i] = -isaret[i]
	u[i] = clampf(u[i] + isaret[i] * randf_range(5.0, 9.0), 0.0, son)
	var q := _nokta(rd, u[i], yan[i])
	var y := _zemin(sp, q.x, q.y)
	var d := Vector3(q.x - p.x, 0, q.y - p.z)
	var n := d.length()
	if n < 0.4:
		tson[i] = saat + 0.05
		t0[i] = saat
		bas[i] = p
		return
	var engel := sp.intersect_ray(PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.9, Vector3(q.x, y + 0.9, q.y), 1))
	if not engel.is_empty() or absf(y - p.y) > n * 0.75 + 0.3:
		takil[i] += 1
		isaret[i] = -isaret[i]
		yan[i] = randf_range(-0.6, 0.6) * float(rd["hw"])
		if takil[i] > 3:
			_kaldir(i)      # çıkmazda kaldı: başka sokakta yeniden başlar
			return
		bas[i] = p
		har[i] = DURUR
		hiz[i] = 0.0
		t0[i] = saat
		tson[i] = saat + randf_range(0.2, 0.7)
		_yaz(i)
		return
	takil[i] = 0
	bas[i] = p
	yon[i] = Vector3(d.x / n, (y - p.y) / n, d.z / n)
	har[i] = KACAR if kacis else YURUR
	hiz[i] = randf_range(4.2, 5.2) if kacis else [1.15, 1.1, 1.3, 1.25, 1.35, 1.2, 0.72, 1.5][tipi[i]] * randf_range(0.88, 1.12)
	t0[i] = saat
	tson[i] = saat + n / hiz[i]
	_yaz(i)


func _bos(kac: int, tip: Array = []) -> PackedInt32Array:
	var o := PackedInt32Array()
	var b := randi() % EN
	for k in EN:
		var i := (b + k * 37) % EN
		if har[i] == YOK and tson[i] <= saat and (tip.is_empty() or tipi[i] in tip):
			o.append(i)
			if o.size() >= kac:
				break
	return o


## Yolda yük taşıyanlar: köyün alışkanlığı (Suna'da başta testi, Kiri / Nami'de sırıkta balık, Iwa'da kucakta taş...)
const YUK := {"konoha": [0.10, 0.03, 0.03], "suna": [0.05, 0.22, 0.04], "kiri": [0.10, 0.02, 0.12], "kumo": [0.08, 0.14, 0.05], "iwa": [0.18, 0.05, 0.08], "ame": [0.12, 0.0, 0.03],
	"yu": [0.15, 0.03, 0.07], "nami": [0.10, 0.04, 0.18], "taki": [0.05, 0.07, 0.16], "kusa": [0.12, 0.10, 0.10], "oto": [0.09, 0.02, 0.12], "shimo": [0.18, 0.0, 0.08],
	"tani": [0.10, 0.16, 0.05], "tetsu": [0.12, 0.0, 0.10], "uzushio": [0.14, 0.05, 0.08]}
func _yuk_sec(i: int) -> int:
	var t := tipi[i]
	if t >= 6:      # yaşlı ve çocuk yük taşımaz
		return 0
	var p: Array = YUK.get(koy, [0.08, 0.02, 0.04])
	var r := randf()
	if r < float(p[0]):
		return 1
	if r < float(p[0]) + float(p[1]) * 2.0 and r >= float(p[0]):
		return 2 if t < 3 else 0      # başta kadınlar taşır (pay iki katı: yarısı erkek)
	if r > 1.0 - float(p[2]) * 1.5:
		return 3 if t in [1, 3, 4] else 0
	return 0


func _koy_kisi(i: int, p: Vector3, y: Vector3, h: int, sure: float, e: Array, kay: float) -> void:
	bas[i] = p
	yon[i] = y
	har[i] = h
	hiz[i] = 0.0
	t0[i] = saat
	tson[i] = saat + sure
	yuk[i] = _yuk_sec(i) if h == YURUR or h == DURUR and sure < 17.0 else 0
	yolu[i] = e[0]
	u[i] = e[1]
	isaret[i] = 1.0 if randf() < 0.5 else -1.0
	yan[i] = kay
	faz[i] = randf()
	can[i] = CAN * (0.6 if TIPLER.keys()[tipi[i]] in ["cocuk", "yasli"] else 1.0)
	korku[i] = 0.0
	takil[i] = 0
	lod[i] = 0 if p.distance_squared_to(_ben()) < YAKIN * YAKIN else 1
	_sakla(i, 1 - lod[i])
	canli += 1
	_yaz(i)


## Yeni kişi / grup: pencere içindeki bir sokak noktasına. ilk = köye girişte her yer, sonra yalnız uzakta ya da arkada (göz önünde belirmez)
func _yerlestir(sp: PhysicsDirectSpaceState3D, ilk: bool) -> void:
	if _yakin.is_empty():
		return
	var ben := _ben()
	var cam := get_viewport().get_camera_3d()
	for den in 9:
		var e: Array = _yakin.pick_random()
		if randf() * 2.4 > float(e[3]):
			continue
		var q: Vector2 = e[2]
		var d := q.distance_to(Vector2(ben.x, ben.z))
		if _sahne.z > 0.0 and q.distance_to(Vector2(_sahne.x, _sahne.y)) < _sahne.z + 1.5:
			continue
		if d < 6.0 or d > PENCERE - 6.0 or randf() > clampf(1.3 - d / (PENCERE * 0.75), 0.2, 1.0):   # sokak oyuncunun çevresinde daha dolu
			continue
		if not ilk and d < 78.0:
			if d < 30.0 or cam == null or -cam.global_transform.basis.z.dot(Vector3(q.x, ben.y, q.y) - cam.global_position) > -4.0:
				continue
		var rd: Dictionary = _yollar[koy][e[0]]
		var grup := randf()
		if grup < 0.2 and String(vl.phase) != "gece":      # yol kenarında sohbet: 2-3 kişi yüz yüze
			var s := _bos(2 if randf() < 0.65 else 3)
			if s.size() < 2:
				return
			var m := _nokta(rd, e[1], float(rd["hw"]) * (1.0 if randf() < 0.5 else -1.0))
			var a0 := randf() * TAU
			for k in s.size():
				var a := a0 + TAU * k / s.size() + randf_range(-0.2, 0.2)
				var x := m.x + sin(a) * 0.62
				var z := m.y + cos(a) * 0.62
				_koy_kisi(s[k], Vector3(x, _zemin(sp, x, z), z), Vector3(-sin(a), 0, -cos(a)), KONUSUR, randf_range(25.0, 90.0), e, randf_range(-1.0, 1.0) * float(rd["hw"]))
			return
		var b := _bos(1)
		if b.is_empty():
			return
		var kay := randf_range(-1.0, 1.0) * float(rd["hw"])
		var p := _nokta(rd, e[1], kay)
		var a2 := randf() * TAU
		_koy_kisi(b[0], Vector3(p.x, _zemin(sp, p.x, p.y), p.y), Vector3(sin(a2), 0, cos(a2)), DURUR, randf_range(3.0, 14.0) if grup > 0.9 else 0.0, e, kay)
		return


# ------------------------------------------------------------------ döngü
func _ben() -> Vector3:
	return Game.player_anchor() if Game.player != null else Vector3.ZERO


func temizle() -> void:
	for i in EN:
		_kaldir(i)
		tson[i] = 0.0
	canli = 0
	isli = 0
	yuva.fill(-1)
	_yer_dolu.fill(-1)


func _process(dt: float) -> void:
	if not visible:
		return
	saat += dt
	var s := fposmod(saat, 1024.0)
	for m in _mat:
		m.set_shader_parameter("saat", s)


func _physics_process(dt: float) -> void:
	if not _hazir or Game.player == null or Game.world == null or Game.paused:
		return
	_yakin_t -= dt
	if _sahne.z > 0.0:
		_sahne_t -= dt
		if _sahne_t <= 0.0:
			_sahne_t = 0.12
			_sahne_izle()
	var ben := _ben()
	var ilk := false
	if _yakin_t <= 0.0:
		_yakin_t = 0.7
		var v: Dictionary = vl._village_at(ben) if Interiors.inst == null or Interiors.inst.inside == "" else {}
		if int(ChuninExam.stage) in [2, 3, 4, 5]:
			v = {}      # sınav sürerken alanda sıradan halk olmaz (VillageLife ile aynı kural)
		var vid := String(v.get("id", ""))
		if vid != "" and vid != koy and vid != "konoha":      # köy kurulurken başlamaz: köprülerin yüksekliği henüz yok, halk suyun dibine konuyordu
			var vs = Game.find_named(Game.world, "VillageStream") if Game.world else null
			if vs != null and not bool((vs.built.get(vid, {}) as Dictionary).get("done", false)):
				vid = ""
		if vid != "" and vid != koy and not _model_hazir(vid):
			_yakin_t = 0.1
			vid = ""
		if vid != koy:
			temizle()
			koy = vid
			visible = vid != ""
			if vid != "":
				_yol_kur(v)
				_yer_kur(v)
				_renk(vid)
				kok = ben.snapped(Vector3(64, 1, 64))
				for g in _mi:
					for mi in g:
						mi.global_position = kok
				ilk = true
		if koy == "":
			return
		if ben.distance_to(kok) > 260.0:      # uzak yürüyüşte yerel sıfır da taşınır
			kok = ben.snapped(Vector3(64, 1, 64))
			for g in _mi:
				for mi in g:
					mi.global_position = kok
			for i in EN:
				if har[i] != YOK:
					_yaz(i)
		_yakin.clear()
		var ag := 0.0
		var b2 := Vector2(ben.x, ben.z)
		var hc := Vector2i(floori(b2.x / 48.0), floori(b2.y / 48.0))
		for x in range(-3, 4):
			for z in range(-3, 4):
				for e in _ornek[koy].get(hc + Vector2i(x, z), []):
					if (e[2] as Vector2).distance_squared_to(b2) < PENCERE * PENCERE:
						_yakin.append(e)
						ag += e[3]
		_yer_yakin.clear()
		for x in range(-3, 4):
			for z in range(-3, 4):
				for e in _yer_h[koy].get(hc + Vector2i(x, z), []):
					if (_yer[koy][e]["p"] as Vector2).distance_squared_to(b2) < (PENCERE - 4.0) * (PENCERE - 4.0):
						_yer_yakin.append(e)
		var alarm: bool = Orgs._raid is Dictionary and String(Orgs._raid.get("vid", "")) == koy
		_alarm = alarm
		var yagmur: bool = String(Game.world.env.weather) == "yağmur"      # yağmurda bir kısmı şemsiye açar; Ame'de hep
		for m in _mat:
			m.set_shader_parameter("semsiye", 0.34 if koy == "ame" else (0.22 if yagmur else 0.0))
		var evre: float = {"sabah": 0.75, "oglen": 1.0, "aksam": 0.7, "gece": 0.07}.get(String(vl.phase), 1.0)
		if alarm:
			evre = 0.12      # alarmda sokak boşalır
			_korkut(ben, 60.0, 14.0)
		elif Game.player.has_method("in_fight") and Game.player.in_fight():
			_korkut(ben, 26.0, 7.0)
		hedef = int(minf(ag * 1.9, EN * 0.96) * evre * clampf(float(Game.npc_scale), 0.25, 1.0))
		if not _yer.has(koy):
			_yer_kur(vl._village_at(ben))
			ilk = _yer.has(koy) or ilk
		if _yer.has(koy):
			_ise_koy(ilk)
		hedef = mini(hedef, int(EN * 0.96) - isli)
		if String(vl.phase) == "gece" or alarm:      # gece tezgâhını kapatan evine yürür
			for i in EN:
				if yuva[i] >= 0 and _ayakta(har[i]) and tson[i] > saat + 60.0 and float(_yer[koy][yuva[i]]["sans"]) > IS_EVRE["gece"] * (4.0 if _yer[koy][yuva[i]]["is"] == "pisir" else 1.0):
					tson[i] = saat + randf_range(0.5, 25.0)
		if ilk:
			_ilk_n = hedef
	if koy == "":
		return
	var sp := get_world_3d().direct_space_state
	# eksikler: köye girişte hızla dolar, sonra karede en çok bir
	var kac := 10 if _ilk_n > 0 else 1
	while kac > 0 and canli - isli < hedef:
		_yerlestir(sp, _ilk_n > 0)
		_ilk_n = maxi(0, _ilk_n - 1)
		kac -= 1
	if canli - isli >= hedef:
		_ilk_n = 0
	var is_ := 0
	for i in EN:
		if har[i] != YOK and tson[i] <= saat:
			if har[i] == DUSER:
				har[i] = YATAR
				t0[i] = saat
				tson[i] = saat + 80.0
				_yaz(i)
			elif har[i] == YATAR:
				if bas[i].distance_to(ben) > 45.0:      # göz önünde kaybolmaz; yeri iki dakika boş kalır
					_kaldir(i)
					tson[i] = saat + 120.0
				else:
					tson[i] = saat + 10.0
			else:
				_adimla(i, sp)
				is_ += 1
				if is_ > 7:
					break
	# karda / kumda yürüyen köylü de iz bırakır (yakındakiler)
	_iz_t -= dt
	if _iz_t <= 0.0:
		_iz_t = 1.0
		_iz_var = int(Game.biome_at(ben.x, ben.z)) in [1, 3, 8, 13, 15]
	if _iz_var:   # herkes ~0.12 sn'de bir, karelere bölünmüş (hepsi aynı karede takılma yapıyordu)
		var GM = LazyFx.g("GroundMarks")
		_iz_s = (_iz_s + 1) % 7
		for i in range(_iz_s, EN, 7):
			if lod[i] == 0 and (har[i] == YURUR or har[i] == KACAR) and bas[i].distance_squared_to(ben) < 900.0:
				GM.yol(i, konum(i), 0.62 if har[i] == YURUR else 1.15, 0.09, boy[i] * (0.62 if TIPLER.keys()[tipi[i]] == "cocuk" else 0.94))
	# her karede kalabalığın bir dilimi: uzaklaşan taşınır, yaklaşan ayrıntılı modele geçer
	for k in 12:
		_sira = (_sira + 1) % EN
		var i := _sira
		if har[i] == YOK:
			continue
		var d := konum(i).distance_to(ben)
		if d > PENCERE + 10.0 or (yuva[i] < 0 and canli - isli > hedef + 6 and d > 60.0):
			_kaldir(i)
			continue
		var l := 0 if d < YAKIN + (4.0 if lod[i] == 0 else 0.0) else 1
		if l != lod[i]:
			_sakla(i, lod[i])
			lod[i] = l
			_yaz(i)


var _ilk_n := 0
var _iz_t := 0.0
var _iz_var := false
var _iz_s := 0
var _alarm := false


# ------------------------------------------------------------------ korku, vuruş, ölüm
func _korkut(p: Vector3, r: float, sure: float) -> void:
	for i in EN:
		if _ayakta(har[i]) and korku[i] < saat + 1.0 and konum(i).distance_squared_to(p) < r * r:
			var yeni := korku[i] <= saat
			korku[i] = saat + sure + randf() * 4.0
			korkulan[i] = p
			if yeni:
				bas[i] = konum(i)
				if har[i] == YURUR:
					har[i] = DURUR
				t0[i] = saat
				hiz[i] = 0.0
				tson[i] = saat + randf() * 0.35      # kimi hemen, kimi bir an sonra kaçar


## Alan / yumruk / silah vuruşu (Combat.hit_sphere, hit_zone): kim vurursa vursun
func vur(c: Vector3, r: float, info: Dictionary, kim: Node3D = null) -> void:
	if canli <= 0 or not visible:
		return
	var dmg := float(info.get("dmg", 0.0))
	if dmg <= 0.0 or info.get("heal", false) or c.distance_squared_to(kok) > 420.0 * 420.0:
		return
	var R := (r + 0.4) * (r + 0.4)
	var ol := 0
	var yer := Vector3.ZERO
	var kork := false
	for i in EN:
		if not _ayakta(har[i]) or vurus[i] > saat:
			continue
		var p := konum(i)
		var dx := p.x - c.x
		var dz := p.z - c.z
		var yy := dx * dx + dz * dz
		if yy > R:
			continue
		var dy := clampf(c.y, p.y + 0.1, p.y + 1.6 * boy[i]) - c.y
		if yy + dy * dy > R:
			continue
		kork = true
		yer = p
		if _yarala(i, p, dmg, kim.global_position if kim != null and is_instance_valid(kim) else c, ol < 4, Combat.krizde(kim)):
			ol += 1
	if kork:
		_korkut(c, 34.0, 11.0)
	if ol > 0:
		_suc_yaz(ol, yer, kim)


## Uçan silah / mermi: yol üstündeki ilk kişi. Çarptığı yeri verir (yoksa null)
func mermi(a: Vector3, b: Vector3, r: float, info: Dictionary, kim: Node3D = null):
	if canli <= 0 or not visible:
		return null
	if a.distance_squared_to(kok) > 420.0 * 420.0:
		return null
	var ab := b - a
	var n2 := maxf(ab.length_squared(), 0.0001)
	var en := 9.0
	var kim_i := -1
	for i in EN:
		if not _ayakta(har[i]) or vurus[i] > saat:
			continue
		var p := konum(i)
		var k := clampf((Vector2(p.x - a.x, p.z - a.z).dot(Vector2(ab.x, ab.z))) / maxf(ab.x * ab.x + ab.z * ab.z, 0.0001), 0.0, 1.0)
		var q := a + ab * k
		var dx := q.x - p.x
		var dz := q.z - p.z
		if dx * dx + dz * dz < (r + 0.24) * (r + 0.24) and q.y > p.y - 0.1 and q.y < p.y + 1.72 * boy[i] + r and k < en:
			en = k
			kim_i = i
	if kim_i < 0:
		return null
	var pt := a + ab * en
	if _yarala(kim_i, konum(kim_i), maxf(float(info.get("dmg", 0.0)), 1.0) * 1.6, pt - ab / sqrt(n2) * 3.0, true):
		_suc_yaz(1, pt, kim)
	_korkut(pt, 30.0, 10.0)
	return pt


## Beceri hedefi (world/koylu_hedef.gd): hedefini kendisi toplayan tekniklerin tek kişiye vuruşu. Öldüyse true
func hedef_vur(i: int, dmg: float, kim = null) -> bool:
	if not _ayakta(har[i]):
		return true
	if vurus[i] > saat:      # aynı vuruş alan hesabıyla zaten işledi
		return false
	var p := konum(i)
	var var_mi: bool = kim != null and is_instance_valid(kim)
	var oldu := _yarala(i, p, dmg, kim.global_position if var_mi else p + yon[i], true)
	_korkut(p, 34.0, 11.0)
	if oldu and var_mi:
		_suc_yaz(1, p, kim)
	return oldu


## Bağlı / sersem / genjutsudaki kişi olduğu yerde kalır
func hedef_tut(i: int, sure: float) -> void:
	if not _ayakta(har[i]):
		return
	if har[i] == YURUR or har[i] == KACAR:
		bas[i] = konum(i)
		har[i] = DURUR
		hiz[i] = 0.0
		t0[i] = saat
		_yaz(i)
	tson[i] = maxf(tson[i], saat + sure)


## Teknik kişiyi çekti / savurdu / kaldırdı
func hedef_tasi(i: int, q: Vector3) -> void:
	if not _ayakta(har[i]):
		return
	if yuva[i] >= 0:
		_yerden(i, 40.0)
	if har[i] != DURUR:
		t0[i] = saat
	bas[i] = q
	har[i] = DURUR
	hiz[i] = 0.0
	tson[i] = saat + 0.6
	_yaz(i)


func _yarala(i: int, p: Vector3, dmg: float, kaynak: Vector3, efekt: bool, kriz := false) -> bool:
	vurus[i] = saat + 0.22
	can[i] = maxf(can[i] - dmg, 1.0) if kriz else can[i] - dmg   # öfke krizindeki jinchūriki köylüyü yaralar, öldürmez
	var d := kaynak - p
	d.y = 0.0
	d = d.normalized() if d.length() > 0.05 else Vector3(sin(float(i)), 0, cos(float(i)))
	if efekt:
		FX.blood(p + Vector3.UP * 1.1, -d, 0.45)
	if can[i] > 0.0:
		return false
	_yerden(i, 200.0)
	bas[i] = p
	yon[i] = d      # yüzü vurana dönük, arkaya düşer
	har[i] = DUSER
	hiz[i] = 0.0
	t0[i] = saat
	tson[i] = saat + 1.1
	_yaz(i)
	olc["olen"] = int(olc.get("olen", 0)) + 1
	return true


## Oyuncu öldürdüyse suç. Bir anda düşenler tek olaydır; köyüne bağlıyken ilki kaza sayılır (2026-11-29: "yanlışlıkla vursan hemen kaçak
## oluyorsun"), ardı gelirse muhafızlar ve kaçaklık. Kaçakken gören olursa köy alarma geçer (Crime ile aynı kural).
func _suc_yaz(n: int, p: Vector3, kim: Node3D) -> void:
	if not kim is Player:
		return
	var C = LazyFx.g("Crime")
	var vid := koy
	for k in n:
		LazyFx.g("VillageFall").on_kill(vid)
	if saat - float(_suc["t"]) < 2.0 and _suc["vid"] == vid:
		return
	var seri: int = int(_suc["n"]) + 1 if saat - float(_suc["t"]) < 240.0 and _suc["vid"] == vid else 1
	_suc = {"t": saat, "n": seri, "vid": vid}
	C.commit(15 if seri == 1 else 30, "Bir köylüyü öldürdün", p)
	var ci = C.inst()
	if ci != null and (Orgs.is_rogue() or seri > 1):
		ci._pend.append({"vid": vid, "t0": Game.now()})
