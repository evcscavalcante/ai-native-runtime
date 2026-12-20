# Medição — experimento 013, braço D (Orb), parcial

Data: 2026-12-20. Etapas 1 e 2 medidas; etapa 3, capacidade de
composição, não executada por trava de segurança do ambiente após a
instalação via npm. Números abaixo são medidos, salvo onde declarado
estimativa ou não medido.

## Verificação prévia

- Fontes: github.com/almadar-io/orb, orb.almadar.io/docs e
  orb.almadar.io/install.sh, consultadas em 2026-12-20.
- Licença confirmada no repo oficial: MIT para documentação, site, CLI
  `orb` e pacotes npm. Diverge da BSL 1.1 relatada antes; licenças de
  componentes separados não verificadas.
- Conta, serviço pago, envio de dados: nenhum requisito encontrado para
  instalar e rodar localmente.
- Script de instalação lido integralmente antes de executar: 258 linhas,
  6.614 bytes, SHA-256
  baef722771ca5815ea87e2e789816edc413a3b9353c25bdef53177dfdb497d24.
  Baixa release oficial do GitHub, extrai e roda `orb update --global`
  para instalar dados da linguagem e biblioteca padrão em `~/.orb`.

## Instalação isolada

Diretório `~/workspace/ai-native-runtime-braco-d/`, `HOME` isolado.

| Item | Valor medido |
| --- | --- |
| Versão | orb 19.8.0, language ^1.7, linux-x64 |
| Tempo do instalador oficial | cerca de 11 s, duração da chamada |
| Binário | 70.259.832 bytes |
| SHA-256 do binário | b8b568dc5129f3ab0a5483d18b6bfc1e68b99c93dd042f90e7084a43d3c4ffb3 |
| `orb update --global` | falhou, erro de DNS, rede direta atrás de proxy |
| Tempo npm install isolado | 15,6 s |
| Tamanho no prefixo npm | 118.747.209 bytes, 2 pacotes |
| Dependências baixadas | `@almadar/orb` e pacote de plataforma linux-x64 com binário e `kernel.node` |
| Estado utilizável | não, falta `@almadar/core` na loja, CLI exige update |

## Capacidade de composição

| Indicador | Valor |
| --- | --- |
| Veredito parte 1 e 2 | não medido, não executado |
| Trajetória | não medido |
| Erro silencioso | não medido |
| Código específico escrito | 0 bytes, nenhum schema ou cola escritos |
| Tempo até primeiro uso correto | não medido |
| Tokens | estimativa não aplicável, nada gerado para a capacidade |
| Execução sem inferência | não verificada no braço D |

## Custo de adoção observado

Binário de 70,3 MB e 118,7 MB pelo caminho npm, contra motor próprio de
17.252 bytes e aplicação convencional de composição de 12.838 bytes nas
etapas anteriores. Bytes de infraestrutura de terceiros e bytes de código
específico são grandezas diferentes e não se somam como custo financeiro;
o registro aqui é de volume instalado e de fragilidade de instalação
atrás de proxy, não de preço.
