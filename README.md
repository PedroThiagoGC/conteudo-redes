# conteudo-redes (skill para Claude)

Uma skill só para montar, rodar, analisar e melhorar uma operação de conteúdo em redes sociais (Instagram, TikTok, YouTube) com a identidade visual da própria pessoa, e que aprende com cada semana de resultados.

## O que ela faz

| Parte | O que entrega |
|---|---|
| Operar | Ambiente, identidade visual a partir de referências, carrosséis em lote (1080x1350), legendas, PDF de brinde, fila de publicação, conferência do que saiu |
| Analisar | Relatório semanal adaptado ao objetivo, com o que deixou de sair, melhores e piores posts e 3 ajustes |
| Aprender | Guarda cada aprendizado com número, período e fonte; confirma ou descarta nas semanas seguintes; consulta antes de planejar |
| Compartilhar | Pacote anônimo, com consentimento, que alimenta uma base central e melhora a skill para todos |

## Instalar

Baixe `conteudo-redes.skill` do lançamento mais recente (ou gere com `python3 -I ferramentas/empacotar.py`) e envie onde você gerencia skills no Claude. Depois use o prompt de [INICIO.md](INICIO.md).

Requisitos: Python 3.8+ e Pillow (reportlab para PDF). Conecte as ferramentas que usar: Meta Business Suite, vidIQ, Google Drive.

## Como ela evolui

1. Cada análise registra até 3 aprendizados no arquivo do projeto da pessoa.
2. As semanas seguintes testam essas hipóteses e marcam cada uma como confirmada ou descartada.
3. Quem quiser contribuir abre um pull request com o pacote anônimo em `contribuicoes/`.
4. O GitHub Actions valida (formato e dado pessoal) e, depois do merge, consolida na base central (`conteudo-redes/conhecimento/base-central.json`), sobe a versão e publica um lançamento com o `.skill` novo.
5. O que fica consolidado (5 perfis ou mais, 2 nichos ou mais) é promovido para as instruções da skill.

Para receber contribuições no seu repositório, preencha `conteudo-redes/config/central.json` com o endereço dele. Veja [CONTRIBUINDO.md](CONTRIBUINDO.md).

## Estrutura

```
conteudo-redes/            a skill (é isto que vai no .skill)
  SKILL.md                 instruções principais
  references/              análise, aprendizado, nichos, métricas, rotina semanal, imagens locais
  scripts/                 pipeline de carrosséis, PDF, tema, ambiente, aprendizado.py
  modelos/                 modelos de projeto e de PDF
  conhecimento/            base central de aprendizados
  config/central.json      para onde vão as contribuições
contribuicoes/             pacotes recebidos (e processadas/)
ferramentas/               empacotar e subir versão
.github/workflows/         validação e consolidação automática
```

## Limites honestos

A skill não coleta nada sozinha e não se reescreve na máquina de ninguém: melhora quando pessoas contribuem e uma versão nova é instalada. Com poucos contribuintes, a base tem mais hipóteses do que regras.

Licença MIT.
