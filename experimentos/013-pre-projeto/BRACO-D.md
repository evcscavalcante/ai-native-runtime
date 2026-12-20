# Braço D — desenho de execução, aguardando autorização

Origem: parecer do ChatGPT em 2026-12-20 sobre licença do Orb e ordem de
execução, registrado aqui com a posição do agente. Nada instalado nem
executado; autorização de execução é do proprietário.

## Ressalvas aceitas

- **Licença.** O CLI do Orb é Business Source License 1.1, uso não
  produtivo gratuito segundo o projeto, conversão para Apache 2.0 prevista
  para 01/02/2030, motor binário nativo em Rust, bibliotecas instaladas
  junto ao ambiente, tamanho total ainda não verificado. Correção aceita:
  Orb não é código aberto com licença irrestrita. Para estudo não
  produtivo, o uso declarado é gratuito; qualquer uso produtivo futuro
  exigiria análise de licença própria, fora deste experimento. Tamanho
  instalado e dependências entram no custo de adoção, medidos na
  instalação, não estimados.
- **Interpretação.** Se Orb também falhar na composição, isso não prova
  que toda arquitetura declarativa seja incapaz; prova que duas
  implementações distintas não resolveram satisfatoriamente. É evidência
  suficiente para repensar a direção antes de consumir mais recursos, não
  refutação da arquitetura inteira. A análise anterior do agente dizia
  "lacuna da arquitetura declarativa em geral"; corrigido para o alcance
  certo.
- **Ordem.** Começar direto pela quarta capacidade, a de composição, por
  ser a mais discriminante e economizar trabalho desnecessário. Se
  funcionar, avançar para as outras três e avaliar custo acumulado de
  adoção. Contra expandir o motor próprio antes desse resultado.

## Desenho de execução do braço D, se autorizado

1. **Verificação prévia sem instalar:** licença vigente no repositório
   oficial, forma de instalação, tamanho declarado, dependências e se roda
   sem conta, sem serviço externo e sem despesa. Se exigir conta, serviço
   pago ou envio de dados para fora, para e reporta ao proprietário antes
   de qualquer instalação.
2. **Instalação isolada** em diretório próprio do workspace, medindo tempo,
   tamanho instalado em bytes, dependências baixadas e versão exata, que
   fica congelada durante o teste.
3. **Capacidade de composição primeiro**, mesmas duas partes do teste
   anterior: composição com convenções atuais e adaptabilidade com
   objetos encostados como conflito. Mesmos casos de aceitação já
   publicados, mesmos resultados esperados, mesmas métricas, código
   intermediário contabilizado integralmente. Funcionalidades equivalentes
   às dos outros braços, incluindo SVG ou representação visual equivalente
   conferível; limitação registrada, não substituída por texto.
4. **Leitura do resultado:** se compuser só declarando, ou com cola
   pequena declarada, avançar para as outras três capacidades e fechar
   custo acumulado de adoção contra A e B. Se exigir cola do tamanho da
   aplicação ou não couber, registrar onde quebrou e parar, sem expandir
   motor próprio nem o de terceiros.
5. **Publicação** de relatório e artefatos completos no repo para
   reprodução independente, como nas etapas anteriores, respeitando a
   licença: publicamos o que escrevemos, schema e medições, não o binário
   nem código de terceiros.

## O que não muda

Protocolo, casos e métricas são os já publicados. Nenhum requisito novo.
Motor próprio não expande antes do resultado. Objeto continua sendo a
evolução da comunicação entre homem e máquina, independentemente de quem
fez a infraestrutura.
