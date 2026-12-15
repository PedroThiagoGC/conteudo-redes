#!/usr/bin/env python3
"""Cria o tema.json a partir de imagens de referência que a pessoa gosta (prints de perfis, posts, logo).
Uso: python3 -I tema_de_referencias.py --nome "Nome" --handle @perfil --saida tema.json img1.jpg img2.png ...
A pessoa deve revisar o resultado: a extração é uma proposta, não uma decisão."""
import argparse, colorsys, json, os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib_carrossel import contraste, misturar

ap = argparse.ArgumentParser()
ap.add_argument("imagens", nargs="+")
ap.add_argument("--nome", required=True)
ap.add_argument("--handle", required=True)
ap.add_argument("--saida", default="tema.json")
a = ap.parse_args()

pix = []
for p in a.imagens:
    if not os.path.isfile(p):
        sys.exit(f"Não encontrei a imagem: {p}")
    im = Image.open(p).convert("RGB").resize((96, 96))
    pix += list(im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata())
pal = Image.new("RGB", (len(pix), 1)); pal.putdata(pix)
q = pal.quantize(colors=8, method=Image.MEDIANCUT)
cores = q.getpalette()[:24]
cont = sorted(q.getcolors(), reverse=True)
cands = [(n, tuple(cores[i * 3:i * 3 + 3])) for n, i in cont]
total = sum(n for n, _ in cands)

def hsv(c):
    return colorsys.rgb_to_hsv(*(v / 255 for v in c))

dom = cands[0][1]
fundo = dom
if 0.2 < (0.2126 * dom[0] + 0.7152 * dom[1] + 0.0722 * dom[2]) / 255 < 0.75:
    fundo = misturar(dom, (0, 0, 0), 0.65)
claro, escuro = (250, 250, 250), (15, 15, 15)
texto = claro if contraste(claro, fundo) >= contraste(escuro, fundo) else escuro
bons = [(n / total * (0.3 + hsv(c)[1]), c) for n, c in cands if hsv(c)[1] >= 0.35 and contraste(c, fundo) >= 3]
if bons:
    destaque = sorted(bons, reverse=True)[0][1]
else:
    h, s, v = hsv(fundo)
    destaque = tuple(int(x * 255) for x in colorsys.hsv_to_rgb((h + 0.5) % 1, 0.75, 0.95))
    if contraste(destaque, fundo) < 3:
        destaque = texto
hx = lambda c: "#%02X%02X%02X" % tuple(int(v) for v in c)
tema = {"nome": a.nome, "handle": a.handle,
        "cores": {"fundo": hx(fundo), "texto": hx(texto), "destaque": hx(destaque), "secundaria": hx(misturar(texto, fundo, 0.55))},
        "fonte_titulo": "", "fonte_texto": "", "imagem_fundo": "", "escurecer_imagem": 0.55, "mostrar_rodape": True}
json.dump(tema, open(a.saida, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("Tema proposto salvo em", a.saida)
for k, v in tema["cores"].items():
    print(f"  {k}: {v}")
print("Mostre à pessoa e ajuste as cores e as fontes (coloque os .ttf escolhidos na pasta 'fontes').")
