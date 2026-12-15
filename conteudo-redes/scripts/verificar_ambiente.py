#!/usr/bin/env python3
"""Confere se o computador está pronto e, com --instalar, instala o que falta.
Uso: python3 -I verificar_ambiente.py [--instalar]"""
import importlib, subprocess, sys, os

PACOTES = [("PIL", "Pillow", True), ("reportlab", "reportlab", False), ("pypdf", "pypdf", False)]
instalar = "--instalar" in sys.argv
print("Verificação do ambiente\n")
print(f"Python: {sys.version.split()[0]}", "OK" if sys.version_info >= (3, 8) else "ATUALIZE (precisa 3.8 ou mais novo)")
falta = []
for mod, pip, obrig in PACOTES:
    try:
        importlib.import_module(mod)
        print(f"{pip}: OK")
    except ImportError:
        print(f"{pip}: FALTA ({'obrigatório para carrosséis' if obrig else 'necessário para PDFs' if pip == 'reportlab' else 'opcional, confere links de PDF'})")
        falta.append(pip)
if falta and instalar:
    for pk in falta:
        for extra in ([], ["--break-system-packages"]):
            r = subprocess.run([sys.executable, "-m", "pip", "install", pk] + extra, capture_output=True, text=True)
            if r.returncode == 0:
                print(f"Instalado: {pk}"); break
        else:
            print(f"Não consegui instalar {pk}. Rode no terminal: python3 -m pip install {pk}")
elif falta:
    print("\nPara instalar o que falta: python3 -I verificar_ambiente.py --instalar")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
try:
    import lib_carrossel as L
    f = L.achar_fonte("", os.getcwd(), "titulo")
    print("Fonte encontrada:", f or "NENHUMA (coloque arquivos .ttf na pasta 'fontes' do projeto)")
except Exception as e:
    print("Aviso ao procurar fontes:", e)
