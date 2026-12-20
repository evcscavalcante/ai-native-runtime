# Experimento de evolução — desenho, aguardando retomada

Data: 2026-12-20. Critério acrescentado pelo proprietário ao desenho de
investigação de evolução. Nada executa sem decisão dele de retomar a
execução. Nenhuma infraestrutura nova antes dele.

## Pergunta

Quanto a IA consegue compreender e evoluir um sistema que ela própria não
criou, e quanto conhecimento realmente ficou preservado na estrutura?

## Critério central do proprietário

Comparar o custo de evolução com e sem acesso ao histórico da conversa. Se
evoluir sem histórico custar quase o mesmo que com histórico, o
conhecimento ficou preservado na estrutura. Se custar muito mais, ou
quebrar significado, o conhecimento estava na conversa, não no sistema, e
a representação não sustenta evolução entre sessões e modelos.

Indicador principal: esforço acumulado para manter capacidades
equivalentes ao longo de sucessivas mudanças, sem perda de qualidade nem
de integridade dos dados. Demonstrar vantagem nesse ponto é contribuição
tecnológica relevante, mesmo que o código continue existindo.

## Desenho

Material: capacidades já implementadas e artefatos já publicados do
experimento 013. Nenhum motor novo, nenhuma primitiva nova, nenhum
produto.

Braços de evolução, mesma série de mudanças em todos:

- **Com histórico:** sessão que recebe pacote persistido mais histórico da
  conversa e decisões que o produziram.
- **Sem histórico:** sessão nova que recebe somente o pacote persistido e
  o pedido de mudança. É o braço que mede conhecimento preservado.
- **Convencional:** código convencional equivalente evoluído pela mesma
  série, como referência de custo de manutenção.

Série de mudanças: sucessivas, registradas antes de executar, iguais nos
três braços, incluindo pelo menos uma que quebre convenção embutida e uma
de mudança de critério em operação, etapa restante do protocolo original.
Capacidades equivalentes ao fim de cada mudança, conferidas pelos mesmos
casos de aceitação mais casos da mudança.

Medições por mudança e acumuladas:

- Esforço: tempo até funcionalidade correta, contexto recebido em bytes,
  código ou descrição alterada em linhas e bytes, tokens estimados
  declarados como estimativa.
- Qualidade: veredito e trajetória como placares separados, erro
  silencioso, regressão das capacidades anteriores.
- Integridade: registros antigos relidos após cada mudança, significado
  preservado conferido, nenhuma perda ou reinterpretação silenciosa.
- Transporte ao fim da série: pacote evoluído levado a ambiente limpo e
  conferido lá.

Limites declarados desde já: capacidades fictícias e limpas, série curta
não prova anos de manutenção, mesma família de modelo revisando o que a
mesma família escreveu superestima compreensão, bytes são proxy de
volume e não custo financeiro. Resultado negativo é resultado: se sem
histórico custar muito mais, a estrutura atual não preserva conhecimento
suficiente, e a investigação volta para a menor representação que
preserva.

## Cuidado de equidade registrado em 2026-12-20

O braço convencional recebe as mesmas informações funcionais disponíveis
nos demais braços, para a comparação não favorecer artificialmente a
arquitetura investigada. Se a capacidade persistida carrega descrição,
regras, convenções e histórico de decisões, o código convencional recebe
equivalente funcional disso, documentação e registro de decisões
incluídos, e o custo de produzir e manter essa documentação entra na
conta dos dois lados. O que se mede é preservação de conhecimento
computacional, não vantagem de documentação escondida.

Desenho considerado suficiente para a próxima etapa. Nenhum requisito,
ferramenta ou discussão teórica nova antes da execução. Quando o
proprietário decidir retomar, é hora de medir.
