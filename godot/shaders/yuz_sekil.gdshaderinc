// Yaşayan yüz: VRoid yüzünün kendi ifade şekilleri köşede saklı (vroid_face.gd sekil_yaz), ağırlıkları kişiye özel.
// CUSTOM0.xyz konuşma ağzı, CUSTOM1.xyz göz kapağı, CUSTOM2.xyz öfke, CUSTOM3.xyz gülme, (CUSTOM0.w, CUSTOM1.w, CUSTOM2.w) üzüntü
instance uniform vec4 ifade : instance_index(0) = vec4(0.0);    // x ağız, y göz kapağı, z öfke, w gülme
instance uniform vec4 ifade2 : instance_index(1) = vec4(0.0);   // x üzüntü, yz bakış (m, yüz uzayı), w sağ göz kapalı durur (Isobu modu)

vec3 yuz_kayma(float x, vec4 a, vec4 b, vec4 c, vec4 d) {
	return a.xyz * ifade.x + b.xyz * max(ifade.y, ifade2.w * step(x, 0.0)) + c.xyz * ifade.z + d.xyz * ifade.w + vec3(a.w, b.w, c.w) * ifade2.x;
}
