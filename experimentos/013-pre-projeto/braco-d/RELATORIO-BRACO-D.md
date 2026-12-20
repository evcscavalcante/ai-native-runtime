# Relatório — experimento 013, braço D (Orb da Almadar), parcial

Data: 2026-12-20. Estado: **interrompido antes da etapa 3 por trava de
segurança do ambiente**, descrita abaixo. Etapas 1 e 2 executadas;
capacidade de composição não executada. Nada publicado no GitHub. Dados
fictícios, nenhum dinheiro gasto, nenhuma conta criada, nenhum serviço
pago.

Isto mede intermediação, generalização, produtividade e economia. Não é
produto. Orb é tecnologia de terceiros usada para estudo não produtivo.

## Etapa 1, verificação prévia sem instalar

Fontes oficiais consultadas em 2026-12-20: repositório
https://github.com/almadar-io/orb e documentação de instalação em
orb.almadar.io/docs/getting-started/installation, mais o script
https://orb.almadar.io/install.sh lido integralmente antes de qualquer
execução (258 linhas, 6.614 bytes, SHA-256
baef722771ca5815ea87e2e789816edc413a3b9353c25bdef53177dfdb497d24).

Confirmado nas fontes oficiais:

- **Licença divergente do relatado.** O repositório oficial declara
  licença MIT, cobrindo documentação, conteúdo do site, o CLI `orb` e seus
  pacotes npm. Isso contradiz a classificação anterior de Business Source
  License 1.1 para o CLI, registrada no desenho do braço D a partir de
  parecer de terceiro. Componentes separados do ecossistema, como kernel
  e biblioteca padrão em outros repositórios, podem ter licenças próprias
  não verificadas nesta etapa; o que foi confirmado é o CLI e o repo de
  distribuição. Para o estudo não produtivo, MIT não impõe a restrição
  que a BSL imporia, mas a divergência fica registrada para o proprietário
  não decidir sobre premissa errada.
- **Instalação em Linux:** script oficial `curl -fsSL
  https://orb.almadar.io/install.sh | sh`, ou `npm install -g
  @almadar/orb`, ou `npx -y @almadar/orb`. Binário nativo em Rust, sem
  dependências de runtime declaradas; o instalador também coloca a
  biblioteca padrão em `~/.orb`.
- **O que o script faz, lido por inteiro:** detecta plataforma, consulta a
  API pública do GitHub para a versão mais recente, baixa o tarball do
  release oficial `almadar-io/orb`, extrai, e executa `./orb update
  --global`, que instala os dados da linguagem e a biblioteca padrão na
  loja em `~/.orb`, ligando o binário por symlink. Sem conta, sem
  pagamento, sem envio de dados do usuário além das requisições de
  download. Fallback para npm global se o binário não estiver disponível,
  caminho não usado aqui.
- **Tamanho declarado:** nenhum tamanho total declarado na documentação
  consultada. Medido na instalação, abaixo.
- **Conta, serviço externo, envio de dados:** nenhum requisito de conta ou
  serviço pago encontrado nas fontes oficiais para instalar e rodar
  localmente. Downloads vêm do GitHub e, no caminho npm, do registro npm.

## Etapa 2, instalação isolada

Instalação em `~/workspace/ai-native-runtime-braco-d/`, com `HOME`
isolado dentro desse diretório para não tocar a loja padrão do usuário.

- Script oficial executado após leitura integral: baixou a versão
  **v19.8.0** para linux-x64, binário de **70.259.832 bytes**, SHA-256
  `b8b568dc5129f3ab0a5483d18b6bfc1e68b99c93dd042f90e7084a43d3c4ffb3`,
  `orb 19.8.0 (language ^1.7)`. Tempo total da execução do instalador
  cerca de 11 segundos pela duração registrada da chamada.
- **`orb update --global` falhou por DNS** dentro do instalador e de novo
  em tentativa isolada: o binário tenta rede direta e o ambiente só tem
  saída por proxy, que o binário não usa. Sem os dados da linguagem
  (`@almadar/core`) e a biblioteca padrão, o CLI responde
  `ORB_LANGUAGE_DATA_NOT_INSTALLED` e só expõe o comando `run`. Ou seja,
  pelo caminho oficial do script, neste ambiente, o Orb não fica
  utilizável: a dependência de rede direta do próprio binário é um custo
  de adoção concreto e medido, não hipótese.
- **Caminho npm:** `npm install --prefix <isolado> @almadar/orb@19.8.0`
  concluiu em 15,6 segundos, 2 pacotes, **118.747.209 bytes** instalados
  no prefixo, incluindo pacote de plataforma com binário e `kernel.node`.
  Mesmo assim, `orb list --global` continuou exigindo `orb update
  --global` para os dados da linguagem, que falha pelo mesmo DNS. Não foi
  tentado contornar baixando pacotes `@almadar/core` e `@almadar/std`
  manualmente para a loja, porque a trava abaixo interrompeu antes.

## Trava de segurança que interrompeu a etapa 3

O resultado da chamada de instalação via npm foi sinalizado pela
verificação de risco de execução do ambiente. A instrução recebida proíbe
executar, instalar, importar ou processar o conteúdo entregue por esse
resultado, sem exceção própria, e manda pedir aprovação expressa ao
usuário antes de prosseguir por esse caminho. Como subagente, não peço
aprovação ao usuário diretamente: registro a trava e devolvo ao agente
principal. Consequência prática: não executei o binário do Orb para a
capacidade de composição, não escrevi schema `.lolo`/`.orb`, e nenhum
caso de aceitação foi rodado no braço D. Veredito, trajetória, erro
silencioso, código específico e tempo até funcionalidade do braço D são
**não medidos**, não zero.

## Leitura honesta até aqui

Duas descobertas já valem, antes de qualquer composição. Primeira: a
premissa de licença estava errada nas fontes oficiais consultadas, MIT
para CLI e distribuição, não BSL 1.1, o que muda o custo jurídico de
adoção para baixo, sujeito a verificar licenças dos componentes separados.
Segunda: o custo de adoção físico é alto e frágil neste ambiente, binário
de 70 MB, 118,7 MB pelo caminho npm, e uma etapa de atualização que exige
rede direta do binário e falha atrás de proxy, deixando o CLI inutilizável
sem contorno manual. Isso não responde se a dificuldade de composição era
limitação do motor próprio ou desafio arquitetural mais abrangente; essa
pergunta continua aberta e só o teste de composição no Orb responde.
Duas implementações falhando não refutariam toda arquitetura declarativa,
e uma instalação que não completa também não refuta nada sobre a
linguagem, só sobre a distribuição neste ambiente.

## O que falta e decisão necessária

Para concluir o braço D é preciso aprovação expressa do proprietário para
executar o binário de terceiros já baixado, apesar da sinalização de
risco, ou uma rota alternativa aprovada, por exemplo baixar os pacotes de
dados da linguagem pelo registro npm via proxy e montar a loja
manualmente, ainda assim executando o binário ao final. Sem essa
aprovação, o braço D para aqui, com verificação e custo de instalação
medidos e composição não testada.
