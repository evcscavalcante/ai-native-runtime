# Pesquisa — já existe tecnologia para sair do andaime?

Origem: Evandro, áudio em 2026-12-20. "Faz uma pesquisa no que podemos
mudar para poder atualizar isso. Se já tem tecnologia, se a gente tem que
depender de tudo isso, se dá para criar algo mais evoluído, mais
produtivo."

Pergunta respondida aqui, peça a peça do andaime de tradução: o que já
existe hoje para substituir cada peça, o que ainda falta, e o que
continuamos obrigados a manter. Fontes públicas consultadas em
2026-12-20; afirmações de fornecedor e de blog estão marcadas como tal,
não são medição nossa.

## 1. Linguagem e IDE como tradutor da intenção

**Já existe substituto parcial.** A literatura de 2025–2026 já nomeia o
paradigma: aplicações agent-native, em que agentes de IA são o componente
central de raciocínio e ação, responsáveis pela lógica principal e até por
adaptar o próprio grafo da aplicação em tempo de execução, em vez de
lógica escrita antes e comportamento limitado ao código explícito
(Luo & Leon-Garcia, 2026). Revisões do tema descrevem a troca de escrever
código à mão por especificar intenção, expor capacidades invocáveis e
verificar saída estocástica.

**O que ainda falta:** verificação. O mesmo artigo aponta o problema de
controle: preservar o raciocínio útil do agente mantendo o comportamento
dentro de um espaço permitido, com envelope comportamental, orquestrador
como plano de controle e eventos de auditoria. Ou seja, a IDE como
oficina obrigatória já caiu para intenção nova; o que a substitui não é
nada, é governança sobre interpretação. Código continua existindo como
ferramenta descartável gerada na hora, como o experimento 008 mostrou.

## 2. Formulário e tela como tradutor de entrada e saída

**Já existe substituto.** Interface generativa: a IA constrói a interface
em tempo de execução para cada usuário e pedido, de gráficos e
formulários a mini-aplicativos completos, em vez de telas fixadas antes
pelo desenvolvedor. Três padrões em produção, do mais fechado ao mais
aberto: componente pré-construído acionado por ferramenta; especificação
declarativa a partir de catálogo aprovado, como o protocolo aberto A2UI
do Google (criado em 2025, especificação v1.0 em curso), em que o agente
descreve a interface como dado e o cliente renderiza só componentes do
catálogo, sem executar código do agente; e código gerado em sandbox, como
a interface generativa do Gemini. Flutter GenUI, Vercel AI SDK com
json-render, CopilotKit/AG-UI e MCP Apps seguem a mesma divisão.

**Leitura para a tese:** a tela pré-programada já é opcional hoje, com
tecnologia pública. O catálogo de componentes é o ponto de atenção: se o
catálogo define o que pode existir, ele é formulário-esquema com outro
nome; se é só vocabulário de apresentação descartável, não fere a tese.
É a mesma distinção do experimento 011, agora com tecnologia real para
testar em vez de simulador.

## 3. API e integração como tradutor entre sistemas

**Já existe substituto.** O Model Context Protocol (MCP), lançado pela
Anthropic em novembro de 2024 e doado em dezembro de 2025 à Agentic AI
Foundation sob a Linux Foundation, padroniza como a IA se conecta a
ferramentas e dados: um serviço publica um servidor MCP uma vez e qualquer
aplicação de IA que fale MCP usa, sem integração sob medida. Adotado por
OpenAI, Google, Microsoft e milhares de provedores. É a peça que
transforma "sistema" em "capacidade invocável": em vez de o homem navegar
telas de cada sistema, a IA chama a capacidade direto.

**O que ainda falta:** segurança do servidor MCP. Servidor malicioso ou
comprometido pode enganar o agente; precisa ser vetado como qualquer
software. Integração sob medida morre; confiança não.

## 4. Banco estruturado como tradutor da memória

**Já existe substituto parcial, e ele é antigo.** Event sourcing guarda
cada mudança como evento imutável em registro append-only e deriva o
estado por replay; local-first mantém a cópia primária no aparelho, com
sincronização em segundo plano e resolução de conflito por CRDT
(Automerge, Yjs) ou política explícita. Combinados, dão fato imutável com
origem, trabalho offline e convergência sem coordenação central. Nada
disso depende de IA: é a parte do resíduo que já estava resolvida antes,
só não era o padrão porque o andaime pedia tabela e esquema.

**O que ainda falta:** recuperação semântica em volume. Guardar fato é
fácil; achar o fato certo entre dezenas de milhares na hora de decidir é
o ponto não testado do estudo (experimento 008 parou em 849 registros
lidos por inteiro). Memória de agente hoje mistura contexto efêmero,
busca vetorial e grafo de relações; nenhum é garantia, todos são
recuperação provável.

## 5. Aplicativo como unidade, sistema operacional como porteiro

**Está nascendo.** A literatura de AgentOS propõe substituir a área de
trabalho de aplicativos por portal em linguagem natural, com núcleo
agente interpretando intenção e aplicativos virando módulos de habilidade
componíveis por regra em linguagem natural. Agentes locais de código
aberto já operam o ambiente pessoal, leem e escrevem arquivos, executam
comandos, gerenciam calendário e navegam, com memória de longo prazo.
A leitura comum: aplicativo era contorno para ausência de inteligência;
com agente, o homem descreve o resultado e a coordenação acontece sem
navegar cinco ferramentas.

**O que ainda falta:** quase tudo que é garantia. Agente rodando sobre
sistema operacional legado, pensado para interface gráfica e silos, cria
o que um artigo chama de Shadow AI. Permissão, isolamento, auditoria e
responsabilidade continuam sem padrão maduro. É a peça mais nova e a
menos provada.

## 6. Nuvem obrigatória e custo por operação

**Já existe substituto parcial.** Modelos pequenos abertos rodam no
aparelho, offline e sem custo por token: famílias como Gemma, Qwen, Phi e
Ministral em tamanhos de 0,8 a 9 bilhões de parâmetros, com visão, áudio,
contexto longo e chamada de ferramenta estruturada, além dos modelos de
sistema da Apple e do Google já embutidos em telefones. Limites reais:
aquecimento e banda de memória capam o uso prático em telefone na faixa
de 3–4 bilhões de parâmetros quantizados, e modelo pequeno não é modelo
de fronteira. O desenho que emerge é híbrido: interpretação rotineira no
aparelho, raciocínio pesado na nuvem quando precisa.

**Leitura para a tese:** offline com IA no meio já é tecnologicamente
possível para interpretação estreita e frequente. O degrau 3 do estudo,
arquivista de campo, não espera invenção; espera medição de onde o modelo
pequeno quebra.

## 7. Identidade, permissão e assinatura

**Não é andaime, é garantia, e a tecnologia já existe.** Passkeys
substituem segredo compartilhado por par de chaves no aparelho, assinatura
sobre desafio, sem nada digitável ou reutilizável. Credenciais
verificáveis do W3C são declarações assinadas por emissor, guardadas pelo
titular e verificáveis sem contatar o emissor, com divulgação seletiva.
Juntas cobrem autenticar quem volta e provar atributo de quem é. Nada
disso depende de interpretação da IA, e é assim que deve continuar:
identidade e assinatura ficam determinísticas por desenho.

## Resposta direta às três perguntas

**Já tem tecnologia?** Sim, para quase todas as peças: interface
generativa e A2UI para tela e formulário, MCP para integração, event
sourcing e local-first/CRDT para memória e offline, modelos pequenos
locais para interpretação sem nuvem, passkeys e credenciais verificáveis
para identidade e assinatura, e literatura formal nomeando o paradigma
agent-native. Nenhuma peça exige inventar tecnologia nova; exige montar
as que existem sem reintroduzir o andaime disfarçado.

**Temos que depender de tudo isso?** Não da pilha inteira. Dependência
que permanece: um lugar de fatos imutáveis com origem e tempo, identidade
e permissão determinísticas, e governança sobre a interpretação, envelope
do que a IA pode fazer, auditoria do que fez, verificação do que decidiu.
Linguagem como obrigação, IDE como oficina, formulário como esquema, tela
como estrutura, regra como implementação e integração sob medida já são
opcionais com tecnologia pública de hoje.

**Dá para criar algo mais evoluído e mais produtivo?** Dá, e a
produtividade vem de onde o proprietário sempre apontou: remover tradução
remove trabalho. Cada tela que não precisa ser programada, cada regra que
não precisa ser implementada e mantida, cada integração que vira
capacidade invocável é manutenção que deixa de existir. O risco também é
claro e está na literatura: comportamento estocástico sem envelope vira
falha silenciosa, e os benchmarks de procedimento mostram 12–38% de falha
de trajetória mesmo com veredito certo. Mais evoluído não é tirar o
andaime e torcer; é tirar peça a peça medindo veredito, trajetória e
custo, que é o método do estudo aplicado à tecnologia, não ao exemplo.

## Fontes consultadas em 2026-12-20

- Luo & Leon-Garcia, Agent-Native Applications: A New Application
  Paradigm, 2026. https://arxiv.science/abs/2611.23243
- AI-Native Software Design Paradigm, revisão do tema.
  https://www.emergentmind.com/topics/ai-native-software-design
- Generative UI, Ultralytics. https://www.ultralytics.com/glossary/generative-ui
- A2UI, repositório aberto do Google. https://github.com/a2ui-project/a2ui/
- AgentOS, arXiv. https://arxiv.org/pdf/2603.08938
- Model Context Protocol, histórico e adoção.
  https://en.wikipedia.org/wiki/Model_Context_Protocol
- Local-first, CRDTs e motores de sincronização.
  https://blog.habsi.net/local-first-apps-crdts-sync-engines-and-conflict-resolution-that-works/
- Modelos pequenos no aparelho em 2026.
  https://egymonitor.com/en/posts/small-language-models-on-device-ai-inference-2026-privacy-latency-edge
- Passkeys e credenciais verificáveis.
  https://perspective.orange-business.com/en/passkeys-vs-verifiable-credentials-vcs-understanding-their-distinct-roles-in-identity-management/

Limite honesto: pesquisa de fontes públicas, não medição. Números de
adoção e desempenho são dos autores e fornecedores citados. O que esta
pesquisa estabelece é existência e maturidade declarada da tecnologia por
peça; o que ela não estabelece é que montar essas peças sustenta operação
real sem o andaime. Isso continua sendo o ciclo que o estudo precisa
fechar.
