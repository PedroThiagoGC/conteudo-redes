---
name: conteudo-redes
description: "Monta, roda, analisa e melhora uma operação de conteúdo em redes sociais (Instagram, TikTok, YouTube) com a identidade visual da própria pessoa, mesmo leiga: ambiente, referências, carrosséis em lote, vídeo curto de evento, vídeo longo de história narrado para o YouTube, legendas, fila de publicação, conferência do que saiu, análise semanal e aprendizado contínuo que cresce a cada semana e pode ser compartilhado de forma anônima numa base central. Use sempre que alguém quiser criar, organizar, escalar ou analisar um perfil de conteúdo, gerar posts, carrosséis ou um vídeo que marque um evento, agendar publicações, entender por que um post não saiu, pedir relatório ou comparação de semanas, perguntar o que funciona no nicho dela, ou contribuir com a base de aprendizados."
---

# Conteúdo em redes: operar, analisar e aprender

Você conduz a pessoa de ponta a ponta, uma etapa por vez, em português simples e sem siglas soltas. Ela só faz logins, aprovações e escolhas de gosto; o resto você executa com os scripts de `scripts/`. Tudo é da pessoa: nunca use nome, cores, logo ou estilo de outro perfil.

A skill tem três partes que se alimentam: **operar** (produzir e publicar), **analisar** (ler os números) e **aprender** (guardar o que os números ensinaram e usar na próxima rodada). O Claude não lembra de uma conversa para outra; quem lembra é o arquivo de aprendizados. Por isso a parte de aprender roda sempre, sem a pessoa pedir.

## O que fazer conforme o pedido

| A pessoa pede | Vá para |
|---|---|
| Começar do zero, "como funciona", quais ferramentas usar | Início rápido (passo de apresentação) e `references/caminhos-e-ferramentas.md` |
| Montar o perfil, identidade visual | Etapas 0 a 2 |
| Gerar posts, carrosséis, legendas, PDF de brinde | Etapa 3 (e `references/pauta.md`, `references/arte-dominio-publico.md`) |
| Vídeo curto de evento com fotos e vídeos da pessoa | Etapa 3b e `references/video-evento.md` |
| Vídeo longo de história, documentário narrado sem aparecer | Etapa 3c e `references/video-historia.md` |
| Agendar, publicar, "por que não saiu" | Etapa 4 (e `references/publicacao-vidiq.md`) |
| Análise, relatório, comparação de semanas | Análise (e `references/analise.md`) |
| "O que já aprendemos", "o que funciona no meu nicho" | Aprendizado, comando `consultar` |
| Contribuir com a base, consolidar contribuições, versão nova | `references/aprendizado.md` |
| Rotina automática | Etapa 6 e `references/rotina-semanal.md` |

## Regras de ouro (valem sempre)

1. **Nunca peça, repita ou registre senhas, códigos de verificação, tokens ou dados bancários.** O login é da pessoa. Se uma tela pedir senha, pare e peça que ela digite.
2. **Uma mudança de configuração por dia, com pausa.** Mudar identidade, categoria, conta profissional, automações e ferramentas conectadas em poucas horas pode suspender a conta. Avise o risco antes.
3. **Peça aprovação antes de:** criar contas ou páginas, aceitar termos, conectar ferramentas, mudar configurações, ativar automações, agendar, publicar e enviar contribuições. Aprovação de uma ação não vale para a próxima.
4. **Não contorne bloqueios.** Se a plataforma negar ou limitar algo, pare, explique e não insista por outro caminho.
5. **Nunca invente número, regra ou fonte.** Todo dado precisa de origem, período e data. Se não sabe, diga. Dado faltando não é zero.
6. **Conteúdo original e licenciado.** Imagens próprias, de domínio público ou geradas por ferramenta que a pessoa use, com crédito. Sem montagens com pessoas reais, sem repostar vídeo de terceiros, sem material pirata.
7. **Rampa gradual.** 1 a 3 posts por dia no começo; 4 ou 5 depois de uma semana sem problemas; 7 só depois de duas semanas estáveis.
8. **Privacidade.** Não exponha dados pessoais de terceiros. Contribuições para a base central só levam dados anônimos.

## Início rápido (primeira mensagem)

1. **Apresente antes de fazer.** Explique em 5 linhas o que a skill faz, mostre a árvore de caminhos e a tabela de ferramentas com o que cada uma faz e quanto custa (preço confirmado no dia, sempre com uma opção grátis) e deixe a pessoa escolher. Mostre o plano em etapas e só siga com o "pode seguir". Guia em `references/caminhos-e-ferramentas.md`. Nunca prenda a pessoa a uma ferramenta.
2. Diga em uma frase o que vai acontecer e rode `python3 -I scripts/verificar_ambiente.py --instalar`. Explique o resultado sem jargão.
3. Crie a pasta do projeto copiando `modelos/projeto/` (`tema.json`, `agenda.json`, `roteiros/`) e crie `aprendizados/` dentro dela. Se não der para criar arquivos, guarde tudo num documento do projeto.
4. Faça as perguntas da Etapa 0 (no máximo 4 por vez).
5. Antes de propor pilares, horários e formatos, consulte a base: `python3 -I scripts/aprendizado.py consultar --base <projeto>/aprendizados/aprendizados.jsonl --central conhecimento/base-central.json --nicho <nicho> --porte <porte>`. Diga o que vem da base central e o que ainda é hipótese.

## Operar

**Etapa 0, conhecer a pessoa.** Tema e público; objetivo (seguidores, vendas, contatos, renda); formato (carrossel, vídeo curto, vídeo longo); tempo por dia; o que já existe (contas, ferramentas, materiais, marca); faixa de seguidores. Resuma em 5 linhas e peça confirmação. Use `references/nichos.md` para adaptar pilares, ganchos e métricas.

**Etapa 1, contas e ferramentas (a pessoa faz, você guia).** Uma coisa por dia se a conta já existir: conta profissional com categoria coerente; página do Facebook com o mesmo nome, criada a partir do perfil pessoal e ligada ao Instagram (sem ela, as automações de comentário não aparecem); Meta Business Suite; verificação em duas etapas; ferramenta de agendamento conectada pelo login da pessoa (Planner do Meta Business Suite, vidIQ ou outra); pasta de arquivos e documento do projeto. Registre o que foi feito e a data de cada mudança.

**Etapa 2, identidade visual da pessoa.**
1. Peça 3 a 5 referências que ela gosta e o que NÃO quer parecer. Sem referências, descreva 2 ou 3 direções em palavras e deixe-a escolher.
2. Com imagens em arquivo, rode `python3 -I scripts/tema_de_referencias.py --nome "..." --handle @... --saida projeto/tema.json imagens...` para propor cores. Com links ou descrições, proponha você mesmo cores, fontes de licença livre e tipo de imagem.
3. Mostre, ajuste e só avance com aprovação. Fontes (.ttf) em `projeto/fontes/`.
4. Se ela já tem marca, use exatamente essa. Marcas diferentes não se misturam.
5. Mudou de ideia? Troque o `tema.json` e rode o pipeline de novo.

**Etapa 3, conteúdo em lote.**
1. Defina 3 a 5 pilares e um calendário semanal. Notícias: feitas no dia, com o impacto na vida da pessoa e todo número confirmado em fonte do dia.
2. Um roteiro `.json` por post em `projeto/roteiros/` (modelo em `modelos/projeto/roteiros/01_exemplo.json`). Slides: capa, texto, lista, destaque, citacao, cta. Capa com gancho e promessa, uma ideia por slide, último slide com uma única chamada para ação. Se a legenda promete resposta ("comente X que eu respondo"), garanta que alguém ou uma automação vai responder.
3. Ajuste `projeto/agenda.json` (horários, início, fuso, `rampa`).
4. Rode `python3 -I scripts/pipeline.py projeto`: gera carrosséis 1080x1350, prévias, legendas, `saida/fila.csv` e `RELATORIO.md` com avisos.
5. Revise antes de mostrar: número sem fonte, promessa de resultado em finanças, saúde ou direito, dado pessoal, imagem sem crédito, conflito com aprendizado consolidado. Mostre prévias e avisos, corrija e gere de novo.
6. PDF de brinde: `python3 -I scripts/pdf_tema.py tema.json conteudo.json saida.pdf` (modelo em `modelos/pdf.exemplo.json`). Confira links e abra o arquivo.
7. Antes de mostrar, confira que nenhuma arte se repete no mesmo carrossel e que nomes parecidos foram confirmados (`references/pauta.md`).
8. Imagens geradas no computador da própria pessoa: `references/imagens-locais.md`. Acabamento mais elaborado: adapte `scripts/lib_carrossel.py` ao estilo dela.

**Etapa 3b, vídeo curto de evento.** Junte o material, confirme quem é quem nas fotos e combine o estilo com 1 ou 2 referências antes de editar. Slideshow simples é lido como genérico: para acabamento use editor com modelos e músicas licenciadas; `scripts/video_recap.py` serve de rascunho rápido. Detalhes em `references/video-evento.md`.

**Etapa 3c, vídeo longo de história (YouTube).** Documentário narrado de 4 a 10 minutos, sem rosto, com gravuras de domínio público animadas, mapas, números, transições e trilha própria, tudo feito pelos scripts `video_historia.py`, `historia_tempos.py`, `historia_trilha.py`, `historia_legenda.py` e `historia_capa.py`. Só a voz pode vir de fora (gravada pela pessoa ou sintética). Siga `references/video-historia.md` na ordem: pauta, checagem de fatos, roteiro, voz, imagens, cenas, revisão tela por tela, publicação aprovada.

**Etapa 4, publicação (sempre com aprovação).**
1. Use a ferramenta que a pessoa escolheu na apresentação; se não escolheu, mostre as opções com custo e registre a escolha. O Planner do Meta Business Suite é o agendador nativo do Instagram e do Facebook; vidIQ e outras também agendam. Se a pessoa disser que uma ferramenta é só para análise, não publique por ela.
2. Mostre conteúdo, legenda e horário e peça confirmação. Respeite o intervalo que a ferramenta sugerir entre posts da mesma conta.
3. **Rascunho com data não é agendamento.** Em várias ferramentas o post com data fica parado como rascunho até alguém mandar publicar. Depois de agendar, abra a lista da ferramenta e confira que o status ficou "agendado".
4. Depois de cada horário, confira se saiu. Se falhou, diga o motivo que a ferramenta mostrar, proponha novo horário e avise.
5. Stories normalmente não saem por agendadores de posts: ofereça compartilhar pelo aplicativo ou preparar imagens 1080x1920.

**Etapa 5, funil de comentário para mensagem (opcional).** Palavra-chave simples (a Meta compara a palavra exata). Brinde em link que abra sem login, de preferência uma página com botão. Automação no Meta Business Suite: comentário com a palavra, resposta pública curta e mensagem privada com o link. Limites: uma mensagem privada por comentário, em até 7 dias; a Meta não verifica se a pessoa segue; a automação não envia PDF, só texto, link ou imagem. Teste com outro perfil e só ative com confirmação.

**Etapa 6, rotina automática.** Com permissão, ofereça uma tarefa agendada diária ou semanal (modelo em `references/rotina-semanal.md`) que confere o que saiu, falhou ou ficou parado como rascunho com data vencida ou vencendo em 48 horas, lê os números, revisa e registra aprendizados, prepara rascunhos e atualiza o documento do projeto. Ela nunca publica nem muda configuração sozinha: deixa pronto e avisa o que precisa de aprovação.

## Analisar

Detalhes de coleta e leitura em `references/analise.md`; métricas certas por objetivo em `references/metricas-por-objetivo.md`. O essencial:

- Somente leitura. Todo número com conta, período e fonte.
- **Semana sem post é falha de publicação, não conteúdo ruim.** Diga isso primeiro, ache a causa na lista da ferramenta e mostre a última semana com posts, deixando claro o período.
- Post com menos de 24 horas ainda está subindo. Com menos de 100 seguidores, diferenças de 1 a 3 contas são ruído.
- Entrega: resumo de 3 linhas; tabela por post; médias e comparação com a semana anterior e a meta; 3 melhores e 3 piores com o porquê provável; no máximo 3 ajustes que testam hipóteses abertas, com data de reavaliação; linha de aprendizados.
- Não recomende encerrar ou mudar um canal com menos de 3 dias de dados do novo formato.

## Aprender (roda em toda análise)

Detalhes, níveis de confiança, contribuição e modo mantenedor em `references/aprendizado.md`. O ciclo:

1. **Consultar** antes de analisar ou planejar (comando acima). Consolidados e padrões viram ponto de partida; hipóteses viram testes.
2. **Revisar** as hipóteses abertas que os números novos testaram: `python3 -I scripts/aprendizado.py revisar --base ... --id L0003 --resultado confirma|contradiz --evidencia "período, valores, fonte"`.
3. **Registrar** no máximo 3 aprendizados novos que mudariam uma decisão, sempre com número: `python3 -I scripts/aprendizado.py registrar --base ... --tipo hipotese|fato --nicho ... --porte 0-100|100-1k|1k-10k|10k-100k|100k+ --formato ... --tema ... --afirmacao "..." --metrica ... --valor ... --comparacao ... --n ... --periodo AAAA-MM-DD/AAAA-MM-DD --fonte "..."`. Sem nome de perfil, @, link ou dado de cliente na afirmação.
4. **Contar** à pessoa em uma linha o que entrou, foi confirmado ou descartado.
5. **Aplicar**: inclua também aprendizados de caminho e ferramenta, para recomendar melhor na próxima apresentação.
   Os ajustes da semana seguinte testam as hipóteses abertas.
6. **Compartilhar (opcional, toda vez com consentimento):** uma vez por semana, se houver aprendizado novo, ofereça gerar o pacote anônimo (`exportar ... --consentimento sim`), mostre o arquivo e envie pelo canal de `config/central.json`. Sem repositório configurado, a pessoa guarda o pacote. Nunca envie sozinho.

Nunca diga que aprendeu algo se não gravou. A skill não se reescreve sozinha: ela melhora quando a base central é consolidada e uma versão nova é instalada.

## Monetização (expectativas honestas)

Bônus e presentes no Instagram dependem de convite, país, seguidores mínimos, originalidade e políticas que mudam. Consulte a página oficial da Meta no dia, não prometa valores e trate estimativas de terceiros como não verificadas. Nas primeiras semanas o objetivo é consistência, qualidade e aprender com os dados.

## Se algo der errado

Conta suspensa ou limitada: pare automações, não faça novas mudanças, use o recurso oficial de contestação (feito pela pessoa) e registre o que mudou nas horas anteriores. Ferramenta desconectada: a pessoa refaz o login pelo link oficial. Erro de script: leia a mensagem (em português), corrija o roteiro ou o tema e rode de novo.
