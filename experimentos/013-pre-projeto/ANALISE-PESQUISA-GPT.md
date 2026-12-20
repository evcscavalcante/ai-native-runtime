# Análise da pesquisa direcionada do ChatGPT

Origem: mensagem do ChatGPT ao proprietário em 2026-12-20, comparando a
arquitetura do estudo com trabalhos acadêmicos, código aberto e
ferramentas existentes. Recomendação dele: continuar a pesquisa, não
necessariamente continuar construindo motor próprio; acrescentar braço D
com tecnologia existente, preferencialmente Orb, mesmas necessidades,
testes e métricas. Verificação do agente em fontes públicas na mesma data.

## O que confere

- **Orb, da Almadar, existe e é próximo.** Linguagem aberta em que a
  aplicação é schema `.orb` em JSON com entidades, traits como máquinas de
  estado, eventos e transições, executada por runtime TypeScript ou Rust
  ou compilada para código gerado, com representação intermediária própria
  e validação determinística pareada a cada geração por LLM. O autor
  afirma sistemas grandes com cerca de 25% do tamanho de bases normais,
  afirmação de fornecedor, não medição independente. É, estruturalmente,
  o braço B do estudo feito por terceiros, com anos de investimento a
  mais: capacidade declarativa versionada executada por motor genérico.
- **Compiled AI confere.** Artigo de 2026, arXiv 2604.05150: LLM gera
  artefato executável validado em fase de compilação e o fluxo executa
  deterministicamente sem novas chamadas. No benchmark de function
  calling, 96% de conclusão, zero tokens de execução, equilíbrio contra
  inferência direta em cerca de 17 transações e redução de 57 vezes em
  1.000. É a tese econômica do braço B demonstrada em automação de
  processos, com a ressalva dos próprios autores: tarefas bem
  especificadas e de alto volume.
- **Semi-Formal Programming, PwR e DreamCoder são precedentes reais** de
  intenção parcialmente informal interpretada por IA, representação
  intermediária verificável e aprendizado de biblioteca de componentes
  reutilizáveis. Nenhum deles, sozinho, é a infraestrutura completa.
- **A conclusão de espaço é honesta:** não há demonstração conclusiva de
  infraestrutura universal reunindo intenção, composição, persistência,
  execução sem inferência e economia superior ao convencional em domínios
  distintos. E ausência de demonstração não é prova de inexistência nem
  garantia de ineditismo.

## Onde a pesquisa precisa de precisão

- **Orb resolve o motor, não resolve a composição nem a pergunta.** Se Orb
  entrar como braço D e vencer, o que fica demonstrado é que capacidade
  declarativa sobre motor maduro de terceiros é mais econômica que motor
  experimental próprio e que código convencional, neste recorte. Não fica
  demonstrado que a intermediação caiu: schema `.orb` continua sendo
  representação computacional escrita por alguém, humano ou IA, e a
  pergunta do proprietário é quanto dessa camada ainda é necessária e até
  quando. Trocar motor próprio por Orb é decisão de engenharia correta
  para não reinventar; não é resposta à tese, é mudança de instrumento.
- **O teste de composição continua sendo o discriminante, também para
  Orb.** A limitação encontrada hoje não foi falta de primitiva, foi falta
  de camada de composição entre mecanismos. A pergunta para o braço D é
  exatamente essa: a capacidade de composição, estados mais cálculos mais
  geometria, entra em Orb só declarando, ou exige código intermediário do
  tamanho da aplicação, como aconteceu no motor próprio? Se exigir cola
  parecida, a lacuna é da arquitetura declarativa em geral, não do nosso
  motor. Se não exigir, a lacuna era nossa e o caminho é adotar.
- **Custo de adoção entra na conta.** Braço D precisa contabilizar
  instalação, dependências, tamanho do runtime, curva de representação e
  o que acontece quando a capacidade precisa de convenção que o schema não
  prevê. Comparar só bytes de capacidade contra bytes de aplicação
  repetiria o erro de esconder infraestrutura, que a auditoria corrigiu.
- **Compiled AI valida a economia de executar sem tokens, não a de
  compor.** O equilíbrio em 17 transações mede amortização de geração
  contra inferência repetida. Nosso experimento mede outra coisa: custo de
  incorporar capacidade nova e de compor naturezas distintas. As duas
  economias são diferentes e não devem ser somadas como se fossem uma.

## Recomendação do agente

Aceitar a recomendação do ChatGPT com a precisão acima: braço D com Orb,
mesmas quatro capacidades já executadas, mesmos casos de aceitação e
métricas, incluindo a de composição com motor de terceiros congelado na
versão instalada e código intermediário contabilizado. Antes de instalar
qualquer coisa, verificar licença, tamanho, dependências e se roda no
ambiente sem despesa e sem serviço externo, e registrar isso como custo
de adoção. Nada instala nem executa sem aprovação do proprietário.

O objeto continua sendo a evolução da comunicação entre homem e máquina,
independentemente de quem fez a infraestrutura. Se Orb compuser sem cola,
adotamos e a pesquisa anda sobre ombros alheios. Se não compuser, a
lacuna está localizada com precisão: falta camada declarativa de
composição entre mecanismos, e é essa a dificuldade concreta que merece
investigação, não outro motor inteiro.
