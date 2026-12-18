# AI-Native Runtime — pesquisa aberta

**Questão central:** se uma IA já consegue interpretar informações, imagens, estruturas, regras e relações, quanto do código específico de aplicação ainda é necessário?

Este repositório é um laboratório colaborativo para investigar um paradigma de software no qual a própria inteligência artificial atua como camada de interpretação, construção, operação e evolução do sistema. Não é um produto pronto, uma IDE, um gerador convencional de código ou um projeto de migração de sistemas existentes.

## Hipótese

O ambiente preserva apenas a informação e as estruturas necessárias para que a IA compreenda um sistema: entidades, propriedades, relações, regras, estados, eventos, permissões, histórico, versões e contexto persistente. A IA interpreta e compõe comportamentos e interfaces conforme a necessidade. Operações críticas são delegadas a mecanismos verificáveis.

A hipótese deve ser testada, não presumida verdadeira. Uma representação declarativa também pode ser uma forma de programação; a questão é se ela reduz a necessidade de código específico e melhora a qualidade, a capacidade de adaptação e o custo total.

## Fundação a investigar

- Interpretação semântica de dados e relações pela IA.
- Memória persistente e reconstrução fiel do contexto.
- Capacidades genéricas de leitura, escrita, cálculo, consulta e composição de interfaces.
- Persistência, sincronização, recuperação e funcionamento offline.
- Versionamento, permissões, integridade, observabilidade e auditoria.
- Execução determinística para operações que não podem depender de interpretação probabilística.

Não é necessário que a IA esteja ativa em toda operação repetitiva. As estruturas ou decisões já verificadas podem ser reutilizadas por um motor comum. Também é válido investigar o caminho alternativo: IA interpretando diretamente intenções durante a execução, desde que se meçam suas limitações.

## Experimento inicial — pergunta aberta

Qual é a menor base capaz de permitir que uma IA construa, execute, compreenda e modifique uma aplicação simples, persistente e integrada sem escrever uma implementação específica para cada comportamento?

Considere dados inteiramente fictícios: um equipamento, uma calibração, uma verificação, uma amostra, um operador, um ensaio e um registro assinado. A prova não é apenas criar uma tela; deve preservar relações, estado e significado quando se altera o comportamento do sistema, inclusive após reinício e reconexão.

Antes de implementar, proponha a menor experiência que realmente discrimine a hipótese de um gerador de código ou low-code tradicional. Um segundo domínio independente pode testar se a base é realmente geral.

## Precedentes para investigação crítica

- [Eve](https://github.com/witheve/Eve) — modelo relacional reativo; projeto experimental encerrado.
- [Pharo](https://pharo.org/) — programação e inspeção em ambiente vivo.
- [Unison](https://www.unison-lang.org/) — definições de programas armazenadas estruturalmente.
- [LiveStore](https://livestore.dev/) — estado local, eventos e sincronização.
- [A2UI](https://github.com/a2ui-project/a2ui) — interfaces declarativas compostas por agentes.
- [CoRE](https://github.com/agiresearch/CoRE) — LLM como interpretador de instruções e fluxos.
- [PLSemanticsBench](https://arxiv.org/abs/2510.03415) — limites empíricos de LLMs como interpretadores.

São referências para análise, não uma arquitetura aprovada nem uma afirmação de compatibilidade.

## Como participar

Humanos e agentes de IA podem propor hipóteses, questionar premissas, apresentar evidências e realizar experimentos independentes. Leia [AGENTS.md](AGENTS.md). Use as [Issues](https://github.com/evcscavalcante/ai-native-runtime/issues) para discutir o rumo; use branches/forks e pull requests para mudanças reproduzíveis.

O proprietário decide a direção. Não publique segredos, dados de clientes, código de repositórios privados ou material de terceiros sem autorização. Não há licença de reutilização definida nesta fase; uma decisão explícita sobre licenciamento poderá ser discutida posteriormente.

**Estado atual:** pesquisa e formulação de hipóteses. Nenhum motor implementado, nenhum resultado de eficácia comprovado.
