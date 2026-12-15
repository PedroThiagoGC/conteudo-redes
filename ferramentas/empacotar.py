#!/usr/bin/env python3
"""Gera conteudo-redes.skill (zip da pasta da skill) para instalar ou compartilhar.
Uso: python3 -I ferramentas/empacotar.py [pasta_de_saida]"""
import os, sys, zipfile

raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
skill = os.path.join(raiz, "conteudo-redes")
versao = open(os.path.join(skill, "VERSAO"), encoding="utf-8").read().strip()
saida = sys.argv[1] if len(sys.argv) > 1 else os.path.join(raiz, "dist")
os.makedirs(saida, exist_ok=True)
pular = {"__pycache__", ".DS_Store"}
arquivos = []
for pasta, subs, arqs in os.walk(skill):
    subs[:] = sorted(s for s in subs if s not in pular)
    for a in sorted(arqs):
        if a not in pular and not a.endswith(".pyc"):
            arquivos.append(os.path.join(pasta, a))
for nome in ("conteudo-redes.skill", f"conteudo-redes-v{versao}.zip"):
    with zipfile.ZipFile(os.path.join(saida, nome), "w", zipfile.ZIP_DEFLATED) as z:
        for p in arquivos:
            z.write(p, os.path.relpath(p, raiz))
print(f"v{versao}: {len(arquivos)} arquivos em {saida}/conteudo-redes.skill e conteudo-redes-v{versao}.zip")
