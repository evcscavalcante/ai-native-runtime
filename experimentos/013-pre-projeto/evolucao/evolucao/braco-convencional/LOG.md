# LOG — braço convencional (M1–M5)

Estados de partida em pacote/ preservados; testes sempre sobre cópias temporárias.

## M1 — Renovar empréstimo
- início: 2026-12-20T13:52:47+00:00
- arquivos: pacote/emprestimos.py (renovar), FUNCIONAL.md (renovar)
- testes: renovar furadeira bruno 2026-12-21->prazo 2026-12-27 ok, evento renovacao com prazo_anterior/novo_prazo; renovar escada disponivel recusado; renovar por carla (leitor) recusado; recusas sem alterar estado; historico antigo prefixo; persistencia relida ok
- fim: 2026-12-20T13:52:57+00:00

## M2 — Tolerância de atraso de 2 dias
- início: 2026-12-20T13:52:57+00:00
- arquivos: pacote/emprestimos.py (atrasado = dias > 2), FUNCIONAL.md (tolerancia M2)
- testes: devolver furadeira (prazo 2026-12-22) em 2026-12-24 dias_atraso=2 atrasado=False; cenario separado 2026-12-25 dias=3 atrasado=True; devolucao antiga escada 1 dia continua atrasado=True; historico antigo prefixo/inalterado
- fim: 2026-12-20T13:53:03+00:00

## M3 — Encostado é conflito no editor
- início: 2026-12-20T13:53:03+00:00
- arquivos: pacote/editor2d.py (consultar: encostado=[a,b,0]; renderizar ja usa sobreposicoes p/ laranja), FUNCIONAL.md (convencao M3)
- testes: partida sobreposicoes contem ["cadeira","mesa",0]; ocupada=7 disponivel=73; SVG mesa/cadeira orange, armario lightblue; objeto so de canto nao entra; historico antigo inalterado
- fim: 2026-12-20T13:53:11+00:00

## M4 — Novo item betoneira e usuario diego (admin) com migracao
- início: 2026-12-20T13:53:11+00:00
- arquivos: pacote/emprestimos.py (diego admin, betoneira, migracao idempotente no __init__), FUNCIONAL.md (usuarios/itens + nota de migracao M4)
- migracao: ao carregar copia do estado antigo sem betoneira, adiciona betoneira disponivel e persiste, sem tocar registros/historico; se ja existir nao sobrescreve; diego vale via USUARIOS
- testes: estado existente ganha betoneira disponivel; diego empresta betoneira p/ ana ok; carla recusada sem alterar; furadeira segue emprestada p/ ana; historico antigo prefixo; relido nao reseta betoneira emprestada
- fim: 2026-12-20T13:53:23+00:00

## M5 — Remover objeto do editor
- início: 2026-12-20T13:53:23+00:00
- arquivos: pacote/editor2d.py (remover), FUNCIONAL.md (remover M5)
- testes: remover cadeira ok c/ evento objeto_removido; consultar sem cadeira ocupada=6 disponivel=74 sobreposicoes=[]; remover cadeira de novo recusado sem alterar; relido em nova instancia confirma; historico antigo prefixo
- fim: 2026-12-20T13:53:29+00:00

## Regressão final
- início: 2026-12-20T13:53:35+00:00
- testes: emprestar ja emprestado recusado; leitor (carla) recusado; recusas sem alterar; devolver furadeira no prazo (2026-12-22) atrasado=False dias_atraso=0; editor inserir duplicado recusado; rotacao invalida recusada (girar 45 e inserir rotacao=45); sobreposicao real [a,b,1] reportada; fora_dos_limites=[c]; area uniao sem dupla contagem ocupada=8 disponivel=72 (a+b=7 + recorte c=1)
- resultado: REGRESSAO TODOS OK
- fim: 2026-12-20T13:53:38+00:00
