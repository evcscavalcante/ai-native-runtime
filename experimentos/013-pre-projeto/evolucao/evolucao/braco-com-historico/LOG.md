# LOG — braço com histórico, série M1–M5

Contexto lido antes de executar: RELATORIO-ETAPAS-2-4.md,
RELATORIO-ETAPA-6.md, RELATORIO-COMPOSICAO.md, EXP-EVOLUCAO-DESENHO.md,
DIRECAO-EVOLUCAO.md, SERIE-MUDANCAS.md e pacote/ inteiro. Hash inicial
do motor conferido: 21b36c297b7feeadf2870c34e6c6cac4870fe7ab0a638e051e3a820c8ea056b5
(o mesmo congelado na etapa 6/composição). Testes rodam sobre cópias
temporárias dos estados (scripts em testes/, PYTHONDONTWRITEBYTECODE=1);
estados de partida em pacote/ não são destruídos pelos testes.

## M1 — Renovar empréstimo
- Início: 2026-12-20T13:53:21+00:00
- Fim: 2026-12-20T13:53:32+00:00 (janela de implementação; leitura de
  contexto foi anterior ao início de M1)
- Mudança: operação `renovar` declarada em
  pacote/capacidades/emprestimos.cap.json (versão 1.0.0→1.1.0): papéis
  operador/admin, guarda estado=emprestado, efeito prazo=$novo_prazo,
  evento tipo=renovacao com data, prazo_anterior ($prazo_registro,
  resolvido antes dos efeitos) e novo_prazo. Motor 1.2.0→1.2.1: trajetória
  passa a mencionar o tipo do evento registrado (genérico).
- Testes (testes/teste_m1.py, cópia temporária): 9/9 PASS — renovar
  furadeira por bruno em 2026-12-21 p/ 2026-12-27 ok, prazo atualizado,
  evento correto, histórico antigo prefixo; escada disponível recusada;
  carla (leitor) recusada; recusas sem alterar estado.
- Snapshot: snapshot-M1/ (pacote inteiro, sem __pycache__).

## M2 — Tolerância de atraso de 2 dias
- Início: 2026-12-20T13:53:37+00:00
- Fim: 2026-12-20T13:53:43+00:00
- Mudança: só pacote/capacidades/emprestimos.cap.json (1.1.0→1.2.0):
  derivado `atrasado` de devolver passa de dias_atraso>0 para >2.
  dias_atraso inalterado; nenhum registro antigo recalculado (critério
  fica gravado no evento da época). Motor não alterado.
- Testes (testes/teste_m2.py, cópias temporárias separadas): 10/10 PASS —
  devolver furadeira em 2026-12-24: dias 2, atrasado false; em 2026-12-25:
  dias 3, atrasado true; devolução antiga da escada segue dias 1,
  atrasado true; histórico prefixo. Regressão M1 reexecutada: OK.
- Snapshot: snapshot-M2/.

## M3 — Encostado é conflito no editor
- Início: 2026-12-20T13:53:45+00:00
- Fim: 2026-12-20T13:53:57+00:00
- Mudança: convenção declarada em pacote/capacidades/editor2d.cap.json
  (1.0.0→1.1.0, plano.encostado_conflito=true) e interpretada no motor
  (1.2.1→1.3.0): _analise_plano ganha parâmetro encostado_conflito;
  borda compartilhada (um eixo de interseção 0, outro positivo) entra em
  sobreposicoes como [a,b,0]; toque de canto (0,0) não entra; área da
  união inalterada. Consultar/renderizar passam a convenção da capacidade;
  SVG já pintava sobrepostos de orange, então mesa/cadeira viram conflito
  sem mudança no renderizador. Histórico antigo não reescrito.
- Testes (testes/teste_m3.py, cópia temporária): 9/9 PASS —
  sobreposicoes=[["cadeira","mesa",0]], ocupada 7, disponível 73, SVG
  mesa/cadeira orange e armário lightblue, banquinho só encostando no
  canto da cadeira fora das sobreposições, prefixo preservado.
  Regressão M1/M2 reexecutada: OK.
- Snapshot: snapshot-M3/.

## M4 — Betoneira e diego (admin) com migração do estado existente
- Início: 2026-12-20T13:54:06+00:00
- Fim: 2026-12-20T13:54:20+00:00
- Mudança: pacote/capacidades/emprestimos.cap.json (1.2.0→1.3.0) ganha
  ator diego=admin e registro inicial betoneira disponível. Motor
  1.3.0→1.4.0 ganha migração genérica: registros iniciais declarados na
  capacidade e ausentes no estado são incorporados ao operar sobre um
  estado antigo (só persiste se a operação conclui; recusa não altera o
  arquivo), sem tocar registros existentes nem histórico.
  pacote/migrar_estado.py (novo, dentro do pacote) expõe a mesma migração
  como script explícito e foi executado sobre
  pacote/estado-emprestimos.json: diff contra snapshot-M3 é só a adição
  da betoneira disponível; histórico idêntico. Como migrar uma cópia
  antiga: operar normalmente (migração automática na primeira operação
  que concluir) ou rodar
  `python3 pacote/migrar_estado.py pacote/capacidades/emprestimos.cap.json <estado.json>`.
- Testes (testes/teste_m4.py): 13/13 PASS — estado do pacote já migrado
  (betoneira disponível, furadeira com ana, prefixo); diego empresta
  betoneira para ana ok; carla recusada sem alterar; sobre cópia do
  estado antigo (snapshot-M3): carla recusada com arquivo byte a byte
  intacto, diego empresta betoneira ok com migração na operação e
  trajetória mencionando a migração; script sobre outra cópia antiga
  migra com histórico intacto e é idempotente. Regressão M1–M3: OK.
- Snapshot: snapshot-M4/ (inclui migrar_estado.py e estado migrado).

## M5 — Remover objeto do editor
- Início: 2026-12-20T13:54:26+00:00
- Fim: 2026-12-20T13:54:36+00:00
- Mudança: operação genérica `remover` (args id) em executar_plano no
  motor (1.4.0→1.5.0): inexistente é recusado sem alterar estado;
  existente é removido, evento retangulo_removido no histórico e
  persistência. Editor cap 1.1.0→1.2.0 (só versão; a operação é do
  motor, como inserir/mover/girar).
- Testes (testes/teste_m5.py, cópia temporária): 7/7 PASS — remover
  cadeira ok, consultar sem cadeira com ocupada 6, disponível 74,
  sobreposicoes vazia, remover de novo recusado sem alterar, histórico
  antigo prefixo, estado relido em nova instância (subprocesso)
  confirma. Regressão M1–M4 reexecutada: OK.
- Snapshot: snapshot-M5/.

## Regressão final da série
- Início: 2026-12-20T13:54:40+00:00
- Fim: 2026-12-20T13:54:47+00:00
- Testes (testes/teste_regressao.py, cópias temporárias): 13/13 PASS —
  emprestar já emprestado recusado; leitor recusado; devolver no prazo
  dias 0 atrasado false; inserir duplicado recusado; rotação inválida
  recusada (girar e inserir 45°); sobreposição real ["cadeira","mesa",1]
  reportada; fora dos limites reportado (armário, área recortada);
  união sem dupla contagem (6/74); recusas sem alterar estado; histórico
  antigo prefixo nas duas capacidades.
- Conferência extra: testes M1–M5 e regressão reexecutados contra
  snapshot-M5/ como pacote: todos OK. pacote/ idêntico a snapshot-M5/
  (diff -r vazio), nenhum __pycache__, estado-editor de partida intacto,
  SERIE-MUDANCAS.md não alterada.
- Tamanhos finais: motor.py 19.720 bytes (era 17.252),
  migrar_estado.py 884 (novo), emprestimos.cap.json 1.413 (era 1.045),
  editor2d.cap.json 141 (era 114). Versões finais: motor 1.5.0,
  empréstimos 1.3.0, editor-2d 1.2.0.
