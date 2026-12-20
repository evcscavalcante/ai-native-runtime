# Análise da evolução — onde está a limitação

Origem: avaliação do proprietário em 2026-12-20 sobre os resultados das
etapas 2 a 6 do experimento 013. Registrada aqui com análise e réplica do
agente, para entrar no repo junto da evidência. O proprietário declara que
a avaliação usa os números relatados e que ainda não auditou
independentemente código, hashes e relatórios.

## A leitura do proprietário

O resultado interessa mais por identificar a limitação tecnológica da
proposta do que por declarar uma arquitetura vencedora. Evolução da
diferença marginal de B contra A: +61,2% na primeira capacidade, +109,0%
na segunda, −7,2% na terceira. Diferença acumulada: +61,2%, +78,8%,
+26,2%. O motor não venceu no acumulado, mas a diferença diminuiu
consideravelmente.

O número que chama atenção: na terceira capacidade, aplicação
convencional de 9.116 bytes contra pacote declarativo de 114 bytes, com
8.350 bytes de expansão do motor. Os 114 bytes não representam toda a
implementação, mas indicam que, incorporada a tecnologia espacial ao
motor, a descrição da capacidade ficou extremamente pequena. Pergunta que
disso nasce: e se o motor fosse construído a partir das naturezas
computacionais fundamentais, dados, estados, eventos, cálculos, geometria,
renderização, tempo, comunicação, persistência, interação, composição e
permissões, em vez de crescer conforme as aplicações? Desafio: descobrir
se existe conjunto suficientemente pequeno de fundamentos que permita à IA
compor capacidades novas sem expandir constantemente o núcleo. Precedentes
em linguagens, máquinas virtuais e motores computacionais impedem presumir
inovação por si só.

Situação das hipóteses segundo o relatório: executar sem tokens
demonstrada no recorte; compartilhar motor entre aplicações distintas
demonstrada parcialmente; reduzir descrição específica com evidência
favorável; universalidade, superioridade econômica e velocidade de
criação não demonstradas.

Próximo passo proposto: não criar quarta natureza imediatamente. Testar
composição inédita das naturezas já existentes, sem permitir alterações no
motor, capacidade combinando estados, cálculos e geometria de maneira não
prevista. Isso descobre se as primitivas são verdadeiramente reutilizáveis
ou apenas três aplicações disfarçadas dentro de um motor compartilhado.

## Análise do agente

Concordo com a leitura e com o próximo passo, com três precisões:

1. **A queda da diferença acumulada tem duas causas, e só uma é
   generalização.** A terceira capacidade era, em A, a maior das três
   (9.116 bytes), porque geometria é código pesado em qualquer arquitetura.
   Parte da aproximação de B vem de A ter ficado caro, não só de B ter
   ficado barato. O marginal de B abaixo de A continua sendo fato, mas a
   interpretação correta é: quando a capacidade é pesada em código, pagar
   a primitiva uma vez no motor sai mais barato que pagar o código inteiro
   na aplicação. Isso é economia de escala da primitiva, não ainda prova
   de composição.
2. **Os 114 bytes são a medida certa da tese e também o seu risco.** Eles
   mostram o tamanho da intenção quando a tecnologia já existe no motor.
   Mas descrição pequena demais pode esconder decisão que deveria ser
   explícita: convenções de rotação, encostar não é sobreposição e objeto
   fora identificado e não recusado moram no motor, não no pacote. Se uma
   capacidade futura precisar de convenção diferente, ou o pacote cresce,
   ou o motor ganha parâmetro, ou nasce primitiva nova. O teste de
   composição precisa incluir pelo menos uma convenção diferente das
   embutidas, senão ele mede só o caminho feliz das primitivas atuais.
3. **Fundamentos primeiro é a pergunta certa e a armadilha conhecida.**
   Construir o motor a partir de naturezas fundamentais é, estruturalmente,
   desenhar uma máquina virtual ou uma linguagem, que têm décadas de
   precedente. O que pode ser novo não é o conjunto de fundamentos, é quem
   compõe sobre eles e a que custo: se a IA compõe capacidade nova só
   declarando, sem humano programando e sem inferência na execução, a
   intermediação humana cai mesmo que a representação computacional
   continue. É a distinção que a tréplica do ChatGPT registrou e que o
   resultado de B, se vier, precisa carregar no rótulo.

## Desenho do teste de composição, para aprovação do proprietário

Sem executar nada antes da aprovação. Capacidade de composição inédita,
combinando estados, cálculos e geometria de maneira não prevista, com
alteração do motor proibida por protocolo: se não couber, o resultado é
"não coube", registrado, sem extensão de emergência.

Sugestão de capacidade, trocável pelo proprietário: **planejador de
ocupação de depósito com custo**. Ambiente retangular com objetos
posicionados e girados (geometria), cada objeto com estado e responsável
(estados, permissões e persistência, natureza da primeira capacidade), e
cálculo derivado de área ocupada, área livre e custo por metro quadrado
ocupado por responsável (cálculo e série, natureza da segunda). Casos de
aceitação definidos antes, incluindo uma convenção diferente das
embutidas no motor, por exemplo objeto encostado contando como conflito
nesta capacidade, ou rotação livre em ângulo não múltiplo de 90 graus,
para testar onde a primitiva quebra. Braços A e C executam a mesma
capacidade para comparação justa; B executa com motor congelado no hash
atual, qualquer alteração invalida o teste e é registrada como resultado,
não corrigida no meio.

Medição igual à das etapas anteriores, com os três pontos de avaliação do
proprietário: generalização, produtividade e economia, marginal e
acumulado das quatro capacidades. Critério de leitura escrito antes: se B
incorporar só com pacote declarativo, primitivas reutilizáveis ganham
evidência forte; se exigir extensão, são três aplicações disfarçadas em
motor compartilhado, e a pergunta dos fundamentos passa a ser o objeto.
