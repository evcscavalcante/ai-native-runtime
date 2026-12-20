# Descrição funcional equivalente das capacidades (para o braço convencional)

Documento produzido pelo coordenador a partir do pacote persistido, para
equidade de informação funcional. Custo de produção contado na medição.

Empréstimos: usuários ana e bruno (operador), carla (leitor) e, desde
M4, diego (admin). Itens furadeira, escada, projetor e, desde M4,
betoneira, cada um disponível ou emprestado com
com_quem e prazo. Operações emprestar e devolver exigem operador ou
admin; emprestar exige item disponível e usuário destino existente;
devolver exige item emprestado, calcula dias_atraso (dias após prazo,
mínimo 0) e atrasado (desde M2, só se dias_atraso > 2 — tolerância de
2 dias; registros antigos não são recalculados, ex.: devolução da escada
com 1 dia continua registrada como atrasada pelo critério da época).
Renovar
(M1): operação renovar(ator, item, hoje, novo_prazo) exige operador ou
admin e item emprestado; atualiza o prazo e registra evento tipo
renovacao com data, prazo_anterior e novo_prazo; trajetória menciona a
renovação. Histórico append-only de eventos empréstimo/devolução/
renovação; estado persistido em JSON; recusas devolvem motivo e
trajetória sem alterar estado.

Editor 2D: ambiente retangular largura x comprimento; objetos
retangulares com largura, comprimento, posição x,y e rotação em múltiplos
de 90 graus (90/270 trocam dimensões efetivas). Operações criar ambiente,
inserir (recusa duplicado, dimensão não positiva, rotação inválida, objeto
maior que ambiente), mover, girar, remover (M5: remover(id) remove objeto
existente, registra evento objeto_removido no histórico e persiste;
remover inexistente é recusado sem alterar estado), salvar, recuperar,
consultar
(sobreposições com área de interseção, fora dos limites, área ocupada da
união recortada ao ambiente sem dupla contagem, área disponível, itens
com caixa efetiva e rotação) e renderizar SVG (vermelho fora dos limites,
laranja sobreposto, azul claro normal). Convenção desde M3: objetos
encostados (trecho de borda comum) são conflito — aparecem em
sobreposicoes como [a, b, 0] e renderizam com cor de sobreposição
(laranja); toque só de canto (ponto) não é conflito; área ocupada não
muda (encostado não soma área). Histórico antigo não reescrito;
consultas novas usam a convenção nova. Histórico append-only; estado
persistido em JSON.

Migração M4: ao carregar um estado já existente sem betoneira, o sistema
a adiciona como disponível e persiste, sem alterar registros nem
histórico (idempotente: se betoneira já existir, não sobrescreve);
diego (admin) vale também para o estado antigo, pois usuários são
definidos no código. Estado novo já nasce com betoneira.
