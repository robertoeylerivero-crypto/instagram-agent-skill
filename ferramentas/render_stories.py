"""Telas de Stories 1080x1920 no estilo Aurema. Uso: python3 -I stories.py stories.json pasta_saida"""
import json, sys, os
from PIL import Image, ImageDraw, ImageFont, ImageOps

W, H, M = 1080, 1920, 72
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

def cover(im, w, h):
    return ImageOps.fit(im.convert("RGB"), (w, h), Image.LANCZOS, centering=(0.5, 0.5))

def rounded(im, r):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    return m

def render(s, i, n, fotos, out):
    dark = s.get("verde", False)
    bg, fg, tit, lab, body = (VERDE, OFF, OFF, AREIA, "#dfe6df") if dark else (OFF, CARVAO, VERDE, TERRA, CARVAO)
    im = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(im)
    f_h = inter(34, "Medium")
    d.text((M, 170), "@pousadaaurema", font=f_h, fill=fg)
    num = f"{i}/{n}"
    d.text((W - M - d.textlength(num, font=f_h), 170), num, font=f_h, fill=fg)
    ph = s.get("foto_h", 640)
    foto = cover(Image.open(os.path.join(fotos, s["foto"])), W - 2 * M, ph)
    im.paste(foto, (M, 236), rounded(foto, 40))
    y = 236 + ph
    if s.get("selo"):
        f_s = inter(40, "SemiBold")
        tw = d.textlength(s["selo"], font=f_s)
        d.rounded_rectangle((M + 30, y - 40, M + 30 + tw + 56, y + 40), 40, fill=TERRA)
        d.text((M + 58, y - 26), s["selo"], font=f_s, fill=OFF)
    y += 70
    if s.get("resposta"):
        f_rl = inter(32, "Bold"); f_rt = inter(38, "Regular")
        lines = wrap(d, s["resposta"], f_rt, W - 2 * M - 80)
        bh = 40 + 44 + len(lines) * 52 + 30
        d.rounded_rectangle((M, y, W - M, y + bh), 32, fill=("#2f5a49" if dark else AREIA))
        d.text((M + 40, y + 34), s.get("resposta_rotulo", "RESPOSTA"), font=f_rl, fill=(AREIA if dark else TERRA))
        yy = y + 34 + 52
        for l in lines:
            d.text((M + 40, yy), l, font=f_rt, fill=(OFF if dark else CARVAO)); yy += 52
        y += bh + 56
    d.text((M, y), s["rotulo"].upper(), font=inter(36, "SemiBold"), fill=lab)
    y += 64
    f_t = fraunces(s.get("titulo_px", 76))
    for l in wrap(d, s["titulo"], f_t, W - 2 * M):
        d.text((M, y), l, font=f_t, fill=tit); y += int(f_t.size * 1.12)
    y += 16
    f_b = inter(40)
    for l in wrap(d, s.get("texto", ""), f_b, W - 2 * M):
        d.text((M, y), l, font=f_b, fill=body); y += 56
    im.save(out, quality=90)
    return y

if __name__ == "__main__":
    spec = json.load(open(sys.argv[1]))
    os.makedirs(sys.argv[2], exist_ok=True)
    n = len(spec["telas"])
    for i, s in enumerate(spec["telas"], 1):
        y = render(s, i, n, spec["fotos_dir"], os.path.join(sys.argv[2], f"story-{i}.jpg"))
        print(f"story-{i}: texto termina em y={y} (espaço livre p/ figurinha até ~1680: {1680 - y}px)")
