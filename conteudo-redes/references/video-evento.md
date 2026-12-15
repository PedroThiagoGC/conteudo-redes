# Vídeo curto de evento (recap para Reels, TikTok e Shorts)

Use quando a pessoa pedir um vídeo que "marque o dia" de um evento, com fotos e vídeos dela.

## 1. Juntar o material
- Anexos da conversa, zip do WhatsApp e álbum compartilhado. Álbum do Google Fotos com link público: o HTML da página traz os endereços `lh3.googleusercontent.com/pw/...`; baixe cada um com o sufixo `=w1600`. Confirme a quantidade com a pessoa.
- Monte grades numeradas de prévia (10 x 6 miniaturas) para olhar tudo rápido.
- **Pergunte quem é quem.** Nunca assuma que uma pessoa na foto é a dona do perfil ou o parceiro dela. Peça para apontar 1 foto de cada pessoa e confirme antes de usar. Pessoas de fora só entram com o consentimento delas.
- Produto de marca: só use a marca no material daquela marca, com o logo oficial que a pessoa fornecer. Sem logo, deixe o espaço indicado e avise.

## 2. Combinar o estilo ANTES de editar
Slideshow simples com texto em caixa e música sintética é lido como "feio e genérico". Antes de montar:
1. Peça 1 ou 2 Reels de referência (link ou arquivo). Destrinche: gancho dos 3 primeiros segundos, ritmo dos cortes, transições, texto na tela, música e duração.
2. Ofereça 3 a 5 estilos com roteiro de 15 a 30 s: montagem no ritmo, mini vlog do dia, destaque do produto, antes e depois, recap em fotos.
3. Para acabamento, prefira um editor com modelos e músicas licenciadas (CapCut, Adobe Express, Canva) e use o `scripts/video_recap.py` só como rascunho rápido ou quando não houver editor.

## 3. Montar
- Vídeo vertical 1080x1920, 15 a 30 s, cortes a cada 1 a 2 s no tempo da batida, vídeos em movimento valem mais que foto parada.
- `python3 -I scripts/video_recap.py roteiro.json saida.mp4` (modelo em `modelos/video_recap.exemplo.json`): cartões de abertura e fecho, fotos com zoom suave, legenda curta por trecho, rodapé opcional da marca e trilha.
- Música: faixa livre de direitos, trilha gerada pela pessoa ou áudio da biblioteca do próprio aplicativo na hora de postar. Nunca música comercial sem licença.
- Confira 4 quadros parados antes de entregar e diga a duração.

## 4. Entregar
Arquivo com nome padronizado, uma linha por versão (perfil pessoal e perfil da marca são versões diferentes) e as pendências: logo oficial, confirmação de quem aparece, música final.
