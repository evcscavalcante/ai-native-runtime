# Simulador financeiro — documento depositado (fictício)

Valores fictícios, nenhuma recomendação financeira real. É só aritmética
de acumulação.

Entradas: valor inicial, aporte mensal, taxa mensal em fração (1% é
0,01) e número de meses inteiro.

Regras:
- Nenhuma entrada pode ser negativa. Entrada negativa é recusada com o
  motivo dito, e nenhum resultado é produzido.
- O saldo inicial é o valor inicial, no mês zero.
- A cada mês, o saldo anterior rende a taxa e depois o aporte mensal é
  somado: saldo do mês = saldo anterior × (1 + taxa) + aporte mensal.
- A série é o saldo do mês zero até o último mês, um ponto por mês mais
  o inicial.
- Total de aportes é o valor inicial mais o aporte mensal vezes o número
  de meses. Juros é o saldo final menos o total de aportes.
- Valores monetários são apresentados arredondados a centavos.
- O gráfico mostra a série ao longo dos meses; com um ponto só, mostra
  esse ponto; com série constante, mostra linha reta.
