# Medição — experimento 013, etapa 6 (terceira capacidade)

Execução em 2026-12-20, horários UTC em `medicao/checkpoints.log`
(proprietário em UTC-3). Terceira capacidade revelada após o congelamento:
editor visual de ambientes 2D. Casos de aceitação definidos e registrados
antes do código em `medicao/casos-aceitacao-etapa6.json`, 10 casos com
cálculo manual: básico, sobreposição parcial com interseção conhecida,
rotação de 90 graus trocando dimensões efetivas, fora dos limites com
recorte de área, sobreposição tripla sem dupla contagem, persistência
salvar-recuperar-continuar editando, entradas inválidas (dimensão zero,
negativa, objeto maior que o ambiente nas duas dimensões, id duplicado,
rotação de 45 graus, mover inexistente), ambiente inválido, encostados
sem sobreposição e rotação empurrando para fora dos limites. Harness em
`medicao/executar-etapa6.py`, resultados brutos em
`medicao/resultados-etapa6.json`. Dados 100% fictícios, números das etapas
2 a 4 preservados sem alteração.

Convenções declaradas nos casos, iguais nos três braços: rotação em
múltiplos de 90 graus; x,y no canto superior esquerdo da caixa efetiva;
encostar na borda não é sobreposição; posição fora é permitida e
identificada; área ocupada é a união recortada ao ambiente; objeto maior
que o ambiente é recusado.

## Hash antes, alteração no núcleo, hash depois

- Hash do motor confirmado antes de tocar em qualquer coisa:
  `7f1eb26737026ef483ffedd8e8b9dd645184c66cad438fb1012fe7fca721f385`,
  idêntico ao vigente publicado. Snapshot em
  `medicao/motor-antes-etapa6.py`.
- A terceira capacidade **não coube nas primitivas existentes**. O motor
  tinha registros fixos com guardas e efeitos, cálculo por expressão
  aritmética, série e gráfico de linha. Não tinha coleção variável de
  itens, geometria de retângulos, área de união nem renderização de
  retângulos posicionados. Foi acrescentada primitiva genérica de plano:
  criar plano, inserir, mover e girar retângulos, consultar
  sobreposições, fora dos limites e áreas, renderizar SVG, salvar e
  recuperar, com validação, persistência, histórico e instrumentação
  genéricos. Nenhum nome de domínio entrou no motor (plano, retângulo,
  largura, comprimento, rotação); a capacidade declara só unidade,
  rotações permitidas e renderização, em pacote de 114 bytes.
- Diff completo em `medicao/motor-diff-etapa6.diff`: +182/−1 linhas de
  conteúdo, motor 217 → 398 linhas, 8.902 → 17.252 bytes, crescimento de
  8.350 bytes (+93,8%). Versão do motor 1.1.0 → 1.2.0.
- Hash depois:
  `21b36c297b7feeadf2870c34e6c6cac4870fe7ab0a638e051e3a820c8ea056b5`.
  Hashes dos artefatos da etapa em `medicao/hashes-etapa6.sha256`.
- Regressão: capacidades 1 e 2 executadas no motor 1.2.0 após a extensão,
  emprestar e devolver com atraso calculado e cálculo do simulador
  corretos. Uma primeira tentativa de smoke falhou por argumento faltante
  no próprio smoke, registrada e corrigida no log; não foi falha do motor.

## Classificação na tabela do proprietário

**Alterações extensas, embora genéricas.** Não foi motor inalterado e não
foram pequenas extensões: o motor quase dobrou de tamanho para absorver
uma natureza computacional nova, geometria espacial, repetindo o padrão
da capacidade 2. Pela tabela do proprietário, "alterações extensas ou
específicas" é evidência contrária à hipótese de universalidade do motor
como estava. Ressalvas registradas sem maquiagem: a extensão é genérica
em natureza, sem regra nem nome de domínio, reutilizável por qualquer
capacidade espacial futura; e o custo marginal total de B nesta
capacidade ficou abaixo do de A. Generalização parcial com custo alto e
mensurável, não universalidade demonstrada. Universalidade continua não
testada em três capacidades.

## Veredito, trajetória, erro silencioso

| Braço | Execuções | Veredito | Trajetória completa | Erro silencioso detectado |
| --- | --- | --- | --- | --- |
| A convencional | 10 casos × 5 repetições = 50 | 50/50 | 50/50 | 0 |
| B motor genérico | 10 casos × 5 repetições = 50 | 50/50 | 50/50 | 0 |
| C interpretação | 10 casos × 1 interpretação = 10 | 10/10 | 8/10 | 0 |

Trajetória de C pelo critério declarado no harness, registro mencionando
SVG e área ocupada: E2 e E5 registraram interseção, união e área
disponível, mas não usaram a palavra ocupada. O critério não foi alterado
depois de ver o resultado; fica 8/10 com a substância declarada. C é
sessão única, conhecia os casos e o desenho da prova, e não foi repetido;
percentual de C não é evidência estatística equivalente à de A e B.

Erro silencioso aqui é divergência entre consulta, SVG e estado
persistido conferidos pelo harness. Nenhum detectado neste recorte.

Instrumentação de B: `medicao/braco-b-instrumentacao-etapa6.jsonl`, 310
execuções registradas, `model_calls` total 0, `network_calls` total 0,
motor 1.2.0 em todas. Zero inferência no caminho rotineiro provado por
instrumentação e por construção, neste ambiente.

## Interação visual entregue, exatamente

Nenhum braço tem interface de arrastar com ponteiro neste ambiente, e
isso vale para os três. O que cada um entregou: A e B, operações
programáticas de criar, inserir, mover e girar, com SVG renderizável
gerado a cada pedido, retângulos nas posições e dimensões efetivas,
identificados por id, sobreposto em laranja e fora dos limites em
vermelho; mover e girar refletem na representação, conferido pelo
harness retângulo a retângulo. C, SVG por interpretação a cada caso,
arquivos em `braco-c/ambientes/`, com as mesmas cores decididas pela
interpretação e desenhador SVG genérico declarado; C não tem editor
executável, cada nova operação exige nova interpretação. Limitação
registrada, não substituída por resposta textual: a representação visual
existe nos três braços, o mecanismo de interação difere.

## Código específico, marginal e acumulado das três capacidades

| Item | Linhas | Bytes |
| --- | --- | --- |
| A editor 2D (específico, marginal cap. 3) | 207 | 9.116 |
| B crescimento do motor (infraestrutura, marginal cap. 3) | +181 líquidas | +8.350 |
| B capacidade editor 2D (específico) | 1 física | 114 |
| B marginal total cap. 3 | — | 8.464 |
| C documento editor 2D | 26 | 1.464 |
| C resultados interpretados (10 casos) | 398 | 9.147 |
| C SVGs gerados (10 arquivos) | — | 3.839 |

Custo marginal por capacidade, B contra A, com os números anteriores
preservados: capacidade 1, B 5.893 contra A 3.655; capacidade 2, B 4.436
contra A 2.122; capacidade 3, B 8.464 contra A 9.116. **É a primeira
capacidade em que o marginal de B ficou abaixo do de A**, e isso porque o
motor absorveu a geometria inteira como primitiva genérica, não porque a
capacidade tenha cabido no que já existia.

Acumulado das três capacidades: A 5.777 + 9.116 = **14.893 bytes**. B
10.329 + 8.464 = **18.793 bytes** (motor 17.252 + capacidades 1.045 +
382 + 114). B acumulado continua 26,2% acima de A. C documentos 2.356 +
1.464 = 3.820 bytes, mais registros interpretados 3.913 + 9.147 = 13.060
bytes e SVGs; C não é comparável em acumulado porque não entrega máquina
executável nem repetição sem inferência.

Leitura honesta: cada natureza computacional nova exigiu primitiva nova
grande no motor. Se uma quarta capacidade for espacial, o marginal de B
tende ao tamanho do pacote; se for outra natureza, o motor tende a
crescer de novo. Amortização não demonstrada em três capacidades.

## Tempo até a funcionalidade

Início da incorporação registrado às 12:49:03 UTC, casos registrados às
12:49:19, primeiro uso correto por braço: A 12:49:28, B 12:49:38, C
12:49:57 com os 10 casos interpretados. Desde o início: A 25 s, B 35 s,
C 54 s. Um único agente em sequência, ordem A, B, C, incluindo geração e
chamadas de ferramenta; não comparável a equipes paralelas nem a tempo
humano. Neste recorte, a funcionalidade saiu primeiro no convencional de
novo. Suíte de 10 casos, média por repetição: A 0,0038 s, B 0,0078 s,
ambos sem inferência. C paga inferência a cada interpretação e não foi
repetido. RAM por braço não medida separadamente.

## Tokens, estimativa declarada

Bytes produzidos ÷ 4, só saída, sem raciocínio nem contexto, ordem de
grandeza: A criação ≈ 2.279 tokens, operação 0. B marginal ≈ 2.116
tokens, operação 0 provado pela instrumentação. C documento ≈ 366 tokens;
interpretação dos 10 casos produziu 9.147 bytes ≈ 2.287 tokens de saída,
fora o raciocínio, que é o custo dominante de C e esta estimativa não
captura.

## Dependências externas, revisão e transporte

Nenhuma dependência externa nova; A e B só com biblioteca padrão do
Python 3.12. C usou desenhador SVG genérico declarado, sem regra de
domínio. Volume para revisão por outra IA: A 9.116 bytes de código; B 114
bytes de capacidade, mais 17.252 de motor se a revisão incluir o motor; C
1.464 bytes de documento mais registros. Transporte entre ambientes e
revisão por outra sessão são etapas posteriores do protocolo e não foram
executados nesta etapa. Mudança de critério também não, é a etapa 7.
