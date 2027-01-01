extends RefCounted
## Elle boyanmış yüzey: değerleri HER TEKNİK kendi dosyasındaki BOYA tablosunda verir (ortak görünüş yok, yalnız malzeme kurucu).
## tablo: {ad: [koyu, orta, acik, uc_renk, {firca.gdshader değerleri}]}
static var _m := {}


static func al(id: String, tablo: Dictionary, ad: String) -> ShaderMaterial:
	var k := id + "/" + ad
	if _m.has(k):
		return _m[k]
	var b: Array = tablo[ad]
	var m := ShaderMaterial.new()
	m.shader = load("res://shaders/stil5/firca.gdshader")
	m.set_shader_parameter("koyu", b[0])
	m.set_shader_parameter("orta", b[1])
	m.set_shader_parameter("acik", b[2])
	m.set_shader_parameter("uc_renk", b[3])
	for p in b[4]:
		m.set_shader_parameter(p, b[4][p])
	_m[k] = m
	return m
