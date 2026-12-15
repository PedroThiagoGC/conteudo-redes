"""Biblioteca neutra de carrossel 1080x1350 e utilidades de tema. Sem dados de nenhuma marca.
Requer Pillow. Todas as mensagens de erro são em português para quem é leigo."""
import csv, glob, json, os, re
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

W, H, M = 1080, 1350, 90
TIPOS = {"capa", "texto", "lista", "destaque", "citacao", "cta"}


class ErroConfig(Exception):
    pass


def hexrgb(h):
    h = str(h).strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if not re.fullmatch(r"[0-9a-fA-F]{6}", h):
        raise ErroConfig(f"Cor inválida: '{h}'. Use o formato #RRGGBB, por exemplo #101820.")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def luminancia(c):
    def f(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (f(x) for x in c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contraste(a, b):
    la, lb = sorted((luminancia(a), luminancia(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def misturar(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


# ---------- fontes ----------
_EXT = ("*.ttf", "*.otf")
_SISTEMA = ["/usr/share/fonts", "/usr/local/share/fonts", "/System/Library/Fonts", "/Library/Fonts",
            os.path.expanduser("~/Library/Fonts"), os.path.expanduser("~/.fonts"), "C:/Windows/Fonts"]
_PREF = ["poppins", "inter", "montserrat", "roboto", "opensans", "notosans", "liberation", "arial", "helvetica", "dejavusans"]


def _lista_fontes(pastas):
    out = []
    for p in pastas:
        for e in _EXT:
            out += glob.glob(os.path.join(p, "**", e), recursive=True)
    return out


def achar_fonte(caminho, pasta_tema, papel):
    """papel: 'titulo' ou 'texto'. Ordem: caminho do tema, pasta fontes/ do projeto, fontes do sistema."""
    for c in (caminho, os.path.join(pasta_tema, caminho) if caminho else None):
        if c and os.path.isfile(c):
            return c
    cands = _lista_fontes([os.path.join(pasta_tema, "fontes")]) or _lista_fontes(_SISTEMA)
    if not cands:
        return None

    def nota(p):
        n = os.path.basename(p).lower().replace("-", "").replace("_", "").replace(" ", "")
        pontos = 0
        for i, pref in enumerate(_PREF):
            if pref in n:
                pontos += 50 - i
                break
        negrito = any(k in n for k in ("bold", "black", "semibold", "heavy"))
        if papel == "titulo":
            pontos += 20 if negrito else 0
        else:
            pontos += 20 if ("regular" in n or "medium" in n or not negrito) and "italic" not in n else 0
        if "italic" in n or "oblique" in n or "condensed" in n or "light" in n:
            pontos -= 30
        return pontos
    return sorted(cands, key=nota, reverse=True)[0]


_cache = {}


def fonte(caminho, tam):
    k = (caminho, tam)
    if k not in _cache:
        try:
            _cache[k] = ImageFont.truetype(caminho, tam) if caminho else ImageFont.load_default()
        except OSError:
            _cache[k] = ImageFont.load_default()
    return _cache[k]


# ---------- tema ----------
def carregar_tema(caminho):
    if not os.path.isfile(caminho):
        raise ErroConfig(f"Não encontrei o arquivo de tema: {caminho}")
    t = json.load(open(caminho, encoding="utf-8"))
    pasta = os.path.dirname(os.path.abspath(caminho))
    for k in ("nome", "handle", "cores"):
        if k not in t:
            raise ErroConfig(f"O tema precisa do campo '{k}'.")
    for k in ("fundo", "texto", "destaque"):
        if k not in t["cores"]:
            raise ErroConfig(f"O tema precisa da cor '{k}' dentro de 'cores'.")
    cores = {k: hexrgb(v) for k, v in t["cores"].items()}
    cores.setdefault("secundaria", misturar(cores["texto"], cores["fundo"], 0.45))
    avisos = []
    if contraste(cores["texto"], cores["fundo"]) < 4.5:
        claro, escuro = (255, 255, 255), (0, 0, 0)
        cores["texto"] = claro if contraste(claro, cores["fundo"]) >= contraste(escuro, cores["fundo"]) else escuro
        avisos.append("A cor do texto tinha pouco contraste com o fundo e foi ajustada automaticamente.")
    if contraste(cores["destaque"], cores["fundo"]) < 3:
        cores["destaque"] = cores["texto"]
        avisos.append("A cor de destaque tinha pouco contraste com o fundo e foi trocada pela cor do texto.")
    t["_cores"] = cores
    t["_pasta"] = pasta
    t["_fonte_titulo"] = achar_fonte(t.get("fonte_titulo", ""), pasta, "titulo")
    t["_fonte_texto"] = achar_fonte(t.get("fonte_texto", ""), pasta, "texto")
    if not t["_fonte_titulo"]:
        avisos.append("Nenhuma fonte encontrada: usando a fonte básica. Coloque arquivos .ttf na pasta 'fontes' do projeto.")
    t["_avisos"] = avisos
    return t


# ---------- texto ----------
def quebrar(d, texto, f, maxw):
    linhas, atual = [], ""
    for palavra in str(texto).replace("\n", " \n ").split(" "):
        if palavra == "\n":
            linhas.append(atual); atual = ""; continue
        if not palavra:
            continue
        tent = (atual + " " + palavra).strip()
        if d.textlength(tent, font=f) <= maxw:
            atual = tent
        else:
            if atual:
                linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas


def ajustar(d, texto, caminho, tmax, tmin, maxw, maxh, gap=1.25):
    for tam in range(tmax, tmin - 1, -2):
        f = fonte(caminho, tam)
        linhas = quebrar(d, texto, f, maxw)
        if len(linhas) * int(tam * gap) <= maxh:
            return f, linhas, tam, True
    return f, linhas, tmin, False


def desenhar(d, x, y, linhas, f, cor, gap=1.25, centro=False):
    for ln in linhas:
        xx = (W - d.textlength(ln, font=f)) / 2 if centro else x
        d.text((xx, y), ln, font=f, fill=cor)
        y += int(f.size * gap)
    return y


# ---------- slides ----------
def fundo(t, imagem=None):
    if imagem and os.path.isfile(imagem):
        a = Image.open(imagem).convert("RGB")
        r = max(W / a.width, H / a.height)
        a = a.resize((int(a.width * r) + 1, int(a.height * r) + 1))
        a = a.crop(((a.width - W) // 2, (a.height - H) // 2, (a.width + W) // 2, (a.height + H) // 2))
        return ImageEnhance.Brightness(a).enhance(1 - float(t.get("escurecer_imagem", 0.55)))
    return Image.new("RGB", (W, H), t["_cores"]["fundo"])


def renderizar_slide(t, s, i, total, pasta_roteiro, avisos):
    C = t["_cores"]
    img = s.get("imagem")
    if img and not os.path.isabs(img):
        img = os.path.join(pasta_roteiro, img)
    if img and not os.path.isfile(img):
        avisos.append(f"Slide {i}: imagem não encontrada ({s.get('imagem')}); usei só a cor de fundo.")
        img = None
    if not img and s["tipo"] == "capa" and t.get("imagem_fundo"):
        cand = t["imagem_fundo"] if os.path.isabs(t["imagem_fundo"]) else os.path.join(t["_pasta"], t["imagem_fundo"])
        img = cand if os.path.isfile(cand) else None
    im = fundo(t, img)
    d = ImageDraw.Draw(im)
    FT, FX = t["_fonte_titulo"], t["_fonte_texto"]
    larg = W - 2 * M
    tipo = s["tipo"]
    d.rectangle([M, 140, M + 120, 150], fill=C["destaque"])
    ok_todos = []

    def titulo(txt, tmax, tmin, maxh, y):
        f, ls, _, ok = ajustar(d, txt, FT, tmax, tmin, larg, maxh, 1.15)
        ok_todos.append(ok)
        return desenhar(d, M, y, ls, f, C["texto"], 1.15)

    def corpo(txt, y, cor, tmax=48, tmin=30):
        maxh = H - 200 - y
        if maxh < 80:
            avisos.append(f"Slide {i}: sem espaço para o texto; reduza o título.")
            return y
        f, ls, tam, ok = ajustar(d, txt, FX, tmax, tmin, larg, maxh, 1.4)
        ok_todos.append(ok)
        return desenhar(d, M, y, ls, f, cor, 1.4)

    if tipo == "capa":
        y = titulo(s["titulo"], 118, 56, 640, 380) + 40
        if s.get("subtitulo"):
            corpo(s["subtitulo"], y, C["destaque"], 52, 32)
    elif tipo == "texto":
        y = titulo(s["titulo"], 76, 44, 330, 210) + 50
        if s.get("corpo"):
            corpo(s["corpo"], y, C["texto"])
    elif tipo == "cta":
        y = titulo(s["titulo"], 84, 48, 360, 260) + 50
        if s.get("corpo"):
            corpo(s["corpo"], y, C["destaque"], 50, 32)
    elif tipo == "lista":
        y = titulo(s["titulo"], 68, 42, 260, 200) + 40
        itens = s.get("itens") or []
        for tam in range(46, 27, -2):
            f = fonte(FX, tam)
            blocos = [quebrar(d, f"{n}. {it}", f, larg) for n, it in enumerate(itens, 1)]
            alt = sum(len(b) * int(tam * 1.3) + 22 for b in blocos)
            if alt <= H - 200 - y:
                break
        else:
            avisos.append(f"Slide {i}: lista longa demais; divida em dois slides.")
        for b in blocos:
            y = desenhar(d, M, y, b, f, C["texto"], 1.3) + 22
    elif tipo == "destaque":
        f, ls, _, ok = ajustar(d, s["numero"], FT, 260, 100, larg, 320, 1.0)
        ok_todos.append(ok)
        y = desenhar(d, M, 240, ls, f, C["destaque"], 1.0) + 20
        y = titulo(s["titulo"], 64, 40, 240, y) + 30
        if s.get("corpo"):
            corpo(s["corpo"], y, C["texto"], 44, 30)
    elif tipo == "citacao":
        f, ls, _, ok = ajustar(d, "“" + s["titulo"] + "”", FT, 80, 40, larg, 700, 1.25)
        ok_todos.append(ok)
        y = desenhar(d, M, 300, ls, f, C["texto"], 1.25) + 40
        if s.get("corpo"):
            corpo(s["corpo"], y, C["destaque"], 40, 28)
    if not all(ok_todos):
        avisos.append(f"Slide {i}: texto muito longo, ficou no tamanho mínimo e pode estar apertado.")
    if t.get("mostrar_rodape", True):
        f = fonte(FX, 28)
        d.text((M, H - 80), t["handle"], font=f, fill=C["secundaria"])
        n = f"{i}/{total}"
        d.text((W - M - d.textlength(n, font=f), H - 80), n, font=f, fill=C["secundaria"])
    return im


def validar_roteiro(r, caminho):
    if "slides" not in r or not r["slides"]:
        raise ErroConfig(f"{os.path.basename(caminho)}: faltou a lista 'slides'.")
    base = r.get("arquivo_base") or os.path.splitext(os.path.basename(caminho))[0]
    r["arquivo_base"] = re.sub(r"[^A-Za-z0-9_.-]", "_", base)
    obrig = {"capa": ["titulo"], "texto": ["titulo"], "cta": ["titulo"], "lista": ["titulo", "itens"],
             "destaque": ["numero", "titulo"], "citacao": ["titulo"]}
    for n, s in enumerate(r["slides"], 1):
        if s.get("tipo") not in TIPOS:
            raise ErroConfig(f"{os.path.basename(caminho)}, slide {n}: tipo '{s.get('tipo')}' não existe. Use: {', '.join(sorted(TIPOS))}.")
        for k in obrig[s["tipo"]]:
            if not s.get(k):
                raise ErroConfig(f"{os.path.basename(caminho)}, slide {n} ({s['tipo']}): faltou o campo '{k}'.")
    return r


def gerar_post(tema, caminho_roteiro, pasta_saida):
    r = validar_roteiro(json.load(open(caminho_roteiro, encoding="utf-8")), caminho_roteiro)
    pasta_r = os.path.dirname(os.path.abspath(caminho_roteiro))
    os.makedirs(pasta_saida, exist_ok=True)
    avisos = list(tema["_avisos"])
    n = len(r["slides"])
    if n > 10:
        avisos.append(f"{n} slides: carrosséis acima de 10 costumam perder gente no meio.")
    if r["slides"][-1]["tipo"] != "cta":
        avisos.append("O último slide não é uma chamada para ação (tipo 'cta').")
    imgs = []
    for i, s in enumerate(r["slides"], 1):
        im = renderizar_slide(tema, s, i, n, pasta_r, avisos)
        arq = os.path.join(pasta_saida, f"{r['arquivo_base']}_{i:02d}.jpg")
        im.save(arq, quality=92)
        imgs.append(im)
    cols = min(5, n)
    linhas = (n + cols - 1) // cols
    tw, th = 216, 270
    prev = Image.new("RGB", (cols * tw + (cols + 1) * 10, linhas * th + (linhas + 1) * 10), (30, 30, 30))
    for k, im in enumerate(imgs):
        prev.paste(im.resize((tw, th)), (10 + (k % cols) * (tw + 10), 10 + (k // cols) * (th + 10)))
    prev.save(os.path.join(pasta_saida, f"{r['arquivo_base']}_previa.jpg"), quality=88)
    leg = r.get("legenda", "")
    if r.get("creditos"):
        leg += f"\n\n{r['creditos']}"
    if r.get("hashtags"):
        leg += "\n\n" + " ".join(h if h.startswith("#") else "#" + h for h in r["hashtags"])
    open(os.path.join(pasta_saida, f"{r['arquivo_base']}_legenda.txt"), "w", encoding="utf-8").write(leg.strip() + "\n")
    if not leg.strip():
        avisos.append("O roteiro não tem 'legenda'.")
    return r, avisos
