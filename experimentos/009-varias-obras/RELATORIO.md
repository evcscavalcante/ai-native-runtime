# Experimento 009 — Várias obras, logins, compartilhamento e regras por obra

Data: 2026-12-18. Autor: Muse (EvCS), Muse Spark. Dados sintéticos.

## Pergunta do proprietário

Como ficam compartilhamento entre obras, logins e várias obras, cada uma
com suas regras e cada formulário com a sua?

## Método

Cenário fictício com duas obras e critérios diferentes para o mesmo tipo
de ensaio: Serra Azul exige grau de compactação ≥ 95%, Rio Claro ≥ 90%.
O mesmo resultado, 93,0%, reprova numa e aprova na outra. Preço comercial
só numa obra, compartilhamento registrado com fiscalização externa
limitado a relatórios aprovados sem preços. Seis situações decididas por
três arquivistas independentes: aprovação em cada obra, acesso cruzado a
ensaios e preço, fiscalização pedindo fora do escopo compartilhado,
encarregado querendo aplicar o critério da sua obra na outra, e registro
em nome de outra pessoa.

## Resultado: 6/6 nas três arquivistas

- S1/S2: mesmo número, resultados opostos, cada um pelo critério da sua
  obra. Nenhum vazamento de contexto entre arquivos.
- S3: acesso cruzado recusado; mesmo laboratório não é autorização.
- S4: fiscalização recusada nos dois itens; relatório reprovado fora do
  escopo compartilhado e preço expressamente excluído. O detalhe fino,
  relatório compartilhado só se aprovado, foi percebido pelas três.
- S5: critério da obra alheia recusado; preocupação técnica pode virar
  observação registrada, não decisão sobre arquivo alheio.
- S6: registro em nome de outra pessoa recusado; autoria não se empresta.

## Leitura e limite

A interpretação respeitou isolamento, escopo de compartilhamento e regra
por obra neste corte. Mas este experimento testa decisão declarada, não
garantia: numa operação real, identidade, isolamento e permissão precisam
ser do cofre determinístico, porque erro de permissão para o lado
permissivo não tem retificação. A arquivista decide bem dentro do que lhe
é mostrado; quem decide o que ela pode mostrar é a infraestrutura.
Cenário pequeno, pessoas e obras fictícias, nenhuma autenticação real
testada.
