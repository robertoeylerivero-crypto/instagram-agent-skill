"""Carrossel 1080x1350 no estilo Aurema.
Uso: python3 -I render_carrossel.py slides.json pasta_fotos pasta_saida
Tipos de slide: capa, interno, resumo, cta (veja slides.json de qualquer pasta de carrossel)."""
import json, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageOps

W, H, M = 1080, 1350, 72
VERDE, VERDE2, TERRA, AREIA, OFF, CARVAO = "#23483a", "#607765", "#81523b", "#e9ddc8", "#f8f5ef", "#252522"
INTER = "/usr/share/fonts/opentype/inter/"
FR = "/home/claude/fonts/fraunces.ttf"


def fraunces(size, wght=560):
    f = ImageFont.truetype(FR, size)
    try:
        f.set_variation_by_axes([min(144, size), wght])
    except Exception:
        pass
    return f


def inter(size, w="Regular"):
    return ImageFont.truetype(INTER + f"Inter-{w}.otf", size)


def wrap(d, text, font, maxw):
    out, line = [], ""
    for w in text.split():
        t = (line + " " + w).strip()
        if d.textlength(t, font=font) <= maxw:
            line = t
        else:
            out.append(line); line = w
    if line:
        out.append(line)
    return out


def cover(im, w, h, fx=0.5, fy=0.5):
    return ImageOps.fit(im.convert("RGB"), (w, h), Image.LANCZOS, centering=(fx, fy))


def rounded(im, r):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    return m


def footer(d, i, n, fg):
    f = inter(32, "Medium")
    d.text((M, H - 72 - 32), "@pousadaaurema", font=f, fill=fg)
    t = f"{i}/{n}"
    d.text((W - M - d.textlength(t, font=f), H - 72 - 32), t, font=f, fill=fg)


def capa(s, i, n, fotos):
    im = cover(Image.open(os.path.join(fotos, s["foto"])), W, H, s.get("fx", 0.5), s.get("fy", 0.5))
    grad = Image.new("L", (1, H))
    for y in range(H):
        a = max(0, (y - H * 0.30) / (H * 0.70))
        grad.putpixel((0, y), int(235 * min(1, a) ** 1.2))
    dark = Image.new("RGB", (W, H), "#14231c")
    im = Image.composite(dark, im, grad.resize((W, H)))
    d = ImageDraw.Draw(im)
    f_tag = inter(32, "SemiBold")
    tag = s["tag"].upper()
    tw = d.textlength(tag, font=f_tag)
    d.rounded_rectangle((M, 96, M + tw + 56, 96 + 70), 35, fill=AREIA)
    d.text((M + 28, 96 + 17), tag, font=f_tag, fill=VERDE)
    f_t = fraunces(s.get("titulo_px", 104), 600)
    tl = wrap(d, s["titulo"], f_t, W - 2 * M)
    f_s = inter(40)
    sl = wrap(d, s.get("sub", ""), f_s, W - 2 * M)
    lh = int(f_t.size * 1.08)
    y = H - 72 - 32 - 70 - len(sl) * 56 - 28 - len(tl) * lh
    for l in tl:
        d.text((M, y), l, font=f_t, fill=OFF); y += lh
    y += 28
    for l in sl:
        d.text((M, y), l, font=f_s, fill="#e8e2d6"); y += 56
    footer(d, i, n, OFF)
    return im


def interno(s, i, n, fotos):
    im = Image.new("RGB", (W, H), OFF)
    d = ImageDraw.Draw(im)
    ph = s.get("foto_h", 620)
    foto = cover(Image.open(os.path.join(fotos, s["foto"])), W - 2 * M, ph, s.get("fx", 0.5), s.get("fy", 0.5))
    im.paste(foto, (M, M), rounded(foto, 36))
    y = M + ph + 52
    d.text((M, y), s["rotulo"].upper(), font=inter(32, "SemiBold"), fill=TERRA)
    y += 58
    f_t = fraunces(s.get("titulo_px", 64))
    for l in wrap(d, s["titulo"], f_t, W - 2 * M):
        d.text((M, y), l, font=f_t, fill=VERDE); y += int(f_t.size * 1.12)
    y += 18
    f_b = inter(36)
    for l in wrap(d, s.get("texto", ""), f_b, W - 2 * M):
        d.text((M, y), l, font=f_b, fill=CARVAO); y += 52
    footer(d, i, n, VERDE2)
    return im, y


def resumo(s, i, n, fotos):
    im = Image.new("RGB", (W, H), AREIA)
    d = ImageDraw.Draw(im)
    y = 150
    d.text((M, y), s["rotulo"].upper(), font=inter(32, "SemiBold"), fill=TERRA)
    y += 62
    f_t = fraunces(s.get("titulo_px", 76))
    for l in wrap(d, s["titulo"], f_t, W - 2 * M):
        d.text((M, y), l, font=f_t, fill=VERDE); y += int(f_t.size * 1.1)
    y += 50
    f_b = inter(40, "Medium")
    for k, it in enumerate(s["itens"], 1):
        d.ellipse((M, y + 2, M + 60, y + 62), fill=VERDE)
        num = str(k)
        fn = inter(32, "Bold")
        d.text((M + 30 - d.textlength(num, font=fn) / 2, y + 13), num, font=fn, fill=OFF)
        ls = wrap(d, it, f_b, W - 2 * M - 96)
        yy = y + 8
        for l in ls:
            d.text((M + 96, yy), l, font=f_b, fill=CARVAO); yy += 54
        y = max(y + 90, yy + 36)
    footer(d, i, n, VERDE)
    return im, y


def cta(s, i, n, fotos):
    im = Image.new("RGB", (W, H), VERDE)
    d = ImageDraw.Draw(im)
    y = M
    if s.get("foto"):
        ph = s.get("foto_h", 520)
        foto = cover(Image.open(os.path.join(fotos, s["foto"])), W - 2 * M, ph, s.get("fx", 0.5), s.get("fy", 0.5))
        im.paste(foto, (M, M), rounded(foto, 36))
        y = M + ph + 60
    d.text((M, y), s["rotulo"].upper(), font=inter(32, "SemiBold"), fill=AREIA)
    y += 60
    f_t = fraunces(s.get("titulo_px", 70))
    for l in wrap(d, s["titulo"], f_t, W - 2 * M):
        d.text((M, y), l, font=f_t, fill=OFF); y += int(f_t.size * 1.12)
    y += 34
    f_b = inter(40, "Medium")
    for it in s["itens"]:
        d.rounded_rectangle((M, y, W - M, y + 84), 42, fill="#2f5a49")
        d.text((M + 40, y + 20), it, font=f_b, fill=OFF)
        y += 104
    footer(d, i, n, AREIA)
    return im, y


if __name__ == "__main__":
    slides = json.load(open(sys.argv[1]))
    fotos, out = sys.argv[2], sys.argv[3]
    os.makedirs(out, exist_ok=True)
    n = len(slides)
    for i, s in enumerate(slides, 1):
        r = {"capa": capa, "interno": interno, "resumo": resumo, "cta": cta}[s["tipo"]](s, i, n, fotos)
        im, y = (r, None) if not isinstance(r, tuple) else r
        name = "01-capa.jpg" if i == 1 else f"{i:02d}.jpg"
        im.save(os.path.join(out, name), quality=90)
        warn = "  << PASSOU DO RODAPÉ" if y and y > H - 130 else ""
        print(name, f"texto até y={y}" if y else "", warn)
