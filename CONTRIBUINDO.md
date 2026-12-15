# Como contribuir com aprendizados

## Para quem usa a skill

1. Use normalmente. A cada análise a skill registra o que os números mostraram.
2. Quando o assistente oferecer, autorize gerar o pacote anônimo. Ele mostra o arquivo antes.
3. Abra um pull request adicionando só o arquivo em `contribuicoes/` (nome sugerido: `contribuicao_AAAA-MM-DD_APELIDO.json`).
4. O GitHub Actions confere o formato e procura dado pessoal. Se reprovar, a mensagem diz o que corrigir.

O pacote leva só: nicho, faixa de seguidores, formato, tema, afirmação, métrica, valor, comparação, quantidade de posts, período, fonte e contagem de confirmações. Nunca leva @, nome, link, e-mail, telefone ou dado de cliente.

## Para quem mantém a base

- Revise o pull request (faz sentido? o número tem fonte?) e aprove o merge.
- O fluxo "Aprendizado contínuo" consolida, move o pacote para `contribuicoes/processadas/`, sobe a versão e publica o lançamento.
- De tempos em tempos, peça ao assistente (seção "Modo mantenedor" de `conteudo-redes/references/aprendizado.md`) para promover o que ficou consolidado para o SKILL.md e retirar o que foi descartado.
- Quem fizer uma cópia (fork) pode manter a própria base: basta preencher `conteudo-redes/config/central.json` com o novo endereço.

## Níveis de confiança

| Nível | Hipótese de desempenho | Fato de ferramenta |
|---|---|---|
| hipotese | 1 ou 2 perfis | não se aplica |
| padrao | 3 perfis ou mais, contradições até metade | 1 perfil |
| consolidado | 5 perfis ou mais, 2 nichos ou mais, contradições até um terço | 2 perfis ou 2 confirmações |
| descartado | mais contradições que confirmações | idem |
