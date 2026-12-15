#!/usr/bin/env python3
"""Sobe a versão de correção da skill (arquivo VERSAO) e registra no CHANGELOG.md.
Uso: python3 -I ferramentas/subir_versao.py "texto da mudança" """
import datetime as dt, os, sys

raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pv = os.path.join(raiz, "conteudo-redes", "VERSAO")
partes = open(pv, encoding="utf-8").read().strip().split(".")
partes[-1] = str(int(partes[-1]) + 1)
versao = ".".join(partes)
open(pv, "w", encoding="utf-8").write(versao + "\n")
texto = sys.argv[1] if len(sys.argv) > 1 else "Atualização da base central."
cl = os.path.join(raiz, "CHANGELOG.md")
antigo = open(cl, encoding="utf-8").read() if os.path.isfile(cl) else "# Histórico de versões\n"
cab, _, resto = antigo.partition("\n")
open(cl, "w", encoding="utf-8").write(f"{cab}\n\n## {versao} ({dt.date.today().strftime('%d/%m/%Y')})\n- {texto}\n{resto}")
print(versao)
