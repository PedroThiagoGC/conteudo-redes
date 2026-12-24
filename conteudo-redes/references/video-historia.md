# Vídeo longo de história para o YouTube

Documentário narrado, 1920x1080, 24 quadros por segundo, sem banco de imagens pago. Trabalhe por papéis, um de cada vez; quem revisa não é quem fez.

## 1. Pauta (papel: pesquisador)
- Peça 1 vídeo de referência e descreva a **estrutura** dele (gancho, capítulos, ritmo, final). Nunca copie texto, imagens ou narração.
- Escolha um mistério com pergunta clara, 3 ou mais lugares ou personagens visuais e uma prova concreta. Ligue ao tema do canal.
- Cada fato em pelo menos uma fonte aberta (museu, universidade, livro antigo, enciclopédia para conferir data). Anote a fonte ao lado do fato. Texto religioso entra como "segundo a Bíblia" ou equivalente. Dúvida se fala em voz alta: "prova definitiva, ninguém tem".

## 2. Roteiro (papel: roteirista)
- 550 a 700 palavras rendem de 4 a 5 minutos. Blocos numerados de 25 a 40 segundos.
- Bloco 1: promessa, nome do mistério, quem errou, e a prova real. Depois título de 4 a 5 segundos.
- Cada bloco termina abrindo a próxima pergunta. Penúltimo bloco: a virada que quase ninguém conta. Último: pergunta que se responde em uma palavra e convite para inscrição.
- Frases curtas, números por extenso, nomes difíceis só quando necessários.
- Mostre o roteiro com as fontes. Só gere a voz depois do aceite.

### Jeito de contar: mistério que ensina
Junta duas escolas: a do **enigma** (objeto concreto, promessa e virada no fim) e a do **estudo** (texto ao lado do fato, pistas que voltam e honestidade sobre dúvidas).

| Peça | Como fazer |
|---|---|
| Abertura (0 a 20 s) | Um objeto ou uma lista em um lugar concreto, e algo errado com ele. Nada de "neste vídeo" na primeira frase. |
| Promessa (até 60 s) | Diga 2 ou 3 descobertas e guarde a maior: "no fim, você vai saber quem...". |
| Pistas plantadas | "Guarda esse nome, ele volta." Plante de 2 a 4 e **pague todas**. Pista sem volta é promessa quebrada. |
| Frase isolada | Depois do dado forte, repita só o essencial em 1 a 3 palavras e pare: "As três." |
| Número que se sente | Troque o número seco por uma conta do dia a dia. |
| Lado a lado | Mostre a regra na tela e confira item por item com o espectador. |
| Virada por bloco | "Só que tem um detalhe", "mas não termina aí", "agora vem a parte que quase ninguém conta". Não repita a mesma no vídeo. |
| Honestidade | Lenda é "segundo a lenda"; debate é "os estudiosos ainda discutem". Isso aumenta a confiança. |
| Respiro | Uma ironia leve, no máximo duas por vídeo. |
| Fecho | O que fica (1 a 3 lições), frase final que retoma o objeto da abertura, pergunta e gancho do próximo vídeo. |

Tom por momento: abertura baixa e lenta; explicação firme e próxima; revelação mais lenta, com silêncio antes; lição calorosa. Ritmo geral de 130 a 145 palavras por minuto. Grave a revelação em bloco próprio.

**Pausas (respiros).** História sem respiro soa como leitura corrida. Marque cada pausa no roteiro e confira com `historia_pausas.py`, que mede e estica os silêncios sem gravar de novo:

| Pausa | Duração | Onde |
|---|---|---|
| Curta | 0,25 a 0,4 s | vírgula, itens de uma lista |
| Normal | 0,5 a 0,7 s | fim de frase |
| Suspense | 0,75 a 0,9 s | antes do nome, do número ou da resposta |
| Impacto | 1,0 s (teto) | depois da frase forte ou antes da pergunta |

De 3 a 5 pausas de suspense ou impacto a cada 30 segundos; mais que isso cansa. Durante a pausa a imagem não para: câmera lenta, trilha subindo e, se houver, personagem reagindo. Ajuste as pausas antes de medir os tempos das palavras e de montar as cenas.

## 3. Voz (papel: narrador)
- Teste o mesmo trecho em 2 ou 3 vozes, sempre em português, e use **a mesma voz em toda a série**.
- **Sotaque:** voz sintética de origem estrangeira pode trocar o português do Brasil pelo de Portugal no meio da narração. Grave todos os blocos com a mesma frase de aquecimento bem brasileira antes do texto, corte essa frase depois e meça cada bloco com `historia_sotaque.py`. Abaixo de 35, grave de novo. Nunca misture tomadas de receitas diferentes no mesmo vídeo.
- **O texto puxa o sotaque.** Construções como "repare", "estes também são" e "quer dizer" levam a voz para Portugal; "olha só", "a gente", "tem um aviso" trazem de volta para o Brasil. Se um bloco falhar duas vezes, reescreva a frase em vez de gravar de novo. Blocos de 10 a 20 segundos seguram melhor o sotaque que os longos.
- Um arquivo por bloco (`voz/1.wav`, 48 kHz mono). Rode `historia_tempos.py voz` para ter o tempo de cada palavra.

## 4. Imagens (papel: iconógrafo)
- Fontes: Project Gutenberg (livros ilustrados antigos), Cleveland Museum of Art, Art Institute of Chicago, bibliotecas nacionais. Confira a licença de cada item e leia a legenda original: imagem de outro assunto não pode ser apresentada como se fosse o fato.
- Prefira 1400 pontos ou mais para tela cheia; as pequenas vão em cartão. Não repita imagem no mesmo vídeo.
- Reconstituição recebe etiqueta "ilustração".
- Mapa: `npm pack world-atlas` traz `land-50m.json` (Natural Earth, domínio público).

## 5. Cenas (papel: diretor)
Modelo em `modelos/video_historia.exemplo.json`. Cada cena tem `ini`, `fim`, `tipo` e `tr` (transição de entrada).

| Tipo | Para que serve |
|---|---|
| `cheia` | gravura em tela cheia, com câmera em perspectiva e névoa |
| `cartao`, `trio` | gravura pequena em papel, com nome; três itens lado a lado |
| `mapa` | rota, pinos, X de erro e áreas acesas |
| `numero`, `titulo`, `frase`, `lista` | texto dourado, contagem, citação |
| `frase` com `tl`, `lista` com `ti` | tempo de entrada de cada linha, para acompanhar a fala |
| `caco` | cerâmica com inscrição (marque como ilustração) |
| `fontes` | créditos finais |

| Transição | Quando usar |
|---|---|
| `queima` | abre capítulo |
| `tinta` | entra em mapa ou frase |
| `passa`, `passa_e` | entra e sai de cartão |
| `luz` | entra em título ou número |
| `mergulho` | entre gravuras |

- Troque de cena a cada 3 a 6 segundos e comece 0,2 a 0,35 segundo antes da palavra que ela ilustra.
- Texto na tela aparece junto com a palavra falada, nunca antes.

## 6. Som
`historia_trilha.py roteiro.json voz trilha.wav` compõe trilha original, efeitos das transições e mar (`"som": "mar"`), abaixa a música sob a voz e normaliza perto de -14 LUFS com pico em -2 dB.

**Clima de mistério:** `historia_trilha_misterio.py` faz bordão grave, cordas, piano distante e pulso, com mais tensão nos blocos de virada. Alvo: música de 12 a 15 dB abaixo da voz enquanto fala, e uns 7 dB acima disso nas pausas. Nunca use a trilha do vídeo de referência: ela tem dono.

**Personagem narrador:** recortado no canto inferior direito o vídeo inteiro, textos e mapas à esquerda. A boca segue os sons medidos no áudio (modelo de fonemas), nunca letras divididas por igual: P, B, M, F e V fecham, A abre, O e U fazem bico.

## 7. Revisão tela por tela (papel: revisor)
1. `video_historia.py roteiro.json prova.jpg --quadros ...` com 2 instantes por cena e 3 por tipo de transição, antes de renderizar.
2. Procure: cabeça cortada, tela vazia por mais de 1 segundo, etiqueta ilegível, nome saindo da borda, imagem repetida, texto adiantado.
3. Renderize em duas partes (`--parte 0/2` e `1/2`) e junte com ffmpeg sem recodificar.
4. Transcreva o arquivo final: a voz precisa ser entendida por cima da trilha. Confira volume, duração e quadros pretos.

## 8. Publicação (sempre com aprovação do vídeo pronto)
- Capa com até 3 palavras grandes (`historia_capa.py`), título com até 70 caracteres, descrição com capítulos (o primeiro em 0:00, cada um com 10 segundos ou mais), fontes e créditos, legenda `.srt` com o texto exato (`historia_legenda.py`).
- Diga na descrição que a narração é sintética, quando for. Pergunte à pessoa a visibilidade e a resposta sobre conteúdo sintético realista.
- Depois de 7 dias: taxa de cliques da capa, retenção em 30 segundos e o ponto de maior queda viram hipóteses para o próximo vídeo.
