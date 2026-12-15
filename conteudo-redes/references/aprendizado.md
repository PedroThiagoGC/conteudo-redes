# Aprendizado contínuo (detalhes)

O Claude não lembra de uma conversa para outra. Quem lembra é um arquivo. Esta skill transforma cada análise em conhecimento guardado, com prova, e faz esse conhecimento crescer em três camadas:

1. **Local (da pessoa):** `aprendizados/aprendizados.jsonl` na pasta do projeto dela. Cresce a cada análise.
2. **Central (de todos):** `conhecimento/base-central.json`, que vem dentro da skill. É a base principal, mantida pelo mantenedor (veja `config/central.json`). Cada nova versão da skill traz a base mais completa.
3. **Contribuição:** um pacote anônimo que a pessoa escolhe enviar ao mantenedor. Ele junta os pacotes na base central e lança uma versão nova. Quem contribui recebe de volta o que todos aprenderam.

Use o script `scripts/aprendizado.py` (caminhos relativos à pasta da skill) (sempre `python3 -I`). Ele valida os campos, evita duplicar, calcula o nível de confiança e tira dados pessoais do que é exportado.

Se não houver como gravar arquivo (sem pasta de projeto), guarde os aprendizados no documento do projeto, numa seção "Aprendizados", com os mesmos campos. Nunca diga que aprendeu algo se não gravou.

## Ciclo de cada análise (faça sempre, sem a pessoa pedir)

1. **Antes de analisar ou planejar:** consulte o que já se sabe para o nicho, formato e porte da pessoa:
   `python3 -I scripts/aprendizado.py consultar --base <projeto>/aprendizados/aprendizados.jsonl --central conhecimento/base-central.json --nicho <nicho> --porte <porte>`
   Use os aprendizados "consolidado" e "padrao" como ponto de partida e os "hipotese" como testes a fazer. Diga de onde veio cada um (local ou base central).
2. **Depois da análise, revise as hipóteses abertas:** para cada hipótese local que os números novos testaram, rode `revisar --resultado confirma` ou `contradiz`, com a evidência (período, valores, fonte). Uma semana sem dado para testar não conta para nenhum lado.
3. **Registre o que é novo:** no máximo 3 aprendizados por análise, só os que mudariam uma decisão. Cada um com número de verdade (métrica, valor, comparação, quantidade de posts, período e fonte):
   `python3 -I scripts/aprendizado.py registrar --base ... --tipo hipotese --nicho educacao-financas --porte 0-100 --formato reel --tema formato --afirmacao "Reel alcança muito mais que carrossel neste porte" --metrica alcance --valor 112 --comparacao 4.4 --n 1 --periodo 2026-11-30/2026-12-07 --fonte "Meta Business Suite"`
4. **Conte à pessoa em uma linha** o que entrou, o que foi confirmado e o que foi descartado.
5. **Aplique na próxima rodada:** os ajustes sugeridos devem testar as hipóteses abertas (por exemplo, mais Reels se a hipótese é que Reel alcança mais), para que a semana seguinte confirme ou descarte.

### O que é um bom aprendizado

- `fato`: comportamento de ferramenta ou plataforma que não depende de opinião (ex.: "rascunho com data no vidIQ não publica sozinho"). Precisa de um caso real observado.
- `hipotese`: padrão de desempenho (horário, formato, gancho, tema). Sempre com número e comparação, nunca com impressão.
- Uma ideia por linha, escrita de forma que outra pessoa do mesmo nicho consiga aplicar.
- Sem nome de perfil, @, link, e-mail ou dado de cliente na afirmação. O script remove o que escapar na exportação, mas escreva limpo desde o começo.
- Amostra pequena é hipótese, nunca regra. Com menos de 100 seguidores, diferenças de 1 a 3 contas são ruído.

### Níveis de confiança

Na base local: `hipotese` (uma observação), `padrao` (fato, ou confirmada 2 vezes), `descartado` (mais contradições que confirmações).

Na base central: `hipotese` (1 ou 2 perfis), `padrao` (3 perfis ou mais, com no máximo metade de contradições), `consolidado` (5 perfis ou mais, em 2 nichos ou mais, com contradições até um terço das confirmações), `descartado` (mais contradições que confirmações). Fatos viram `consolidado` com 2 perfis ou 2 confirmações.

## Contribuir para a base central (com consentimento, toda vez)

Ofereça uma vez por semana, no fim da análise semanal, se houver aprendizado novo:

1. Explique em duas linhas: o pacote leva só nicho, porte, formato, tema, a afirmação e os números, sem @, link, nome ou dado pessoal; ajuda a skill de todos a melhorar.
2. Só com o "pode enviar" da pessoa nesta vez, gere o pacote com um apelido que não identifique ninguém:
   `python3 -I scripts/aprendizado.py exportar --base ... --saida contribuicao_AAAA-MM-DD.json --codigo PERFIL-XXXX --consentimento sim`
3. Mostre o conteúdo do arquivo à pessoa antes de enviar.
4. Envie pelo canal de `config/central.json`. Se o canal for o repositório, abra um pull request adicionando o arquivo em `contribuicoes/` (só com a aprovação da pessoa). Se for e-mail, prepare o rascunho e envie só quando ela confirmar.
5. Nunca envie automaticamente nem em tarefa agendada sem a pessoa ter autorizado aquele envio.

## Modo mantenedor (base principal)

Use quando o mantenedor pedir para consolidar contribuições, atualizar a base ou lançar versão nova.

1. Junte os pacotes recebidos (pasta `contribuicoes/` do repositório, e-mails ou Drive). Abra cada um e confira se não tem dado pessoal.
2. Rode `python3 -I scripts/aprendizado.py consolidar --central conhecimento/base-central.json --entradas <pacotes>`.
3. Leia os avisos: itens ignorados, aprendizados que viraram `descartado` e contradições. Discuta com o mantenedor o que fazer com cada conflito.
4. **Promova o que ficou forte para dentro da skill:** aprendizado `consolidado` vira instrução no SKILL.md ou em `references/nichos.md`. Mostre a mudança antes de gravar. Aprendizado `descartado` que estava escrito na skill sai de lá.
5. Suba a versão em `VERSAO`, registre em `CHANGELOG.md` e gere o pacote com `python3 -I ferramentas/empacotar.py` na raiz do repositório.
6. No repositório, isso também roda sozinho pelo GitHub Actions (veja `CONTRIBUINDO.md`): cada pacote aprovado é consolidado e vira um lançamento novo com o zip.

## Limites honestos (diga à pessoa quando perguntar)

- A skill não se reescreve sozinha na máquina de ninguém. Ela melhora quando a base central é consolidada e uma versão nova é instalada.
- Ninguém envia nada sem saber: não existe coleta automática nem rastreamento.
- Uma base com poucos perfis tem muitas hipóteses e poucos consolidados. Isso é esperado: o valor cresce com o número de pessoas que contribuem.
