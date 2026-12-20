# Pausa do desenvolvimento, investigação tecnológica aberta

Data: 2026-12-20. Síntese registrada a partir de parecer repassado pelo
proprietário, com posição do agente. Desenvolvimento pausado,
investigação tecnológica mantida aberta.

## Quatro lições que a pesquisa já ensinou

1. **Execução sem inferência é viável.** Capacidade criada uma vez,
   revisada quando necessário e executada repetidamente sem tokens,
   inclusive com modelo e rede bloqueados e instrumentação provando zero
   chamadas. Demonstrado no recorte das capacidades executadas.
2. **Reutilizar primitivas isoladas é diferente de conseguir compô-las.**
   Estados, cálculos e geometria funcionaram isolados no motor; combinados
   numa capacidade não prevista, a composição aconteceu ao redor do motor,
   com código intermediário do tamanho da aplicação convencional. Falta
   camada de composição, e é nela que a intermediação se esconde hoje.
3. **Reduzir o tamanho da descrição não significa reduzir a complexidade
   computacional.** Pacote declarativo de 114 bytes conviveu com expansão
   de motor de 8.350 bytes e convenções embutidas invisíveis na descrição.
   Complexidade muda de lugar antes de desaparecer; contar só a descrição
   é esconder a conta.
4. **Superioridade econômica sobre a programação convencional ainda não
   foi demonstrada.** No acumulado medido, aplicação convencional gerada
   por IA liderou custo e tempo; amortização do motor não demonstrada;
   bytes são proxy de volume, não custo financeiro; tokens foram
   estimados, não medidos.

## Decisão

- Pausar o desenvolvimento: nenhum motor novo, nenhuma expansão do motor
  próprio, nenhuma quarta natureza, nenhum contorno de instalação de
  terceiros.
- Manter a investigação tecnológica aberta: literatura, tecnologias
  existentes e contribuições que entrem são analisadas, avaliadas e
  rebatidas, como sempre neste estudo.
- Próxima descoberta pode vir da literatura ou de tecnologia existente, e
  não de escrever mais código. Quando vier, o teste discriminante continua
  sendo composição: naturezas distintas trabalhando juntas só declarando,
  ou com cola pequena declarada, sem esconder código intermediário.
- Retomada de execução exige ambiente adequado, procedência verificada e
  decisão do proprietário. Etapas restantes do protocolo seguem sem
  execução e sem cancelamento formal, subordinadas a essa decisão.

## Posição do agente

Concordo com a pausa e com as quatro lições, com uma precisão: a lição 1
vale para o caminho rotineiro de capacidade conhecida; criação, revisão e
mudança de convenção continuaram custando inferência e código em todos os
braços medidos. É exatamente essa fronteira, entre executar sem pensar e
mudar sem reprogramar, que a próxima literatura ou tecnologia precisa
atacar para merecer nova execução.
