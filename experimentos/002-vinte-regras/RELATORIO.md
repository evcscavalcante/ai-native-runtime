# Experimento 002 — teste das 20 regras

Data: 2026-12-18. Dados 100% sintéticos, regras genéricas de domínio escritas para este teste (nenhuma copiada de sistema real). Nenhum acesso ao repositório privado EvCS, nada publicado no GitHub. Execução local em `~/workspace/ai-native-runtime-exp2/`.

Pergunta: de 20 regras típicas de laboratório geotécnico/controle tecnológico, quantas cabem nas primitivas atuais do núcleo do experimento 001, quantas exigem primitiva nova genérica e quantas só com código específico?

Primitivas do experimento 001: `require_related_record_not_expired`, `require_related_date_not_future`, `immutable_in_state`, mais a estrutura declarativa (entidades, campos, relações, estados/transições, permissões por papel).

Método: cada regra foi testada isolada — variante do modelo contendo só aquela regra — com um caso válido que deve passar e um inválido que deve bloquear, usando o núcleo sem alteração para as regras A. Para as B, as primitivas novas foram implementadas de forma genérica no núcleo e os testes re-rodados. Ao final, caminho feliz com o modelo completo (todas as regras juntas) e regressão do experimento 001 com o núcleo novo. Saídas completas em `saida-20-regras.txt` e `saida-regressao-001.txt`.

## Resultado: A=5, B=13, C=2 (20/20 testes com o resultado esperado)

| # | Regra (linguagem natural) | Classe | Como foi expressa |
|---|---|---|---|
| R01 | Ensaio só executa com calibração do equipamento vigente | A | `require_related_record_not_expired` (original) |
| R02 | Ensaio só executa com treinamento do operador vigente | A | mesma primitiva, outra entidade |
| R03 | Registro assinado é imutável | A | `immutable_in_state` (original) |
| R04 | Só o encarregado assina | A | permissão estrutural do modelo |
| R05 | Estados em sequência, sem pular etapa | A | transições estruturais do modelo |
| R06 | Equipamento inativo não executa ensaio | B | `require_expression`: estado do relacionado |
| R07 | Resultado entre 90 e 110 para aprovar | B | `require_expression`: faixa |
| R08 | Ocorrência exige justificativa para assinar | B | `require_expression`: obrigatoriedade condicional |
| R09 | Quem executou não pode aprovar | B | `require_expression`: `actor_id != executado_por` |
| R10 | Amostra ensaiada em até 7 dias da coleta | B | `require_expression`: `days_between(...) <= 7` |
| R11 | Temperatura ambiente entre 15 e 30 °C | B | `require_expression`: faixa |
| R12 | Umidade calculada das massas úmida e seca | B | `derived_field`: fórmula aritmética |
| R13 | Densidade calculada de massa/volume | B | `derived_field` |
| R14 | Código de amostra único por obra | B | `unique_field` com escopo |
| R15 | Serial de equipamento único | B | `unique_field` sem escopo |
| R16 | Mínimo de 3 leituras para aprovar | B | `require_related_aggregate` count |
| R17 | Média das leituras entre 90 e 110 | B | `require_related_aggregate` avg |
| R18 | Encarregado libera bloqueio com justificativa registrada | B | `override` (meta-regra sobre R01 e R10) |
| R19 | Proibido excluir registro antes do prazo de retenção | C | núcleo não tem operação de exclusão |
| R20 | Umidade ótima por ajuste de curva sobre os pontos | C | regressão sobre conjunto não cabe nas primitivas |

Evidência resumida (saída real de `python3 teste_20_regras.py`, 0,066 s): cada regra A/B aceitou o caso válido e bloqueou o inválido com a mensagem declarada no modelo; R12 recalculou a umidade ao editar a massa (10,0 → 5,0); R18 bloqueou sem justificativa e com papel errado, liberou com encarregado + justificativa e gravou o override no evento de auditoria, nos dois bloqueios (calibração e prazo); integração com o modelo completo terminou em estado `assinado`, umidade 10,0, densidade 1,8, cadeia de hash íntegra.

## Primitivas novas (todas genéricas, sem nome de domínio)

1. **`require_expression`** — predicado booleano sobre campos do registro, do relacionado (`rel_<campo>_<atributo>`, `rel_<campo>_state`), `actor_id`, `today` e funções `days_between`/`non_empty`/`abs`/`min`/`max`/`round`. Avaliador AST com lista branca; variável ausente recusa (fail-closed). Serviu a **6 regras** (R06–R11).
2. **`derived_field`** — campo calculado por expressão aritmética na criação e na edição. Serviu a **2 regras** (R12, R13).
3. **`unique_field`** — unicidade de campo, opcionalmente dentro de escopo. Serviu a **2 regras** (R14, R15).
4. **`require_related_aggregate`** — count/avg/min/max/sum dos registros que apontam para este, com limites. Serviu a **2 regras** (R16, R17).
5. **`override`** — meta-regra: regra bloqueante declara papéis que a liberam com justificativa obrigatória; a liberação entra no evento. Serviu a **2 bloqueios** (R01 e R10, via R18).

## Custo medido

- Núcleo: 154 → **314 linhas** (+160 líquidas; diff: 192 linhas adicionadas, 32 removidas). O avaliador de expressões é a maior parte do crescimento.
- Modelo das 20 regras: 354 linhas de JSON (8 entidades, 15 regras declaradas; R04/R05 são estruturais, R18 é meta-regra, R19/R20 não entraram).
- Script de testes: 282 linhas. Tempo total dos 20 testes + integração: 0,066 s.
- Regressão do experimento 001 com o núcleo novo: **passou integral** (tarefas a–f, 0 ocorrências de "ERRO", cadeia íntegra, biblioteca no mesmo núcleo).

## Onde a hipótese sofreu mais

1. **Só 5 de 20 couberam no que já existia.** O vocabulário original era estreito demais; a hipótese não se sustenta com 3 primitivas, sustenta-se — neste teste — com 8.
2. **`require_expression` é uma mini-linguagem.** Ela sozinha cobriu 6 regras porque é, no fundo, programação escrita dentro do JSON. O ganho real não é "sem código", é código de regra num lugar só, legível, versionável e interpretado por um núcleo pequeno — mas quem escreve a expressão continua programando, e expressão errada bloqueia ou libera errado. A fronteira entre "modelo declarativo" e "low-code" ficou fina aqui, e é honesto dizer isso.
3. **Viés de seleção.** Eu escrevi as 20 regras já conhecendo as primitivas que pretendia propor. Regras reais de um laboratório — com exceções históricas, normas com tabelas de correção, arredondamentos normativos, unidades — provavelmente empurram mais casos para C. O número A/B/C mede este conjunto, não o domínio inteiro.
4. **C de verdade existe e é estrutural.** Retenção/exclusão exige operação nova no núcleo (não só regra); ajuste de curva exige algoritmo sobre conjunto relacionado. Notificação automática de vencimento, nem testada aqui, exigiria agendador/efeito colateral — outra categoria fora do núcleo atual.
5. **Limites das primitivas novas, não resolvidos:** `actor_id` é declarado por quem chama, não autenticado (segregação R09 vale o quanto vale a identidade); unicidade é verificação em processo único, sem garantia sob concorrência; agregado só enxerga filhos diretos; campo derivado não tem unidade, arredondamento normativo nem proteção contra divisão por zero além da recusa; override é poder de liberar bloqueio — governança de quem pode e auditoria de uso viram problema de produto, não de primitiva.

## Recomendação honesta: investigar, com o próximo corte bem definido

O resultado é favorável mas não conclusivo: 18 de 20 regras couberam num núcleo genérico de 314 linhas, e cada primitiva nova serviu a pelo menos 2 regras — não foi primitiva sob medida por regra. Ao mesmo tempo, a primitiva que mais rendeu é uma linguagem de expressões, o que desloca a pergunta: o ganho está em a IA escrever e manter essas expressões a partir de linguagem natural com segurança, não em elas não existirem.

Próximo experimento discriminante sugerido: pegar regras descritas por outra pessoa (ou extraídas de uma norma pública, sem copiar sistema real), sem eu conhecer a lista antes, e medir quantas a IA expressa corretamente nas 8 primitivas atuais, quantas expressa errado silenciosamente e quantas pede primitiva nova. Erro silencioso de expressão é o risco que este teste, com regras minhas, não mediu.

## Arquivos

- `nucleo.py` (314 linhas, estendido) e `nucleo-original-001.py` (154, referência)
- `modelo-20-regras.json` (354 linhas)
- `teste_20_regras.py` (282 linhas) e `saida-20-regras.txt`
- `regressao001/` (experimento 001 re-rodado com o núcleo novo) e `saida-regressao-001.txt`
