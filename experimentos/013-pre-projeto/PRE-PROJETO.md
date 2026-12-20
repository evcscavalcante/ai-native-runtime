# Pré-projeto — prova A/B/C no ambiente do agente

Origem: Evandro, 2026-12-20. "O que consegue fazer no seu ambiente, um pré
projeto? Mas não fuja do que é."

O que é, sem fugir: a pergunta do proprietário é quanta intermediação
entre intenção humana e máquina ainda é necessária e até quando, com a IA
entendendo os dois lados. Este pré-projeto não constrói produto, não
constrói motor para vender, não toca o EvCS. Ele monta, no ambiente do
agente, a prova comparativa que o debate de hoje consolidou, para medir
tradução removida, veredito, trajetória e custo. Exemplo é instrumento;
domínio é trocável; a peça medida é da tecnologia.

## O que o ambiente tem, verificado em 2026-12-20

- Python 3.12.3 e Node 24.22.1 disponíveis; 148 GB livres; RAM total
  7,8 GiB com pouca folga no momento da checagem, o que impõe execução
  sequencial e leve, como já estabelecido para QA pesado.
- Experimentos anteriores locais reutilizáveis como evidência, não como
  base de código: núcleo do 001, fatos do 003, análises do 011/012.
- Subagentes independentes em sessões separadas, já usados nos
  experimentos 003, 004, 008 e 009 para interpretar sem compartilhar
  contexto. É assim que o braço C roda aqui: interpretação por sessão
  independente, não por modelo local.
- Sem modelo local instalado: nenhum runtime de inferência local
  encontrado na checagem. Braço C local de verdade exigiria baixar modelo
  pequeno aberto e runtime, o que é possível no ambiente, mas é etapa
  separada, com custo de disco, RAM e tempo declarados antes. Não prometer
  como se já existisse.
- GitHub do estudo com leitura e escrita autorizadas pelo proprietário;
  tudo que for produzido vai para o repo, pela regra dele.

## Desenho da prova, como consolidado hoje

Três braços, mesmas tarefas, mesmos dados fictícios, mesmas mudanças:

- **A — aplicação convencional produzida por IA.** Código gerado por IA,
  com liberdade de usar o que já existe, executando as tarefas. É o
  controle: se A vencer, geração convencional já atende e a tese recua.
- **B — capacidade persistente em motor genérico.** Capacidade criada uma
  vez pela IA, versionada, executada repetidamente com inferência
  bloqueada no caminho rotineiro. Zero chamadas ao modelo provado por
  instrumentação, não por declaração.
- **C — interpretação contínua.** Sessões independentes interpretando
  fatos e documentos depositados, com ferramentas genéricas, sem
  capacidade congelada. Variante local só se o modelo pequeno for
  instalado como etapa própria; até lá, C roda com o modelo do agente e o
  custo é contabilizado como inferência remota.

D, híbrido adaptativo, só entra se A/B/C mostrarem vantagem potencial,
como a tréplica propôs.

## Tarefas e mudanças

- Duas necessidades pequenas de domínios distintos, escolhidas para não
  serem laboratório, para o exemplo não virar objeto. Sugestão: controle
  de empréstimo de ferramentas de uma oficina e reserva de salas de um
  prédio comercial. Domínios trocáveis pelo proprietário sem mudar o
  desenho.
- Uma terceira necessidade inédita, revelada só depois de congelar núcleo
  e contratos do braço B, preparada por avaliador independente. Aqui,
  avaliador independente significa sessão separada que não conhece o
  desenho dos braços, ou o próprio proprietário, se quiser segurar a
  surpresa. Declarar qual foi usado; surpresa preparada por quem desenhou
  o teste é armadilha autoral, vício conhecido dos experimentos 001–010.
- Uma mudança de critério no meio da operação, com registros antigos
  preservando significado e versão. É onde B paga revisão e publicação e
  C paga documento novo depositado.
- Persistência real em arquivo, fechar e reabrir, recuperar em segunda
  instância. Duas instâncias locais não são prova entre dispositivos
  físicos, e o relatório vai dizer isso.
- Revisão de uma capacidade por outra sessão sem histórico da conversa,
  a partir só do pacote persistido.

## Medição

Por braço e por tarefa: veredito certo ou errado; trajetória completa ou
falha de caminho, como placar separado; erro silencioso; tempo humano;
tokens de criação, validação, revisão e operação; CPU, RAM, disco,
tráfego e latência quando mensuráveis no ambiente; custo total por
execução correta em N execuções, com custo do motor separado do custo
marginal por capacidade. Hashes de núcleo, artefatos e dependências
registrados. Critérios de refutação escritos antes de rodar: B não reduz
esforço ou custo total, ou desloca complexidade para o núcleo sem ganho
verificável; C falha trajetória acima do tolerável declarado; A vence nos
três placares.

## O que este pré-projeto não faz

Não constrói produto nem motor para uso real. Não usa dado real de
cliente, não toca o EvCS nem o repositório privado, que segue suspenso.
Não contrata serviço, não gera despesa, não publica nada fora do repo do
estudo. Não promete universalidade: três capacidades não testam o motor,
só não o refutam em três casos, e o relatório declara isso. Não chama
execução local de prova de campo nem de offline em aparelho físico.

## Etapas, na ordem

1. Congelar protocolo: tarefas, critérios de refutação, placares e formato
   de registro, publicado no repo antes de qualquer execução.
2. Braço A: gerar aplicação convencional das duas tarefas, executar,
   medir.
3. Braço B: motor genérico mínimo e capacidades versionadas, inferência
   bloqueada no caminho rotineiro com instrumentação, executar, medir.
4. Braço C: interpretação contínua por sessões independentes sobre fatos e
   documentos depositados, executar, medir.
5. Terceira necessidade inédita e mudança de critério nos três braços,
   medir de novo, incluindo custo de revisão.
6. Relatório com veredito, trajetória e custo por braço, limites
   declarados e rótulo honesto do resultado: redução de trabalho humano
   recorrente não é fim da intermediação.
7. Publicar tudo no repo e comentar na issue #1 para análise e réplica.

Cada etapa só começa com a anterior registrada. Se uma etapa refutar o
braço, o braço para e o resultado negativo é publicado, não escondido.

## Decisão que falta do proprietário

Aprovar o pré-projeto como está, trocar os domínios de exemplo, ou segurar
a terceira necessidade como surpresa dele. Sem aprovação, nada roda: o
desenho do 011 já mostrou o que acontece quando o agente avança no
experimento que faz sentido para ele e não para o proprietário.
