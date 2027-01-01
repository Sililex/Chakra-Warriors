extends Node
## Konoha çevresinin oyundaki gerçek zemin yüksekliği -> _tmp/sehir/konoha_zemin.bin (float32: x0, z0, adım, nx, nz, sonra nz*nx yükseklik).
## plan/parsel.py sur dışına ağaç dikerken bunu okur. Konoha yer şekli (konoha_bl.gd h / olum_deresi.json) değişince yeniden koşulur.
var main: Node
func _ready() -> void:
	await get_tree().process_frame
	main.creator_state = {"slot": 96, "name": "Deneme", "gender": "m", "clan": "none", "element": "katon", "village": "konoha", "hair_style": "diken", "hair": Color(0.15, 0.12, 0.1), "top": Color(0.2, 0.32, 0.22), "pants": Color(0.15, 0.15, 0.17), "skin": Color(0.96, 0.8, 0.66), "eye": Color(0.2, 0.15, 0.1)}
	main._start_new_game()
	await get_tree().create_timer(4.0).timeout
	while main.loading != null:
		await get_tree().create_timer(0.5).timeout
	var a := 4.0
	var x0 := -2300.0
	var z0 := -1300.0
	var nx := 901
	var nz := 851
	var o := PackedFloat32Array([x0, z0, a, nx, nz])
	o.resize(5 + nx * nz)
	for j in nz:
		for i in nx:
			o[5 + j * nx + i] = Game.terrain_height(x0 + i * a, z0 + j * a)
	var f := FileAccess.open("res://../_tmp/sehir/konoha_zemin.bin", FileAccess.WRITE)
	f.store_buffer(o.to_byte_array())
	f.close()
	print("ZEMIN_DOK tamam köken ", Game.konoha_bl.O)
	get_tree().quit()
