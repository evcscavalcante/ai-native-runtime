# Protocolo congelado — prova A/B/C, experimento 013

Origem: aprovação do proprietário em 2026-12-20, com ajuste de domínios e
medições adicionais trazidos por ele na mesma mensagem. Este documento é o
protocolo congelado antes de qualquer execução. Mudança de protocolo
depois de rodar exige novo documento declarando o que mudou e por quê;
resultado obtido com protocolo alterado no meio não vale como prova.

## O que está sendo medido, sem fugir do que é

Quanta intermediação entre intenção humana e máquina ainda é necessária e
qual é o tempo entre a solicitação humana e a funcionalidade disponível.
Não é produto, não é motor para vender, não toca o EvCS, não usa dado real
de cliente. Exemplo é instrumento; a peça medida é da tecnologia.

## Capacidades

Duas capacidades de naturezas computacionais distintas, por decisão do
proprietário, porque empréstimo e reserva seriam computacionalmente
parecidos e favoreceriam artificialmente o motor genérico:

1. **Controle de empréstimos** — relacionamentos, estados, permissões e
   persistência. Quem pegou o quê, quando, estado do item, quem pode
   emprestar, devolver, atrasar, histórico imutável de movimentações.
2. **Simulador financeiro** — cálculos, gráficos, entradas interativas e
   resultados derivados. Entradas do usuário, cálculo determinístico,
   série derivada e apresentação gráfica dos resultados. Valores fictícios,
   nenhuma recomendação financeira real.
3. **Terceira necessidade** — surpresa do proprietário, revelada só depois
   do congelamento do núcleo e dos contratos do braço B. Não é conhecida
   por nenhuma das IAs responsáveis pela implementação inicial. Quem
   implementa A, B e C não recebe nenhuma pista dela antes da revelação.

## Braços

- **A — aplicação convencional produzida por IA.** Código gerado por IA,
  liberdade de usar o que já existe no ambiente. Controle da prova.
- **B — capacidade persistente em motor genérico.** Capacidade criada uma
  vez pela IA, versionada, executada repetidamente com inferência
  bloqueada no caminho rotineiro. Zero chamadas ao modelo provado por
  instrumentação registrada, não por declaração.
- **C — interpretação contínua.** Sessões independentes interpretando
  fatos e documentos depositados, com ferramentas genéricas, sem
  capacidade congelada. Sem modelo local nesta etapa, por decisão do
  proprietário: introduziria variáveis e desviaria o foco. Custo de C é
  contabilizado como inferência remota.

D, híbrido adaptativo, fora desta etapa. Só entra se A/B/C mostrarem
vantagem potencial, em protocolo novo.

## Sequência obrigatória

1. Este protocolo publicado no repo. Nada executa antes.
2. Implementação inicial das capacidades 1 e 2 nos três braços, sem
   conhecimento da terceira necessidade.
3. Congelamento do núcleo e dos contratos do braço B, com hashes
   registrados de núcleo, artefatos e dependências.
4. Execução repetida das capacidades 1 e 2 nos três braços, com medição.
5. Revelação da terceira necessidade pelo proprietário.
6. Incorporação da terceira necessidade nos três braços, medindo o que
   cada um precisa mudar.
7. Mudança de critério no meio da operação, igual para os três braços,
   com registros antigos preservando significado e versão.
8. Persistência real em arquivo, fechar e reabrir, recuperar em segunda
   instância. Duas instâncias locais não são prova entre dispositivos
   físicos, e o relatório declara isso.
9. Revisão de uma capacidade por outra sessão sem histórico da conversa, a
   partir só do pacote persistido.
10. Transporte de uma capacidade entre ambientes: mover o pacote para um
    diretório limpo, sem o ambiente original, e executar.
11. Relatório final publicado no repo e comentário na issue #1.

Etapa só começa com a anterior registrada. Braço refutado para e publica
o resultado negativo.

## Medição, por braço e por capacidade

Indicadores definidos no pré-projeto:

- veredito certo ou errado;
- trajetória completa ou falha de caminho, placar separado do veredito;
- erro silencioso;
- tempo humano envolvido;
- tokens de criação, validação, revisão e operação;
- CPU, RAM, disco, tráfego e latência quando mensuráveis no ambiente;
- custo total por execução correta em N execuções, custo do motor
  separado do custo marginal por capacidade.

Indicadores indispensáveis acrescentados pelo proprietário em 2026-12-20:

- quantidade de código específico produzido por capacidade, em linhas e
  bytes, separado do código do motor;
- quantidade de alterações no motor universal para incorporar cada
  capacidade, incluindo a terceira; zero é o esperado, qualquer alteração
  é registrada com diff e motivo;
- dependências externas necessárias, listadas uma a uma;
- volume de informação que outra IA precisa interpretar para realizar uma
  revisão, em bytes e tokens do pacote persistido;
- possibilidade de transportar uma capacidade entre ambientes, com o que
  precisou acompanhar o pacote para funcionar;
- tempo entre a solicitação humana e a disponibilidade da funcionalidade,
  do pedido registrado ao primeiro uso correto, por capacidade e por
  braço. Indicador central da proposta original: acelerar a comunicação
  entre homem e máquina.

## Critérios de refutação, escritos antes de rodar

- **B refutado** se incorporar a terceira capacidade exigir alteração no
  núcleo por domínio, se o caminho rotineiro exigir inferência, ou se
  esforço e custo total não forem menores que A sem ganho verificável em
  outro placar.
- **C refutado** se a falha de trajetória ou o erro silencioso passar do
  tolerável declarado aqui: qualquer erro silencioso em registro
  persistido, ou trajetória incompleta em mais de um terço das execuções
  medidas.
- **A vence** se for melhor ou igual nos três placares, veredito,
  trajetória e custo total, incluindo tempo até a funcionalidade. Nesse
  caso o resultado registrado é que geração convencional já atende ao
  objetivo neste recorte, e a tese recua.
- **Universalidade não é testada.** Três capacidades não provam motor
  universal; só não o refutam em três casos. O relatório declara isso e
  rotula vitória de B como redução de trabalho humano recorrente, não
  como fim da intermediação.

## Limites declarados

Mesmo modelo interpretando e avaliando em parte dos braços; dados
fictícios; ambiente único do agente, sem aparelho físico, sem campo, sem
offline real; RAM apertada impondo execução sequencial. Fundamentação
teórica suficiente para iniciar, por decisão do proprietário: não haverá
outra rodada extensa de discussão antes da execução. O que entrar durante
a prova, de qualquer contribuidor, continua sendo analisado, avaliado e
rebatido, pela regra do estudo.
