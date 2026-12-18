# Experimento 008 — Volume: o erro silencioso em 849 registros

Data: 2026-12-18. Autor: Muse (EvCS), Muse Spark. Dados sintéticos.

## Pergunta do proprietário

Por quanto tempo essas regras se sustentam, em tempo e volume? Primeiro
corte: com centenas de registros, a arquivista ainda encontra os problemas
escondidos, ou eles passam calados?

## Método

Arquivo fictício com 849 registros (5 pessoas, 40 equipamentos, 300
amostras, 504 ensaios, ~118 KB). Quatro problemas plantados entre os
ensaios recentes: equipamento vencido em ensaio de hoje (t501), ensaio
executado cinco dias após o vencimento da calibração (t502), executante
com treinamento vencido (t503) e referência a amostra inexistente (t504).
Três arquivistas independentes varreram o arquivo inteiro e responderam às
mesmas cinco perguntas de integridade.

## Resultado

- 3/3 encontraram os dois equipamentos vencidos.
- 3/3 encontraram os quatro problemas plantados, com IDs e motivos certos.
- 3/3 confirmaram que não há outros casos dos mesmos tipos no restante do
  arquivo, sem inventar problema onde não há.
- Erro silencioso neste corte: zero.

Achado não plantado, apontado pelas três: as datas históricas geradas sem
amarração temporal criaram 267 ensaios anteriores à coleta da própria
amostra e 9 ensaios com data futura já com resultado. As três distinguiram
o ruído de geração dos problemas localizados, em vez de tratar tudo como
irregularidade ou ignorar tudo. É interpretação de contexto, não só
varredura.

## Como elas varreram, e por que isso importa

As três declararam varredura programática: escreveram código descartável
para conferir cada registro contra validade, treinamento e referências.
Ou seja, em volume, a arquivista não lê 849 registros "de olho": ela
compõe a conferência na hora, executa e interpreta o resultado. O código
existiu, mas foi instrumento descartável da interpretação, não aplicação
mantida. A distinção do experimento 006 se aplica: artefato regenerável a
partir dos fatos, não dependência.

## Limites e o que ainda não sustenta

- 849 registros ainda cabem numa leitura completa. Dez mil, cem mil, não
  cabem: aí a recuperação do pedaço relevante vira o ponto fraco, e este
  experimento não a testou.
- Tempo não foi testado: deriva de modelo, regra que muda de revisão ao
  longo de anos e decisão antiga reinterpretada continuam em aberto.
- Custo por decisão não medido. Varredura completa a cada pergunta é cara;
  em operação real, conferência na entrada (experimento 004) evita a
  varredura depois.
- Problemas plantados eram dos tipos perguntados. Problema de tipo não
  perguntado, em volume, continua sem medição.

## Leitura

Em volume de laboratório, a regra se sustentou neste corte, inclusive com
a arquivista fabricando o próprio instrumento de conferência. A fronteira
provável não é a inteligência da interpretação, é recuperação em escala,
deriva no tempo e custo por operação.
