# Braço D — encerramento neste ambiente

Data: 2026-12-20. Decisão registrada a partir de parecer do ChatGPT
repassado pelo proprietário, com posição do agente. O binário de terceiros
não será executado neste ambiente.

## Decisão

- Suspender o braço D neste ambiente.
- Preservar as evidências coletadas: relatório parcial, medição, hashes,
  tamanhos e a divergência de licença, já publicados no repo.
- Retomar o teste em ambiente descartável e adequadamente isolado, se
  necessário e se o proprietário decidir.
- Não expandir o motor próprio enquanto isso.

## Fundamento

- Licença: repositório oficial declara MIT atualmente. A consulta anterior
  que encontrou BSL 1.1 estava desatualizada. Correção registrada dos dois
  lados, sem decidir sobre premissa errada.
- O problema não são os 118,7 MB. É a necessidade de contornar a
  instalação e autorizar um executável sinalizado pelo ambiente sem
  verificação suficiente de procedência e integridade. O hash do binário
  foi registrado, mas hash calculado depois do download não prova origem;
  sem assinatura ou checksum publicado conferido na fonte oficial, a
  procedência não está fechada.
- O objeto do estudo não é desenvolver o Orb nem resolver problema de
  instalação de terceiros. É estudar uma nova arquitetura computacional.
  Contornar instalação viraria maratona de desenvolvimento fora do objeto,
  o mesmo desvio que o estudo já corrigiu outras vezes.

## Leitura honesta

A falha de instalação não refuta o Orb nem a hipótese. Demonstra limitação
de adoção neste ambiente: distribuição que exige rede direta do binário e
não completa atrás de proxy, mais trava de risco de execução sem
verificação de procedência suficiente. A pergunta se a dificuldade de
composição era limitação do motor próprio ou desafio arquitetural mais
abrangente continua aberta, e só um teste de composição executado responde,
seja no Orb em ambiente isolado, seja em outra tecnologia existente.

## Estado que fica

- Motor próprio congelado, sem expansão.
- Capacidade de composição medida nos braços A, B e C, com cola do tamanho
  da aplicação no B.
- Braço D suspenso, evidências preservadas, retomada condicionada a
  ambiente descartável isolado e decisão do proprietário.
- Etapas restantes do protocolo original, mudança de critério, recuperação
  em segunda instância, revisão por outra sessão e transporte, seguem sem
  execução e sem cancelamento formal.
