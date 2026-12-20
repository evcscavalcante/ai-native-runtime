# Relatório — experimento 013, teste de composição

Data: 2026-12-20. Protocolo congelado e condições do proprietário
respeitados. Motor rigorosamente congelado: hash
`21b36c297b7feeadf2870c34e6c6cac4870fe7ab0a638e051e3a820c8ea056b5`
confirmado antes de qualquer toque e ao final, zero alterações no motor
e no mecanismo que executa os pacotes. Capacidade de composição inédita:
planejador de ocupação de depósito com custo, combinando geometria,
estados, relações, permissões, persistência e cálculos derivados de
maneira não prevista. Casos de aceitação registrados antes do código, 8
na parte 1 e 4 na parte 2, com cálculo manual em
`medicao/casos-aceitacao-composicao.json`. Medição completa em
`medicao/MEDICAO-COMPOSICAO.md`. Nada publicado no GitHub nesta rodada.
Dados 100% fictícios, nada de EvCS, nenhuma despesa, nenhuma dependência
externa nova.

Isto mede intermediação, generalização, produtividade e economia. Não é
produto.

## Parte 1, composição: coube, mas não só com pacote declarativo

A capacidade foi incorporada nos três braços com funcionalidades
equivalentes e passou em tudo: A 40/40, B 40/40, C 8/8 de veredito;
trajetória completa A e B 40/40, C 3/8 pelo critério de palavras
declarado antes dos registros, com a substância registrada; erro
silencioso detectado zero, conferindo consulta, SVG, histórico e estado
persistido relido em nova instância. B executou sem inferência e sem
rede, provado em log persistido.

Mas a resposta à pergunta do teste é negativa na forma forte: **B não
incorporou só com pacote declarativo.** O pacote tem 191 bytes, mas
precisou de 14.648 bytes de código intermediário de composição,
contabilizado integralmente como código específico, maior que a
aplicação convencional inteira da parte 1, de 12.838 bytes. Marginal da
parte 1: B 14.839 bytes contra A 12.838, B 15,6% acima.

O motivo é estrutural e foi identificado ao ler o motor: ele tem três
mecanismos que não se conectam. O plano conhece retângulos sem
responsável, estado ou permissão, e não tem operação de remover; os
registros conhecem estados e guardas sobre itens fixos declarados no
pacote, sem geometria e sem permissão por dono; o cálculo conhece
fórmulas sem registros nem plano. Compor as três naturezas exigiu uma
cola que mantém responsável, estado, permissão, preço e histórico por
fora, recalcula área e custo por responsável com repartição de
sobreposição e gera o próprio SVG filtrado, reusando do motor apenas o
CRUD do plano com validação, persistência e instrumentação. Sem alterar o
motor, a composição aconteceu **ao redor** dele, não **dentro** dele.

## Parte 2, adaptabilidade: convenção nova custou parecido nos dois

Objetos encostados como conflito entraram nos três braços sem tocar no
motor e sem quebrar a parte 1, que regrediu limpa em A e B. Veredito A e
B 20/20, C 4/4, trajetória completa nos três, erro silencioso zero.
Marginal da adaptabilidade: A +709 bytes de código; B +890 bytes, sendo
666 de cola e 224 do pacote novo que declara a convenção; C +532 bytes de
adendo ao documento. A convenção nova não estava no pacote nem no motor:
nos dois braços executáveis ela virou código novo de detecção de
encostados, quase do mesmo tamanho. Declarar a convenção no pacote de B
não bastou, porque quem interpreta a declaração é a cola, e a cola
precisou aprender a convenção. Adaptabilidade, neste recorte, não é
vantagem do motor; é custo de programação nos dois, menor em C como
documento, pago com inferência a cada uso.

## Economia e produtividade

Acumulado das quatro capacidades: A 28.440 bytes, B 34.522 bytes, B
21,4% acima, diferença absoluta de 6.082 bytes, maior que os 3.900 após a
terceira capacidade. A diferença percentual caiu porque o denominador
cresceu, não porque B tenha ficado mais barato: nesta capacidade o
marginal de B voltou a ficar acima do de A nas duas partes. Amortização
do motor continua não demonstrada, e superioridade econômica e de
velocidade de criação continuam não demonstradas. Tempo até a
funcionalidade, agente sequencial com limites declarados na medição:
convencional primeiro de novo.

## Leitura honesta

Primitivas reutilizáveis de verdade ou três aplicações disfarçadas em
motor compartilhado? A evidência deste teste aponta para o meio, mais
perto da segunda descrição no que importa: as primitivas são
reutilizáveis **isoladas** (o plano serviu de novo sem alteração, os
pacotes continuam pequenos, a execução segue sem tokens), mas **não são
componíveis entre si** sem código intermediário do tamanho de uma
aplicação. O motor, como está, é três mecanismos vizinhos num arquivo só,
sem camada de composição, e é exatamente essa camada que a capacidade
inédita precisou e não encontrou. Quem compôs foi a IA escrevendo cola,
ou seja, programação específica como trabalho recorrente voltou, agora
com o nome de código intermediário, contabilizado linha a linha como o
proprietário exigiu para não deslocar a programação de lugar disfarçada.

Isso não refuta a tese inteira e não prova universalidade de nada. Prova
uma limitação concreta e localizada: falta ao motor uma forma declarativa
de ligar registro, geometria e cálculo, permissão por dono sobre item
geométrico, estado sobre item geométrico, derivado calculado sobre o
conjunto. Se essa camada de composição existir um dia como fundamento, o
teste que a valida é este mesmo, repetido: mesma capacidade, motor novo
congelado, e a cola tem que encolher para perto do pacote. Enquanto a
cola for do tamanho da aplicação, o ganho do braço B é só execução sem
tokens e descrição pequena do que já coube, não redução do trabalho de
criar capacidade nova. Vitória futura de B, se houver, continua sendo
redução de trabalho humano recorrente, não fim da intermediação.

## Limites honestos e o que ficou fora

Mesmo modelo implementando e avaliando; casos autorais definidos antes do
código com cálculo manual; C em sessão única que conhecia os casos, com
consulta transcrita do cálculo manual e sem repetição, percentual não
comparável; tempos de agente sequencial; tokens estimados por bytes;
rotação só em múltiplos de 90 graus; sem GUI de ponteiro, interação
visual é operação programática mais SVG conferido; sem aparelho físico,
campo ou dado imperfeito. Fora desta etapa: mudança de critério como
etapa própria do protocolo, recuperação em segunda instância, revisão por
outra sessão, transporte entre ambientes, fundamentos primeiro como novo
desenho de motor e publicação no repo, que é do agente principal.
