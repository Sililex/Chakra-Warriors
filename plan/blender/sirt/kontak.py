"""python kontak.py <çıktı.jpg> <sütun> <başlık> <png=etiket> ..."""
import sys
from PIL import Image, ImageDraw, ImageFont
cik, sut, bas = sys.argv[1], int(sys.argv[2]), sys.argv[3]
par = [p.rsplit("=", 1) for p in sys.argv[4:]]
ims = [Image.open(p).convert("RGB") for p, _ in par]
w, h = ims[0].size; sat = -(-len(ims) // sut); B = 64 if bas else 0
F = lambda n: ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", n)
S = Image.new("RGB", (w * sut, h * sat + B), (244, 244, 242)); d = ImageDraw.Draw(S)
if bas:
    d.text((18, 12), bas, font=F(30), fill=(30, 30, 36))
for k, (im, (_, e)) in enumerate(zip(ims, par)):
    x, y = k % sut * w, k // sut * h + B
    S.paste(im.resize((w, h)), (x, y)); d.rectangle((x, y, x + w - 1, y + h - 1), outline=(190, 192, 196)); d.text((x + 12, y + 8), e, font=F(22), fill=(40, 40, 48))
S.save(cik, quality=92); print(cik, S.size)
