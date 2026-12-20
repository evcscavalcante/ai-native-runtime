# Medição — experimento de evolução (2026-12-20)

Série de 5 mudanças registrada antes da execução em
`evolucao/SERIE-MUDANCAS.md`: M1 renovar empréstimo, M2 tolerância de
atraso de 2 dias (mudança de critério), M3 encostado é conflito (quebra de
convenção), M4 novo item/usuário com migração do estado existente, M5
remover objeto. Capacidades: empréstimos e editor 2D. Três braços em
sessões separadas e isoladas: com histórico (pacote B + relatórios),
sem histórico (só pacote B + série), convencional (código A + descrição
funcional equivalente + série). Verificação independente do coordenador
em `evolucao/verificar.py`, resultados em
`evolucao/resultados-verificacao.json`. Diffs por mudança calculados dos
snapshots M1–M5 em `evolucao/diffs-por-mudanca.json` (JSON de capacidade
normalizado com indentação para contagem de linhas/bytes, pois o arquivo
original é uma linha só).

## Contexto recebido (bytes; tokens estimados = bytes/4, estimativa)

| Braço | Pacote | Série | Extra | Total | Tokens est. |
|---|---|---|---|---|---|
| Com histórico | 20.306 | 3.983 | 26.493 (5 relatórios/desenhos) | 50.782 | ~12.696 |
| Sem histórico | 20.306 | 3.983 | 0 | 24.289 | ~6.072 |
| Convencional | 14.644 | 3.983 | 1.527 (FUNCIONAL.md) | 20.154 | ~5.039 |

Produção do FUNCIONAL.md pelo coordenador: 1.527 bytes, contado como
custo de documentação do braço convencional; manutenção dele entra nos
bytes alterados abaixo.

## Esforço por mudança (bytes alterados = adicionados+removidos no diff)

| Mudança | Com histórico | Sem histórico | Convencional |
|---|---|---|---|
| M1 renovar | 650 | 554 | 1.888 |
| M2 tolerância | 70 | 70 | 429 |
| M3 encostado | 1.183 | 961 | 900 |
| M4 migração | 2.618 | 970 | 1.461 |
| M5 remover | 690 | 491 | 764 |
| **Total** | **5.211** | **3.046** | **5.442** |
| Linhas alteradas | 147 | 81 | 99 |
| Tokens de alteração est. | ~1.303 | ~762 | ~1.361 |

Onde cada mudança morou: M2 foi só declaração nos braços B (70 bytes,
um número) contra código+doc no convencional. M1 foi quase só declaração
em B, com pequeno ajuste genérico de trajetória no motor. M3, M4 e M5
exigiram código no motor genérico nos dois braços B (convenção geométrica,
migração de registros, operação remover), não só pacote. O braço com
histórico gastou mais em M4 por criar também `migrar_estado.py` redundante
(884 bytes) além da migração automática no motor; o sem histórico fez a
migração só no motor.

## Tempo (janelas de implementação registradas nos LOG.md, segundos)

| Mudança | Com histórico | Sem histórico | Convencional |
|---|---|---|---|
| M1 | 11 | 20 | 10 |
| M2 | 6 | 1 | 6 |
| M3 | 12 | 9 | 8 |
| M4 | 14 | 9 | 12 |
| M5 | 10 | 5 | 6 |
| **Total janelas** | **53** | **44** | **42** |

Limite: janelas são de implementação por mudança, leitura inicial de
contexto fora da janela de M1; braços rodaram em paralelo na mesma VM;
tempos de agente, não de humano, e não comparáveis como produtividade
fina. Servem como ordem de grandeza: nenhuma diferença dramática.

## Qualidade, integridade, transporte (verificação do coordenador)

| Placar | Com histórico | Sem histórico | Convencional |
|---|---|---|---|
| Veredito | 24/24 | 24/24 | 24/24 |
| Trajetória | 5/5 | 5/5 | 5/5 |
| Integridade | 7/7 | 7/7 | 7/7 |
| Erro silencioso detectado | 0 | 0 | 0 |
| Regressão | limpa | limpa | limpa |
| Transporte a diretório limpo | ok | ok | ok |

Integridade conferida: histórico antigo é prefixo após todas as mudanças,
devolução antiga de 1 dia continua registrada como atrasada pelo critério
da época, recusas não alteram estado, migração M4 preserva registros.
Transporte: pacote final copiado a diretório limpo fora do workspace do
experimento, renovar e consultar executados lá com resultado correto nos
três braços (`evolucao/transporte.json`).
