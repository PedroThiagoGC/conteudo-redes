#!/usr/bin/env python3
"""Pipeline automático: lê a pasta do projeto, gera TODOS os carrosséis e monta a fila de publicação.
Uso: python3 -I pipeline.py pasta_do_projeto
Estrutura: tema.json, agenda.json, roteiros/*.json  ->  saida/<post>/ , saida/fila.csv, saida/RELATORIO.md
Nada é publicado: a fila é rascunho até a pessoa aprovar."""
import csv, datetime as dt, glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib_carrossel as L

proj = sys.argv[1] if len(sys.argv) > 1 else "."
try:
    tema = L.carregar_tema(os.path.join(proj, "tema.json"))
    roteiros = sorted(glob.glob(os.path.join(proj, "roteiros", "*.json")))
    if not roteiros:
        raise L.ErroConfig("Nenhum roteiro em 'roteiros/'. Crie um arquivo .json por post (veja modelos/projeto/roteiros).")
    ag_p = os.path.join(proj, "agenda.json")
    ag = json.load(open(ag_p, encoding="utf-8")) if os.path.isfile(ag_p) else {"horarios": ["13:00", "20:30"]}
    horarios = sorted(ag.get("horarios") or ["13:00"])
    rampa = ag.get("rampa") or [len(horarios)]
    dia = dt.date.fromisoformat(ag["inicio"]) if ag.get("inicio") else dt.date.today() + dt.timedelta(days=1)
except (L.ErroConfig, ValueError, json.JSONDecodeError) as e:
    sys.exit(f"Erro: {e}")

saida = os.path.join(proj, "saida")
os.makedirs(saida, exist_ok=True)
fila, rel, k, idx_dia, usados = [], [], 0, 0, 0
for cam in roteiros:
    try:
        r, avisos = L.gerar_post(tema, cam, os.path.join(saida, os.path.splitext(os.path.basename(cam))[0]))
    except (L.ErroConfig, json.JSONDecodeError, KeyError) as e:
        rel.append(f"- ERRO em {os.path.basename(cam)}: {e}")
        continue
    cota = max(1, min(len(horarios), rampa[min(idx_dia, len(rampa) - 1)]))
    if usados >= cota:
        dia += dt.timedelta(days=1); idx_dia += 1; usados = 0
        cota = max(1, min(len(horarios), rampa[min(idx_dia, len(rampa) - 1)]))
    hora = r.get("hora") or horarios[usados]
    data = r.get("data") or dia.isoformat()
    usados += 1
    fila.append([len(fila) + 1, os.path.basename(cam), r["arquivo_base"], data, hora, ag.get("fuso", "America/Sao_Paulo"),
                 "rascunho: aguardando aprovação", "; ".join(avisos)])
    rel.append(f"- {r['arquivo_base']}: {len(r['slides'])} slides, {data} {hora}" + (f" (avisos: {len(avisos)})" if avisos else ""))
    for av in avisos:
        rel.append(f"    - aviso: {av}")
with open(os.path.join(saida, "fila.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["ordem", "roteiro", "post", "data", "hora", "fuso", "status", "avisos"]); w.writerows(fila)
open(os.path.join(saida, "RELATORIO.md"), "w", encoding="utf-8").write(
    f"# Relatório de geração\n\nPerfil: {tema['nome']} {tema['handle']}\nPosts gerados: {len(fila)}\n\n" + "\n".join(rel) +
    "\n\nNada foi publicado. Revise as prévias e aprove antes de agendar.\n")
print(f"Pronto: {len(fila)} post(s) em {saida}. Veja RELATORIO.md e fila.csv.")
