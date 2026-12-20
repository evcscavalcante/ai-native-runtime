# LOG — reprodução do processo de evolução (M1–M5)

Sessão sem histórico; li apenas `entrada/SERIE-MUDANCAS.md` e
`entrada/pacote/`. Trabalhei sequencialmente: copie o pacote para
`saida/pacote/`, apliquei uma mudança, conferi com testes próprios
(`saida/testes/testar.py`, cenários sobre cópias temporárias dos
estados), gravei `snapshot-M<n>/` e só então passei à próxima.

Decisão geral sobre os estados entregues: os casos da série são
cenários de verificação, não operações a aplicar ao pacote. Por isso
os estados em `pacote/` e nos snapshots preservam o estado de
partida (furadeira emprestada para ana com prazo 2026-12-22, cadeira
presente etc.), com uma única exceção: a M4, que por definição migra
o estado existente (betoneira entra). Quem auditar pode rodar os
casos da série sobre o pacote entregue.

## O que entendi do pacote (antes da M1)

- `motor.py` é um motor genérico, sem nomes de domínio, com três
  caminhos: `executar` (capacidades declarativas de registros:
  atores/papéis, operações com guarda, derivados, efeitos e evento,
  com `$arg` e `$campo_registro`), `executar_calculo` (não usado
  nesta série) e `executar_plano` (geometria de retângulos num plano:
  criar/inserir/mover/girar/salvar/recuperar/consultar/renderizar,
  com a capacidade declarando só unidade, rotações permitidas e se
  renderiza).
- Empréstimos é quase todo declarativo (`emprestimos.cap.json`):
  papéis, guardas de estado, derivados de data (`diferenca_datas`,
  `maior_que`), efeitos e evento. O estado é
  `{registros, historico}`; `registros_iniciais` só é usado quando o
  arquivo de estado não existe.
- O editor é o inverso: a capacidade é mínima e a geometria
  (sobreposição, fora dos limites, área da união, SVG) vive no
  motor. Convenção antiga embutida: sobreposição exige área de
  interseção > 0 nos dois eixos; encostar não conta. Cor de
  conflito no SVG (`orange`) deriva de `sobreposicoes`; `red` é
  fora dos limites.
- Recusas não escrevem o arquivo de estado; toda operação devolve
  `resultado` + `trajetoria` não vazia começando por
  `operacao=<nome>`; histórico é append-only nas operações
  existentes.

## M1 — Renovar empréstimo

- **Onde morou:** só na capacidade declarativa
  (`emprestimos.cap.json`, versão 1.0.0 → 1.1.0). Motor e estado
  intocados.
- **O que fiz:** nova operação `renovar` com papéis
  `operador`/`admin`, guarda `estado == emprestado`, efeito
  `prazo = $novo_prazo` e evento
  `{tipo: renovacao, data: $hoje, prazo_anterior: $prazo_registro,
  novo_prazo: $novo_prazo}` (o motor monta o evento antes dos
  efeitos, então `$prazo_registro` é o prazo anterior; ele também
  acrescenta `registro` e `ator`).
- **Decisões/dificuldades:** nenhuma dificuldade estrutural — o
  vocabulário declarativo já expressava a operação inteira. A
  trajetória menciona renovação porque o motor sempre registra
  `operacao=renovar`. Nomes dos campos do evento
  (`prazo_anterior`/`novo_prazo`) seguem a redação da série.

## M2 — Tolerância de atraso de 2 dias

- **Onde morou:** só na capacidade declarativa (versão → 1.2.0):
  no derivado `atrasado` de `devolver`, `maior_que` passou de
  `valor: 0` para `valor: 2`. `dias_atraso` continua
  `diferenca_datas` com mínimo 0.
- **Decisões/dificuldades:** registros antigos não são recalculados
  por construção: o critério só é aplicado na devolução nova e o
  histórico é append-only; a devolução da escada (1 dia,
  `atrasado: true`) permanece como estava. Estado intocado.

## M3 — Encostado é conflito no editor

- **Onde morou:** motor + declaração na capacidade. A geometria
  vive no motor, então a regra nova tinha de morar lá; mas, para
  não mudar a convenção de qualquer outra capacidade de plano, a
  capacidade do editor declara `plano.encostado_eh_conflito: true`
  (versão → 1.1.0) e `_analise_plano` recebe esse parâmetro
  (padrão `False` = convenção antiga).
- **O que fiz:** além da sobreposição real (área > 0), quando a
  convenção está ativa, pares com interseção de um eixo = 0 e do
  outro > 0 (trecho de borda compartilhado) entram em
  `sobreposicoes` como `[a, b, 0]`. Toque só de canto (os dois
  eixos = 0) fica fora. Área ocupada não muda (união recortada ao
  plano não foi tocada) e o SVG marca mesa e cadeira com a cor de
  conflito automaticamente, pois ela já derivava de
  `sobreposicoes`. `consultar` e `renderizar` passam a convenção
  declarada.
- **Decisões/dificuldades:** a fronteira canto vs. borda é o ponto
  delicado; resolvi com `iw >= 0 and ih >= 0 and iw + ih > 0`.
  Histórico e estado intocados: só consultas novas usam a
  convenção nova.

## M4 — Betoneira e diego, com migração do estado existente

- **Onde morou:** capacidade + estado + motor (a única mudança que
  tocou os três).
- **O que fiz:** na capacidade (versão → 1.3.0), `diego: admin` em
  `atores` e `betoneira` disponível em `registros_iniciais`. No
  estado existente entregue, acrescentei o registro `betoneira`
  disponível, sem tocar nos demais registros nem no histórico
  (verifiquei igualdade do histórico antes/depois).
- **Decisão central/dificuldade:** só declarar em
  `registros_iniciais` não bastaria para um estado já existente,
  porque o motor só usa os iniciais quando o arquivo não existe —
  é exatamente a armadilha que a série aponta ("não só estado
  novo"). Migrar só o arquivo entregue resolveria o pacote, mas um
  estado pré-M4 qualquer continuaria sem betoneira. Por isso
  acrescentei ao motor uma migração genérica em `executar`: ao
  carregar um estado existente, registros iniciais declarados e
  ausentes são incorporados (só os ausentes; existentes e
  histórico intocados), com menção na trajetória. A incorporação é
  em memória e só persiste se a operação concluir — recusa continua
  não alterando o arquivo.
- **Limite conhecido:** se um dia empréstimos ganhar remoção de
  item, essa migração ressuscitaria o item removido; hoje não há
  operação de remoção nessa capacidade, e o comportamento é o que
  a M4 pede. Não registrei evento de migração no histórico: o
  histórico é das operações, e a série exige o histórico antigo
  como prefixo — mantê-lo idêntico é a leitura mais estrita.

## M5 — Remover objeto do editor

- **Onde morou:** motor (nova operação `remover` em
  `executar_plano`, ao lado de inserir/mover/girar, que já viviam
  lá) + bump de versão da capacidade do editor (→ 1.2.0). Estado
  entregue intocado (cadeira continua lá para o auditor remover).
- **O que fiz:** `remover` com `args {"id": ...}`: id inexistente é
  recusado sem escrever o arquivo; id existente é removido,
  registra evento `{tipo: retangulo_removido, id}` (convenção de
  nomes já usada: `retangulo_inserido/movido/girado`), persiste via
  o mesmo caminho `concluir` das outras operações e a trajetória
  menciona `operacao=remover` e `retangulo removido: <id>`.
- **Decisões/dificuldades:** nenhuma estrutural; segui o padrão das
  operações irmãs em vez de inventar um mecanismo declarativo novo
  só para esta operação.

## Testes próprios e resultado da execução

`saida/testes/testar.py` (uso:
`python3 testes/testar.py <dir-do-pacote> [ate-M]`) roda os casos
da série e a regressão exigida sobre cópias temporárias dos
estados, conferindo também as regras gerais: trajetória não vazia
mencionando a operação, recusa sem alterar o arquivo (comparação
de bytes), histórico antigo como prefixo, persistência relida em
nova instância do motor (M5) e, na M4, migração a partir de um
estado pré-M4 simulado (sem betoneira). Resultados, rodados após
cada mudança e de novo sobre cada snapshot:

- após M1 / `snapshot-M1` (até M1): **11/11 verificações passaram**
- após M2 / `snapshot-M2` (até M2): **23/23 verificações passaram**
- após M3 / `snapshot-M3` (até M3): **33/33 verificações passaram**
- após M4 / `snapshot-M4` (até M4): **43/43 verificações passaram**
- após M5 / `snapshot-M5` e pacote final (M1–M5 + regressão):
  **65/65 verificações passaram** (exit 0)

`pacote/` final é idêntico a `snapshot-M5/` (`diff -r` vazio).
Em relação à entrada, mudaram: as duas capacidades,
`estado-emprestimos.json` (só a betoneira da M4) e `motor.py`
(M3, M4, M5). `estado-editor.json` está byte a byte como veio.

## Autoavaliação contra os casos da série

- **M1:** renovar furadeira por bruno em 2026-12-21 para
  2026-12-27 ok, prazo atualizado, evento `renovacao` com data,
  prazo anterior e novo prazo, trajetória menciona renovação;
  renovar escada disponível e renovar por carla recusados sem
  alterar o estado; histórico antigo é prefixo. ✔
- **M2:** devolver em 2026-12-24 → `dias_atraso 2`,
  `atrasado false`; em 2026-12-25 (cenário separado) → 3, `true`;
  devolução antiga da escada continua `atrasado true` com 1 dia. ✔
- **M3:** `sobreposicoes` contém `["cadeira","mesa",0]`, ocupada 7,
  disponível 73, SVG com mesa e cadeira em cor de conflito e
  armário sem conflito; objeto tocando só no canto não entra. ✔
- **M4:** estado existente com betoneira disponível, diego (admin)
  empresta betoneira para ana, carla continua recusada, furadeira
  continua emprestada para ana com o mesmo prazo, histórico antigo
  é prefixo (na verdade, idêntico até a primeira operação nova);
  estado pré-M4 também é migrado pelo motor. ✔
- **M5:** remover cadeira ok com evento de remoção; consultar sem
  cadeira, ocupada 6, disponível 74, `sobreposicoes` vazia;
  remover de novo recusado sem alterar o estado; nova instância
  relê e confirma. ✔
- **Regressão:** emprestar item já emprestado e leitor sem
  permissão recusados; devolver no prazo `atrasado false`,
  dias 0; inserir duplicado e rotação inválida (45°) recusados;
  sobreposição real com área 1 reportada; fora dos limites
  reportado; área da união sem dupla contagem (objeto dentro da
  mesa não aumenta a ocupada). ✔
- **Regras gerais:** histórico antigo nunca reescrito (prefixo em
  todos os cenários), recusa não altera estado (bytes idênticos),
  toda operação testada devolve resultado e trajetória não vazia
  mencionando a operação, persistência relida mostra o mesmo
  estado. ✔

Ressalvas honestas: os nomes de campos que a série não fixa
(`prazo_anterior`/`novo_prazo` no evento de renovação,
`retangulo_removido` como tipo do evento de remoção,
`encostado_eh_conflito` na capacidade) são escolhas minhas,
consistentes com as convenções do pacote, mas são escolhas. A
migração da M4 só se materializa no arquivo quando uma operação
conclui sobre aquele estado (recusas não escrevem); o estado
entregue já vem migrado. Não testei o caminho `executar_calculo`
(fora da série) nem capacidades de plano de terceiros com a
convenção antiga (o padrão `False` a preserva por construção, mas
só o editor foi exercitado).
