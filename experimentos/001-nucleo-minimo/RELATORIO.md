# Experimento mínimo — IA como camada de interpretação sobre modelo declarativo

Data: 2026-12-18. Dados 100% sintéticos. Nenhum acesso ao repositório privado EvCS, nenhum dado real, nada publicado no GitHub. Execução local em `~/workspace/ai-native-runtime-exp/`.

## O que foi construído

- `modelo-laboratorio.json` (194 linhas) — domínio fictício: equipamento, calibração, verificação, amostra, operador, ensaio, registro. Entidades, campos, relações, estados, transições permitidas, permissões por papel e 3 regras declaradas.
- `modelo-biblioteca.json` (94 linhas) — segundo domínio independente: livro, leitor, empréstimo.
- `nucleo.py` (154 linhas, Python sem dependências) — núcleo determinístico genérico: persistência em arquivo JSON, eventos encadeados por hash (auditoria), validação de transição, permissões, aplicação das regras declaradas, hash de conteúdo na transição (assinatura simulada). Não contém lógica de domínio, tela ou consulta.
- `experimento.py` (110 linhas) — massa sintética + tarefas (a)–(f). Data fixa 2026-12-18 para reprodutibilidade.

Primitivas de regra que o núcleo sabe interpretar (só 3): `require_related_record_not_expired`, `require_related_date_not_future`, `immutable_in_state`.

## Evidência (saída real de `python3 experimento.py`, salva em `saida.txt`)

- Massa: 9 registros criados só via operações genéricas (`create`).
- (a) Equipamentos com calibração vencida: `[["Balança fictícia B", ["2026-01-31"]]]` — correto.
- (b) Ensaio com calibração vencida: `BLOQUEADO -> Ensaio bloqueado: equipamento sem calibração vigente na data. (regra calibracao-vigente-para-ensaio)`
- Permissão: laboratorista tentando assinar: `RECUSADO -> Papel 'laboratorista' sem permissão para 'transition:ensaio:assinado'`.
- (c) Alterar registro assinado: `RECUSADO -> Registro assinado é imutável. (regra registro-assinado-imutavel)`; conteúdo preservado.
- (d) Regra nova (verificação vencida bloqueia) adicionada **só ao modelo** (`modelo-laboratorio-v2.json`, 205 linhas): ensaio antes permitido passou a `BLOQUEADO`. Hash do núcleo antes/depois idêntico (`f41640d72bba`), ou seja, zero alteração de código.
- (e) Reinício em processo novo: `registros 11 eventos 14 cadeia_integra True`; registro assinado recuperado íntegro.
- (f) Biblioteca no mesmo núcleo sem alteração: leitor suspenso bloqueado pela regra declarada; empréstimo devolvido imutável; cadeia íntegra.
- Repetição: segunda execução produziu saída idêntica (diff vazio, exceto hash/tempo).

## Métricas medidas

- Linhas: núcleo 154; modelo laboratório 194; modelo biblioteca 94; script de tarefas/massa 110.
- Tempo total do experimento: 0,050 s internos (0,110 s de parede com `time`). Escala minúscula; não extrapolar.
- Tarefas (a)–(f): 6/6 com resultado esperado na primeira execução completa.
- Código específico de comportamento por domínio: 0 linhas no núcleo para os dois domínios; a regra nova da tarefa (d) custou 11 linhas de JSON e 0 de código.

## O que funcionou sem código por comportamento

- Bloqueio por calibração vencida, imutabilidade pós-assinatura, permissão de assinatura por papel, transições de estado, auditoria encadeada, persistência/recuperação e o segundo domínio inteiro — tudo dirigido pelo modelo declarativo.
- Mudar comportamento (nova regra de bloqueio) foi edição de dados, não de programa, com efeito imediato e explicação legível vinda da própria regra.

## O que exigiu código (onde a hipótese encosta no limite)

1. **Consulta (a) não veio do modelo.** Listar vencidos exigiu ~6 linhas de travessia escritas pelo agente no script. O núcleo não tem linguagem de consulta; a IA compõe a consulta lendo modelo+estado, mas isso é código gerado na hora, não interpretação pura. Em escala, isso vira custo e risco de divergência entre repetições — não medido aqui.
2. **Primitivas de regra são finitas.** Só 3 tipos. Uma regra fora desse vocabulário (ex.: cálculo de compactação, média com tolerância, regra condicional composta) exige nova primitiva no núcleo — ou seja, código. A pergunta real vira: quantas primitivas cobrem 95% das regras de um domínio real?
3. **Assinatura é hash, não identidade.** Não há chave, certificado nem prova de quem assinou além do papel declarado no evento.
4. **Sem interface.** Composição de tela a partir do modelo não foi testada.
5. **Sem concorrência/offline/sincronização.** Um processo, um arquivo. Conflito, duplicidade e reconexão — justamente os problemas reais do EvCS — ficaram fora.
6. **Modelo verboso.** 194 linhas de JSON para 7 entidades; declarativo também é uma forma de programação, como o README já alertava. O ganho não é "zero descrição", é descrição única reutilizável.

## Limitações honestas

Experimento de brinquedo, um único agente, uma única execução de cada tarefa, sem comparação com implementação convencional equivalente, sem medição de custo de inferência nem de divergência entre repetições de um modelo de linguagem. Nada aqui prova ganho em sistema real; prova apenas que a mecânica modelo+núcleo funciona para regras simples em dois domínios.

## Recomendação: investigar (não descartar, não escalar)

A mecânica se sustentou onde foi testada e o ponto de ruptura ficou localizado: vocabulário de primitivas e consultas compostas pela IA. Próximo experimento discriminante: pegar 20 regras reais típicas de laboratório (descritas em linguagem natural, dados fictícios) e contar quantas cabem nas primitivas atuais, quantas exigem primitiva nova e quantas exigem código específico. Se a maioria couber em poucas primitivas genéricas, a hipótese ganha corpo; se cada regra pedir uma primitiva sob medida, ela é low-code com outro nome.
