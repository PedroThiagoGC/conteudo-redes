#!/usr/bin/env python3
"""Aprendizado contínuo da skill conteudo-redes.

Guarda o que cada análise ensina, consulta o que já se sabe, exporta uma contribuição anônima
e, na base central, junta as contribuições de todas as pessoas que usam a skill.

Uso (sempre com python3 -I):
  registrar   --base aprendizados.jsonl --tipo hipotese --nicho educacao-financas --porte 0-100 \
              --formato carrossel --tema horario --afirmacao "..." --metrica alcance --valor 6 \
              --comparacao 4.4 --n 1 --periodo 2026-12-01/2026-12-07 --fonte "Meta Business Suite"
  revisar     --base aprendizados.jsonl --id L0003 --resultado confirma|contradiz --evidencia "..."
  consultar   --base aprendizados.jsonl [--central base-central.json] [--nicho X] [--formato Y] [--porte Z]
  exportar    --base aprendizados.jsonl --saida contribuicao.json --codigo PERFIL-XXXX --consentimento sim
  consolidar  --central base-central.json --entradas contrib1.json contrib2.json ...
  validar     --arquivo base-central.json | aprendizados.jsonl
"""
import argparse, datetime as dt, hashlib, json, os, re, sys, unicodedata

TIPOS = ("fato", "hipotese")
FORMATOS = ("carrossel", "reel", "video-longo", "story", "foto", "texto", "geral")
PORTES = ("0-100", "100-1k", "1k-10k", "10k-100k", "100k+")
TEMAS = ("horario", "formato", "gancho", "legenda", "frequencia", "publicacao", "ferramenta",
         "funil", "visual", "metrica", "conta", "outro")
NIVEIS = ("hipotese", "padrao", "consolidado", "descartado")
# Campos que podem sair do computador da pessoa. Nada além disso é exportado.
CAMPOS_EXPORTAVEIS = ("id", "tipo", "nicho", "porte", "formato", "tema", "afirmacao", "metrica", "valor",
                      "comparacao", "n", "periodo", "fonte", "confirmacoes", "contradicoes", "criado")


class Erro(Exception):
    pass


def agora():
    return dt.date.today().isoformat()


def normalizar(txt):
    t = unicodedata.normalize("NFKD", txt.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def chave(item):
    """Mesma afirmação, nicho, formato e tema = mesmo aprendizado, venha de quem vier."""
    base = "|".join([item.get("nicho", ""), item.get("formato", ""), item.get("tema", ""),
                     normalizar(item.get("afirmacao", ""))])
    return hashlib.sha1(base.encode("utf-8")).hexdigest()[:12]


def anonimizar(txt):
    """Tira @, e-mail, telefone, link e números de documento de qualquer texto livre."""
    if not isinstance(txt, str):
        return txt
    txt = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[e-mail removido]", txt)
    txt = re.sub(r"https?://\S+|www\.\S+", "[link removido]", txt)
    txt = re.sub(r"@[\w.]{2,}", "[perfil removido]", txt)
    txt = re.sub(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b", "[documento removido]", txt)
    txt = re.sub(r"\(?\b\d{2}\)?\s?9?\d{4}-?\d{4}\b", "[telefone removido]", txt)
    return txt


def ler_jsonl(caminho):
    if not os.path.isfile(caminho):
        return []
    itens = []
    with open(caminho, encoding="utf-8") as f:
        for i, linha in enumerate(f, 1):
            linha = linha.strip()
            if not linha:
                continue
            try:
                itens.append(json.loads(linha))
            except json.JSONDecodeError as e:
                raise Erro(f"Linha {i} de {caminho} não é JSON válido: {e}")
    return itens


def gravar_jsonl(caminho, itens):
    pasta = os.path.dirname(os.path.abspath(caminho))
    os.makedirs(pasta, exist_ok=True)
    tmp = caminho + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for it in itens:
            f.write(json.dumps(it, ensure_ascii=False) + "\n")
    os.replace(tmp, caminho)


def ler_central(caminho):
    if not os.path.isfile(caminho):
        return {"versao": "0", "atualizado": agora(), "contribuintes": [], "aprendizados": [], "historico": []}
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def checar_item(it, origem="item"):
    erros = []
    for campo in ("tipo", "nicho", "porte", "formato", "tema", "afirmacao", "fonte", "periodo"):
        if not it.get(campo):
            erros.append(f"{origem}: falta '{campo}'")
    if it.get("tipo") and it["tipo"] not in TIPOS:
        erros.append(f"{origem}: tipo '{it['tipo']}' inválido (use {', '.join(TIPOS)})")
    if it.get("formato") and it["formato"] not in FORMATOS:
        erros.append(f"{origem}: formato '{it['formato']}' inválido (use {', '.join(FORMATOS)})")
    if it.get("porte") and it["porte"] not in PORTES:
        erros.append(f"{origem}: porte '{it['porte']}' inválido (use {', '.join(PORTES)})")
    if it.get("tema") and it["tema"] not in TEMAS:
        erros.append(f"{origem}: tema '{it['tema']}' inválido (use {', '.join(TEMAS)})")
    if it.get("tipo") == "hipotese" and it.get("valor") is None:
        erros.append(f"{origem}: hipótese precisa de --valor (o número que sustenta a ideia)")
    return erros


def nivel_central(c):
    """Regra de confiança da base central (explicada no SKILL.md)."""
    perfis = len(c.get("perfis", []))
    nichos = len(c.get("nichos", []))
    contra = c.get("contradicoes", 0)
    a_favor = c.get("confirmacoes", 0) + perfis
    if contra > a_favor:
        return "descartado"
    if c.get("tipo") == "fato":
        return "consolidado" if perfis >= 2 or c.get("confirmacoes", 0) >= 2 else "padrao"
    if perfis >= 5 and nichos >= 2 and contra * 3 <= a_favor:
        return "consolidado"
    if perfis >= 3 and contra * 2 <= a_favor:
        return "padrao"
    return "hipotese"


def nivel_local(it):
    if it.get("contradicoes", 0) > it.get("confirmacoes", 0):
        return "descartado"
    if it.get("tipo") == "fato" or it.get("confirmacoes", 0) >= 2:
        return "padrao"
    return "hipotese"


# ---------- comandos ----------

def cmd_registrar(a):
    itens = ler_jsonl(a.base)
    novo = {"tipo": a.tipo, "nicho": a.nicho, "porte": a.porte, "formato": a.formato, "tema": a.tema,
            "afirmacao": a.afirmacao.strip(), "metrica": a.metrica, "valor": a.valor, "comparacao": a.comparacao,
            "n": a.n, "periodo": a.periodo, "fonte": a.fonte, "evidencias": [], "confirmacoes": 0,
            "contradicoes": 0, "criado": agora()}
    erros = checar_item(novo)
    if erros:
        raise Erro("; ".join(erros))
    k = chave(novo)
    for it in itens:
        if it.get("chave") == k:
            it["confirmacoes"] = it.get("confirmacoes", 0) + 1
            it.setdefault("evidencias", []).append({"data": agora(), "resultado": "confirma", "valor": a.valor,
                                                     "periodo": a.periodo, "fonte": a.fonte})
            it["nivel"] = nivel_local(it)
            gravar_jsonl(a.base, itens)
            print(f"Já existia ({it['id']}): contei mais uma confirmação. Nível agora: {it['nivel']}.")
            return
    novo["id"] = f"L{len(itens) + 1:04d}"
    novo["chave"] = k
    novo["nivel"] = nivel_local(novo)
    itens.append(novo)
    gravar_jsonl(a.base, itens)
    print(f"Registrado {novo['id']} ({novo['nivel']}): {novo['afirmacao']}")


def cmd_revisar(a):
    itens = ler_jsonl(a.base)
    for it in itens:
        if it.get("id") == a.id:
            campo = "confirmacoes" if a.resultado == "confirma" else "contradicoes"
            it[campo] = it.get(campo, 0) + 1
            it.setdefault("evidencias", []).append({"data": agora(), "resultado": a.resultado,
                                                     "nota": a.evidencia})
            it["nivel"] = nivel_local(it)
            gravar_jsonl(a.base, itens)
            print(f"{it['id']}: {it.get('confirmacoes', 0)} confirmação(ões), {it.get('contradicoes', 0)} "
                  f"contradição(ões). Nível: {it['nivel']}.")
            return
    raise Erro(f"Não achei o aprendizado {a.id} em {a.base}.")


def filtra(itens, a):
    out = []
    for it in itens:
        if a.nicho and it.get("nicho") not in (a.nicho, "geral"):
            continue
        if a.formato and it.get("formato") not in (a.formato, "geral"):
            continue
        if a.porte and it.get("tipo") != "fato" and it.get("porte") != a.porte:
            continue
        out.append(it)
    return out


def cmd_consultar(a):
    ordem = {"consolidado": 0, "padrao": 1, "hipotese": 2, "descartado": 3}
    linhas = []
    if a.central:
        cen = ler_central(a.central)
        for c in filtra(cen.get("aprendizados", []), a):
            linhas.append((ordem.get(c.get("nivel"), 9), "central", c))
    for it in filtra(ler_jsonl(a.base), a) if a.base else []:
        linhas.append((ordem.get(it.get("nivel"), 9), "local", it))
    if not linhas:
        print("Nenhum aprendizado para esse filtro ainda. Siga a rotina e registre o que a análise mostrar.")
        return
    linhas.sort(key=lambda x: x[0])
    for _, origem, it in linhas:
        if it.get("nivel") == "descartado" and not a.todos:
            continue
        extra = ""
        if origem == "central":
            extra = f" | {len(it.get('perfis', []))} perfil(is), {len(it.get('nichos', []))} nicho(s)"
        print(f"[{it.get('nivel')}] ({origem} {it.get('id')}) {it.get('afirmacao')}"
              f" | {it.get('nicho')}, {it.get('formato')}, porte {it.get('porte')}{extra}")


def cmd_exportar(a):
    if a.consentimento != "sim":
        raise Erro("Exportar só com o consentimento da pessoa nesta vez: rode de novo com --consentimento sim "
                   "depois que ela disser que pode enviar.")
    if not re.fullmatch(r"[A-Za-z0-9-]{4,40}", a.codigo):
        raise Erro("--codigo deve ser um apelido sem dados pessoais (letras, números e hífen), ex.: PERFIL-7K2Q.")
    itens = [it for it in ler_jsonl(a.base) if it.get("nivel") != "descartado" or a.incluir_descartados]
    if not itens:
        raise Erro("Não há aprendizados para exportar ainda.")
    saida = []
    for it in itens:
        limpo = {k: anonimizar(it.get(k)) for k in CAMPOS_EXPORTAVEIS if k in it}
        limpo["chave"] = chave(it)
        saida.append(limpo)
    pacote = {"formato": "conteudo-redes/contribuicao", "versao_formato": 1, "gerado": agora(),
              "contribuinte": a.codigo, "aprendizados": saida}
    with open(a.saida, "w", encoding="utf-8") as f:
        json.dump(pacote, f, ensure_ascii=False, indent=2)
    print(f"Contribuição anônima com {len(saida)} aprendizado(s) salva em {a.saida}. "
          f"Mostre o arquivo à pessoa antes de enviar.")


def cmd_consolidar(a):
    cen = ler_central(a.central)
    por_chave = {c["chave"]: c for c in cen.get("aprendizados", [])}
    novos, reforcos, conflitos = 0, 0, []
    for cam in a.entradas:
        with open(cam, encoding="utf-8") as f:
            pac = json.load(f)
        if pac.get("formato") != "conteudo-redes/contribuicao":
            raise Erro(f"{cam} não é um pacote de contribuição do conteudo-redes.")
        quem = pac.get("contribuinte") or "anonimo"
        if quem not in cen["contribuintes"]:
            cen["contribuintes"].append(quem)
        for it in pac.get("aprendizados", []):
            erros = checar_item(it, f"{cam}:{it.get('id')}")
            if erros:
                conflitos.append("ignorado: " + "; ".join(erros))
                continue
            k = it.get("chave") or chave(it)
            c = por_chave.get(k)
            if c is None:
                c = {k2: it.get(k2) for k2 in ("tipo", "nicho", "porte", "formato", "tema", "afirmacao", "metrica",
                                               "fonte")}
                c.update({"id": f"C{len(por_chave) + 1:04d}", "chave": k, "perfis": [], "nichos": [],
                          "confirmacoes": 0, "contradicoes": 0, "evidencias": [], "criado": agora()})
                por_chave[k] = c
                novos += 1
            else:
                reforcos += 1
            if quem not in c["perfis"]:
                c["perfis"].append(quem)
            if it.get("nicho") and it["nicho"] not in c["nichos"]:
                c["nichos"].append(it["nicho"])
            c["confirmacoes"] += int(it.get("confirmacoes") or 0)
            c["contradicoes"] += int(it.get("contradicoes") or 0)
            c["evidencias"].append({"perfil": quem, "valor": it.get("valor"), "comparacao": it.get("comparacao"),
                                    "n": it.get("n"), "periodo": it.get("periodo"), "porte": it.get("porte")})
            antes = c.get("nivel")
            c["nivel"] = nivel_central(c)
            if c["nivel"] == "descartado" and antes != "descartado":
                conflitos.append(f"{c['id']} virou descartado (mais contradições que confirmações): {c['afirmacao']}")
    cen["aprendizados"] = sorted(por_chave.values(), key=lambda c: c["id"])
    partes = (cen.get("versao") or "0").split(".")
    try:
        partes[-1] = str(int(partes[-1]) + 1)
    except ValueError:
        partes.append("1")
    cen["versao"] = ".".join(partes)
    cen["atualizado"] = agora()
    cen.setdefault("historico", []).append({"data": agora(), "versao": cen["versao"], "pacotes": len(a.entradas),
                                            "novos": novos, "reforcos": reforcos})
    with open(a.central, "w", encoding="utf-8") as f:
        json.dump(cen, f, ensure_ascii=False, indent=2)
    niveis = {}
    for c in cen["aprendizados"]:
        niveis[c["nivel"]] = niveis.get(c["nivel"], 0) + 1
    print(f"Base central v{cen['versao']}: {novos} novo(s), {reforcos} reforço(s), "
          f"{len(cen['contribuintes'])} contribuinte(s). Níveis: {niveis}")
    for linha in conflitos:
        print("  atenção: " + linha)


def cmd_validar(a):
    erros = []
    if a.arquivo.endswith(".jsonl"):
        for i, it in enumerate(ler_jsonl(a.arquivo), 1):
            erros += checar_item(it, f"linha {i}")
    else:
        with open(a.arquivo, encoding="utf-8") as f:
            d = json.load(f)
        if d.get("formato") == "conteudo-redes/contribuicao":
            if not d.get("aprendizados"):
                erros.append("pacote sem aprendizados")
            for it in d.get("aprendizados", []):
                ref = it.get("id", "?")
                erros += checar_item(it, ref)
                for campo, valor in it.items():
                    if isinstance(valor, str) and anonimizar(valor) != valor:
                        erros.append(f"{ref}: o campo '{campo}' parece ter dado pessoal ou link")
            d = {}
        for it in d.get("aprendizados", []):
            ref = it.get("id", "?")
            for campo in ("id", "chave", "tipo", "nicho", "porte", "formato", "tema", "afirmacao", "nivel"):
                if not it.get(campo):
                    erros.append(f"{ref}: falta '{campo}'")
            if it.get("nivel") and it["nivel"] not in NIVEIS:
                erros.append(f"{ref}: nível '{it['nivel']}' inválido")
            if not it.get("evidencias"):
                erros.append(f"{ref}: sem evidências")
            for ev in it.get("evidencias", []):
                if not ev.get("periodo"):
                    erros.append(f"{ref}: evidência de {ev.get('perfil')} sem período")
                if it.get("tipo") == "hipotese" and ev.get("valor") is None:
                    erros.append(f"{ref}: evidência de {ev.get('perfil')} sem valor")
    if erros:
        print("Problemas encontrados:\n- " + "\n- ".join(erros))
        sys.exit(1)
    print("Arquivo válido.")


def main():
    p = argparse.ArgumentParser(description="Aprendizado contínuo do conteudo-redes")
    s = p.add_subparsers(dest="cmd", required=True)
    r = s.add_parser("registrar")
    r.add_argument("--base", required=True)
    r.add_argument("--tipo", required=True, choices=TIPOS)
    r.add_argument("--nicho", required=True)
    r.add_argument("--porte", required=True, choices=PORTES)
    r.add_argument("--formato", required=True, choices=FORMATOS)
    r.add_argument("--tema", required=True, choices=TEMAS)
    r.add_argument("--afirmacao", required=True)
    r.add_argument("--metrica")
    r.add_argument("--valor", type=float)
    r.add_argument("--comparacao", type=float)
    r.add_argument("--n", type=int)
    r.add_argument("--periodo", required=True)
    r.add_argument("--fonte", required=True)
    v = s.add_parser("revisar")
    v.add_argument("--base", required=True)
    v.add_argument("--id", required=True)
    v.add_argument("--resultado", required=True, choices=("confirma", "contradiz"))
    v.add_argument("--evidencia", required=True)
    c = s.add_parser("consultar")
    c.add_argument("--base")
    c.add_argument("--central")
    c.add_argument("--nicho")
    c.add_argument("--formato")
    c.add_argument("--porte")
    c.add_argument("--todos", action="store_true")
    e = s.add_parser("exportar")
    e.add_argument("--base", required=True)
    e.add_argument("--saida", required=True)
    e.add_argument("--codigo", required=True)
    e.add_argument("--consentimento", required=True)
    e.add_argument("--incluir-descartados", action="store_true")
    k = s.add_parser("consolidar")
    k.add_argument("--central", required=True)
    k.add_argument("--entradas", nargs="+", required=True)
    va = s.add_parser("validar")
    va.add_argument("--arquivo", required=True)
    a = p.parse_args()
    try:
        {"registrar": cmd_registrar, "revisar": cmd_revisar, "consultar": cmd_consultar, "exportar": cmd_exportar,
         "consolidar": cmd_consolidar, "validar": cmd_validar}[a.cmd](a)
    except (Erro, OSError, json.JSONDecodeError) as e:
        sys.exit(f"Erro: {e}")


if __name__ == "__main__":
    main()
