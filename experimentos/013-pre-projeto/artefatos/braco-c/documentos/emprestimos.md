# Controle de empréstimos — documento depositado (fictício)

Pessoas e papéis: ana é operadora, bruno é operador, carla é leitora.
Itens: furadeira, escada, projetor. Todos começam disponíveis, sem
ninguém com eles e sem prazo.

Regras:
- Só operador ou admin pode registrar empréstimo e devolução. Leitor não
  pode; a tentativa é recusada por falta de permissão e nada muda.
- Item já emprestado não pode ser emprestado de novo; a tentativa é
  recusada, o item continua com quem estava, e nenhum movimento novo
  entra no histórico.
- Devolver item que não está emprestado é recusado; nada muda.
- Empréstimo registra item, quem registrou, para quem, data e prazo de
  devolução. O item passa a emprestado, com a pessoa e o prazo.
- Devolução registra item, quem registrou, de quem voltou e a data. Se a
  data da devolução passar do prazo, é devolução com atraso, e os dias de
  atraso são a diferença em dias entre devolução e prazo. No prazo ou
  antes, não há atraso e os dias de atraso são zero. O item volta a
  disponível, sem pessoa e sem prazo.
- O histórico de movimentações é imutável: movimento registrado nunca é
  alterado nem apagado; correção seria um movimento novo. Recusa não é
  movimentação e não entra no histórico, mas o motivo da recusa é dito a
  quem pediu.
