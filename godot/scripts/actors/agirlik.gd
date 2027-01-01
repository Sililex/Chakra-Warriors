extends RefCounted
## Bedenin ağırlığı (oyuncu + düşman aynı): hız bir anda yeni yöne geçmez, bedenin gittiği yön sınırlı hızla döner (hızlıyken
## daha geniş kavis), dönerken biraz hız kaybedilir, kalkış ve duruş zamana yayılır; bakış yönü yaylıdır (kütle gecikir).

const DON_YAVAS := 15.0   # rad/sn: yürürken dönüş
const DON_HIZLI := 4.6    # rad/sn: ninja koşusunda (17 m/sn) dönüş


## Yatay hızı hedefe ağırlıkla götürür. kalk / dur: 1/sn
static func hiz(hv: Vector3, hedef: Vector3, dt: float, kalk := 5.5, dur := 7.0, carpan := 1.0) -> Vector3:
	var s := hv.length()
	var hs := hedef.length()
	if hs < 0.1:
		return hv * exp(-dur * dt)
	if s < 1.2:
		return hv.lerp(hedef, 1.0 - exp(-kalk * dt))
	var a := hv.signed_angle_to(hedef, Vector3.UP)
	var w := lerpf(DON_YAVAS, DON_HIZLI, clampf((s - 3.0) / 14.0, 0.0, 1.0)) * carpan
	hs *= 1.0 - 0.45 * absf(sin(a * 0.5))   # keskin dönüşte hız düşer
	var d := (hv / s).rotated(Vector3.UP, clampf(a, -w * dt, w * dt))
	return d * lerpf(s, hs, 1.0 - exp(-(kalk if hs > s else dur) * dt))


## Bakış yönü: kritik sönümlü yay. st = [açısal hız]. Dönüş: yeni açı
static func bak(simdi: float, hedef: float, st: Array, dt: float, w := 15.0) -> float:
	var x := wrapf(simdi - hedef, -PI, PI)
	var v: float = st[0]
	var e := exp(-w * dt)
	var t := (v + w * x) * dt
	st[0] = (v - w * t) * e
	return hedef + (x + t) * e
