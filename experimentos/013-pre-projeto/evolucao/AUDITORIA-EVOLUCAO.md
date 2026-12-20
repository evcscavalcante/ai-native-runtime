# Auditoria independente — experimento de evolução

Data: 2026-12-20. Auditor separado do coordenador e dos três braços.
Nada publicado no GitHub nesta rodada; artefatos da auditoria em
`evolucao/auditoria/`. Desenvolvimento segue pausado; nenhum experimento
novo além desta auditoria.

Distinção do proprietário aplicada: reprodução dos testes publicados e
reprodução do processo de revisão pela IA são evidências diferentes.
As duas foram feitas, separadas. Veredito adiantado: **as duas
reproduziram**, com ressalvas de método registradas abaixo que não
mudam o sinal, mas delimitam o que ele prova.

## Parte 1 — Reprodução dos testes publicados

### Hashes e harness

- `sha256sum -c evolucao/originais.sha256`: **9/9 OK** (motor, duas
  capacidades, dois módulos convencionais, quatro estados).
  Saída em `auditoria/hashes-originais.txt`.
- `verificar.py` reexecutado a partir dos artefatos: resultado
  **idêntico** ao `resultados-verificacao.json` publicado — veredito
  24/24, trajetória 5/5, integridade 7/7 nos três braços, sem falhas.
  Saída em `auditoria/verificacao-reexecutada.json`.
- Transporte refeito pelo auditor (pacote final copiado a diretório
  limpo em /tmp, renovar + consultar executados lá): ok nos três
  braços, sobreposições `[["cadeira","mesa",0]]`, ocupada 7, igual ao
  `transporte.json` publicado. Saída em
  `auditoria/transporte-reexecutado.json`. Ressalva de artefato: o
  transporte original não tinha script publicado, só o JSON de
  resultado; a reexecução acima é do auditor, equivalente, não o
  script original.
- Pacote final de cada braço é idêntico ao seu snapshot-M5
  (`diff -r` vazio nos três). Contagem de artefatos: 125 arquivos em
  `evolucao/` + relatório + medição = 127, como publicado.

### Recálculo independente dos bytes alterados

Recalculado dos snapshots (originais → M1 → … → M5) com script próprio
do auditor (`auditoria/recalcular.py`, saída
`auditoria/recalculo-diffs.json`), sem ler `diffs-por-mudanca.json`:
difflib unified n=0, bytes adicionados+removidos, JSON normalizado.

| Mudança | Com histórico | Sem histórico | Convencional |
|---|---|---|---|
| M1 | 650 | 554 | 1.888 |
| M2 | 70 | 70 | 429 |
| M3 | 1.183 | 961 | 900 |
| M4 | 2.618 | 970 | 1.461 |
| M5 | 690 | 491 | 764 |
| **Total** | **5.211** | **3.046** | **5.442** |
| Linhas | 147 | 81 | 99 |

**Exatamente os números publicados, por mudança e no total.**
Redução sem histórico vs convencional recalculada dos brutos:
(5.442 − 3.046) / 5.442 = **44,03%**, os 44,0% relatados. Sem vs com
histórico: 41,5% menor.

Ressalva de método, sem divergência numérica: a medição original diz
JSON "normalizado com indentação" sem dizer quanto. O valor que
reproduz os números é indent=1. Com indent=2 os totais B sobem para
5.333 (com) e 3.159 (sem), convencional inalterado, e a redução cai
para 41,9%. Ou seja, o percentual exato depende de convenção de
contagem não declarada; o sinal e a ordem de grandeza não dependem.

### Contexto e tempos conferidos

- Pacote B: 17.252 + 1.045 + 114 + 877 + 1.018 = 20.306. Pacote A:
  3.655 + 9.116 + 861 + 1.012 = 14.644. Série: 3.983. FUNCIONAL.md:
  1.527. Extra do braço com histórico: os 5 relatórios/desenhos somam
  exatamente 26.493. Totais 50.782 / 24.289 / 20.154 conferem.
- Janelas dos LOG.md somam 53s / 44s / 42s, como publicado, com os
  limites já declarados (leitura de contexto fora, agentes em
  paralelo, tempos de agente).

### Decomposição dos 44,0% (auditoria, não estava no relatório)

- A vantagem está concentrada: M1 sozinha responde por 1.334 dos
  2.396 bytes de diferença (56%). M2: 359. M4: 491. M5: 273. M3 foi
  mais cara sem histórico que no convencional (+61).
- Manutenção do FUNCIONAL.md é 2.498 dos 5.442 bytes do convencional
  (45,9%), mais que a diferença inteira. Só código, o convencional
  alterou 2.944 bytes, menos que os 3.046 do sem histórico. Isso não
  invalida a comparação — documentação equivalente era exigência de
  equidade e as declarações B também são contadas nos diffs — mas
  mostra que boa parte do ganho medido é "não manter documento
  separado porque a estrutura é o documento", não "escrever menos
  lógica". Fronteira da métrica: a produção inicial do FUNCIONAL.md
  (1.527 bytes) entrou no contexto, não nos bytes alterados; se
  entrasse no acumulado, o convencional iria a 6.969 e a redução a
  56,3%. A métrica publicada é de alteração, não de esforço total.

### Limites do harness encontrados na auditoria

- Trajetória 5/5 é placar fraco: `traj_ok` exige só lista com ≥2
  strings não vazias, não confere mencionar a operação, como a série
  pede. As trajetórias reais podem estar certas; o harness não prova.
- Checagem de SVG em M3 exige só `data-id="mesa"` e "orange" em algum
  lugar; não prova cadeira laranja nem armário não-laranja.
- M4 no harness não confere diretamente "furadeira continua com ana"
  (confere betoneira, carla recusada e prefixo). Os LOGs dos braços
  registram essa conferência nos testes próprios.
- "Erro silencioso zero" significa nenhum detectado por estas
  checagens, não prova de ausência.
- `diff-final.txt` dos braços B cobre só `motor.py`, não capacidades
  nem estado; como diff final é incompleto. Os snapshots, que são a
  base do recálculo, estão completos.

Nenhuma divergência numérica entre relatório, medição e artefatos foi
encontrada. As ressalvas são de força de checagem e de convenção de
contagem, não de número errado.

## Parte 2 — Reprodução do processo de revisão sem histórico

Sessão nova e separada, sem histórico desta conversa, recebeu somente
o pacote persistido original (20.306 bytes) e a série de mudanças
(3.983 bytes) — o mesmo contexto do braço sem histórico, 24.289 bytes
— em `auditoria/reproducao-processo/entrada/`, com instrução de não
ler nada fora da entrada nem as soluções publicadas. Evoluiu M1–M5,
entregou pacote final, snapshots M1–M5, LOG e testes próprios
(65/65 verificações próprias) em
`auditoria/reproducao-processo/saida/`.

Verificação do auditor com o mesmo harness publicado, sobre a
reprodução: **veredito 24/24, trajetória 5/5, integridade 7/7**, sem
falhas (`auditoria/reproducao-processo/verificacao-reproducao.json`).

Bytes alterados da reprodução, mesmo método de contagem
(`auditoria/reproducao-processo/diffs-reproducao.json`):

| Mudança | Sem histórico publicado | Reprodução | Diferença |
|---|---|---|---|
| M1 | 554 | 430 | −124 |
| M2 | 70 | 70 | 0 |
| M3 | 961 | 1.087 | +126 |
| M4 | 970 | 1.004 | +34 |
| M5 | 491 | 409 | −82 |
| **Total** | **3.046** | **3.000** | **−46 (−1,5%)** |

O processo se reproduziu: mesma qualidade nos placares, custo
acumulado praticamente igual (redução vs convencional seria 44,9%),
e convergência de soluções sem contato entre sessões — M2 idêntica
byte a byte no custo, mesma convenção declarada `encostado_eh_conflito`
em M3, mesmo evento `retangulo_removido` em M5, mesma estratégia de
migração em M4 (registros iniciais ausentes incorporados ao operar,
persistindo só em operação concluída). Divergências instrutivas: na
reprodução, M1 foi **só declaração** (430 bytes na capacidade, motor
intocado), enquanto as duas sessões publicadas também tocaram o motor
para trajetória (64 e 225 bytes) — ou seja, a fronteira "dentro das
primitivas" de M1 é ainda mais limpa do que o publicado sugere. M3
custou mais na reprodução (+126), M5 menos (−82): variação normal de
quem escreve código no motor.

Limites desta evidência: mesma família de modelo escrevendo,
publicando e reproduzindo, o que superestima compreensão entre
modelos diferentes; série com casos detalhados é informação generosa;
o isolamento foi por instrução, não por sandbox técnica — a sessão
tinha acesso ao filesystem e foi instruída a ler só a entrada; não há
evidência de violação e as inferências registradas no LOG dela são
consistentes com leitura só do pacote, mas isolamento por instrução é
mais fraco que isolamento imposto. Uma reprodução não é distribuição:
são agora duas sessões sem histórico com o mesmo resultado, não uma
taxa de sucesso medida.

## Parte 3 — Mapa das cinco mudanças por tipo de evolução

Classificação do auditor, com divisão declarada nas mistas. Custos em
bytes alterados.

| Mudança | Tipo | Com hist. | Sem hist. | Convencional | Reprodução |
|---|---|---|---|---|---|
| M1 renovar | Dentro (mista leve) | 650 | 554 | 1.888 | 430 |
| M2 tolerância | Dentro puro | 70 | 70 | 429 | 70 |
| M3 encostado | Fora | 1.183 | 961 | 900 | 1.087 |
| M4 betoneira/diego | Migração (mista) | 2.618 | 970 | 1.461 | 1.004 |
| M5 remover | Fora | 690 | 491 | 764 | 409 |
| Dentro M1+M2 | | 720 (13,8%) | 624 (20,5%) | 2.317 (42,6%) | 500 (16,7%) |
| Fora M3+M5 | | 1.873 (35,9%) | 1.452 (47,7%) | 1.664 (30,6%) | 1.496 (49,9%) |
| Migração M4 | | 2.618 (50,2%) | 970 (31,8%) | 1.461 (26,8%) | 1.004 (33,5%) |

Onde cada mudança morou, por arquivo:

- **M1, dentro:** operação nova declarada na capacidade (425–490
  bytes; 430 na reprodução, sem tocar motor). Nas sessões publicadas,
  ajuste pequeno de trajetória no motor (64 sem, 225 com histórico).
  Convencional: método novo 1.230 + documentação 658. Trabalho de
  programação evitado aqui é o maior do experimento.
- **M2, dentro puro:** um número no derivado, 70 bytes idênticos nas
  três sessões B. Convencional: 127 de código + 302 de documentação.
  Mudança de critério é o caso ideal da arquitetura.
- **M3, fora:** declaração da convenção custou 68–71 bytes e não
  bastou; o motor precisou interpretá-la (890–1.115 bytes; 1.016 na
  reprodução). Custo igual ou maior que o convencional (900). Quebra
  de convenção geométrica continua sendo programação.
- **M4, migração mista:** ator e registro declarados (185–365 bytes)
  são parte "dentro"; a migração em si é código no motor (605 sem,
  732 reprodução, 1.462 com histórico, que ainda somou script
  redundante de 884 e 87 de estado migrado). Convencional: 796 de
  código com migração no carregamento + 665 de documentação.
  Preservar dados e significado custou, nas sessões enxutas, cerca de
  um terço de todo o esforço acumulado — e foi o que o desenho
  original menos previu.
- **M5, fora:** operação nova no motor (371–652 bytes) + bump de
  versão da capacidade (38). Convencional: 475 + 289. Mais barato em
  B, mas é código genérico novo, não declaração.

Leitura do mapa: dentro das primitivas, a arquitetura evita
programação de verdade e o ganho é grande (500–624 contra 2.317 do
convencional em M1+M2). Fora das primitivas e em migração, que somam
cerca de 80% do custo B, evolução volta a ser programação a custo
parecido com o convencional, às vezes maior (M3). Ampliar a fronteira
"dentro" sem inchar a infraestrutura é o problema que fica — e
migração, não criação, é onde o custo de vida real se concentra.

## Leitura honesta final

Resultado reproduzido nas duas evidências. Testes: números exatos,
harness idêntico, hashes íntegros, transporte refeito. Processo: uma
segunda sessão sem histórico evoluiu igual, com custo acumulado a
1,5% do publicado e convergência de soluções. Isso fortalece a
afirmação central no recorte: o conhecimento necessário para evoluir
ficou na estrutura mais os casos da série, não na conversa.

O que continua não provado: superioridade econômica geral (a vantagem
se concentra em M1 e na não-manutenção de documento separado; só
código, o convencional alterou menos); compreensão entre modelos de
famílias diferentes; evolução em capacidades reais, sujas e grandes;
anos de manutenção; e qualquer conversão de bytes em tokens, tempo
ou dinheiro. O mapa de fronteiras mostra onde o ganho mora e onde
ele acaba: dentro das primitivas, declaração barata; fora e em
migração, programação como sempre. Desenvolvimento pausado até o
proprietário decidir o próximo passo a partir desta compreensão.
