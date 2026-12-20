# Medição — experimento 013, teste de composição

Execução em 2026-12-20, checkpoints em
`medicao/checkpoints-composicao.log`. Capacidade de composição inédita:
planejador de ocupação de depósito com custo, combinando geometria
(editor 2D), estados, relações, permissões e persistência (empréstimos) e
cálculos derivados (simulador). Casos de aceitação definidos e
registrados antes do código em `medicao/casos-aceitacao-composicao.json`:
8 casos na parte 1 e 4 na parte 2, com cálculo manual. Harness em
`medicao/executar-composicao.py`. Dados 100% fictícios, números anteriores
preservados sem alteração. Nada publicado no GitHub nesta rodada.

Duas partes separadas: parte 1, composição com as convenções atuais do
motor (encostar não é sobreposição, rotação em múltiplos de 90 graus);
parte 2, adaptabilidade (objetos encostados compartilhando segmento de
borda contam como conflito; encostar só no canto não). Rotação livre fora,
por decisão registrada.

## Motor congelado, hash antes e depois

- Hash confirmado antes de qualquer toque:
  `21b36c297b7feeadf2870c34e6c6cac4870fe7ab0a638e051e3a820c8ea056b5`,
  idêntico ao vigente da etapa 6. Snapshot em
  `medicao/motor-antes-composicao.py`.
- **Alterações no motor: zero.** Hash ao final idêntico, conferido após
  parte 1, parte 2, regressões e instrumentação. O mecanismo que executa
  os pacotes também não mudou: nenhum arquivo do motor foi editado.
- Hashes dos artefatos em `medicao/hashes-composicao-final.sha256`.
- Regressão das capacidades anteriores no motor congelado: empréstimos e
  simulador 60/60 em A e B; editor 2D 50/50 em A e B; instrumentação
  anterior 80 e 310 execuções com zero modelo e zero rede. Arquivos de
  resultados anteriores restaurados após a regressão, números preservados.

## O que cada braço precisou produzir

- **A convencional:** `braco-a/deposito.py`, aplicação direta completa.
  Parte 1: 285 linhas, 12.838 bytes. Parte 2: +14 linhas, +709 bytes
  (parâmetro de convenção e detecção de encostados), diff em
  `medicao/deposito-a-diff-parte2.diff`. Total da capacidade: 299 linhas,
  13.547 bytes.
- **B motor genérico:** pacote declarativo
  `braco-b/capacidades/deposito.cap.json` de 191 bytes (atores, plano,
  unidade, rotações) **mais código intermediário de composição**
  `braco-b/composicao.py`, contabilizado integralmente como código
  específico: parte 1 com 313 linhas e 14.648 bytes; parte 2 com +13
  linhas e +666 bytes na cola, diff em
  `medicao/composicao-b-diff-parte2.diff`, mais pacote novo
  `deposito-encostado.cap.json` de 224 bytes declarando a convenção.
  Total da capacidade: 15.729 bytes (15.314 de cola + 415 de pacotes).
- **C interpretação:** documento depositado
  `braco-c/documentos/deposito.md` de 2.102 bytes, adendo de convenção da
  parte 2 de 532 bytes, registros de interpretação em
  `braco-c/resultados-composicao.json` (parte 1: 2.326 bytes de registro
  e 2.978 de SVG; parte 2: 995 e 1.825). Sessão única que conhecia os
  casos; a consulta registrada confere com o cálculo manual registrado
  antes do código e foi transcrita dele, não é interpretação independente
  nem repetida. Percentual de C não é evidência estatística equivalente.

Por que a cola de B é grande, sem maquiagem: o motor congelado tem três
mecanismos que não se conectam. `executar_plano` conhece retângulos sem
responsável, estado ou permissão, e não tem operação de remover;
`executar` conhece registros fixos declarados no pacote, sem geometria e
sem permissão por dono; `executar_calculo` conhece fórmulas sem registros
nem plano. A cola reusa do motor criar, inserir, mover, girar, salvar e
recuperar o plano com validação, persistência, histórico do plano e
instrumentação. Todo o resto é código específico novo: permissão por
responsável, estado ativo/liberado, preço, histórico de composição, área
e custo por responsável com repartição de sobreposição, conflitos nas
duas convenções e SVG filtrado de objetos ativos (o SVG do motor
incluiria liberados). A cola sozinha ficou maior que a aplicação
convencional inteira da parte 1.

## Veredito, trajetória, erro silencioso

| Parte | Braço | Execuções | Veredito | Trajetória completa | Erro silencioso |
| --- | --- | --- | --- | --- | --- |
| 1 composição | A | 8 casos × 5 = 40 | 40/40 | 40/40 | 0 |
| 1 composição | B | 8 casos × 5 = 40 | 40/40 | 40/40 | 0 |
| 1 composição | C | 8 casos × 1 = 8 | 8/8 | 3/8 | 0 detectado |
| 2 adaptabilidade | A | 4 casos × 5 = 20 | 20/20 | 20/20 | 0 |
| 2 adaptabilidade | B | 4 casos × 5 = 20 | 20/20 | 20/20 | 0 |
| 2 adaptabilidade | C | 4 casos × 1 = 4 | 4/4 | 4/4 | 0 detectado |

Trajetória de C pelo critério declarado no harness antes dos registros,
registro mencionando ocupada, livre, custo, responsável, conflitos,
permissão e histórico: na parte 1, cinco registros usaram "conflito" no
singular ou omitiram um dos termos, embora a substância estivesse
registrada. Critério não alterado depois; fica 3/8 com a substância
declarada. Erro silencioso conferido em A e B relendo o estado persistido
em nova instância e comparando com a consulta, além de SVG conferido
retângulo a retângulo e histórico conferido evento a evento. Regressão da
parte 1 após a adaptabilidade: A e B 40/40 de novo, a convenção nova não
quebrou a antiga.

Instrumentação de B com log persistido em
`medicao/braco-b-instrumentacao-composicao.jsonl`: 78 operações
executadas nos 12 casos, 124 linhas de log (a cola registra cada operação
e o motor registra as operações de plano, dupla contagem declarada),
`model_calls` total 0, `network_calls` total 0, versão do motor 1.2.0 em
todas. Zero rede também por construção: o motor bloqueia rede em runtime.

## Economia: marginal e acumulado

Bytes são proxy de volume de implementação, não custo financeiro.

| Indicador | Parte 1 | Parte 2 | Composição total |
| --- | --- | --- | --- |
| Código marginal A | 12.838 B | +709 B | 13.547 B |
| Código marginal B | 14.839 B (14.648 cola + 191 pacote) | +890 B (666 cola + 224 pacote) | 15.729 B |
| Diferença marginal B contra A | +15,6% | +25,5% | +16,1% |
| Documento C | 2.102 B | +532 B | 2.634 B |

Acumulado das quatro capacidades, preservando os números anteriores
(A 14.893 B, B 18.793 B após a terceira): A 28.440 bytes, B 34.522
bytes, diferença absoluta de 6.082 bytes, B 21,4% acima. A diferença
percentual caiu de 26,2% para 21,4%, mas a diferença absoluta **cresceu**
de 3.900 para 6.082 bytes, porque nesta capacidade o marginal de B voltou
a ficar acima do de A. Não há amortização demonstrada.

Tokens estimados por bytes ÷ 4, declarado como estimativa sem raciocínio
nem contexto: parte 1, A ≈ 3.210, B ≈ 3.710, C documento ≈ 526 mais
interpretação ≈ 1.326 de saída; parte 2, A ≈ 177, B ≈ 223, C adendo
≈ 133 mais interpretação ≈ 705 de saída.

Dependências externas novas: nenhuma nos três braços, só biblioteca
padrão Python.

## Produtividade: tempo até a funcionalidade

Agente único em sequência, ordem A, B, C, limite declarado; tempos são
intervalos entre checkpoints, não medição de equipe nem de humano. Parte
1: código de A pronto em cerca de 11 s a partir do início do braço A; B
mais harness de medição até o primeiro uso correto dos dois braços em
cerca de 33 s a partir do início do braço B, com o harness incluído no
intervalo; documento e registros de C em cerca de 12 s. Parte 2 inteira,
três braços, em cerca de 14 s até o primeiro uso correto. Suíte média por
execução completa dos casos: parte 1, A ≈ 0,0014 s por caso, B ≈ 0,0027 s;
parte 2, A ≈ 0,0017 s, B ≈ 0,0034 s. B executa sem inferência; C paga
inferência a cada interpretação e não foi repetido.

## Limites honestos

Mesmo modelo implementando e avaliando; casos autorais, ainda que
definidos antes do código e com cálculo manual; C em sessão única que
conhecia os casos, consulta transcrita do cálculo manual, sem repetição;
tempos de agente sequencial com harness dentro de um dos intervalos;
tokens estimados; rotação só em múltiplos de 90 graus; sem GUI de
ponteiro em nenhum braço, interação visual é operação programática mais
SVG renderizável conferido; sem aparelho físico, campo ou dado imperfeito.
Universalidade não é testada em quatro capacidades.
