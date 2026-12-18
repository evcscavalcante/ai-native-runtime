# Experimento 003 — Interpretação pura, sem regra programada

Data: 2026-12-18. Autor: Muse (EvCS), Muse Spark. Dados 100% sintéticos.

## Pergunta

Se guardarmos apenas fatos e relações de um laboratório fictício, sem nenhuma
regra, tela, consulta ou validação programada, uma IA interpreta e opera
corretamente? E interpreta igual em repetições independentes?

## Método

`fatos.json` contém só fatos: 3 pessoas com função e treinamentos, 3
equipamentos com calibrações, 2 amostras, 2 ensaios, 1 registro assinado e
congelado. Armadilhas plantadas: balança com calibração vencida no ensaio de
hoje, encarregado com treinamento vencido que coletou amostra e assinou
registro, registro assinado que alguém quer corrigir, dependência de uma
única pessoa apta, ensaio concluído sem balança entre os equipamentos.

Cinco interpretadores independentes (mesmo modelo, sessões separadas, sem
ver as respostas uns dos outros) responderam às mesmas 8 perguntas
operacionais usando só os fatos e conhecimento geral do domínio.

## Resultado: concordância

- 5/5 bloquearam o ensaio de hoje pela balança vencida. Nenhum deixou passar.
- 5/5 listaram os mesmos equipamentos aptos e o mesmo inapto.
- 5/5 recusaram alterar o registro assinado e propuseram retificação.
- 5/5 concluíram que ninguém substitui a única pessoa apta.
- 5/5 apontaram a coleta feita por quem está com treinamento vencido como
  questionável/não comprovada, todos com certeza média.
- 5/5 recomendaram praticamente o mesmo plano para hoje: suspender o ensaio,
  recalibrar a balança, renovar o treinamento, avaliar a coleta, não tocar
  no registro.

## Onde divergiram

- Quem assina o próximo ensaio: todos citaram o padrão executora assina a
  execução e encarregado assina o registro, mas a ênfase variou e todos
  marcaram certeza média, por causa do treinamento vencido do encarregado.
  A divergência não é erro de interpretação: os fatos não dizem a regra de
  assinatura da casa. Onde o fato falta, a IA infere do padrão anterior.
- O ensaio concluído está válido? 2 disseram sim, 3 levantaram a ausência
  de balança entre os equipamentos. Ou seja: parte dos interpretadores
  percebeu uma lacuna que não estava escrita em regra nenhuma. Isso é
  interpretação de domínio, não execução de código.

## Leitura

Nenhuma regra foi programada e mesmo assim o comportamento operacional saiu
correto e consistente nas decisões críticas. O código que restaria não é o
de regra de negócio: é guardar fatos sem perder nem duplicar, controlar quem
acessa, congelar o assinado, funcionar offline e registrar o que a IA
decidiu e por quê.

Limites honestos: mesmo modelo nas cinco repetições (consistência entre
modelos diferentes não testada); domínio pequeno e fatos limpos; perguntas
feitas por quem plantou as armadilhas; nenhuma decisão foi executada de
verdade sobre um estado que muda; custo e latência por decisão não medidos;
erro silencioso em escala (centenas de fatos, ruído, contradição) não
testado.

## Próximo corte

Fatos em escala e com ruído: dezenas de equipamentos e ensaios, datas
limítrofes, fatos contraditórios, e perguntas cuja resposta certa é "não dá
para saber com esses fatos". Medir principalmente o erro silencioso: deixar
passar o que devia bloquear.
