# Histórico de versões

## 0.8.1 (24/12/2026)
- Pausas dramáticas: tabela de durações com teto de 1 segundo e `historia_pausas.py`, que mede e estica os silêncios da narração sem gravar de novo.

## 0.8.0 (24/12/2026)
- Vídeo de história: jeito de contar que junta mistério e ensino (objeto na abertura, promessa, pistas que voltam, frase isolada, virada por bloco, honestidade e fecho), com ritmo de 130 a 145 palavras por minuto e pausas marcadas.
- Trilha original de mistério (`historia_trilha_misterio.py`), com tensão por bloco e volume medido em relação à voz.
- Personagem narrador fixo no canto, com a boca guiada pelos sons medidos no áudio.

## 0.7.2 (23/12/2026)
- Vídeo de história: linhas de frases e listas entram no tempo da fala, números com milhar, comparação de dois cartões e câmera melhor em mapas.
- Aprendizado de narração: o texto puxa o sotaque; blocos curtos e frases brasileiras.

## 0.7.1 (23/12/2026)
- Narração: frase de aquecimento e medição de sotaque (`historia_sotaque.py`) para a voz não escorregar para o português de Portugal.

## 0.7.0 (23/12/2026)
- Vídeo longo de história para o YouTube feito inteiro pela skill: `references/video-historia.md`, modelo de cenas e cinco scripts (vídeo, tempos da voz, trilha original, legenda exata e capa). Só a voz pode vir de fora.
- Gravuras de domínio público com câmera em perspectiva e névoa, mapas animados e cinco transições (queima, tinta, passagem, luz e mergulho).
- Papéis de trabalho separados (pesquisador, roteirista, narrador, iconógrafo, diretor e revisor) e revisão tela por tela antes de mostrar.

## 0.6.0 (15/12/2026)
- Sem dependência de ferramenta: no início a skill explica o que faz, mostra a árvore de caminhos e a tabela de ferramentas com o que cada uma faz e o custo confirmado no dia (sempre com opção grátis), apresenta o plano e só segue com o aceite (`references/caminhos-e-ferramentas.md`).
- Aprendizado também sobre caminhos e ferramentas, para a base central recomendar melhor por nicho e porte.

## 0.5.0 (15/12/2026)
- Vídeo curto de evento: `references/video-evento.md` e `scripts/video_recap.py` (rascunho vertical 1080x1920 com zoom suave, legendas e trilha), com modelo em `modelos/video_recap.exemplo.json`. Regra nova: confirmar quem é quem nas fotos e combinar o estilo com referências antes de editar.
- Publicação pelo vidIQ passo a passo, com rodadas de 5 envios de imagem (`references/publicacao-vidiq.md`).
- Arte de domínio público e verificação de artes repetidas (`references/arte-dominio-publico.md`).
- Pauta: confirmar nomes parecidos, copiar a mecânica de comentário de posts de referência, ano certo nos ganchos (`references/pauta.md`).
- Base central v3 com 3 aprendizados novos.
- `config/central.json` preenchido com o repositório para receber contribuições.

## 0.4.0 (15/12/2026)
- Tudo numa skill só (`conteudo-redes`): operar, analisar e aprender no mesmo SKILL.md, com detalhes em `references/`.
- Aprendizado contínuo: registrar, revisar, consultar, exportar contribuição anônima com consentimento e consolidar na base central com níveis de confiança (`scripts/aprendizado.py`).
- Base central inicial com 8 aprendizados (4 fatos de ferramenta e 4 hipóteses de desempenho).
- Publicação: escolher a ferramenta que publica, "rascunho com data não é agendamento", conferir status depois de agendar, alerta de rascunhos parados.
- Análise: semana sem post tratada como falha de publicação, 3 melhores e 3 piores, ajustes que testam hipóteses, modelo de rotina semanal.
- Repositório com GitHub Actions que valida contribuições, consolida e publica o `.skill` a cada versão.
