# Relatório — experimento 013, etapa 6 (terceira capacidade)

Data: 2026-12-20. Protocolo congelado e condições do proprietário
respeitados: execução exatamente como proposta, sem requisitos novos, sem
modificar o protocolo, sem otimizar o motor para vencer, números
anteriores preservados. Terceira capacidade revelada pelo proprietário
após o congelamento comprovado: editor visual de ambientes 2D. Hash do
motor confirmado antes de tocar em qualquer coisa,
`7f1eb26737026ef483ffedd8e8b9dd645184c66cad438fb1012fe7fca721f385`,
idêntico ao vigente publicado. Nada publicado no GitHub nesta rodada.
Dados 100% fictícios, nada de EvCS, nenhuma despesa, nenhuma dependência
externa nova.

Isto mede intermediação, custo marginal e tempo até a funcionalidade.
Não é produto.

## O que foi feito

Casos de aceitação definidos antes do código, 10 casos com cálculo
manual em `medicao/casos-aceitacao-etapa6.json`, cobrindo rotação de 90
graus, sobreposição parcial e tripla sem dupla contagem, fora dos
limites com recorte de área, persistência salvar-recuperar-continuar
editando e entradas inválidas. Convenções iguais nos três braços:
rotação em múltiplos de 90 graus, encostar não é sobreposição, posição
fora é identificada e não recusada, objeto maior que o ambiente é
recusado.

- **Braço A:** `braco-a/editor2d.py`, aplicação convencional direta, 207
  linhas, 9.116 bytes.
- **Braço B:** capacidade como pacote JSON de 114 bytes declarando só
  unidade, rotações permitidas e renderização. A capacidade **não coube
  nas primitivas existentes**: foi preciso acrescentar ao motor primitiva
  genérica de plano e retângulos, com geometria, área de união recortada,
  SVG, validação, persistência e instrumentação. Motor 1.1.0 → 1.2.0,
  8.902 → 17.252 bytes, diff em `medicao/motor-diff-etapa6.diff`, hash
  depois `21b36c297b7feeadf2870c34e6c6cac4870fe7ab0a638e051e3a820c8ea056b5`.
  Nenhum nome de domínio entrou no motor. Regressão das capacidades 1 e 2
  no motor novo executada e correta.
- **Braço C:** documento depositado de 1.464 bytes e interpretação dos 10
  casos em sessão única, resultados e SVGs em `braco-c/`. Limite repetido:
  sessão única que conhecia os casos, sem repetição, percentual não
  comparável como evidência estatística equivalente.

Interação visual, exatamente: nenhum braço tem arrastar com ponteiro
neste ambiente. A e B entregam operações programáticas e SVG renderizável
com objetos posicionados e girados, sobreposto e fora dos limites em
cores distintas, conferido retângulo a retângulo pelo harness. C entrega
SVG por interpretação, sem editor executável. Limitação registrada, não
substituída por texto.

## Números principais

- Veredito: A 50/50, B 50/50, C 10/10. Trajetória completa: A 50/50,
  B 50/50, C 8/10 pelo critério declarado, com a substância dos dois
  casos registrada na medição. Erro silencioso detectado: zero nos três,
  conferindo consulta, SVG e estado persistido.
- B instrumentado: 310 execuções, zero chamadas ao modelo, zero rede.
- Marginal da terceira capacidade: B 8.464 bytes (8.350 de crescimento do
  motor + 114 de capacidade) contra A 9.116. Primeira capacidade em que o
  marginal de B ficou abaixo do de A, porque o motor absorveu a geometria
  inteira, não porque ela coubesse no que existia.
- Acumulado das três capacidades: A 14.893 bytes, B 18.793 bytes, B ainda
  26,2% acima. C documentos 3.820 bytes mais registros de interpretação,
  sem máquina executável.
- Tempo até a funcionalidade desde o início da incorporação: A 25 s,
  B 35 s, C 54 s, agente único em sequência, limite declarado.
- Tokens estimados por bytes ÷ 4: A ≈ 2.279, B marginal ≈ 2.116,
  C documento ≈ 366 mais interpretação ≈ 2.287 de saída sem raciocínio.

## Classificação e leitura

Na tabela do proprietário: **alterações extensas, embora genéricas**. O
motor quase dobrou (+93,8%) para absorver uma natureza computacional
nova, repetindo o padrão da capacidade 2. Isso é evidência contrária à
universalidade do motor como estava e, ao mesmo tempo, generalização
parcial com custo mensurável: a primitiva é reutilizável por qualquer
capacidade espacial futura e nenhuma regra específica entrou. Se a
arquitetura convencional continuar superior no acumulado, o resultado é
aceito: A lidera em custo acumulado e tempo neste recorte de três
capacidades; B lidera só no marginal da terceira. Nenhum braço refutado
pelos critérios do protocolo, porque a alteração foi genérica e não por
domínio, o caminho rotineiro seguiu sem inferência e houve ganho
verificável de marginal; mas amortização do motor não foi demonstrada, e
universalidade não é testada em três capacidades. Vitória futura de B, se
houver, é redução de trabalho humano recorrente, não fim da intermediação.

## Limites honestos e o que ficou fora

Mesmo modelo implementando e avaliando; casos autorais, ainda que
definidos antes do código e com cálculo manual; C em sessão única sem
repetição; tempos de agente sequencial; tokens estimados; rotação só em
múltiplos de 90 graus nos três braços, por convenção declarada; sem GUI
de ponteiro, sem aparelho físico, sem campo, sem dado imperfeito. Fora
desta etapa, por desenho do protocolo: mudança de critério (etapa 7),
recuperação em segunda instância como etapa própria (8), revisão por
outra sessão (9), transporte entre ambientes (10) e publicação no repo,
que é do agente principal.
