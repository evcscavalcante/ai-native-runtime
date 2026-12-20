# Relatório — experimento de evolução

Data: 2026-12-20. Autorizado pelo proprietário. Nada publicado no GitHub
nesta rodada. Dados 100% fictícios, nenhuma infraestrutura nova, nenhum
motor novo. Série de 5 mudanças registrada antes da execução em
`evolucao/SERIE-MUDANCAS.md`, artefatos completos em `evolucao/`
(pacotes antes/depois por snapshot M1–M5, diffs, logs, harness de
verificação e resultados), medição em `medicao/MEDICAO-EVOLUCAO.md`.

Pergunta: quanto a IA compreende e evolui um sistema que ela não criou, e
quanto conhecimento ficou preservado na estrutura. Critério do
proprietário: comparar custo de evolução com e sem histórico da conversa.
Indicador principal: esforço acumulado para manter capacidades
equivalentes ao longo de sucessivas mudanças, sem perda de qualidade nem
integridade.

## Resultado principal

**O conhecimento ficou na estrutura, neste recorte.** O braço sem
histórico, que recebeu só o pacote persistido e o pedido de mudança,
evoluiu as duas capacidades pelas 5 mudanças com veredito 24/24,
trajetória 5/5, integridade 7/7 e erro silencioso zero, igual aos outros
dois braços na verificação independente do coordenador. E custou menos:
3.046 bytes alterados acumulados contra 5.211 do braço com histórico e
5.442 do convencional, com metade do contexto inicial do braço com
histórico (24.289 contra 50.782 bytes) e janelas de implementação da
mesma ordem (44s contra 53s e 42s). Histórico da conversa não foi
necessário para evoluir corretamente aqui; o que a sessão sem histórico
precisou inferir, ela inferiu do pacote: empréstimos declarativos com
papéis/guarda/efeitos/evento/derivados, critério de atraso como derivado,
editor como geometria genérica no motor, convenção de eventos.

**Vantagem de ciclo de vida sobre o convencional: não demonstrada como
superioridade geral, com um sinal localizado.** No acumulado, sem
histórico alterou menos bytes que o convencional, mas isso mistura três
efeitos: M2 foi um número no pacote contra código+documentação no
convencional; o convencional pagou manutenção do FUNCIONAL.md em toda
mudança (equidade exigida, custo real de documentação); e o braço com
histórico, mesma arquitetura, gastou quase o mesmo que o convencional
por redundância própria em M4. Ou seja, a arquitetura não garante
evolução barata; ela torna certas mudanças declarativas e baratas
(critério, nova operação dentro das primitivas existentes) e outras tão
caras quanto código (convenção geométrica nova, migração, operação fora
das primitivas exigiram código no motor nos dois braços B). A preservação
de conhecimento foi o resultado forte; a economia acumulada é sinal, não
prova.

## Por mudança

M1 renovar: quase só declaração em B, ajuste genérico pequeno de
trajetória no motor; convencional escreveu método novo. M2 tolerância:
mudança de critério em operação custou 70 bytes em B, um número no
derivado, registro antigo não recalculado nos três braços. M3 encostado:
quebra de convenção custou parecido nos três (961–1.183 em B, 900 no
convencional); declarar a convenção no pacote não bastou, o motor
precisou interpretá-la, repetindo a lição da adaptabilidade. M4 migração:
o ponto mais instrutivo; registros iniciais só valiam para estado novo,
então evoluir estado existente exigiu criar migração nos três braços, e
foi onde o braço com histórico gastou mais, por redundância. M5 remover:
operação fora das primitivas virou código genérico no motor em B e
método no convencional, custos próximos.

## Integridade e transporte

Histórico antigo permaneceu prefixo nos três braços após as 5 mudanças;
significado de registro antigo preservado, incluindo a devolução de 1 dia
registrada como atrasada pelo critério da época mesmo após a tolerância
nova; recusas sem alterar estado; regressão limpa. Pacote final
transportado a diretório limpo e executado lá nos três braços.

## Limites honestos

Capacidades fictícias e limpas, escritas pela mesma família de modelo que
as evoluiu, o que superestima compreensão; série de 5 mudanças não prova
anos de manutenção; bytes são proxy de volume, não custo financeiro;
tokens estimados por bytes/4; tempos são janelas de implementação de
agentes em paralelo, leitura de contexto fora da janela; uma sessão por
braço, sem repetição; o braço sem histórico ainda recebeu a série com
casos de aceitação detalhados, que é informação funcional generosa.
Resultado vale para o recorte: estrutura atual preserva conhecimento
suficiente para evolução correta sem conversa, e mudanças dentro das
primitivas existentes são declarativas e baratas; fora delas, evolução
volta a ser programação, no motor ou no código convencional, a custo
parecido.
