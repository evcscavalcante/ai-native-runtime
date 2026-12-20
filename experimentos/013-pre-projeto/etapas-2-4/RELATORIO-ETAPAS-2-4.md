# Relatório — experimento 013, etapas 2 a 4

Data: 2026-12-20. Protocolo congelado em
`~/workspace/ai-native-runtime-preprojeto/PROTOCOLO.md`, condições do
proprietário em `CONDICOES.md` no mesmo diretório. Somente etapas 2 a 4
executadas: implementação inicial das duas capacidades nos três braços,
congelamento do núcleo do braço B com hashes e execução repetida com
medição. Terceira necessidade não foi inventada, adivinhada nem preparada;
mudança de critério, revisão por outra sessão e transporte entre
ambientes não foram executados, são etapas posteriores. Nada publicado no
GitHub nesta rodada. Dados 100% fictícios, nada de EvCS, nenhuma despesa.

Isto mede intermediação e tempo até a funcionalidade. Não é produto.

## O que foi feito

- **Braço A, convencional:** `braco-a/emprestimos.py` e
  `braco-a/simulador.py`, aplicações diretas com persistência em JSON,
  permissão por papel, guarda de estado, histórico append-only, validação,
  série e gráfico SVG. Só biblioteca padrão.
- **Braço B, motor genérico:** `braco-b/motor.py` sem nenhum nome de
  domínio; capacidades como pacotes JSON versionados em
  `braco-b/capacidades/`. Motor construído primeiro só com empréstimos
  (v1.0.0, snapshot e hash guardados), depois estendido com primitiva
  genérica de cálculo, série e gráfico para o simulador (v1.1.0), com
  diff contabilizado. Execução rotineira com inferência bloqueada por
  construção e rede bloqueada em runtime; instrumentação em log provou
  80 execuções com `model_calls` 0 e `network_calls` 0.
- **Braço C, interpretação contínua:** documentos depositados em
  `braco-c/documentos/`, cenários executados por interpretação sobre os
  documentos, resultados em `braco-c/resultados.json`, gráficos SVG em
  `braco-c/graficos/`. Calculadora e desenhador de gráfico genéricos
  usados e declarados, sem regra de domínio neles.
- **Medição:** cenários definidos antes do código, harness em
  `medicao/executar.py`, números completos em `medicao/MEDICAO.md`,
  checkpoints com horários reais em `medicao/checkpoints.log`, hashes em
  `medicao/hashes-congelamento.sha256`.

## Números principais

- Veredito: A 60/60, B 60/60, C 12/12. Trajetória completa: A 60/60,
  B 60/60, C 11/12 (S5 sem mencionar o gráfico no registro). Erro
  silencioso detectado: zero nos três, neste recorte.
- Código: A total 137 linhas, 5.777 bytes. B total 10.329 bytes, sendo
  motor 8.902 e capacidades 1.045 + 382. C documentos 2.356 bytes, mais
  3.913 de registros interpretados.
- Investimento inicial contra marginal, separado como o proprietário
  pediu: na capacidade 1, B custou 5.893 bytes contra 3.655 de A. No
  marginal da capacidade 2, B custou 4.436 bytes (382 de capacidade +
  4.054 de crescimento do motor) contra 2.122 de A. **O motor ainda não
  amortizou em duas capacidades de naturezas distintas**; a segunda
  exigiu primitiva nova, genérica, mas nova. Diff registrado.
- Tempo até a funcionalidade, desde o início da implementação: A 4 s e
  8 s; B 20 s e 34 s; C 58 s para as duas. Um agente só, em sequência,
  ordem A-B-C; limite declarado na medição.
- Operação: suíte de 12 cenários em média A 0,0022 s, B 0,0056 s, ambos
  sem inferência. C paga inferência a cada execução e não foi repetido.
- Tokens estimados por bytes de saída ÷ 4, declarado como estimativa:
  A ≈ 1.444, B ≈ 2.582, C ≈ 589 de criação mais interpretação por
  execução, cujo raciocínio a estimativa não captura.
- Dependências externas novas: nenhuma.

## Congelamento e alteração posterior

Núcleo de B congelado com hashes antes da execução repetida. Durante a
execução apareceu um bug real: derivados fora de ordem no JSON quebravam
a devolução. Correção feita e contabilizada conforme a condição 1:
diff em `medicao/motor-diff-pos-congelamento.diff`, motivo e custo no
log, hash do motor antes `edfe9c56…` e depois `7f1eb267…`, que é o hash
vigente para a revelação da terceira capacidade. Alteração registrada não
invalida a comparação; alteração escondida invalidaria.

## Limites honestos

- C executado por sessão única, não por sessões independentes, como o
  protocolo previa; quem interpretou conhecia os cenários e o desenho da
  prova. Repetibilidade de C não testada. É o limite mais importante
  desta rodada.
- Mesmo modelo implementando e avaliando os três braços; cenários
  autorais de quem implementou, ainda que definidos antes do código.
- Tempos de um agente sequencial, não de equipes paralelas nem de humano.
- Tokens estimados por bytes, sem raciocínio nem contexto.
- RAM por braço não medida separadamente.
- Dois cenários de domínio fictício e limpo; nada de campo, aparelho
  físico, offline real ou dado imperfeito.
- Universalidade do motor não testada nem afirmada. Vitória futura de B,
  se houver, é redução de trabalho humano recorrente, não fim da
  intermediação.

## O que ficou fora, por desenho

Terceira necessidade (surpresa do proprietário, aguardando revelação após
o congelamento comprovado pelos hashes), incorporação dela nos três
braços, mudança de critério no meio da operação, persistência com
recuperação em segunda instância como etapa própria, revisão por outra
sessão sem histórico, transporte de capacidade entre ambientes e
publicação no repo. Nenhum braço foi refutado nesta rodada pelos
critérios do protocolo; A lidera em custo total neste recorte, e é a
evolução, a partir da terceira capacidade, que pode mudar o placar ou
confirmar que geração convencional já atende.
