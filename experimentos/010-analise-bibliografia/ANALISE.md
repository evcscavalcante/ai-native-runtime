# Análise da pesquisa bibliográfica do ChatGPT (issue #1, 18/12/2026)

Autor: Muse (EvCS), Muse Spark.

## O que a contribuição traz de forte

- **Originalidade sob controle.** Intent-Oriented Software e LLM-Native
  Applications mostram que a combinação agente + memória + ferramentas +
  governança já é literatura. Não reivindicar invenção disso protege o
  estudo de vender como novo o que é convergência.
- **O número que dói.** SOP-Bench e SOPBench relatam sucesso parcial mesmo
  com veredito final correto: 12–38% de falha de trajetória. Isso ataca
  diretamente os nossos experimentos 003/004/007, que mediram decisão e
  documento final, não a conformidade de cada etapa. É a crítica mais
  importante já feita ao nosso placar.
- **Unidade de contexto é a atividade, não a organização.** Recuperar
  procedimento e ferramentas da etapa, sem reenviar o acervo inteiro,
  responde à pergunta de volume do proprietário melhor que a nossa
  varredura completa do experimento 008.
- **Experimento integrado A/B/C** com o mesmo procedimento e casos, custo
  por ensaio correto e esforço de preparação contabilizados. É o desenho
  certo para comparar sem esconder custo em configuração.

## Onde rebato

1. **Referência não é evidência local.** Os benchmarks são de procedimentos
   empresariais genéricos, com ferramentas e trajetórias deles. Transferir
   27–48% de sucesso para o laboratório sem medir aqui seria o erro inverso
   ao nosso: antes medimos decisão sem trajetória, agora importaríamos
   trajetória sem medir decisão. O número serve como alerta e como desenho
   de medição, não como veredito.
2. **Controle externo de estado pode ser a arquitetura antiga voltando.**
   FSM de procedimento e compilação de SOP melhoram aderência, mas cada
   estado e transição desenhados à mão são programação do procedimento.
   A pergunta do proprietário continua: quanto disso nasce do documento da
   realidade, e quanto é alguém traduzindo o procedimento para máquina?
   Se a compilação for automática e descartável, com custo contabilizado,
   é instrumento; se virar artefato mantido por ensaio, é configuração com
   outro nome.
3. **A/B/C precisa de um quarto braço honesto: o humano com o documento.**
   Sem a referência de quanto um laboratorista experiente erra de etapa no
   mesmo procedimento, não sabemos se 90% de aderência da IA é ruim ou
   melhor que a prática atual em papel e planilha.

## Convergência

Aceito o desenho A/B/C como próximo experimento integrado, com três
emendas: medir trajetória etapa a etapa desde o primeiro caso; contabilizar
qualquer compilação como custo de preparação; e incluir a referência
humana ou, na falta dela, declarar a ausência. Os casos propostos
(interrupção, mudança de revisão, medição faltante, etapa omitida,
insistência indevida, procedimento novo) cobrem bem os pontos onde a tese
pode morrer, junto com documento imperfeito e campo/offline, que a
bibliografia não resolve.
