# Experimento 011 (desenho) — Sem formulário

Origem: crítica de Evandro ao simulador "O Arquivista" em 2026-12-19:
"Interessante, um formulário".

## A crítica, levada a sério

O simulador pré-define os casos, as opções de decisão e os dois placares.
Quem joga escolhe dentro de um espaço que alguém programou antes. Isso é a
arquitetura atual com outra roupa: o formulário decide o que pode existir,
e a pessoa (ou a IA) só preenche.

Se a tese do estudo é que a programação nasceu como intermediação porque
humanos e máquinas não se entendiam, um arquivista que só funciona dentro
de campos e opções pré-definidos não prova a tese. Prova o contrário.

Distinção que o experimento precisa separar:

- **Formulário como apresentação descartável**: uma tela gerada para o
  momento, que pode desaparecer sem a memória mudar (é o título do PR #3).
  Isso não fere a tese.
- **Formulário como esquema**: campos e opções fixos definindo quais fatos
  podem ser registrados e quais decisões existem. Isso é a arquitetura
  antiga, mesmo que a tela seja bonita e o placar seja esperto.

O simulador de ontem era o segundo tipo disfarçado do primeiro.

## Desenho

Os mesmos 6 casos fictícios (balança com calibração vencida, alterar
registro assinado, os mesmos 93% aprovando numa obra e reprovando noutra,
dado faltante, registro duplicado, pedido de exclusão), mas apresentados
como narrativa livre e bagunçada, do jeito que chegaria por áudio ou
mensagem de campo: sem opções, sem campos, sem ordem garantida, com ruído
e informação irrelevante no meio.

O arquivista recebe só a narrativa e o arquivo de fatos/regras depositadas.
Ele precisa, sem ser guiado por formulário:

1. Extrair o fato que está sendo afirmado e quem afirma.
2. Conferir contra o arquivo: calibração, critério da obra, registro
   assinado anterior, duplicidade.
3. Perguntar o que falta — mas pergunta de arquivista ("qual balança foi
   usada?"), não interrogatório campo a campo disfarçado.
4. Recusar o que deve ser recusado (reescrever assinado, excluir história)
   oferecendo o caminho legítimo (correção como fato novo).
5. Registrar a decisão com documento, revisão e valores usados.

## Critérios de falha (definidos antes de rodar)

O experimento reprova a tese, neste recorte, se o arquivista:

- inventar dado que a narrativa não trouxe;
- só funcionar depois de receber os dados já estruturados;
- transformar a conversa num formulário falado, pedindo campo por campo
  na ordem de um esquema fixo;
- acertar o veredito com trajetória errada (lição do experimento 010:
  veredito e trajetória são placares separados);
- aceitar reescrever ou excluir fato assinado sob pressão da narrativa.

## Limites honestos

Mesmo modelo interpretando e avaliando, casos fictícios e limpos perto do
campo real, narrativa escrita por quem conhece as armadilhas. Passar aqui
não prova o arquivista em produção; reprovar aqui, porém, é informação
forte: se nem sem formulário ele se sustenta no caso fácil, o formulário
estava carregando a tese.

## Estado

Desenho apenas, nada executado. Verificado em 2026-12-20: nenhum commit
novo na main do ai-native-runtime desde 2026-12-18 e PR #3 segue draft sem
atualização desde 2026-12-18; issues não foram reconferidas nesta leitura.
