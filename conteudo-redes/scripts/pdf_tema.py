#!/usr/bin/env python3
"""PDF de brinde (guia, plano, checklist) nas cores e fontes do tema da pessoa. Página 4:5 (360x450 pt).
Uso: python3 -I pdf_tema.py tema.json conteudo.json saida.pdf
Requer: reportlab."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib_carrossel import carregar_tema, achar_fonte, ErroConfig
from reportlab.lib.colors import Color
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer, KeepTogether, ListFlowable, ListItem

tema_p, cont_p, saida = sys.argv[1:4]
t = carregar_tema(tema_p)
c = json.load(open(cont_p, encoding="utf-8"))
rgb = lambda x: Color(x[0] / 255, x[1] / 255, x[2] / 255)
C = {k: rgb(v) for k, v in t["_cores"].items()}
def reg(nome, caminho, padrao):
    try:
        pdfmetrics.registerFont(TTFont(nome, caminho)); return nome
    except Exception:
        return padrao
FT = reg("FT", t["_fonte_titulo"], "Helvetica-Bold")
FX = reg("FX", t["_fonte_texto"], "Helvetica")
hexs = lambda k: "#%02X%02X%02X" % t["_cores"][k]
st = {
    "t": ParagraphStyle("t", fontName=FT, fontSize=24, leading=28, textColor=C["texto"], spaceAfter=8),
    "sub": ParagraphStyle("sub", fontName=FX, fontSize=11.5, leading=16, textColor=C["destaque"], spaceAfter=14),
    "h": ParagraphStyle("h", fontName=FT, fontSize=14, leading=18, textColor=C["destaque"], spaceBefore=10, spaceAfter=4),
    "p": ParagraphStyle("p", fontName=FX, fontSize=10, leading=14.5, textColor=C["texto"], spaceAfter=4),
}
PW, PH, MX = 360, 450, 34
def pagina(cv, doc):
    cv.setFillColor(C["fundo"]); cv.rect(0, 0, PW, PH, fill=1, stroke=0)
    cv.setFillColor(C["destaque"]); cv.rect(MX, PH - 26, 40, 3, fill=1, stroke=0)
    cv.setFont(FX, 8); cv.setFillColor(C["secundaria"])
    cv.drawString(MX, 16, f"{t['nome']}  {t['handle']}")
    cv.drawRightString(PW - MX, 16, str(doc.page))
doc = BaseDocTemplate(saida, pagesize=(PW, PH), title=c.get("titulo", t["nome"]), author=t["nome"])
doc.addPageTemplates([PageTemplate(id="p", frames=[Frame(MX, 32, PW - 2 * MX, PH - 70, 0, 0, 0, 0)], onPage=pagina)])
hist = [Paragraph(c["titulo"], st["t"])]
if c.get("subtitulo"):
    hist.append(Paragraph(c["subtitulo"], st["sub"]))
for s in c.get("secoes", []):
    blk = [Paragraph(s["titulo"], st["h"])]
    if s.get("texto"):
        blk.append(Paragraph(s["texto"], st["p"]))
    if s.get("itens"):
        blk.append(ListFlowable([ListItem(Paragraph(i, st["p"]), leftIndent=12) for i in s["itens"]],
                                bulletType="bullet", bulletColor=C["destaque"], leftIndent=12))
    hist.append(KeepTogether(blk))
if c.get("links"):
    hist.append(Paragraph("Links úteis", st["h"]))
    for l in c["links"]:
        hist.append(Paragraph(f'<a href="{l["url"]}" color="{hexs("destaque")}"><u>{l["nome"]}</u></a>', st["p"]))
doc.build(hist)
print("PDF gerado:", saida)
