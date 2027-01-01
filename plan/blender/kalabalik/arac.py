# kur() içinden: iş aletleri ve yükler. Parça no gölgelendiricide açılır (shaders/kalabalik.gdshader arac_mi).
# sağ elde 15 testere 16 kürek 17 kazma yuvası 18 yelpaze 19 kılıç 20 fırça 21 anahtar 22 tokmak; solda 23 tokmak, 24 ağırlık (sol), 25 ağırlık (sağ)
# gövdede 30 biwa 31 kukla 32 kalbur 33 önde yük 34 başta yük 35 sırık
cy = mrk(0)[1]
if not T.get('kucuk'):
    AL = ALET[VID]; nq = (8, 5)[q]; el_ = k_('R', 'Hand') + Vector((-.005, -.03, -.075)); el2 = k_('L', 'Hand') + Vector((.005, -.03, -.075)); yn_ = lambda d: Vector((0, -math.sin(math.radians(d)), -math.cos(math.radians(d))))
    def cub(no, P, R, r, k=None, kp=(1, 1)): S.ekle(*boru([tuple(p) for p in P], R, k or nq, kp), no, r, SABIT)
    def kutu(no, c, rx, ry, h, r, us=5., ust=1.): S.ekle(*loft([halka((c[0], c[1], c[2] + z), rx * k_2, ry * k_2, nq, us) for z, k_2 in ((0, 1.), (h, ust))], (1, 1)), no, r, SABIT)
    KUL = ISLER.get(VID, ()); _S = S
    if not q:
        S = Kisi() if 'testere' not in KUL else _S; u = yn_(-14); w = yn_(76); cub(15, [el_ - u * .05, el_ + u * .09], (.017, .015), '7a5636', 6)
        S.ekle([tuple(el_ + u * a + w * b) for a, b in ((.08, -.05), (.62, -.03), (.62, .035), (.08, .06))] + [tuple(el_ + u * a + w * b + Vector((.004, 0, 0))) for a, b in ((.08, -.05), (.62, -.03), (.62, .035), (.08, .06))], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 3, 7, 4), (1, 5, 6, 2), (3, 2, 6, 7), (0, 4, 5, 1)], 15, 'b4bcc2', SABIT)
        S = _S if 'kurek' in KUL else Kisi()
        u = yn_(-22); w = yn_(68); yu_ = AL['kurek'] == 'kurekyu'; cub(16, [el_ - u * .55, el_ + u * .62], (.014, .014), '8a6a45', 5)
        S.ekle([tuple(el_ + u * a + Vector((x, 0, 0)) + w * b) for b in (-.006, .012) for a, x in ((.58, -.09), (.58, .09), (.92 if yu_ else .84, .10), (.92 if yu_ else .88, 0), (.92 if yu_ else .84, -.10))], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), *[(i, (i + 1) % 5, 5 + (i + 1) % 5, 5 + i) for i in range(5)]], 16, 'c9a26a' if yu_ else '6b7278', SABIT)
        S = _S if 'kazma' in KUL else Kisi()
        u = yn_(38); w = yn_(-52); kz = AL['kazma']; cub(17, [el_ - u * .22, el_ + u * .56], (.015, .014), '7a5636', 5)
        if kz == 'kazma': cub(17, [el_ + u * .50 + w * .22, el_ + u * .55 + w * .10, el_ + u * .56, el_ + u * .55 - w * .10, el_ + u * .50 - w * .24], (.004, .018, .024, .018, .005), '5b6166', 6)
        elif kz == 'balta': S.ekle([tuple(el_ + u * a + w * b + Vector((x, 0, 0))) for x in (-.010, .010) for a, b in ((.47, -.02), (.56, -.02), (.60, .13), (.42, .13))], [(0, 1, 2, 3), (7, 6, 5, 4), *[(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]], 17, '7d868c', SABIT)
        else: S.ekle([tuple(el_ + u * a + w * b + Vector((x, 0, 0))) for x in (-.055, .055) for a, b in ((.545, 0.), (.565, 0.), (.50, .20), (.49, .19))], [(0, 1, 2, 3), (7, 6, 5, 4), *[(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]], 17, '6b7278', SABIT)
        S = _S if 'yelpaze' in KUL else Kisi()
        u = yn_(40); cub(18, [el_ - u * .06, el_ + u * .10], (.009, .008), '9a7a48', 5); c_ = el_ + u * .22; S.ekle([tuple(c_ + u * math.cos(i * math.pi / 5) * .13 + Vector((math.sin(i * math.pi / 5) * .125, 0, 0))) for i in range(10)], [tuple(range(10))], 18, 'e9dcc0', SABIT); S.ekle([tuple(c_ + u * math.cos(i * math.pi / 4) * .055 + Vector((math.sin(i * math.pi / 4) * .055, 0, 0)) + yn_(130) * k) for k in (-.004, .004) for i in range(8)], [tuple(range(8)), tuple(range(15, 7, -1))], 18, 'b8433a', SABIT)
        S = _S if 'kata' in KUL else Kisi()
        u = yn_(22); cub(19, [el_ - u * .16, el_ + u * .10], (.016, .016), '3a2c22', 6); cub(19, [el_ + u * .10, el_ + u * .115], (.034, .034), '4a4a50', 8); cub(19, [el_ + u * .115, el_ + u * .60, el_ + u * .86], ((.008, .017), (.008, .015), (.003, .005)), 'c9a878', 6)
        S = _S if 'yaz' in KUL else Kisi()
        u = yn_(10); cub(20, [el_ - u * .10, el_ + u * .10], (.008, .008), 'a8824a', 5); cub(20, [el_ + u * .10, el_ + u * .13, el_ + u * .17], (.013, .014, .002), '22222a', 6)
        S = _S if 'anahtar' in KUL else Kisi()
        u = yn_(0); cub(21, [el_ - u * .06, el_ + u * .30], ((.012, .018), (.012, .016)), '7d868c', 6); cub(21, [el_ + u * .30 - yn_(90) * .045, el_ + u * .33, el_ + u * .30 + yn_(90) * .045], ((.014, .022),) * 3, '8d969b', 6)
        S = _S if 'davul' in KUL else Kisi()
        for no, c_ in ((22, el_), (23, el2)): u = yn_(18); cub(no, [c_ - u * .06, c_ + u * .30], (.012, .013), 'c9a26a', 5)
        S = _S if 'agirlik' in KUL else Kisi()
        for no, c_ in ((25, el_), (24, el2)):
            cub(no, [c_ - Vector((.12, 0, 0)), c_ + Vector((.12, 0, 0))], (.014, .014), '4a4a50', 6)
            for s in (-1, 1): cub(no, [c_ + Vector((s * .10, 0, 0)), c_ + Vector((s * .115, 0, 0)), c_ + Vector((s * .175, 0, 0)), c_ + Vector((s * .19, 0, 0))], (.065, .078, .078, .065), '8b8478', 8)
        # biwa: gövdeye yaslı, sapı sol omza
        S = _S if 'cal' in KUL else Kisi()
        g0 = Vector((-.06, cy - .19, zH + .13)); ax = Vector((.80, -.06, .60)).normalized(); S.ekle(*boru([tuple(g0 - ax * .17), tuple(g0 - ax * .13), tuple(g0), tuple(g0 + ax * .14), tuple(g0 + ax * .24)], ((.03, .02), (.085, .03), (.115, .038), (.07, .03), (.022, .018)), 8, (1, 1)), 30, '8a4a2c', SABIT); cub(30, [g0 + ax * .22, g0 + ax * .52], (.015, .012), '4a2c1e', 5); cub(30, [g0 + ax * .50, g0 + ax * .56 + Vector((0, .07, .01))], (.016, .012), '4a2c1e', 5); S.ekle(*boru([tuple(g0 + Vector((-.02, -.030, 0)) - ax * .08), tuple(g0 + Vector((-.02, -.030, 0)) - ax * .02)], ((.05, .012),) * 2, 6, (1, 1)), 30, 'e2c48a', SABIT)
        # kukla: iplerle iki elden sarkar
        S = _S if 'kukla' in KUL else Kisi()
        P0 = Vector((0, cy - .62, .42)); hk = [Vector((s * .16, cy - .46, zH + .16)) for s in (-1, 1)]
        cub(31, [P0 + Vector((0, 0, -.02)), P0 + Vector((0, 0, .06)), P0 + Vector((0, 0, .16))], ((.05, .035), (.045, .035), (.06, .04)), '8d3a34', 7); S.ekle(*loft([halka(tuple(P0 + Vector((0, 0, z))), r, r, 7) for z, r in ((.165, .02), (.185, .042), (.225, .046), (.262, .02))], (1, 1)), 31, 'd9b483', SABIT); cub(31, [P0 + Vector((0, .01, .235)), P0 + Vector((0, .02, .30))], (.045, .006), '2a211d', 6)
        for s in (-1, 1):
            cub(31, [P0 + Vector((s * .06, 0, .15)), P0 + Vector((s * .13, -.02, .13)), P0 + Vector((s * .17, -.03, .20))], (.016, .013, .012), 'd9b483', 5); cub(31, [P0 + Vector((s * .025, 0, -.02)), P0 + Vector((s * .04, -.02, -.12)), P0 + Vector((s * .045, 0, -.21))], (.020, .015, .014), '4a3a2e', 5)
            for a in (P0 + Vector((s * .17, -.03, .20)), P0 + Vector((s * .03, 0, .25))): cub(31, [hk[(s + 1) // 2], a], (.0035, .0035), 'cfe6ef', 3, (0, 0))
        S = _S if 'savur' in KUL else Kisi()
        c_ = Vector((0, cy - .40, zH + .06)); S.ekle(*loft([halka(tuple(c_ + Vector((0, 0, z))), r, r, 12) for z, r in ((.0, .19), (.045, .215), (.048, .200), (.014, .180))], (1, 1)), 32, 'b8965a', SABIT); S.ekle(*loft([halka(tuple(c_ + Vector((0, 0, z))), r, r, 9) for z, r in ((.016, .165), (.036, .10), (.046, .01))], (0, 1)), 32, {'kusa': '6d8f45', 'tani': 'dcb866'}.get(VID, 'c9a866'), SABIT)
    S = _S
    # --- önde iki kolla taşınan
    c_ = Vector((0, cy - .33, zH + .10)); on = AL['on']
    if on in ('sandik', 'balikkasa'):
        kutu(33, c_ - Vector((0, 0, .08)), .20, .145, .20, '9a7446' if on == 'sandik' else '7a8a90', 8.)
        if not q: [cub(33, [c_ + Vector((x, y, .12)), c_ + Vector((x * 1.02, y * 1.02 - .02, .19))], ((.045, .02), (.012, .008)), r) for x, y, r in (((-.09, .0, '9fb4bd'), (.02, -.05, '86a0ac'), (.10, .03, 'a9bcc4')) if on == 'balikkasa' else ((-.08, .0, 'c0503c'), (.05, .02, '7f9a44'), (.0, -.06, 'd8a03c')))]
    elif on == 'hali': [cub(33, [c_ + Vector((-.36, y, z)), c_ + Vector((.36, y, z))], (.055, .055), r) for y, z, r in ((-.05, -.03, 'a03c30'), (.055, -.03, 'c98a3c'), (.0, .06, '3f6472'))[:3 if not q else 1]]
    elif on in ('odun', 'demir', 'ot'): [cub(33, [c_ + Vector((-.30 + dx, y, z)), c_ + Vector((.30 + dx, y, z))], (.038 if on != 'demir' else .022,) * 2, r) for y, z, r, dx in ((-.08, -.03, *(('8a6440',) if on == 'odun' else ('70787e',) if on == 'demir' else ('8f9a4a',)), .02), (.0, -.035, *(('755233',) if on == 'odun' else ('5d666c',) if on == 'demir' else ('a8ab58',)), -.03), (.08, -.03, *(('93704a',) if on == 'odun' else ('848d92',) if on == 'demir' else ('7f8f42',)), .0), (-.04, .04, *(('805c3a',) if on == 'odun' else ('8a5a3c',) if on == 'demir' else ('b8b566',)), -.01), (.045, .04, *(('93704a',) if on == 'odun' else ('70787e',) if on == 'demir' else ('949e50',)), .03))[:5 if not q else 2]]
    elif on == 'cuval': S.ekle(*loft([halka(tuple(c_ + Vector((x, 0, .02))), .01, .01, nq) if 0 else [tuple(c_ + Vector((x, r * math.cos(2 * math.pi * j / nq), .02 + r * .85 * math.sin(2 * math.pi * j / nq)))) for j in range(nq)] for x, r in ((-.27, .03), (-.21, .10), (0., .125), (.17, .11), (.22, .04), (.27, .06))], (1, 1)), 33, 'c9ad7c', SABIT)
    elif on == 'tas': S.ekle(*loft([[(x * (1 + .10 * ((j * 7) % 3 - 1)), c_[1] + (y - c_[1]) * (1 + .08 * ((j * 5) % 3 - 1)), z) for j, (x, y, z) in enumerate(halka(tuple(c_ + Vector((0, 0, dz))), rx, ry, nq, 3.))] for dz, rx, ry in ((-.09, .13, .10), (-.03, .19, .145), (.07, .18, .13), (.13, .10, .07))], (1, 1)), 33, 'a08468', SABIT)
    elif on == 'havlu': [kutu(33, c_ + Vector((0, 0, -.06 + i * .052)), .17, .12, .046, r, 6.) for i, r in enumerate(('f4f1ea', 'dfe8ea', 'f0d8d2', 'f4f1ea')[:4 if not q else 2])]
    # --- başın üstünde
    c_ = Vector((0, m[1] + .01, hd[2] + (.262 if any(e[0] in ('bere', 'sarik', 'kurklu') for e in T.get('ek', ())) else .238)))
    if AL['bas'] == 'testi': S.ekle(*loft([halka(tuple(c_ + Vector((0, 0, z))), r, r, nq + 2) for z, r in ((0, .07), (.05, .125), (.14, .15), (.22, .115), (.265, .055), (.30, .052), (.32, .075))], (1, 1)), 34, 'b0693f', SABIT); S.ekle(*loft([halka(tuple(c_ + Vector((0, 0, z))), r, r, nq + 2) for z, r in ((.150, .153), (.178, .146))]), 34, 'e2c79a', SABIT)
    else:
        S.ekle(*loft([halka(tuple(c_ + Vector((0, 0, z))), r, r, nq + 2) for z, r in ((0, .13), (.02, .16), (.10, .20), (.105, .185), (.07, .17))], (1, 1)), 34, 'b08a50', SABIT)
        if not q: [S.ekle(*loft([halka(tuple(c_ + Vector((x, y, .07 + z))), r, r, 6) for z, r in ((0, .04), (.035, .055), (.075, .02))], (0, 1)), 34, r_, SABIT) for x, y, r_ in ((-.07, 0, 'c0503c'), (.06, .06, 'd8a03c'), (.05, -.07, '7f9a44'), (-.03, .09, 'c0503c'), (-.04, -.09, 'd8a03c'))]
    # --- omuz sırığı: sağ omuzda, öne ve arkaya
    s0 = Vector(E['R_UpperArm']) + Vector((.045, 0, .085)); cub(35, [s0 + Vector((0, -.74, -.05)), s0 + Vector((0, -.38, .0)), s0, s0 + Vector((0, .38, .0)), s0 + Vector((0, .74, -.05))], (.016, .019, .020, .019, .016), '9a7a48', 5)
    for s in (-1, 1):
        t_ = s0 + Vector((0, s * .70, -.05)); b_ = Vector((t_[0], t_[1], .46)); sy = AL['sirik']
        if not q: [cub(35, [t_, b_ + Vector((x, 0, .26))], (.004, .004), 'cbb98a', 3, (0, 0)) for x in (-.13, .13)]
        if sy == 'kova': S.ekle(*loft([halka(tuple(b_ + Vector((0, 0, z))), r, r, nq + 2) for z, r in ((0, .11), (.24, .145), (.24, .128), (.20, .125))], (1, 1)), 35, '9a7446', SABIT); S.ekle(*loft([halka(tuple(b_ + Vector((0, 0, z))), r, r, nq) for z, r in ((.205, .124), (.206, .01))], (0, 1)), 35, '6fa3b8', SABIT)
        elif sy == 'testi': S.ekle(*loft([halka(tuple(b_ + Vector((0, 0, z))), r, r, nq + 2) for z, r in ((0, .07), (.06, .13), (.15, .15), (.24, .06), (.29, .075))], (1, 1)), 35, 'b0693f', SABIT)
        elif sy == 'tas': S.ekle(*loft([halka(tuple(b_ + Vector((0, 0, z))), r, r, nq, 3.) for z, r in ((.05, .14), (.12, .17), (.13, .15), (.24, .10))], (1, 1)), 35, 'a08468', SABIT)
        elif sy == 'odun': [cub(35, [b_ + Vector((x, -.22, z)), b_ + Vector((x, .22, z + .012))], (.04, .04), r) for x, z, r in ((-.08, .10, '8a6440'), (0, .09, '755233'), (.08, .10, '93704a'), (-.04, .165, '805c3a'), (.04, .165, '93704a'))[:5 if not q else 2]]
        elif sy == 'ot': S.ekle(*loft([halka(tuple(b_ + Vector((0, 0, z))), r, r, nq + 1) for z, r in ((-.06, .17), (.06, .13), (.14, .075), (.20, .12), (.30, .17), (.31, .02))], (1, 1)), 35, 'b8ab58' if VID == 'oto' else '8f9a4a', SABIT)
        else:
            S.ekle(*loft([halka(tuple(b_ + Vector((0, 0, z))), r, r, nq + 2) for z, r in ((.02, .13), (.13, .18), (.135, .165), (.10, .15))], (1, 1)), 35, 'b08a50', SABIT)
            if not q: [cub(35, [b_ + Vector((x, -.12, .13)), b_ + Vector((x, 0, .165)), b_ + Vector((x * 1.2, .15, .15))], ((.010, .008), (.036, .024), (.008, .004)), r) for x, r in ((-.07, '9fb4bd'), (.0, '86a0ac'), (.07, 'a9bcc4'))]
