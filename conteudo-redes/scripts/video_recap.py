#!/usr/bin/env python3
"""Rascunho rápido de vídeo vertical de evento (1080x1920) com fotos, zoom suave e trilha.

Uso: python3 -I scripts/video_recap.py roteiro.json saida.mp4
O roteiro segue modelos/video_recap.exemplo.json. Precisa de ffmpeg e Pillow.
Para acabamento profissional, prefira um editor com modelos e músicas licenciadas (references/video-evento.md).
"""
import json, os, subprocess, sys, wave
from PIL import Image, ImageDraw, ImageFont, ImageOps

W, H, FPS = 1080, 1920, 30


def fonte(t):
    for c in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "C:/Windows/Fonts/arialbd.ttf"):
        if os.path.isfile(c):
            return ImageFont.truetype(c, t)
    return ImageFont.load_default()


def cor(v):
    return tuple(int(v.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)) if isinstance(v, str) else tuple(v)


def cartao(bg, linhas, sub=None):
    im = Image.new("RGB", (W, H), cor(bg)); d = ImageDraw.Draw(im); y = H // 2 - len(linhas) * 70
    for t in linhas:
        f = fonte(90); w = d.textlength(t, font=f); d.text(((W - w) / 2, y), t, font=f, fill="white"); y += 120
    if sub:
        f = fonte(34); w = d.textlength(sub, font=f); d.text(((W - w) / 2, H - 170), sub, font=f, fill=(230, 230, 240))
    return im


def legenda(im, t):
    if not t:
        return im
    d = ImageDraw.Draw(im); f = fonte(64); w = d.textlength(t, font=f)
    d.rounded_rectangle([(W - w) / 2 - 30, H - 420, (W + w) / 2 + 30, H - 320], 20, fill=(0, 0, 0))
    d.text(((W - w) / 2, H - 410), t, font=f, fill="white"); return im


def trilha(caminho, dur, bpm):
    import numpy as np
    sr = 44100; t = np.arange(int(sr * dur)); out = np.zeros(len(t)); b = 60 / bpm
    for i in range(int(dur / b)):
        s = int(i * b * sr); n = min(int(0.3 * sr), len(out) - s); x = np.arange(n) / sr
        out[s:s + n] += np.sin(2 * np.pi * (55 + 90 * np.exp(-x * 30)) * x) * np.exp(-x / 0.12)
    out = out / max(1e-9, abs(out).max()) * 0.8
    with wave.open(caminho, "w") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((out * 32767).astype("int16").tobytes())


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    cfg = json.load(open(sys.argv[1], encoding="utf-8")); base = os.path.dirname(os.path.abspath(sys.argv[1]))
    batida = 60 / cfg.get("bpm", 120); segs = cfg["trechos"]
    total = sum(s.get("batidas", 3) for s in segs) * batida
    musica = cfg.get("musica")
    if musica:
        musica = os.path.join(base, musica)
    else:
        musica = os.path.splitext(sys.argv[2])[0] + "_batida.wav"; trilha(musica, total + 1, cfg.get("bpm", 120))
        print("Aviso: sem música, usei uma batida simples. Troque por faixa licenciada ou pelo áudio do aplicativo.")
    rod = cfg.get("rodape")
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-i", musica, "-shortest", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", sys.argv[2]], stdin=subprocess.PIPE)
    for k, s in enumerate(segs):
        n = int(s.get("batidas", 3) * batida * FPS)
        if s.get("tipo") == "cartao":
            fr = cartao(s.get("cor", "#111111"), s["linhas"], s.get("sub")).tobytes()
            for _ in range(n):
                p.stdin.write(fr)
            continue
        im = ImageOps.fit(ImageOps.exif_transpose(Image.open(os.path.join(base, s["arquivo"]))).convert("RGB"),
                          (int(W * 1.12), int(H * 1.12)), Image.LANCZOS)
        bw, bh = im.size
        for i in range(n):
            z = 1.0 + 0.1 * i / n if k % 2 else 1.1 - 0.1 * i / n
            cw, ch = int(W * 1.12 / z), int(H * 1.12 / z); x, y = (bw - cw) // 2, (bh - ch) // 2
            fr = legenda(im.crop((x, y, x + cw, y + ch)).resize((W, H), Image.BILINEAR), s.get("texto"))
            if rod:
                d = ImageDraw.Draw(fr); f = fonte(30); d.rectangle([0, H - 90, W, H], fill=cor(rod.get("cor", "#000000")))
                w = d.textlength(rod["texto"], font=f); d.text(((W - w) / 2, H - 70), rod["texto"], font=f, fill="white")
            p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
    print(f"ok {sys.argv[2]} ({total:.1f} s)")


if __name__ == "__main__":
    main()
