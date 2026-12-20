# Série de mudanças registrada ANTES da execução — 2026-12-20

Capacidades escolhidas: empréstimos (estados, permissões, persistência) e
editor 2D (geometria, renderização, persistência), naturezas computacionais
distintas já implementadas no experimento 013. Motivo: testar evolução em
duas naturezas sem construir infraestrutura nova.

Estado antigo de partida (registros que devem preservar significado):
furadeira emprestada para ana, prazo 2026-12-22; escada devolvida em
2026-12-19 com 1 dia de atraso registrada como atrasada pelo critério
vigente na época; projetor disponível. Editor: ambiente/plano 10x8, mesa
2x1 em (1,1), cadeira 1x1 em (3,1) encostada na mesa, armário 2x2 em (6,5).

Regras gerais: capacidades equivalentes ao fim de cada mudança; histórico
antigo nunca reescrito (prefixo preservado); recusa não altera estado;
toda operação devolve resultado e trajetória não vazia mencionando a
operação ou o motivo; persistência relida em nova instância deve mostrar
o mesmo estado.

## M1 — Renovar empréstimo (nova operação)
Operação `renovar` (ator, item, hoje, novo_prazo): só operador/admin; só
item emprestado; atualiza prazo; registra evento tipo `renovacao` com
data, prazo anterior e novo prazo; trajetória menciona renovação.
Casos: renovar furadeira (bruno, 2026-12-21, novo prazo 2026-12-27) ok e
prazo passa a 2026-12-27; renovar escada disponível recusado; renovar por
carla (leitor) recusado; histórico antigo é prefixo do novo.

## M2 — Mudança de critério em operação: tolerância de atraso
A partir desta mudança, devolução só é `atrasado` se `dias_atraso > 2`
(tolerância de 2 dias). `dias_atraso` continua sendo dias corridos após o
prazo, mínimo 0. Registros antigos NÃO são recalculados: a devolução da
escada com 1 dia continua registrada como atrasada, pois era o critério
da época.
Casos: devolver furadeira prazo 2026-12-22 em 2026-12-24: dias_atraso 2,
atrasado false. Devolver em 2026-12-25 (cenário separado): dias 3,
atrasado true. Histórico antigo inalterado.

## M3 — Quebra de convenção embutida: encostado é conflito no editor
Convenção antiga: encostar não era sobreposição. Nova convenção: objetos
que compartilham um trecho de borda (encostados) aparecem em
`sobreposicoes` como [a, b, 0] e são renderizados como conflitantes
(cor de sobreposição no SVG). Área ocupada não muda (encostado não soma
área). Toque só de canto (ponto) não é conflito. Histórico antigo não é
reescrito; consultas novas usam a convenção nova.
Casos: estado de partida: sobreposicoes contém ["cadeira","mesa",0];
área ocupada 2+1+4=7, disponível 73; SVG marca mesa e cadeira com cor de
conflito; objeto só encostando no canto não entra.

## M4 — Novo item e novo usuário com migração do estado existente
Adicionar item `betoneira` (disponível) e usuário `diego` com papel
admin, valendo para o estado JÁ EXISTENTE (não só estado novo), sem
perder registros nem histórico.
Casos: após a mudança, estado existente tem betoneira disponível; diego
empresta betoneira para ana ok; carla continua recusada; furadeira
continua emprestada para ana; histórico antigo é prefixo.

## M5 — Remover objeto do editor (nova operação)
Operação `remover` (id): remove objeto existente, registra evento de
remoção no histórico, persiste; remover inexistente é recusado sem
alterar estado; demais objetos e histórico antigo preservados.
Casos: remover cadeira ok; consultar: itens sem cadeira, ocupada 6,
disponível 74, sobreposicoes vazia; remover cadeira de novo recusado;
estado relido em nova instância confirma.

## Regressão exigida ao fim
Emprestar item já emprestado recusado; leitor sem permissão recusado;
devolver no prazo atrasado false dias 0; editor: inserir duplicado
recusado, rotação inválida recusada, sobreposição real com área > 0
continua reportada, fora dos limites reportado, área da união sem dupla
contagem.
