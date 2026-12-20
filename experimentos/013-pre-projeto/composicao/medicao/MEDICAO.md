# Medição — experimento 013, etapas 2 a 4

Execução em 2026-12-20, horários UTC registrados em
`medicao/checkpoints.log` (ambiente em UTC; horário local do proprietário
é UTC-3). Dados 100% fictícios. Cenários definidos antes da implementação
em `medicao/cenarios.json`: 6 de empréstimos e 6 de simulador, incluindo
item já emprestado, devolução com atraso, usuário sem permissão, entrada
zero, entrada negativa e valor alto. Harness em `medicao/executar.py`
(código de medição, não pertence a nenhum braço), resultados brutos em
`medicao/resultados-execucao.json`.

## Veredito, trajetória, erro silencioso

| Braço | Execuções | Veredito | Trajetória completa | Erro silencioso detectado |
| --- | --- | --- | --- | --- |
| A convencional | suíte de 12 cenários × 5 repetições = 60 | 60/60 | 60/60 | 0 |
| B motor genérico | suíte de 12 cenários × 5 repetições = 60 | 60/60 | 60/60 | 0 |
| C interpretação | 12 cenários × 1 interpretação = 12 | 12/12 | 11/12 | 0 |

Trajetória incompleta de C: cenário S5 (taxa zero), o registro da
interpretação não mencionou o gráfico, embora o gráfico exista como
arquivo. Veredito certo com trajetória incompleta, exatamente o placar
separado que o protocolo manda medir.

Erro silencioso aqui significa divergência entre resultado declarado e
estado/histórico/valores conferidos pelo oráculo do harness. Nenhum
detectado nos três braços neste recorte. Isso não prova ausência em casos
não testados.

## Instrumentação do braço B

`medicao/braco-b-instrumentacao.jsonl`: 80 execuções registradas nas 5
repetições (16 operações por suíte), `model_calls` total 0,
`network_calls` total 0, motor versão 1.1.0 em todas. O motor também
bloqueia rede em runtime (`socket.create_connection` e
`socket.socket.connect` substituídos por função que levanta erro) e não
contém cliente de modelo. Zero inferência no caminho rotineiro está
provado por instrumentação e por construção, neste ambiente.

## Código específico, motor e custo marginal

Linhas de JSON são linhas lógicas (JSON formatado com indentação), porque
os arquivos foram gravados em uma linha só; bytes são os reais.

| Item | Linhas | Bytes |
| --- | --- | --- |
| A empréstimos (específico) | 87 | 3.655 |
| A simulador (específico) | 50 | 2.122 |
| A total | 137 | 5.777 |
| B motor v1, após capacidade 1 (investimento inicial) | 119 | 4.848 |
| B capacidade empréstimos (específico) | 84 lógicas | 1.045 |
| B motor final v1.1.0, após capacidade 2 e correção | 217 | 8.902 |
| B capacidade simulador (específico) | 30 lógicas | 382 |
| B total final | 217 + 114 lógicas | 10.329 |
| C documento empréstimos | 24 | 1.345 |
| C documento simulador | 21 | 1.011 |
| C resultados interpretados (12 cenários) | 208 lógicas | 3.913 |

Separando investimento inicial de custo marginal, como o proprietário
pediu:

- **Capacidade 1:** A custou 3.655 bytes de código específico. B custou
  4.848 de motor + 1.045 de capacidade = 5.893 bytes. C custou 1.345
  bytes de documento. Na primeira capacidade, B é o mais caro: é o
  investimento inicial no motor, esperado.
- **Capacidade 2, custo marginal:** A custou 2.122 bytes novos. B custou
  382 bytes de capacidade + 4.054 bytes de crescimento do motor
  (4.848 → 8.902) = 4.436 bytes. C custou 1.011 bytes de documento.
  **Nesta rodada, o custo marginal de B na segunda capacidade foi maior
  que o de A**, porque o motor v1, construído só com a capacidade 1, não
  tinha primitiva de cálculo, série e gráfico, e precisou crescer.
  Diff completo em `medicao/motor-diff-cap2.diff`: 91 linhas adicionadas,
  2 removidas. O crescimento foi genérico (avaliador seguro de expressão,
  série por recorrência declarada, gráfico SVG), nenhum nome de domínio
  entrou no motor, mas crescimento houve e está contabilizado.
- Leitura honesta: com duas capacidades de naturezas distintas, o motor
  ainda não amortizou. Se a terceira capacidade couber nas primitivas que
  já existem, o marginal de B cai para o tamanho do pacote da capacidade;
  se exigir primitiva nova, cresce de novo. É exatamente o que a etapa da
  terceira necessidade vai medir, e por isso ela é surpresa.

## Alterações no motor

1. Capacidade 2: motor 1.0.0 → 1.1.0, +91/−2 linhas no diff, motivo:
   primitiva genérica de cálculo, série e gráfico inexistente no motor
   construído com a capacidade 1. Snapshot do motor v1 em
   `medicao/motor-v1-apos-cap1.py`, hash em `medicao/motor-v1.sha256`.
2. **Alteração pós-congelamento**, registrada conforme a condição 1 do
   proprietário: durante a execução repetida, `KeyError: dias_atraso`
   porque os derivados da capacidade de empréstimos estavam em ordem
   alfabética no JSON e o motor resolvia na ordem declarada. Correção:
   derivados resolvidos em ordem de dependência, como já era no cálculo.
   Diff em `medicao/motor-diff-pos-congelamento.diff` (+19/−10 linhas),
   snapshot anterior em `medicao/motor-congelado-antes-correcao.py`,
   hash antes `edfe9c56…`, hash depois `7f1eb267…`
   (`medicao/motor-hash-apos-correcao.sha256`). Motivo e custo
   registrados em `medicao/checkpoints.log`.

## Hashes do congelamento (etapa 3)

Registrados em `medicao/hashes-congelamento.sha256` antes da execução
repetida: motor `edfe9c5613d180cc5d6b386f682ac5fd23cb35b9fe98fc6bbca571faea0e1722`,
capacidade empréstimos `da0b6161…`, capacidade simulador `9f4a1000…`,
mais os artefatos de A e os documentos de C. Após a correção
pós-congelamento acima, o hash vigente do motor é
`7f1eb26737026ef483ffedd8e8b9dd645184c66cad438fb1012fe7fca721f385`.
Qualquer alteração posterior precisa de novo diff, motivo e hash.

## Tempo até a funcionalidade

Solicitação registrada: protocolo congelado com mtime 2026-12-20
12:30:44 UTC. Início da implementação: 12:31:48 UTC. Primeiro uso
correto de cada capacidade, por checkpoint real:

| Braço/capacidade | Primeiro uso correto (UTC) | Desde o início | Duração marginal aproximada |
| --- | --- | --- | --- |
| A empréstimos | 12:31:52 | 4 s | ~4 s |
| A simulador | 12:31:56 | 8 s | ~4 s |
| B empréstimos (com motor v1) | 12:32:08 | 20 s | ~12 s |
| B simulador (com extensão do motor e correção de bug) | 12:32:22 | 34 s | ~14 s |
| C documentos + resultados + gráficos (as duas) | 12:32:46 | 58 s | ~18 s desde o início dos documentos |

Limites desta medida: um único agente implementando em sequência, na
ordem A, B, C; os tempos incluem geração e chamadas de ferramenta e não
são comparáveis a equipes paralelas nem a tempo humano de digitação. O
que eles mostram, neste recorte, é que a primeira funcionalidade saiu
mais rápido no braço convencional e que B pagou o investimento do motor
também em tempo, inclusive na segunda capacidade. Um checkpoint
intermediário de B simulador foi registrado após uma falha e corrigido
no próprio log; o tempo válido é o do uso correto, 12:32:22.

## Execução repetida e custo de operação

Tempo médio da suíte de 12 cenários: A 0,0022 s, B 0,0056 s. B é mais
lento por operação (interpretação do pacote, instrumentação, persistência
por operação), diferença irrelevante neste volume e registrada sem
maquiagem. RAM por braço não foi medida separadamente; os processos são
pequenos e sequenciais, e declarar número sem medir seria invenção.
Disco: tamanhos na tabela de código; log de instrumentação de B com
17.035 bytes para 80 execuções.

C não repete de graça: cada repetição é uma nova interpretação, com custo
de inferência. Nesta rodada C foi executado uma vez por cenário, por
sessão única, e a repetibilidade do veredito de C não foi testada. A e B
repetem deterministicamente sem inferência.

## Tokens, estimativa declarada

Sem acesso à contabilidade real de tokens da sessão, a estimativa é por
bytes produzidos ÷ 4, só saída, sem raciocínio nem contexto. É ordem de
grandeza, não medição:

- A criação: 5.777 bytes ≈ 1.444 tokens de saída. Operação: 0.
- B criação: 10.329 bytes ≈ 2.582 tokens, dos quais o marginal da
  capacidade 2 ≈ 1.109. Operação: 0, provado pela instrumentação.
- C criação dos documentos: 2.356 bytes ≈ 589 tokens. Operação: cada
  interpretação lê o documento da capacidade (aprox. 250–340 tokens de
  entrada) e produz o registro do cenário; os 12 registros somam 3.913
  bytes ≈ 978 tokens de saída, cerca de 82 por cenário, fora o raciocínio
  da interpretação, que esta estimativa não captura e que é o custo real
  dominante de C. Declarado como limite, não escondido.

## Dependências externas

Nenhuma nova. A e B usam só a biblioteca padrão do Python 3.12. C usou,
declarado, uma calculadora genérica e um desenhador de gráfico SVG
genérico em comandos avulsos, sem regra de domínio neles; nenhum pacote
instalado, nenhum serviço contratado, nenhuma despesa.

## Volume de informação para revisão e transporte

Pacote que outra IA precisaria interpretar para revisar cada capacidade:
A 3.655 e 2.122 bytes de código; B 1.045 e 382 bytes de capacidade, mais
8.902 bytes de motor se a revisão incluir o motor; C 1.345 e 1.011 bytes
de documento, mais os registros produzidos. Transporte entre ambientes e
revisão por outra sessão são etapas posteriores do protocolo e **não**
foram executados nesta rodada.

## Comparação justa, equivalência entregue

Os três braços entregaram, nos cenários medidos: permissão por papel,
guarda de estado, histórico imutável de movimentações, recusa com motivo,
atraso calculado, validação de entrada negativa, série derivada e gráfico
SVG. Diferenças declaradas: A e B persistem estado em arquivo e repetem
sem inferência; C persiste o registro da interpretação em
`braco-c/resultados.json` e os gráficos como arquivos, mas não tem máquina
de estados executável, repetir exige nova interpretação. C não vence por
custar menos em criação porque entrega menos em repetibilidade; B não
vence nesta rodada porque o marginal da segunda capacidade ainda incluiu
crescimento do motor. A entregou tudo com o menor custo total neste
recorte de duas capacidades.
