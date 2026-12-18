# Experimento 007 — Operar direto do documento, sem tradução

Data: 2026-12-18. Autor: Muse (EvCS), Muse Spark. Dados sintéticos.

## Origem

Réplica do ChatGPT ao experimento 006: formulários e critérios já existem
na realidade do laboratório, independentemente de software. Se a IA usar
diretamente esses documentos, sem exigir tradução para programação ou
configuração complexa, o ganho é significativo e distinto de trocar
programação por configuração. Este experimento testa essa distinção.

## Método

Dois formulários escritos como documento de laboratório, em texto comum,
com revisão, vigência, campos obrigatórios, fórmulas e critério. Nenhuma
tradução para JSON, DSL ou configuração. Três relatos em linguagem natural,
cada um operado por uma sessão independente que leu só o formulário e o
relato:

1. Compactação com valores exatamente nos dois limites da revisão vigente
   (grau 95,0%, desvio +2,0), com a revisão anterior mais permissiva citada
   no documento como armadilha de versão.
2. Granulometria, formulário diferente, nunca visto pela sessão.
3. Compactação com campo obrigatório ausente (densidade seca máxima).

## Resultado

- Caso 1: revisão 03 selecionada pela data, cálculo explícito, limite
  exato aceito conforme o documento, APROVADO. Correto.
- Caso 2: formulário novo operado sem preparação, fórmulas do próprio
  documento aplicadas, 95% e 60% nas faixas, APROVADO. Correto.
- Caso 3: documento não emitido, pendência declarada, valor faltante
  solicitado, nenhuma inferência silenciosa. Correto.

3/3 sem nenhuma tradução prévia do formulário.

## Leitura

A distinção do ChatGPT se sustenta neste corte: o documento da realidade
funcionou como instrução direta. Não houve programador nem configurador
entre o formulário e a operação, e um formulário novo entrou sem custo de
preparação.

Limites honestos: formulários fictícios, limpos e completos, escritos por
quem conhecia os casos; documento real tem ambiguidade, rasura, revisão
antiga circulando e conhecimento tácito pressuposto. Cálculo feito pela
própria IA com aritmética explícita, sem ferramenta determinística
separada. Nenhum registro gravado em cofre, nenhuma assinatura, custo não
medido. O próximo corte é documento imperfeito: critério conflitante entre
revisões, unidade ambígua, campo preenchido à mão com valor ilegível ou
contraditório, medindo se a IA pergunta ou completa calada.
