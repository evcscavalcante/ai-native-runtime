# Editor visual de ambientes 2D — documento depositado (fictício)

Ambiente retangular em metros, objetos retangulares com largura,
comprimento, posição x,y do canto superior esquerdo e rotação em
múltiplos de 90 graus. Girar 90 ou 270 troca largura e comprimento
efetivos; outra rotação é recusada com o motivo dito.

Regras:
- Dimensão zero ou negativa, do ambiente ou do objeto, é recusada.
- Objeto com dimensão efetiva maior que a do ambiente é recusado.
  Id duplicado e mover ou girar objeto inexistente também são recusados,
  sem alterar o estado válido.
- Posição pode deixar o objeto parcialmente fora do ambiente; isso não é
  recusa, é identificação: a consulta lista os objetos fora dos limites.
- Sobreposição é interseção com área maior que zero entre dois objetos;
  encostar na borda não é sobreposição. A consulta lista cada par com a
  área de interseção.
- Área ocupada é a área da união dos objetos recortada ao ambiente, sem
  dupla contagem de sobreposição e sem contar área externa. Área
  disponível é a área do ambiente menos a ocupada.
- A representação visual é um SVG com o ambiente e um retângulo por
  objeto na posição e dimensões efetivas, identificado pelo id; objeto
  sobreposto ou fora dos limites aparece com preenchimento distinto.
  Mover e girar refletem na representação.
- O estado é salvo em arquivo; recuperar recarrega o ambiente e ele
  continua editável.
