// Gece hangi odanın lambası yanıyor: tam sayılı zar. lights.gd (oda_zar) aynı sayıyı işlemcide bulur, yanan pencereye ışığını koyar;
// eski sinüslü zar ekran kartında başka, işlemcide başka sonuç veriyordu.
uint oda_yer(vec3 p) {   // bina yeri -> tohum
	ivec2 r = ivec2(floor(p.xz + 0.5)) + ivec2(65536);
	return uint(r.x) ^ (uint(r.y) << 3u);
}
float oda_zar(ivec3 c, uint t) {
	uvec3 u = uvec3(c + ivec3(65536));
	uint h = (u.x * 73856093u) ^ (u.y * 19349663u) ^ (u.z * 83492791u) ^ (t * 2654435761u);
	h ^= h >> 13u;
	h *= 1274126177u;
	h ^= h >> 16u;
	return float(h & 65535u) / 65535.0;
}
