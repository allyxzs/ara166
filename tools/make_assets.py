#!/usr/bin/env python3
"""Gera assets/logo.svg, print.png e demo.gif (PIL) refletindo a UI
escura grafite + neon vermelho do ARA 166. grafico.svg é do próprio
código (comando `grafico`), não daqui."""
import math
import os

from PIL import Image, ImageDraw, ImageFont

BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
BG = (18, 19, 23)
CARD = (32, 34, 41)
CARD2 = (27, 29, 35)
RED = (255, 59, 78)
ORANGE = (255, 122, 69)
TEXT = (236, 233, 230)
MUT = (167, 173, 184)
GREEN = (61, 220, 132)


def fonte(tamanho, negrito=False):
    nome = "DejaVuSans-Bold.ttf" if negrito else "DejaVuSans.ttf"
    for pasta in ("/usr/share/fonts/truetype/dejavu", "/usr/share/fonts"):
        caminho = os.path.join(pasta, nome)
        if os.path.exists(caminho):
            return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


def card(d, caixa, raio=26, cor=CARD):
    d.rounded_rectangle(caixa, radius=raio, fill=cor, outline=(255, 255, 255, 40))


def lupa(d, cx, cy, r, cor=RED, largura=16):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=cor, width=largura)
    x0, y0 = cx + r * 0.72, cy + r * 0.72
    d.line([x0, y0, x0 + r * 0.85, y0 + r * 0.85], fill=cor, width=largura + 6)


def cena(scan=0.0, nota=30):
    img = Image.new("RGB", (1200, 760), BG)
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(1200):  # brilho vermelho no canto
        a = max(0, 60 - int(60 * abs(i - 1050) / 700))
        d.line([i, 0, i, 260], fill=(120, 18, 30, a))
    # pílulas de navegação
    x = 48
    for i, rotulo in enumerate(["Analisar", "Quiz", "Checklist", "Catálogo"]):
        w = 40 + len(rotulo) * 11
        d.rounded_rectangle([x, 36, x + w, 76], radius=20,
                            fill=RED if i == 0 else (255, 255, 255, 22))
        d.text((x + 20, 46), rotulo, font=fonte(19, i == 0), fill=(255, 255, 255))
        x += w + 12
    d.text((48, 96), "ARA 166 · Pensamento Crítico", font=fonte(42, True), fill=TEXT)
    d.text((48, 150), "lupa sobre a afirmação — falácia, evidência, veredito",
           font=fonte(20), fill=MUT)
    # cartão-herói da afirmação
    card(d, [48, 205, 740, 700])
    lupa(d, 618, 322, 92)
    d.text((84, 240), "CARTÃO DA AFIRMAÇÃO", font=fonte(18, True), fill=RED)
    linhas = ["“Ou você está com a gente,",
              "ou está contra a gente. Todo",
              "mundo está comprando isso!”"]
    for i, linha in enumerate(linhas):
        d.text((84, 285 + i * 42), linha, font=fonte(27), fill=TEXT)
    # varredura da lupa (animação)
    sx = 84 + int(scan * 560)
    d.line([sx, 270, sx, 430], fill=(255, 59, 78, 160), width=4)
    for i, (nome, score) in enumerate([("Falsa dicotomia", 55),
                                       ("Apelo à popularidade", 55)]):
        y = 465 + i * 95
        d.rounded_rectangle([84, y, 84 + score * 6, y + 34], radius=17, fill=RED)
        d.text((84, y + 42), f"{nome} · {score}/100", font=fonte(20, True), fill=TEXT)
    # checklist lateral
    card(d, [772, 205, 1152, 700], cor=CARD2)
    d.text((806, 240), "CHECKLIST", font=fonte(18, True), fill=RED)
    itens = [("Fonte identificável", True), ("Fonte primária", False),
             ("Data conhecida", False), ("Corroboração ×1", True),
             ("Dados verificáveis", False), ("Autor da área", False)]
    for i, (rotulo, ok) in enumerate(itens):
        y = 292 + i * 44
        d.rounded_rectangle([806, y, 838, y + 32], radius=9,
                            fill=GREEN if ok else (255, 255, 255, 30))
        if ok:
            d.text((813, y + 3), "✓", font=fonte(22, True), fill=(10, 30, 18))
        d.text((852, y + 4), rotulo, font=fonte(20), fill=TEXT if ok else MUT)
    d.text((806, 575), str(nota), font=fonte(92, True), fill=TEXT)
    d.text((806 + 60 * len(str(nota)), 632), "/100 evidência", font=fonte(20), fill=MUT)
    return img


def main():
    os.makedirs(BASE, exist_ok=True)
    cena().save(os.path.join(BASE, "print.png"))
    frames = [cena(scan=i / 11, nota=round(30 * i / 11)) for i in range(12)]
    frames[0].save(os.path.join(BASE, "demo.gif"), save_all=True,
                   append_images=frames[1:], duration=180, loop=0)
    logo = """<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240" viewBox="0 0 240 240">
<rect width="240" height="240" rx="48" fill="#121317"/>
<rect x="34" y="52" width="128" height="16" rx="8" fill="#3a3f4a"/>
<rect x="34" y="84" width="104" height="16" rx="8" fill="#ff3b4e"/>
<rect x="34" y="116" width="118" height="16" rx="8" fill="#3a3f4a"/>
<circle cx="142" cy="128" r="58" fill="#ff3b4e22" stroke="#ff3b4e" stroke-width="15"/>
<line x1="184" y1="170" x2="218" y2="204" stroke="#ff3b4e" stroke-width="20" stroke-linecap="round"/>
</svg>
"""
    with open(os.path.join(BASE, "logo.svg"), "w", encoding="utf-8") as f:
        f.write(logo)
    print("assets em", os.path.normpath(BASE))


if __name__ == "__main__":
    main()
