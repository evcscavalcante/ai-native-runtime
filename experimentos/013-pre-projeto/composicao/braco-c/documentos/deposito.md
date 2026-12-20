# Planejador de ocupação de depósito com custo

Documento depositado para interpretação. Unidade: metro. Atores: ana e
bruno são responsáveis; carla é admin.

O depósito é um ambiente retangular com largura, comprimento e preço por
metro quadrado ocupado. Objetos retangulares têm dimensões próprias,
posição x,y no canto superior esquerdo da caixa efetiva, rotação em
múltiplos de 90 graus (90 e 270 trocam largura e comprimento efetivos),
responsável e estado ativo ou liberado.

Permissões: responsável insere objeto para si mesmo; inserir para outro,
mover, girar ou liberar objeto de outro responsável, só o admin; ator
desconhecido é recusado. Objeto liberado sai da ocupação e do custo,
permanece no registro e no histórico, e não pode mais ser movido nem
girado. Toda mutação aceita gera evento no histórico imutável com tipo,
objeto e ator; recusa não gera evento.

Recusas: dimensão zero ou negativa, preço negativo, objeto maior que o
ambiente, id duplicado, rotação fora dos múltiplos de 90 graus, objeto
inexistente, falta de permissão.

Área ocupada é a união dos objetos ativos recortada ao ambiente, sem
dupla contagem de sobreposição e sem contar área externa. Área livre é a
área total menos a ocupada. A área por responsável reparte região coberta
por mais de um responsável em partes iguais entre eles, de modo que a
soma das áreas por responsável é a área ocupada. Custo por responsável é
área por responsável vezes o preço por metro quadrado; custo total é área
ocupada vezes o preço.

Conflito, nesta convenção, é apenas sobreposição com área maior que zero.
Objetos encostados na borda não são conflito. Objeto ativo que passa de
qualquer borda é identificado como fora dos limites.

Persistência: estado salvo em arquivo a cada mutação; recuperar recarrega
do arquivo e continua editável, com responsável, estado e histórico
preservados. Representação visual em SVG com retângulo por objeto ativo,
conflito e fora dos limites em cores distintas, liberado fora da
representação de ocupação.
