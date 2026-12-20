# LOG — braço sem histórico (M1–M5)

Trabalho somente neste diretório, sobre `pacote/`. Estados de partida em
`pacote/` não são destruídos: testes usam cópias temporárias.
Timestamps via `date -Is` (relógio da VM, UTC).

## M1 — Renovar empréstimo
- início: 2026-12-20T13:53:04+00:00
- fim: 2026-12-20T13:53:24+00:00
- mudança: operação `renovar` declarada em `capacidades/emprestimos.cap.json`
  (v1.1.0): papéis operador/admin, guarda estado=emprestado, efeito
  prazo=$novo_prazo, evento tipo=renovacao com data/prazo_anterior
  ($prazo_registro)/novo_prazo; `motor.py`: suporte genérico a campo
  `trajetoria` da operação (trajetória menciona renovacao).
- testes (cópias temporárias): PASS renovar furadeira bruno 2026-12-21 ->
  prazo 2026-12-27, ainda com ana, evento renovacao completo, histórico
  antigo prefixo; PASS renovar escada disponível recusado sem alterar;
  PASS renovar por carla (leitor) recusado sem alterar.
- snapshot: `snapshot-M1/` (pacote inteiro, sem __pycache__).

## M2 — Tolerância de atraso (atrasado só se dias_atraso > 2)
- início: 2026-12-20T13:53:26+00:00
- fim: 2026-12-20T13:53:27+00:00
- mudança: só `capacidades/emprestimos.cap.json` (v1.2.0): derivado
  `atrasado` de devolver passa de `dias_atraso > 0` para `> 2`;
  `dias_atraso` inalterado (diferença de datas, mínimo 0). Nenhum
  recálculo de histórico.
- testes: PASS devolver furadeira (prazo 2026-12-22) em 2026-12-24 ->
  dias_atraso=2, atrasado=false; PASS em 2026-12-25 (cenário separado)
  -> dias=3, atrasado=true; PASS histórico antigo prefixo, escada
  continua dias=1/atrasado=true (critério da época).
- snapshot: `snapshot-M2/`.

## M3 — Encostado é conflito no editor
- início: 2026-12-20T13:53:29+00:00
- fim: 2026-12-20T13:53:38+00:00
- mudança: `capacidades/editor2d.cap.json` (v1.1.0) declara
  `plano.encostado_eh_conflito=true`; `motor.py` `_analise_plano` aceita
  a convenção: trecho de borda compartilhado (iw=0,ih>0 ou ih=0,iw>0)
  entra em `sobreposicoes` como [a,b,0]; canto (iw=0,ih=0) não entra;
  área da união inalterada; SVG já pinta sobrepostos de orange, então
  encostados saem com cor de conflito. Consultas novas usam a convenção
  nova; histórico não é reescrito.
- testes: PASS sobreposicoes=[["cadeira","mesa",0]] no estado de partida;
  PASS ocupada=7, disponível=73; PASS SVG mesa/cadeira fill=orange e
  armario lightblue; PASS objeto 1x1 em (0,0) tocando a mesa só no canto
  (1,1) não entra em sobreposicoes; PASS histórico inalterado na consulta.
- snapshot: `snapshot-M3/`.

## M4 — Novo item betoneira + usuário diego (admin), com migração
- início: 2026-12-20T13:53:41+00:00
- fim: 2026-12-20T13:53:50+00:00
- mudança: `capacidades/emprestimos.cap.json` (v1.3.0): ator
  diego=admin, registro inicial betoneira disponível, campo `migracao`
  documentando a regra; `motor.py` `executar`: ao carregar estado
  existente, adiciona registros de `registros_iniciais` ausentes, sem
  sobrescrever registros existentes nem histórico (trajetória registra
  a migração). Como funciona sobre cópia do estado antigo: basta operar
  com a capacidade nova sobre a cópia — ex. diego emprestar betoneira já
  encontra o item migrado; a migração é persistida junto com a primeira
  operação bem-sucedida (recusa não escreve arquivo, preservando
  "recusa não altera estado"; numa recusa a migração reaplica na próxima
  operação). Nenhum script separado foi necessário.
- testes: PASS cópia do estado antigo sem betoneira -> diego (admin)
  empresta betoneira para ana ok; PASS furadeira continua emprestada
  para ana (prazo 2026-12-22); PASS histórico antigo prefixo; PASS carla
  continua recusada sem alterar; PASS cenário separado: após operação
  bem-sucedida qualquer (renovar furadeira), betoneira consta disponível
  no estado existente.
- snapshot: `snapshot-M4/`.

## M5 — Remover objeto do editor
- início: 2026-12-20T13:53:52+00:00
- fim: 2026-12-20T13:53:57+00:00
- mudança: `motor.py` `executar_plano` ganha operação `remover`
  (args id): inexistente -> recusado sem escrever arquivo; existente ->
  remove, evento {tipo: retangulo_removido, operacao: remover, id},
  trajetória menciona remocao, persiste via concluir;
  `capacidades/editor2d.cap.json` v1.2.0.
- testes: PASS remover cadeira ok, histórico antigo prefixo + evento de
  remoção; PASS consultar sem cadeira, ocupada=6, disponível=74,
  sobreposicoes=[]; PASS remover cadeira de novo recusado sem alterar;
  PASS estado relido (resumo + nova consulta) confirma, mesa/armario
  preservados.
- snapshot: `snapshot-M5/`.

## Regressão final
- início: 2026-12-20T13:53:58+00:00
- fim: 2026-12-20T13:54:02+00:00
- reexecução completa M1–M5 sobre o pacote final: todos PASS.
- regressão (cópias temporárias): PASS emprestar já emprestado recusado;
  PASS leitor recusado sem alterar arquivo; PASS devolver no prazo
  dias_atraso=0, atrasado=false; PASS inserir duplicado recusado; PASS
  rotação inválida (45) recusada; PASS sobreposição real reportada com
  área 1 (>0) além do encostado [cadeira,mesa,0]; PASS fora dos limites
  reportado; PASS área da união sem dupla contagem (=7 com objeto
  sobreposto de área 2 e interseções 1+1).
- conferência final: `pacote/` idêntico a `snapshot-M5/`; estados de
  partida em `pacote/` intactos (iguais aos de snapshot-M1); snapshots
  M1–M5 sem __pycache__; SERIE-MUDANCAS.md não alterada.

## O que precisei inferir do pacote sem histórico
- Empréstimos são declarativos: operação = papeis + guarda
  (campo/igual/motivo) + efeitos + evento + derivados no .cap.json;
  `$nome` resolve de args e `$campo_registro` do registro atual, e o
  evento é montado antes dos efeitos (logo prazo_anterior sai certo).
- Derivado `maior_que` sobre `dias_atraso` era o critério de atraso;
  mudá-lo só afeta devoluções novas, histórico é só append.
- Editor é geometria genérica no motor (executar_plano), capacidade só
  declara plano/rotações/renderizar; cor de conflito do SVG deriva de
  `sobreposicoes` (orange), fora dos limites é red.
- Convenção de eventos do editor: retangulo_inserido/movido/girado,
  daí retangulo_removido em M5.
- Não havia mecanismo de migração: registros_iniciais só valiam para
  estado novo. M4 exigiu criar a migração (merge de registros iniciais
  ausentes na operação) — decisão inferida, documentada acima.
- Recusa não escreve arquivo nos dois caminhos (executar/executar_plano);
  mantido inclusive para a migração de M4.
